"""Du et al. style: three agents answer, read each other's answers, and vote.

The original uses no retrieval; here every agent gets the same passages, for fairness.
Du et al. get different answers by sampling. At temperature 0 identical prompts would give three
identical agents, so each agent is numbered and reads the same passages in a different order.
"""

import json
from collections import Counter
from typing import Literal

from pydantic import BaseModel, Field

from src.baselines import RULES, scope
from src.llm import chat
from src.papers import evidence_ids, format_passages, retrieve

AGENTS = 3


class Answer(BaseModel):
    reason: str = Field(description="one or two short sentences")
    verdict: Literal["supported", "refuted"]
    chunk_ids: list[str] = Field(description="IDs of the passages the verdict rests on")


SYSTEM = """You are agent {n} of {total} who check one claim against passages from research papers. """ + RULES

REVISE = """These are the answers of the other agents:

{others}

Using their answers as additional advice, give an updated answer to the claim. Check them against the passages: keep your answer if it still holds, change it if they are right."""


def check(claim):
    chunks = retrieve(claim.text, paper_ids=scope(claim))
    prompts = [_prompt(claim.text, chunks, n) for n in range(AGENTS)]
    first = [chat(prompt, schema=Answer) for prompt in prompts]
    final = [chat(prompts[n] + _revision(first, n), schema=Answer) for n in range(AGENTS)]

    winner = Counter(a["verdict"] for a in final).most_common(1)[0][0]
    named = [c for a in final if a["verdict"] == winner for c in a["chunk_ids"]]
    return {
        "verdict": winner.upper(),
        "evidence": evidence_ids(named, chunks),
        "trace": {"round_1": first, "round_2": final},
    }


def _prompt(text, chunks, n):
    ordered = chunks[n:] + chunks[:n]
    return [
        {"role": "system", "content": SYSTEM.format(n=n + 1, total=AGENTS)},
        {"role": "user", "content": f"Passages:\n\n{format_passages(ordered)}\n\nClaim: {text}"},
    ]


def _revision(answers, n):
    others = "\n\n".join(f"Agent {i + 1}: {a['verdict']}. {a['reason']}"
                         for i, a in enumerate(answers) if i != n)
    return [
        {"role": "assistant", "content": json.dumps(answers[n])},
        {"role": "user", "content": REVISE.format(others=others)},
    ]
