# Type-Routed Claim Verification

B.Tech Project, NSUT. Prototype of a claim checker that routes each claim by type and verifies cross-paper claims with blind per-paper checks and counting in code.

A literature review mixes sentences that need very different checks. "Tool-MAD uses two debaters" can be checked against one passage. "Four of the six papers use multi-round debate" cannot, because no single passage holds the count. "We now turn to evaluation" needs no check at all. Standard checkers judge every sentence against its best passages. This system first sorts each claim by type, then runs the check that type needs:

| Claim type | Check |
|---|---|
| **Direct** (one paper) | Claim against the cited paper's passages; if that fails, search the other papers for the real source (misattribution) |
| **Cross-paper** (a count over papers) | Parse the set, property and quantifier; ask each paper the property question **blind** (without the claim); count the answers **in Python** |
| **Interpretation** | Look for a passage that contradicts the author's reading |
| **Signposting** | Not checked |

See `docs/` for the design, architecture, roadmap and evaluation metrics.

## Results

Pilot test set: 60 hand-built claims about six multi-agent hallucination-detection papers, 18 with a planted error. All checkers use the same model (`qwen3:8b` via Ollama, temperature 0, thinking off) and the same retrieval. Full tables are in [`results/scores.md`](results/scores.md).

| Metric | Standard | Debate-style | Tool-MAD-style | ClaimVer-style | GSAR-style | **Full system** |
|---|---|---|---|---|---|---|
| Cross-paper error recall (/9) | 7 | 8 | 9 | 8 | 2 | 7 |
| Overall error recall (/18) | 15 | 16 | 18 | 15 | 9 | 15 |
| False alarms (/41) ↓ | 8 | 13 | 12 | 13 | 4 | **3** |
| Flag precision | 62% | 53% | 58% | 52% | 64% | **79%** |
| Misattribution diagnosis (/3) | 0 | 0 | 0 | 0 | 0 | **2** |
| Exact verdict accuracy (/60) | 25 | 24 | 24 | 20 | 25 | **51** |
| LLM calls per claim | 1.17 | 6.00 | 4.77 | 9.60 | 1.00 | 4.17 |

How to read it:
- **Error recall is about the same for every checker except GSAR-style.** The full system's gains are fewer false alarms, more precise flags, naming the real source of a swapped citation, and the right kind of verdict (`OVERSTATED`, `MISATTRIBUTED`, `INFERENCE`, `SKIPPED`).
- **Exact accuracy favours the full system by design.** The other checkers answer only `SUPPORTED` or `REFUTED`, so at most 34 of the 60 gold verdicts are within their reach.
- **Significance (exact McNemar, Table 6 of `scores.md`):** on the exact verdict, the full system beats every other checker (p < 1e-5). On a plain flag / no-flag decision, it beats the debate-style, ClaimVer-style and GSAR-style checkers (p ≈ 0.01–0.02) but not the standard or Tool-MAD-style checkers (p = 0.18 and 0.15). The p-values are not corrected for multiple comparisons.
- **Small numbers:** one claim moves a metric by 2–50 points.

## Setup

Tested with Python 3.14 on Linux.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**LLM.** Any OpenAI-compatible endpoint works. The results above used [Ollama](https://ollama.com) locally:

```bash
ollama pull qwen3:8b
# the server ran with OLLAMA_CONTEXT_LENGTH=8192 and OLLAMA_NUM_PARALLEL=1
```

Copy `.env.example` to `.env` and fill it in:

```
LLM_API_KEY=ollama                         # any non-empty value for Ollama
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen3:8b
LLM_THINKING=off                           # Qwen3 thinking off in every call
LLM_WORKERS=1                              # how many LLM calls run at once
```

The embedding model (`BAAI/bge-small-en-v1.5`) downloads on first use. The six papers are in `data/papers/` and the test set is in `data/testset/`.

## Running

```bash
.venv/bin/python -m pytest tests/                         # counting rules and answer-key consistency

.venv/bin/python run.py full_system                       # writes results/full_system.json
.venv/bin/python run.py standard_checker
.venv/bin/python run.py debate_style                      # also toolmad_style, claimver_style, gsar_style
.venv/bin/python run.py full_system --ids C04 D17         # a few claims, printed, nothing written

.venv/bin/python score.py                                 # writes results/scores.md and scores.json
```

- **Caching.** Every LLM reply is cached in `cache/llm/` by model, messages, schema and thinking setting, so a run that stops can be started again and continues from where it stopped. The cache is not in the repository, so a fresh clone calls the model again.
- **Errors.** A checker writes no results if any claim fails; `--allow-errors` writes them with a null verdict for the failed claims.
- **Call log.** Every call (cached or not) is logged to `results/llm_calls.jsonl`, which `score.py` uses for the cost tables.

## Repository layout

```
run.py                 run a checker on the 60 claims
score.py               all metrics; the only program that reads the answer key
src/
  llm.py               the only place that calls the LLM: JSON schema, retries, cache, call log
  papers.py            PDF loading, 300-token chunks, BM25 + dense retrieval
  registry.py          what the system may read from the test set
  router.py            claim type, with a keyword check that routes up when unsure
  counting.py          quantifier verdicts from per-paper answers (pure Python)
  checks/              direct, cross_paper (blind per-paper questions), interpretation
  full_system.py       router + type-specific checks
  standard_checker.py  baseline: every claim against its top 5 passages
  baselines/           prompt-only re-implementations of four base papers' methods
tests/                 counting rules; counting reproduces every gold cross-paper verdict
dev/                   per-paper check tuning on practice properties (not in the test set)
data/papers/           the six papers (PDF)
data/testset/          60 claims, paper × property answer table, build scripts
results/               results, traces, call log, scores
docs/                  design, architecture, roadmap, evaluation metrics
```

## Rules the checkers follow

- **No gold.** A checker reads only `id`, `text` and `cited` from `test_claims.json`, and only the papers, groups and property catalogue (question + definition) from `answer_table.json`. `score.py` is the only reader of the answer key (`tests/test_answer_key.py` checks its consistency without running the system).
- **Blind per-paper checks.** A per-paper question gets only a property ID and a paper ID, never the claim or its count.
- **Counting in code.** The LLM never counts. `counting.py` turns yes / no / unknown answers into `SUPPORTED`, `REFUTED`, `OVERSTATED` or `UNRESOLVED`.
- **Same retrieval scope for all baselines:** the cited paper for a cited claim, otherwise all six papers.

## Baselines

All baselines use the same model, retrieval and LLM wrapper, and map anything they cannot confirm to `REFUTED`. They are prompt-only versions of each paper's checking method, adapted to this task:

| Checker | Based on | Method here |
|---|---|---|
| `standard_checker` | — | One judge call over the top 5 passages |
| `debate_style` | Du et al. | 3 agents × 2 rounds over the same 5 passages, majority vote. Agents are numbered and read the passages in different orders, since identical prompts at temperature 0 would give identical agents. |
| `toolmad_style` | Tool-MAD | Two debaters with different search tools (the project's retrieval vs keyword overlap), query rewriting each round, up to 3 rounds, judge if they still disagree. No stability score. |
| `claimver_style` | ClaimVerAgents | Query → top 5 → one evidence call per passage → decision; repeats with a new query (up to 3 rounds) on `not_enough_info` or confidence < 50 |
| `gsar_style` | GSAR | One judge call: four-way label + evidence type, then the GSAR score with threshold 0.80. Scored one claim at a time, the score is always 0 or 1, so the weights and threshold do not change the verdict. |

## Known limitations

- **Pilot scale:** 60 claims about 6 papers, written by the authors.
- **JSON format differs between runs.** The standard checker and almost all of the full system's calls ran with the provider's plain JSON mode, and some needed a retry (counted in their LLM calls). The four baselines ran later with schema-constrained JSON. Calls per claim are therefore not exactly like-for-like.
- **Retrieval for Tool-MAD's debater A** is the project's blend (70% BM25, 30% dense), not pure dense retrieval.
- **C17**, the deliberately unresolvable claim, is not reported as `UNRESOLVED` by any checker.
- **No long-context baseline** (a model reading all six papers at once) yet.
