"""The only place that calls an LLM: temperature 0, disk cache, JSON mode, call log."""

import hashlib
import json
import os
import random
import re
import threading
import time
from pathlib import Path

import openai
from dotenv import load_dotenv
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "cache" / "llm"
LOG_PATH = ROOT / "results" / "llm_calls.jsonl"

MAX_ATTEMPTS = 9          # per request, for rate limits and network errors
TIMEOUT_SECONDS = 120
RETRY_MESSAGE = "Return a JSON object with the actual values, not the schema."

load_dotenv(ROOT / ".env")

# run.py fills this in so each logged call can be traced to a checker and a run
run_label = {"run_id": None, "checker": None}

_lock = threading.Lock()
_client = None
_json_mode = True         # switched off if the provider rejects response_format


class LLMError(RuntimeError):
    """The LLM gave no usable answer to this call."""


class LLMUnavailable(RuntimeError):
    """No call can succeed: bad settings, bad key, or quota used up. Stop the run."""


def model_name():
    model = os.getenv("LLM_MODEL", "").strip()
    if not model:
        raise LLMUnavailable("LLM_MODEL is empty in .env")
    return model


def thinking():
    """The LLM_THINKING setting. "off" (the default) turns the model's thinking off."""
    return os.getenv("LLM_THINKING", "").strip().lower() or "off"


def max_workers():
    """How many LLM calls may run at once (LLM_WORKERS, default 1)."""
    return max(1, int(os.getenv("LLM_WORKERS", "").strip() or 1))


def chat(messages, schema=None):
    """Send messages and return the reply text, or a dict when a pydantic schema is given.

    Replies are cached on disk by hash(model + messages + schema + thinking setting). Cached hits
    are logged too, with the tokens and time of the original call, so a run's cost can be
    computed from its log lines even when it was served from the cache.
    """
    model = model_name()
    schema_json = schema.model_json_schema() if schema else None
    key = hashlib.sha256(
        json.dumps([model, messages, schema_json, thinking()], sort_keys=True).encode()
    ).hexdigest()
    path = CACHE_DIR / f"{key}.json"

    if path.exists():
        entry = json.loads(path.read_text(encoding="utf-8"))
        _log(key, model, entry, cached=True)
        return entry["result"]

    entry = _ask(model, messages, schema, schema_json)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)
    _log(key, model, entry, cached=False)
    return entry["result"]


def _ask(model, messages, schema, schema_json):
    entry = {"result": None, "api_calls": 0, "prompt_tokens": 0,
             "completion_tokens": 0, "seconds": 0.0}
    if schema is None:
        entry["result"] = _request(model, messages, None, entry)
        return entry

    messages = messages + [{
        "role": "user",
        "content": "Reply with exactly one JSON object and nothing else. "
                   "It must match this JSON schema:\n" + json.dumps(schema_json),
    }]
    response_format = {"type": "json_schema",
                       "json_schema": {"name": schema.__name__, "schema": schema_json}}
    for attempt in range(2):      # one retry on bad JSON
        text = _request(model, messages, response_format, entry)
        try:
            entry["result"] = _parse(text, schema)
            return entry
        except (ValidationError, ValueError) as exc:
            error = str(exc)
            # only this request changes: the cache key comes from chat()'s own messages
            messages = messages + [{"role": "user", "content": RETRY_MESSAGE}]
    raise LLMError(f"no valid JSON after one retry: {error[:300]}")


def _parse(text, schema):
    data = _unwrap(json.loads(_extract_json(text)), schema)
    return schema.model_validate_json(json.dumps(data)).model_dump()


def _unwrap(data, schema):
    """Some models answer in the shape of the schema: {"properties": {<the answer>}}."""
    required = {name for name, field in schema.model_fields.items() if field.is_required()}
    inner = data.get("properties")
    if not required <= data.keys() and isinstance(inner, dict) and required <= inner.keys():
        return inner
    return data


def _strip_thinking(text):
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


def _extract_json(text):
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("the reply contains no JSON object")
    return text[start:end + 1]


def _get_client():
    global _client
    with _lock:
        if _client is None:
            settings = {k: os.getenv(k, "").strip() for k in ("LLM_API_KEY", "LLM_BASE_URL")}
            missing = [k for k, v in settings.items() if not v]
            if missing:
                # without a base URL the key would silently go to the SDK's default host
                raise LLMUnavailable(f"{' and '.join(missing)} empty in .env")
            _client = openai.OpenAI(api_key=settings["LLM_API_KEY"],
                                    base_url=settings["LLM_BASE_URL"],
                                    timeout=TIMEOUT_SECONDS, max_retries=0)
        return _client


def _request(model, messages, response_format, entry):
    """One API request, waiting and retrying on rate limits and transient errors."""
    global _json_mode
    client = _get_client()
    attempt = 0
    while True:
        extra = {"response_format": response_format} if response_format and _json_mode else {}
        if thinking() == "off":
            extra["extra_body"] = {"reasoning_effort": "none"}     # Ollama: thinking disabled
        start = time.perf_counter()
        try:
            reply = client.chat.completions.create(
                model=model, messages=messages, temperature=0, **extra)
        except openai.BadRequestError as exc:
            if "response_format" in extra and "response_format" in str(exc):
                _json_mode = False
                continue
            raise LLMError(f"request rejected: {exc}") from exc
        except (openai.RateLimitError, openai.APIConnectionError,
                openai.InternalServerError) as exc:       # APITimeoutError is a connection error
            attempt += 1
            if attempt >= MAX_ATTEMPTS:
                raise LLMUnavailable(f"gave up after {MAX_ATTEMPTS} attempts: {exc}") from exc
            wait = _wait_seconds(exc, attempt)
            print(f"  [llm] {type(exc).__name__}, waiting {wait:.0f}s "
                  f"(attempt {attempt}/{MAX_ATTEMPTS})", flush=True)
            time.sleep(wait)
            continue
        except openai.APIStatusError as exc:              # bad key, unknown model, ...
            raise LLMUnavailable(f"request failed: {exc}") from exc

        entry["seconds"] += time.perf_counter() - start
        entry["api_calls"] += 1
        if reply.usage:
            entry["prompt_tokens"] += reply.usage.prompt_tokens or 0
            entry["completion_tokens"] += reply.usage.completion_tokens or 0
        text = reply.choices[0].message.content if reply.choices else None
        text = _strip_thinking(text or "")
        if text or response_format:     # an empty JSON reply goes through the bad-JSON retry
            return text
        raise LLMError("the model returned an empty reply")


def _wait_seconds(exc, attempt):
    response = getattr(exc, "response", None)
    try:
        wait = float(response.headers.get("retry-after"))
    except (AttributeError, TypeError, ValueError):
        wait = min(60, 4 * 2 ** (attempt - 1))
    return wait + random.uniform(0, 2)


def _log(key, model, entry, cached):
    line = json.dumps({
        "time": time.strftime("%Y-%m-%dT%H:%M:%S"), **run_label, "key": key, "model": model,
        "thinking": thinking(), "cached": cached, "api_calls": entry["api_calls"],
        "prompt_tokens": entry["prompt_tokens"],
        "completion_tokens": entry["completion_tokens"],
        "seconds": round(entry["seconds"], 3),
    })
    with _lock:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
