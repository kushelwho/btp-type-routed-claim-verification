# Roadmap: Type-Routed Claim Verification (Submission Prototype)

**Deadline:** tomorrow (2 Dec 2026)
**Goal:** a working prototype of the core idea, evaluated on the 60-claim pilot test set, compared against a standard checker.

The full-scale plan (report generation, revision loop, scaling tests, API/UI, Docker) is moved to [After Submission](#after-submission) as future work.

Each step lists:
- **Needs:** what must exist before starting
- **Tasks:** what to build
- **Outcome:** what you have afterwards
- **Done when:** checks to pass before moving on

---

## Already Done

| Item | Output | Notes |
|---|---|---|
| Read and analysed the six base papers | Summary + critique (in chat) | Du et al., Yang et al., Tool-MAD, ClaimVerAgents, MARCH, GSAR |
| Project design | `Type_Routed_Claim_Verification.md` | Problem, novelties, evaluation design, metrics, related work, risks |
| System architecture | `Architecture.md` | Components, checker internals, data formats, folder layout |
| Model and budget decision | — | Free API tier for everything; **$0 spend**. Kaggle setup (`kaggle_qwen3_setup.md`) kept only as a backup |
| **Answer table** | `answer_table.json` / `.csv` | 10 properties × 6 papers, each cell with an evidence note; 6 judgement calls reviewed against the paper text |
| **Pilot test set** | `test_claims.json` / `.csv` | 60 claims: 20 cross-paper, 20 direct, 10 interpretation, 10 signposting; 18 contain planted errors |
| **Answer key + scoring rules** | `test_set.md` | Gold verdicts; cross-paper verdicts computed in code from the answer table |
| **Report metrics section** | `report_metrics.md` | Metric definitions, denominators, fill-in results tables, how to read them, evaluation limitations |
| Test set generator | `build.py`, `make_md.py` | Edit a cell and re-run; every affected gold verdict updates automatically |

**Testing uses this test set only.** Nothing else needs to be built for evaluation.

---

## Rules the Code Must Follow (read before writing any code)

These keep the evaluation honest. An examiner may ask about them.

### What the system may read

| Source | Allowed? | Why |
|---|---|---|
| `test_claims.json` → `id`, `text`, `cited` | **Yes** | The claim as it would appear in a report |
| `test_claims.json` → every other field (`type`, `gold_verdict`, `is_error`, `property`, `paper_set`, `quantifier`, `claimed_count`, `gold_per_paper`, `true_count`, `correct_paper`, `error_type`, `note`) | **No, scorer only** | These are the answers |
| `answer_table.json` → `papers`, `groups` | **Yes** | This is the paper registry (names and groups) |
| `answer_table.json` → each property's `question` and `definition` | **Yes** | This is the predicate catalogue the design calls for. Say so in the report |
| `answer_table.json` → each property's `answers` | **No, scorer only** | These are the per-paper gold answers |
| The six PDFs | **Yes** | The evidence |

### Verdict labels (must match the answer key exactly)

`SUPPORTED`, `REFUTED`, `OVERSTATED`, `MISATTRIBUTED`, `UNRESOLVED`, `INFERENCE`, `SKIPPED`

### Output format: one JSON file per checker

`results/full_system.json` and `results/standard_checker.json`, each a list of:

```json
{
  "id": "C04",
  "verdict": "REFUTED",
  "predicted_type": "cross-paper",
  "per_paper": {"du": "yes", "yang": "yes", "toolmad": "yes", "claimver": "no", "march": "no", "gsar": "no"},
  "count_range": [3, 3],
  "correct_paper": null,
  "fix": "Three of the six papers use multi-round debate between agents.",
  "evidence": ["toolmad_p3_c04", "..."]
}
```

Fields that don't apply are `null`. The standard checker only fills `id`, `verdict` and `evidence`.

### Paper IDs and file names

Rename the PDFs in `data/papers/` to match the IDs used in the test set:

| ID | File |
|---|---|
| `du` | `du.pdf` (Multiagent Debate) |
| `yang` | `yang.pdf` (Adversarial Debate + Voting) |
| `toolmad` | `toolmad.pdf` |
| `claimver` | `claimver.pdf` |
| `march` | `march.pdf` |
| `gsar` | `gsar.pdf` |

---

## Prerequisites (about 30 minutes)

- [ ] **Free LLM API key**, e.g. the Gemini API free tier. Put it in `.env` as `LLM_API_KEY`, with `LLM_BASE_URL` and `LLM_MODEL` (use the provider's OpenAI-compatible endpoint)
- [ ] Python 3.11+
- [ ] Install: `pip install openai pymupdf sentence-transformers numpy pydantic pytest python-dotenv`
- [ ] Repo layout:

```
btp-1/
├── data/
│   ├── papers/          # du.pdf, yang.pdf, toolmad.pdf, claimver.pdf, march.pdf, gsar.pdf
│   └── testset/         # unzip pilot_test_set.zip here
├── src/
│   ├── llm.py
│   ├── papers.py        # load, chunk, embed, retrieve
│   ├── counting.py      # pure Python, no LLM
│   ├── router.py
│   ├── checks/
│   │   ├── direct.py
│   │   ├── cross_paper.py
│   │   └── interpretation.py
│   ├── full_system.py   # routes each claim to its check
│   └── standard_checker.py
├── tests/test_counting.py
├── run.py               # runs a checker on all 60 claims → results/<checker>.json
├── score.py             # compares results with the answer key
├── results/
└── .env
```

---

## Day 1 (today): Foundations

### Step 1: LLM wrapper
**Effort:** ~1 hour

**Needs:** API key working.

**Tasks**
- `llm.py` with one function, `chat(messages, schema=None)`:
  - temperature 0
  - **disk cache** keyed by a hash of (model + messages + schema): re-runs cost nothing and don't hit free-tier limits
  - JSON output when a schema is passed; one retry on bad JSON
  - logs tokens and time per call to `results/llm_calls.jsonl`
  - waits and retries on rate-limit errors (free tier)

**Outcome:** every LLM call in the project goes through one place.

**Done when**
- [ ] The same call twice → the second returns instantly from the cache
- [ ] A JSON call returns a parsed dict

---

### Step 2: Paper loader and retrieval
**Effort:** ~2 hours

**Needs:** PDFs renamed in `data/papers/`.

**Tasks**
- Parse each PDF with PyMuPDF, keeping page numbers.
- Chunk into ~300–500-token pieces, each with `chunk_id` (e.g. `march_p5_c02`), `paper_id`, `page`, `text`.
- Embed with a small sentence-transformers model; keep everything **in memory** (NumPy), with no vector database.
- `retrieve(query, k=5, paper_ids=None, exclude_paper_ids=None)` → top-k chunks by cosine similarity.

**Outcome:** search over the six papers, limited to chosen papers or excluding them.

**Done when**
- [ ] `retrieve("Kmax replan budget", paper_ids=["gsar"])` returns only GSAR chunks, including the one with the default settings
- [ ] `retrieve("Milvus vector database")` puts a Tool-MAD chunk first
- [ ] `exclude_paper_ids` never returns excluded papers

---

### Step 3: Counting module (the exact core)
**Effort:** ~1.5 hours

**Needs:** nothing else; pure Python.

**Tasks** (`counting.py`)
- `count_range(answers)` → `(min, max)`, where each answer is `"yes"`, `"no"` or `"unknown"`, and unknowns widen the range.
- Quantifier rules, with k = papers where the property holds and n = papers in the set:

| Quantifier | Holds when |
|---|---|
| exactly X / "only one" | k = X |
| all | k = n |
| none | k = 0 |
| most | k > n/2 |
| some | k ≥ 1 |

- **Verdict rules** (must match the answer key exactly):
  - every count in the range satisfies the claim → `SUPPORTED`
  - no count satisfies it:
    - quantifier is `all` or `most` and the lowest count > 0 → `OVERSTATED`
    - otherwise → `REFUTED`
  - some counts satisfy it and some don't → `UNRESOLVED`
- `make_fix(...)` → corrected sentence from the true count and supporting papers.
- `tests/test_counting.py` covering every rule.

**Outcome:** the novelty's arithmetic, exact and proven before any LLM is involved.

**Done when**
- [ ] All unit tests pass
- [ ] **Answer-key check:** feed `counting.py` each cross-paper claim's `gold_per_paper` and quantifier (in a test only; never in the system). It reproduces all 20 gold verdicts exactly. This proves that any later errors come from reading, not counting.

---

### Step 4: Router
**Effort:** ~1.5 hours

**Needs:** Step 1.

**Tasks** (`router.py`)
- LLM classifier: claim text + citations → `direct`, `cross-paper`, `interpretation` or `signposting`, plus a confidence.
- Few-shot prompt with 2 examples per type, written fresh. **Do not copy test claims into the prompt.**
- Keyword pre-check: quantifiers ("all", "none", "most", "some", "only one", "two of", "three of") push towards `cross-paper`.
- Route-up rule: if confidence is low, use the stronger check (cross-paper > direct > interpretation > signposting).

**Outcome:** every claim gets a type.

**Done when**
- [ ] Run on all 60 claims; compare with the gold `type` (scorer side). Aim for 54/60 or better
- [ ] No factual claim (direct or cross-paper) is routed to `signposting`

---

## Day 2 (tomorrow, morning): Checks

### Step 5: Direct check + misattribution
**Effort:** ~2 hours

**Needs:** Steps 1, 2 and 4.

**Tasks** (`checks/direct.py`)
- Retrieve top-5 chunks from the **cited** paper only.
- LLM judge (JSON): `supported` / `refuted` / `not_enough_info` + chunk IDs used.
- If not supported: run the same check on each other paper. If one supports it → `MISATTRIBUTED`, with `correct_paper` set to that paper.
- Otherwise `refuted` → `REFUTED`; `not_enough_info` → `REFUTED` (the cited paper doesn't back it).

**Outcome:** direct claims verified, with wrong citations diagnosed.

**Done when**
- [ ] On the 20 direct claims, most verdicts match the answer key
- [ ] D17, D18, D19 come back `MISATTRIBUTED` naming `march`, `gsar`, `toolmad`

---

### Step 6: Cross-paper check (the main novelty)
**Effort:** ~3 hours

**Needs:** Steps 1–4.

**Tasks** (`checks/cross_paper.py`)
1. **Resolve set:** LLM maps the claim to a group from the registry ("all six papers", "debate-based papers", "pipeline papers").
2. **Parse the claim:** LLM returns JSON with:
   - the matching property from the catalogue
   - the quantifier (`exactly` / `all` / `none` / `most` / `some`)
   - the claimed count (if any)
3. **Blind per-paper checks:** for each paper in the set:
   - fill the property's `question` with the paper's name
   - retrieve that paper's chunks for the question
   - ask the LLM for `yes` / `no` / `unknown` + chunk IDs, with the property `definition` included

   **The function must not take the original claim as an argument.** That's how blindness is enforced.
4. **Count** with `counting.py` → verdict → `make_fix`.
5. Run per-paper checks in parallel (threads) to save time.

**Outcome:** the core novelty working end to end.

**Done when**
- [ ] Set resolution correct on all 20 cross-paper claims
- [ ] **Per-paper accuracy:** compare `per_paper` answers with `gold_per_paper` (scorer side) and report the % of cells correct
- [ ] Most of the 20 verdicts match the answer key
- [ ] C17 comes back `UNRESOLVED`, or, if not, the failure is explained in the report

---

### Step 7: Interpretation and signposting
**Effort:** ~1 hour

**Needs:** Steps 1, 2 and 4.

**Tasks**
- **Interpretation** (`checks/interpretation.py`): retrieve top chunks across all papers; ask the LLM whether any passage directly contradicts the claim. Contradiction → `REFUTED`; otherwise → `INFERENCE`.
- **Signposting:** return `SKIPPED` with no LLM call.
- `full_system.py`: route → call the matching check → one result per claim in the output format.

**Outcome:** the full system runs on all 60 claims.

**Done when**
- [ ] I05 and I06 come back `REFUTED`; most other interpretation claims come back `INFERENCE`
- [ ] All 10 signposting sentences come back `SKIPPED`
- [ ] `results/full_system.json` has exactly 60 entries

---

### Step 8: Standard checker (the baseline)
**Effort:** ~1 hour

**Needs:** Steps 1 and 2.

**Tasks** (`standard_checker.py`), with no router, counting or misattribution:
- Direct claims: retrieve top-5 from the cited paper.
- All other claims (no citation): retrieve top-5 from any paper using the claim text.
- LLM judge: `supported` → `SUPPORTED`; `refuted` → `REFUTED`; `not_enough_info` → `REFUTED` (unsupported means flagged).
- **Same LLM and same retrieval settings as the full system.**

**Outcome:** the "before" in the before/after comparison.

**Done when**
- [ ] `results/standard_checker.json` has exactly 60 entries

---

## Day 2 (tomorrow, afternoon): Results and Write-up

### Step 9: Scoring
**Effort:** ~1.5 hours

**Needs:** Steps 7 and 8.

**Tasks** (`score.py`): compute every metric in **`report_metrics.md`**, which has the definitions, formulas, denominators and fill-in tables for the report. In brief:

| Metric | Denominator |
|---|---|
| Cross-paper error recall (headline) | 9 |
| Direct error recall | 7 |
| Interpretation error recall | 2 |
| Overall error recall | 18 |
| False-alarm rate (C17 excluded) | 41 |
| Signposting false alarms | 10 |
| Flag precision | number of flags |
| Misattribution diagnosis (D17–D19) | 3 |
| Exact verdict accuracy | 60 |
| Honest uncertainty: C17 reported `UNRESOLVED` | 1 |
| Recall by error type (Table 2) | per type |

"Flagged" = verdict is `REFUTED`, `OVERSTATED` or `MISATTRIBUTED`.

Full-system diagnostics:

| Diagnostic | Denominator |
|---|---|
| Router accuracy | 60 |
| Factual claims lost to signposting | 40 |
| Set resolution accuracy | 20 |
| Per-paper answer accuracy (unique property–paper cells) | 57 |
| Cost: LLM calls, tokens, time (from `llm_calls.jsonl`) | n/a |

Print results as **counts and percentages** (e.g. `7/9 (78%)`).

**Outcome:** the results table.

**Done when**
- [ ] Tables 1–4 in `report_metrics.md` filled in
- [ ] Every number traces back to the results JSON files

---

### Step 10: Error analysis and freeze
**Effort:** ~1 hour

**Tasks**
- List every claim the full system got wrong and give each one a cause: wrong route, wrong set, wrong property, wrong per-paper answer, or a retrieval miss.
- Pick one clean worked example for the report, e.g. C04: "Four of the six…" → per-paper answers → count 3 → `REFUTED` → fix.
- **Freeze:** commit results; no code changes after this point.

---

### Step 11: Report and slides
**Effort:** rest of the day

**Use the existing documents:**

| Report section | Source |
|---|---|
| Problem, idea, novelties | `Type_Routed_Claim_Verification.md` §1–3 |
| Architecture | `Architecture.md` + the two diagrams |
| Related work | `Type_Routed_Claim_Verification.md` §8 |
| Test set | `test_set.md` (answer table, claim mix, judgement calls) |
| **Evaluation metrics** | `report_metrics.md` §1–2 (setup, definitions, why these metrics) |
| **Results** | `report_metrics.md` §3 Tables 1–4 + worked example, §4 how to read them |
| Evaluation limitations | `report_metrics.md` §5 |
| Limitations | See below |
| Future work | [After Submission](#after-submission) |

**Limitations to state honestly:**
- Pilot scale: 60 hand-built claims about 6 papers, not generated reports
- The property catalogue (questions + definitions) is given to the system; free-form predicate extraction is future work
- One free-tier LLM; no long-context baseline yet
- Interpretation check is contradiction-only
- The test set was built by the authors, so per-error-type results matter more than one overall score

---

## Cut List (if behind schedule)

Cut in this order:
1. Interpretation contradiction check → return `INFERENCE` for all interpretation claims (I05/I06 then count as misses; say so)
2. Fix generation (`make_fix`)
3. Misattribution (direct failures stay `REFUTED`)
4. Parallel per-paper calls

**Never cut:** `counting.py` + its answer-key check, blind per-paper checks, the standard checker baseline, `score.py`.

---

## Timeline at a Glance

| When | Steps | Result |
|---|---|---|
| Today, afternoon | Prerequisites, 1, 2 | LLM wrapper + paper search working |
| Today, evening | 3, 4 | Counting proven against the answer key; router working |
| Tomorrow, morning | 5, 6, 7, 8 | Full system and baseline both produce 60 results |
| Tomorrow, early afternoon | 9, 10 | Results table, error analysis, freeze |
| Tomorrow, rest of day | 11 | Report and slides |

---

## After Submission

The full-scale plan, as future work:

1. **Report generation pipeline** (planner → researcher → synthesizer) so claims come from real generated reports
2. **Claim splitter** and **revision loop** (fix, re-check, max 2 rounds)
3. **Open-ended counterexample search** for claims like "unlike prior work"
4. **Free-form predicate extraction** instead of a fixed property catalogue
5. **Stronger baselines:** long-context checker, ClaimVerAgents-, RAGAS- and GSAR-style checkers
6. **Larger evaluation:** ~30 reports, 8 planted error types, natural errors, claim-type annotation with Cohen's κ
7. **Side experiments:** blindness test (checker shown the claim vs blind), scaling to 10 and 20 papers
8. **Qdrant**, **FastAPI** and a **Streamlit UI** for the demo
9. **Docker** (lowest priority)

Details for each are in `Architecture.md` and `Type_Routed_Claim_Verification.md`.
