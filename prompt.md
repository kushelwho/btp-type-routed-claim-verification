# Task: Set Up the Repository for Type-Routed Claim Verification

You are setting up the repository for a B.Tech project. **Do not write any implementation code.** Your job is only to:

1. Create the folder structure.
2. Write the documentation files **exactly** as given below, character for character.
3. Create placeholder (stub) code files that contain **only** a single TODO comment.
4. Unzip the test set and place the paper PDFs.
5. Verify everything and report back.

## Rules

- **Copy file contents verbatim.** Each file's content is between `<file path="...">` and `</file>`. Write everything between those two lines exactly: do not edit, summarise, reformat, fix typos, or add anything. Do not include the `<file>` / `</file>` lines themselves.
- **Do not write implementation code** in any `.py` file. Stubs contain only the one comment line specified.
- **Do not create any file that isn't listed here.**
- **Do not commit or push.** Leave changes uncommitted for the user to review.
- If something in this task can't be done (e.g. a missing input file), skip that part, continue with the rest, and list it in your final report.

---

## Step 1: Create the folder structure

Create this tree in the current repository root (the repo may already exist; keep any existing files unless a path below overwrites them):

```
btp-1/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── docs/
│   ├── Type_Routed_Claim_Verification.md
│   ├── Architecture.md
│   ├── roadmap.md
│   └── report_metrics.md
├── data/
│   ├── papers/          (6 PDFs, Step 4)
│   └── testset/         (unzipped test set, Step 4)
├── src/
│   ├── __init__.py
│   ├── llm.py
│   ├── papers.py
│   ├── registry.py
│   ├── counting.py
│   ├── router.py
│   ├── checks/
│   │   ├── __init__.py
│   │   ├── direct.py
│   │   ├── cross_paper.py
│   │   └── interpretation.py
│   ├── full_system.py
│   └── standard_checker.py
├── tests/
│   ├── test_counting.py
│   └── test_answer_key.py
├── run.py
├── score.py
├── cache/
├── results/
└── report/
    └── figures/
```

`btp-1/` is the repository root; don't create a nested `btp-1` folder if you're already inside it.

---

## Step 2: Write the small config files

<file path="requirements.txt">
openai
pymupdf
sentence-transformers
numpy
pydantic
pytest
python-dotenv
</file>
<file path=".gitignore">
.env
cache/
__pycache__/
*.pyc
.pytest_cache/
</file>
<file path=".env.example">
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=
</file>
<file path="README.md">
# Type-Routed Claim Verification

B.Tech Project, NSUT. Prototype of a claim checker that routes each claim by type and verifies cross-paper claims with blind per-paper checks and counting in code.

See `docs/` for the design, architecture, roadmap and evaluation metrics.

*Setup and run instructions will be added when the code is complete.*
</file>

---

## Step 3: Create stub files and empty folders

Each stub `.py` file below contains **exactly one line**: the comment shown. `__init__.py` files are **empty**.

| File | Content |
|---|---|
| `src/__init__.py` | (empty) |
| `src/checks/__init__.py` | (empty) |
| `src/llm.py` | `# TODO: implement - see docs/roadmap.md, Step 1 (LLM wrapper)` |
| `src/papers.py` | `# TODO: implement - see docs/roadmap.md, Step 2 (paper loader and retrieval)` |
| `src/registry.py` | `# TODO: implement - see docs/roadmap.md, Steps 4 and 6 (paper registry, groups, property questions and definitions; never the answers)` |
| `src/counting.py` | `# TODO: implement - see docs/roadmap.md, Step 3 (counting module)` |
| `src/router.py` | `# TODO: implement - see docs/roadmap.md, Step 4 (router)` |
| `src/checks/direct.py` | `# TODO: implement - see docs/roadmap.md, Step 5 (direct check + misattribution)` |
| `src/checks/cross_paper.py` | `# TODO: implement - see docs/roadmap.md, Step 6 (cross-paper check)` |
| `src/checks/interpretation.py` | `# TODO: implement - see docs/roadmap.md, Step 7 (interpretation check)` |
| `src/full_system.py` | `# TODO: implement - see docs/roadmap.md, Step 7 (full system)` |
| `src/standard_checker.py` | `# TODO: implement - see docs/roadmap.md, Step 8 (standard checker baseline)` |
| `tests/test_counting.py` | `# TODO: implement - see docs/roadmap.md, Step 3 (unit tests for counting rules)` |
| `tests/test_answer_key.py` | `# TODO: implement - see docs/roadmap.md, Step 3 (answer-key check: counting reproduces all 20 cross-paper gold verdicts)` |
| `run.py` | `# TODO: implement - see docs/roadmap.md, Steps 7 and 8 (run a checker on all 60 claims -> results/<checker>.json)` |
| `score.py` | `# TODO: implement - see docs/roadmap.md, Step 9 (scoring; metrics as defined in docs/report_metrics.md)` |

Create these empty files so the folders exist in git:

- `results/.gitkeep`
- `cache/.gitkeep`
- `report/figures/.gitkeep`
- `data/papers/.gitkeep`

---

## Step 4: Test set and papers

### 4a. Test set

The user will place `pilot_test_set.zip` in the repository root. Unzip it into `data/testset/`, so these files exist directly inside that folder (not in a subfolder):

```
data/testset/answer_table.csv
data/testset/answer_table.json
data/testset/build.py
data/testset/make_md.py
data/testset/test_claims.csv
data/testset/test_claims.json
data/testset/test_set.md
```

Then delete the zip. **Do not modify any of these files.** Check: `test_claims.json` must contain exactly 60 entries (count them with a one-line Python command).

If the zip isn't present, skip this step and report it.

### 4b. Papers

The user will place the six PDFs in the repository root or in a folder they tell you about. Their file names start with an ID prefix (e.g. `2ba252ae-ClaimVerAgents_...pdf`). **Copy** each into `data/papers/` with the new name, matching by these keywords in the original file name:

| Keyword in original file name | New file name |
|---|---|
| `Improving_Factuality` | `data/papers/du.pdf` |
| `Minimizing_Hallucinations` | `data/papers/yang.pdf` |
| `Tool-MAD` | `data/papers/toolmad.pdf` |
| `ClaimVerAgents` | `data/papers/claimver.pdf` |
| `MARCH` | `data/papers/march.pdf` |
| `GSAR` | `data/papers/gsar.pdf` |

Copy, don't move, so the originals stay where they are. Remove `data/papers/.gitkeep` once the PDFs are in. If any PDF is missing, report which.

---

## Step 5: Write the documentation files

Write each of the following four files verbatim.

<file path="docs/Type_Routed_Claim_Verification.md">
# Type-Routed Claim Verification
### Hallucination-Resistant Long-Form Research Synthesis

**B.Tech Project, NSUT, CSE**
Krish Garg (2023UCS1685) · Kanishka Yadav (2023UCS1696) · Kushel Rohilla (2023UCS1712)
Supervisor: Dr. Vivek Mehta

---

## Overview

**In one sentence:** the system writes a research report from a fixed set of papers, then fact-checks every sentence using the kind of check that sentence needs.

**The problem.** AI models write fluent surveys but make confident mistakes. The standard fix checks each claim against the single passage it cites. That works for short answers. In long reports it breaks, because many sentences draw on **several papers at once** ("three of the five frameworks limit retries"), and no single passage can confirm or refute them.

**Our approach, in five steps:**

1. **Sort:** label every sentence by type before checking it.
2. **Check per paper:** split claims that span several papers into one yes/no question per paper.
3. **Count in code:** Python counts, compares and tests "all/none". The model only reads.
4. **Stay blind:** the per-paper checker never sees the original sentence, so it can't just agree with it.
5. **Search for counterexamples:** for open-ended sweeping claims, look in the papers the sentence didn't cite.

**How we prove it.** We plant known mistakes in clean reports, then measure how many each checker catches and how many correct sentences it wrongly flags. We compare against a standard checker, re-built versions of published checkers, and a strong model that reads all the papers at once.

**Expected result.** On claims that span several papers, existing checkers miss most planted errors and ours catches most of them. On simple single-fact claims, both perform the same, which shows nothing got worse.

---

## Table of Contents

1. [Problem](#1-problem)
2. [Core Idea: Three Novelties](#2-core-idea-three-novelties)
3. [Extensions Inside the Checker](#3-extensions-inside-the-checker)
4. [System Pipeline](#4-system-pipeline)
5. [Evaluation Design](#5-evaluation-design)
6. [Metrics](#6-metrics)
7. [Expected Results](#7-expected-results)
8. [Related Work and Positioning](#8-related-work-and-positioning)
9. [Risks and Mitigations](#9-risks-and-mitigations)
10. [Implementation Notes](#10-implementation-notes)
11. [Build Order](#11-build-order)

---

## 1. Problem

### 1.1 Why the standard check fails on long reports

| Sentence in a report | What a standard checker does | Why it's wrong |
|---|---|---|
| "Three of the five frameworks limit retries." | Looks at one cited passage; can't confirm "three of five" | A correct count gets flagged, or a wrong one slips through |
| "All frameworks use a judge agent." | The cited passage agrees, so it passes | The counterexample is in a paper the sentence never cited |
| "We now turn to evaluation." | Reports "no supporting passage" | It isn't a factual claim at all, so this is a false alarm |

### 1.2 Problem statement

> Check every claim in a long AI-written report, including claims no single passage can confirm, and measure how often the checker itself is wrong.

---

## 2. Core Idea: Three Novelties

All three novelties live inside the **Checker**. The rest of the pipeline (planning, retrieval, writing, revising) is unchanged.

### 2.1 Claim-type routing: sort claims before checking

| Claim type | Example | Check applied |
|---|---|---|
| **Direct** | "MARCH uses three agents." | Checked against its cited passage (standard check) |
| **Cross-paper** | "Three of the five frameworks limit retries." | Per-paper checks + counting in code |
| **Interpretation** | "This suggests retrieval quality is the bottleneck." | Checked only for contradictions; labelled as inference |
| **Signposting** | "We now turn to evaluation." | Not checked, so no false alarm |

**Safety rule: route up when unsure.** If the router isn't confident, the claim gets the stronger check (cross-paper > direct > interpretation > signposting). This stops a wrong claim from escaping by being labelled as "interpretation" or "signposting."

### 2.2 Per-paper checking with counting in code

A claim about several papers is split into one fact per paper. Each fact is checked against **its own** paper. Plain Python then counts, compares or tests "all/none".

```
Claim:  "Three of the five frameworks limit retries."
Split:  GSAR limits retries?            → ✓
        ClaimVerAgents limits retries?  → ✓
        Tool-MAD limits retries?        → ✗
        MARCH limits retries?           → ✗
        Du et al. limits retries?       → ✗
Count:  2 (computed in Python)
Verdict: REFUTED: "2 of 5, not 3"
```

The model only reads; the arithmetic is code, so it is exact and unit-testable.

### 2.3 Counterexample search

A sweeping claim ("unlike prior work", "consistently", "never") cites the passage that agrees with it, so that passage can never refute it. Counterexample search reads the passages the claim **does not** cite and looks for one that breaks it.

**Scope:** used only when the set of papers is open-ended ("unlike prior work"). When the set is known ("all five frameworks"), per-paper counting already covers it: "all" just means the count equals the total. This keeps counterexample search cheap and separates it cleanly from counting in the ablation.

---

## 3. Extensions Inside the Checker

These are small to build. They all sit on top of per-paper checking, so they don't add new experimental conditions.

### 3.1 Quantifier calibration

After counting gives the true count, check the claim's wording against a fixed list:

| Word in claim | Required count (k of n papers) |
|---|---|
| all, every, consistently, always | k = n |
| none, never, no | k = 0 |
| most, the majority | k > n/2 |
| many, several | k ≥ 2 |
| some, a few | k ≥ 1 |
| exactly "X of N" | k = X |

If the word doesn't fit the count, the claim is **overstated** (or understated). This catches real facts stated too broadly, which per-claim checkers pass.

### 3.2 Counting with "unknown"

Each per-paper check returns **yes / no / unknown**. Counting keeps unknowns as unknowns, so the result is a range:

```
✓ ✓ ? ✗ ✗  →  count is 2–3 of 5
```

- **Supported** if every count in the range satisfies the claim
- **Refuted** if no count in the range satisfies it
- **Unresolved** otherwise, and the unclear papers are named

The system never fakes certainty when a paper is ambiguous.

### 3.3 "Misattributed" verdict

If a direct claim fails against its cited paper, the same check runs on the other papers. If another paper supports it, the verdict is **"true, but cited to the wrong paper,"** with the correct paper named. This separates wrong citations from made-up facts.

### 3.4 Blind per-paper checks

The per-paper checker sees only the question ("Does GSAR limit retries?") and that paper's passages. It never sees the original sentence or the claimed count. This applies MARCH's idea of keeping the answer from the checker to claims that span several papers.

### 3.5 Automatic corrections

Because counting knows the true count and which papers satisfy the claim, the system can rewrite the sentence from a template:

> "Three of the five frameworks limit retries."
> → "Two of the five frameworks (GSAR, ClaimVerAgents) limit retries."

The facts come from computed results, so the correction itself can't hallucinate.

---

## 4. System Pipeline

```
 Fixed paper set
       │
       ▼
 ┌──────────┐   ┌────────────┐   ┌─────────────┐
 │ Planner  │ → │ Researcher │ → │ Synthesizer │ → draft report
 └──────────┘   └────────────┘   └─────────────┘
                                         │
                                         ▼
 ┌──────────────────────────── CHECKER ─────────────────────────────┐
 │ 1. Split report into claims                                      │
 │ 2. Router → Direct / Cross-paper / Interpretation / Signposting  │
 │    (route up when unsure)                                        │
 │                                                                  │
 │   Direct         → check vs cited paper → if fail, try other     │
 │                    papers (misattribution)                       │
 │   Cross-paper    → split per paper → blind yes/no/unknown checks │
 │                    → Python count (range) → quantifier check     │
 │   Interpretation → contradiction check only, labelled inference  │
 │   Signposting    → skip                                          │
 │   Open-ended sweeping claims → counterexample search             │
 │                                                                  │
 │ 3. Verdict per claim + evidence + suggested fix                  │
 └──────────────────────────────────────────────────────────────────┘
                                         │
                                         ▼
                           Reviser → final report + check log
```

**Stack:** LangGraph (orchestration), FastAPI, Qdrant (vector store), sentence-transformers (embeddings), an NLI model, Streamlit (UI), Docker Compose.

### 4.1 Verdict labels

| Verdict | Meaning |
|---|---|
| `SUPPORTED` | Confirmed by evidence |
| `REFUTED` | Contradicted by evidence |
| `OVERSTATED` | Facts true, wording too strong for the count |
| `MISATTRIBUTED` | True, but supported by a different paper than the one cited |
| `UNRESOLVED` | Evidence unclear; unclear papers listed |
| `INFERENCE` | Interpretation claim with no contradiction found |
| `SKIPPED` | Signposting |

---

## 5. Evaluation Design

### 5.1 Planted errors

Take clean reports, plant known mistakes at known places, and count how many each checker catches.

| Error type | Example | Caught by |
|---|---|---|
| Changed number | "8B" → "13B" | Direct check (control) |
| Swapped citation | MARCH's result attributed to GSAR | Direct check + misattribution |
| Quantifier inflation | "some" → "consistently" | Counting + quantifier calibration |
| Miscount | "2 of 5" → "3 of 5" | Counting |
| False contrast | "unlike X, Y does Z" when X also does Z | Counterexample search |
| Reversed trend | "improves" → "degrades" | Direct check (control) |
| False universal | "all use a judge" when one doesn't | Counting / counterexample search |
| Fabricated detail | Invented component or dataset | Direct check (control) |

The **changed number, reversed trend and fabricated detail** errors are controls. They aren't what the novelties target, so they show nothing got worse.

**Avoiding circularity:** because we designed the error types, we also report:
- results **per error type**, never just one combined average
- **false alarms on clean, unmodified reports**
- a small set of **natural errors**: unmodified generator output, labelled by humans

### 5.2 Checkers compared

| Checker | What it does |
|---|---|
| **Standard checker** | Claim vs its cited passage only (baseline) |
| **Long-context checker** | A strong model given **all** papers at once |
| **+ Claim-type routing** | Standard checker with routing added; cross-paper claims fall back to the standard check |
| **+ Counting in code** | Adds per-paper checks and counting, including the extensions in Section 3 |
| **Full system** | Adds counterexample search |

The ablation adds one novelty at a time because each depends on the one before: counting and counterexample search both need the router to send claims to them. Everything else is identical, so any difference comes from the novelty added.

**Re-built baselines from published work** (prompt-only versions, run on our reports):
- **ClaimVerAgents-style:** each claim checked on its own, verdict real/fake/not enough info
- **RAGAS-style faithfulness:** claim checked against all retrieved text, as used in Tool-MAD
- **GSAR-style:** claims sorted into grounded / ungrounded / contradicted / complementary, with a weighted score

### 5.3 Side experiments

- **Blindness test:** run counting with the per-paper checker shown the original sentence vs blind. If the shown version accepts more wrong counts, that measures anchoring bias.
- **Scaling test:** repeat with reports drawing on **5, 10 and 20 papers**.

### 5.4 Claim-type agreement

Two annotators independently label a sample of claims with the four claim types.
- Agreement between annotators: **Cohen's κ** (Fleiss' κ if there are more than two annotators)
- **Router accuracy** against the labels the annotators agreed on

---

## 6. Metrics

### Main metrics (where improvement should be clear)

| Metric | Formula | Expected |
|---|---|---|
| **Cross-paper error recall** (miscount, quantifier inflation, false contrast, false universal) | caught ÷ planted | Baselines low, ours high (**headline**) |
| **False-alarm rate** | wrongly flagged ÷ correct sentences in clean reports | Ours lower (signposting skipped, cross-paper claims checked properly) |
| **Count accuracy** | correct counts ÷ counting claims | No arithmetic errors; any errors come from per-paper checks |
| **Misattribution diagnosis** | correct paper named ÷ swapped-citation errors | Baselines ≈ 0 (they only say "unsupported") |

### No-regression check

| Metric | Expected |
|---|---|
| **Control error recall** (changed number, reversed trend, fabricated detail) | About equal to baselines |

### Combined and scaling

| Metric | Expected |
|---|---|
| **F1 per error type** (table: rows = error types, columns = checkers) | High block in our column for cross-paper rows |
| **Recall vs number of papers** (5 → 10 → 20) | Long-context checker drops as papers increase; ours stays roughly flat |

### Also reported

- **Escape rate:** share of planted errors the router sent to interpretation or signposting
- **Router accuracy / κ**
- **Cost:** LLM calls and time per report
- **Statistics:** same reports across all checkers; McNemar test or bootstrap 95% CIs

**If space is limited, report cross-paper error recall, false-alarm rate and recall vs number of papers.**

---

## 7. Expected Results

These are hypotheses, not measured results.

| Error type | Standard checker | Long-context checker | Full system | Confidence |
|---|---|---|---|---|
| Miscount | Mostly missed | Partly caught at 5 papers, worse at 20 | Caught | High |
| Quantifier inflation | Usually passes | Partly caught | Caught | High |
| False alarms on signposting | Flagged | Mixed | Skipped | High |
| Swapped citation | "Unsupported" | Sometimes diagnosed | Diagnosed with correct paper | Medium |
| Control errors | Caught | Caught | Caught | About equal |

**Where we do *not* expect gains:** the base papers' own benchmarks (FEVER, PolitiFact, RAGTruth). Their claims are mostly single facts, so the system runs the standard check and scores about the same. The contribution is a **new task** that existing checkers don't handle, not a higher score on old benchmarks.

**Target claim for the report:**
> On claims that span several papers in long-form reports, existing checkers miss X% of planted errors; ours catches Y%, with fewer false alarms, and the gap grows as the number of papers increases.

---

## 8. Related Work and Positioning

| Work | What it does | Gap we address |
|---|---|---|
| **Du et al. (2023)**, Multiagent Debate | Model copies debate until they agree | Agreement isn't truth: the paper admits debates can converge confidently on wrong answers. We check claims against evidence instead of agreement |
| **Yang et al. (2025)**, Adversarial Debate + Voting | Debate with weighted voting and retrieval triggered by disagreement | Still consensus-based; per-model weights computed from ground-truth labels |
| **Tool-MAD (2026)** | Two debaters with different tools (RAG + web search), adaptive queries, RAGAS scores guide the judge | Checks single claims; no counting across papers |
| **ClaimVerAgents (2025)** | Agent pipeline: extract → search → evaluate → verdict, with confidence-gated retry and "not enough info" | Extracts one key claim per input; explanations aren't given the evidence |
| **MARCH (2026)** | Checker kept blind to the answer; trained with RL | Its Proposer extracts **numbers only**, so the blind check covers a single claim type. We extend blind checking to claims across papers |
| **GSAR (2026)** | Four-way claim classes, evidence-type weights, contradiction penalty, proceed / regenerate / replan decision | Types the **evidence source**, not the **kind of claim**. No checking across papers |
| **ProgramFC (2023)** | Splits complex claims into sub-claims via a reasoning program | Not built for claims about a set of papers, deterministic counting, or counterexamples in uncited papers |

**Our position:** the first checker that routes claims by **what kind of check they need**, and verifies claims spanning several papers by checking each paper blind and counting in code.

---

## 9. Risks and Mitigations

| Risk | Why it matters | Mitigation |
|---|---|---|
| **Weak baseline** | Beating only "one passage" looks like a strawman | Add the long-context checker and re-built published checkers |
| **Which papers does "the five frameworks" mean?** | The hardest step in counting; errors start here | Record the resolved paper set in the output; evaluate it separately |
| **Vague predicates** ("limits retries") | Different readings give different counts | Write a definition per predicate; "unknown" verdicts; report a range |
| **Errors multiply** | 90% per-paper accuracy gives about 59% all-correct for 5 papers | Report per-paper accuracy; ranges stop single errors from being hidden |
| **Router misroutes errors** | Wrong claims sent to interpretation or signposting skip checking | Route up when unsure; report escape rate |
| **Counterexample search false alarms and cost** | Reading every uncited passage is expensive and noisy | Use only for open-ended claims; measure its precision |
| **Circular evaluation** | Planted errors match our novelties | Per-type results, control errors, false alarms on clean reports, natural errors |
| **Small samples** | Gains may sit inside noise | Same reports across checkers; McNemar test / bootstrap CIs |
| **Weak interpretation check** | Contradiction-only is lenient | Report interpretation claims separately; label them clearly as inference |

---

## 10. Implementation Notes

### 10.1 Quantifier calibration

```python
QUANTIFIERS = {
    "all": lambda k, n: k == n,  "every": lambda k, n: k == n,
    "consistently": lambda k, n: k == n,  "always": lambda k, n: k == n,
    "none": lambda k, n: k == 0,  "never": lambda k, n: k == 0,
    "most": lambda k, n: k > n / 2,  "majority": lambda k, n: k > n / 2,
    "many": lambda k, n: k >= 2,  "several": lambda k, n: k >= 2,
    "some": lambda k, n: k >= 1,  "a few": lambda k, n: k >= 1,
}
```

### 10.2 Counting with "unknown"

```python
def count_range(answers):            # answers: list of "yes" | "no" | "unknown"
    yes = answers.count("yes")
    unk = answers.count("unknown")
    return yes, yes + unk             # (min possible count, max possible count)

def verdict(answers, holds):          # holds(k, n) -> bool, e.g. a QUANTIFIERS entry
    n = len(answers)
    lo, hi = count_range(answers)
    results = [holds(k, n) for k in range(lo, hi + 1)]
    if all(results):
        return "SUPPORTED"
    if not any(results):
        return "REFUTED"             # wording-only mismatch is reported as OVERSTATED
    return "UNRESOLVED"
```

### 10.3 Checker output per claim

```json
{
  "claim": "Three of the five frameworks limit retries.",
  "type": "cross-paper",
  "paper_set": ["GSAR", "ClaimVerAgents", "Tool-MAD", "MARCH", "Du et al."],
  "predicate": "has an explicit cap on retry / replan / debate rounds",
  "per_paper": {"GSAR": "yes", "ClaimVerAgents": "yes", "Tool-MAD": "no",
                "MARCH": "no", "Du et al.": "no"},
  "count_range": [2, 2],
  "verdict": "REFUTED",
  "fix": "Two of the five frameworks (GSAR, ClaimVerAgents) limit retries.",
  "evidence": ["<passage ids>"]
}
```

The predicate definition and per-paper answers above are an illustrative format only. Under a looser definition, fixed debate rounds might count as a limit too, which is exactly why the predicate definition is written down.

---

## 11. Build Order

1. **Claim splitter + router** with the route-up-when-unsure rule
2. **Direct check** + misattribution fallback
3. **Per-paper checking:** splitting, blind yes/no/unknown checks, counting with unknowns, quantifier calibration, automatic corrections
4. **Counterexample search** for open-ended claims only
5. **Planted-error generator** (all eight error types) + clean report set
6. **Baselines:** standard checker, long-context checker, ClaimVerAgents-style, RAGAS-style, GSAR-style
7. **Run all checkers** and compute the metrics
8. **Side experiments:** blindness test, 5/10/20-paper scaling
9. **Annotation:** claim-type labels, κ, router accuracy

---

*Base papers: Du et al. (Multiagent Debate, 2023); Yang et al. (Adversarial Debate and Voting, Applied Sciences 2025); Jeong et al. (Tool-MAD, 2026); Sallami et al. (ClaimVerAgents, IEEE AICCSA 2025); Li et al. (MARCH, 2026); Kamelhar (GSAR, 2026). Additional: Pan et al. (ProgramFC, 2023).*
</file>

<file path="docs/Architecture.md">
# Architecture: Type-Routed Claim Verification

This document describes how the system is built: the components, how data moves between them, what each one takes in and returns, and how the code is organised.

**Two design rules run through everything:**
1. **The model reads; code decides.** LLMs extract and answer questions about text. Counting, comparing, quantifier checks, verdicts and scores are plain Python.
2. **The checker is blind.** Any step that checks a fact against a paper sees only the question and that paper's passages, never the sentence that made the claim.

---

## 1. System at a Glance

```mermaid
flowchart TD
    PDF[Paper PDFs<br/>fixed paper set] --> ING[Ingestion<br/>parse, chunk, embed]
    ING --> KS[(Knowledge store<br/>Qdrant + paper registry)]

    subgraph GEN [Generation pipeline]
        PL[Planner<br/>outline + sub-questions] --> RE[Researcher<br/>retrieve evidence]
        RE --> SY[Synthesizer<br/>draft with citations]
    end

    KS --> RE
    SY --> CH[Checker<br/>route, check, count, verdict]
    KS --> CH
    CH --> RV[Reviser<br/>apply fixes]
    RV -- re-check, max 2 rounds --> CH
    RV --> OUT[Final report + check log]
    OUT -.-> EV[Evaluation harness<br/>planted errors, baselines, metrics]
```

### Layers

| Layer | What it does | Runs |
|---|---|---|
| **Ingestion** | Turns PDFs into searchable chunks + a paper registry | Once per paper set |
| **Generation** | Plans, retrieves and drafts the report | Per report |
| **Checker** | Verifies every claim in the draft | Per report, per revision round |
| **Revision** | Applies fixes, re-checks | Up to 2 rounds |
| **Evaluation** | Plants errors, runs baselines, computes metrics | Offline experiments |
| **Serving** | API, UI, containers | Always on |

---

## 2. Ingestion (offline)

| Step | What happens | Tool (example) |
|---|---|---|
| **Parse** | PDF → text with section headings and page numbers | PyMuPDF or GROBID |
| **Chunk** | Split by section, then into ~300–500-token chunks with small overlap. A chunk never crosses a section boundary | Python |
| **Embed** | Each chunk → dense vector | sentence-transformers |
| **Store** | Vector + metadata into one Qdrant collection | Qdrant |
| **Register** | One entry per paper in the paper registry | JSON file |

### Chunk metadata (stored with every vector)

```json
{
  "chunk_id": "march_s3_p5_c02",
  "paper_id": "march",
  "section": "2.3 MARCH Implementation",
  "page": 5,
  "text": "..."
}
```

Every retrieval can be **filtered by `paper_id`**. This is what makes per-paper checking and "search only the uncited papers" possible.

### Paper registry

```json
{
  "paper_id": "march",
  "title": "MARCH: Multi-Agent Reinforced Self-Check for LLM Hallucination",
  "aliases": ["MARCH"],
  "year": 2026,
  "categories": ["framework", "multi-agent", "hallucination"]
}
```

The registry is how the checker works out which papers "the five frameworks" refers to: it matches the claim's wording against titles, aliases and categories.

---

## 3. Generation Pipeline

Built as a **LangGraph** graph. Every node reads from and writes to one shared state object.

| Node | Input | Output | Type |
|---|---|---|---|
| **Planner** | User topic | Outline + sub-questions per section | LLM |
| **Researcher** | Sub-questions | Top-k chunks per sub-question | Retrieval (code) |
| **Synthesizer** | Outline + chunks | Draft report; every factual sentence carries citations (`[march]`, `[gsar]`) | LLM |
| **Checker** | Draft + knowledge store | One verdict per claim | Subgraph (Section 4) |
| **Reviser** | Draft + verdicts | Revised draft | LLM + templates |

### Shared state

```python
class PipelineState(TypedDict):
    topic: str
    outline: list[Section]
    evidence: dict[str, list[Chunk]]   # sub-question -> chunks
    draft: str
    claims: list[Claim]
    verdicts: list[Verdict]
    revision_round: int                # stops at 2
    check_log: list[Verdict]           # every verdict from every round
```

### Edges

```
Planner → Researcher → Synthesizer → Checker → Reviser
Reviser → Checker        if revision_round < 2 and any verdict needs fixing
Reviser → END            otherwise
```

---

## 4. The Checker

```mermaid
flowchart TD
    SP[Claim splitter<br/>sentences to claims] --> RT{Router}
    RT -- signposting --> SKIP[Skipped]

    RT -- direct --> D1[Cited paper<br/>NLI + LLM check]
    D1 -- fails --> D2[Other papers<br/>misattribution]

    RT -- cross-paper --> C1[Resolve set<br/>which papers]
    C1 --> C2[Blind checks<br/>yes / no / unknown per paper]
    C2 --> C3[Count in code<br/>range + quantifier wording]

    RT -- open-ended --> O1[Uncited papers<br/>retrieve passages]
    O1 --> O2[Counterexample<br/>NLI + LLM check]

    RT -- interpretation --> I1[Contradiction search]
    I1 --> I2[Inference label<br/>if nothing found]

    D1 --> V[Verdict + evidence + fix]
    D2 --> V
    C3 --> V
    O2 --> V
    I2 --> V
    SKIP --> V
```

### 4.1 Claim splitter

| | |
|---|---|
| **Input** | Draft report |
| **Output** | List of claims, each with its sentence, citations and position |
| **How** | LLM splits each sentence into atomic claims; citations are carried over by code |
| **Rule** | A sentence that mixes a fact and an interpretation is split into two claims |

### 4.2 Router

| | |
|---|---|
| **Input** | One claim |
| **Output** | Claim type + confidence |
| **Types** | Direct · Cross-paper · Open-ended · Interpretation · Signposting |
| **How** | LLM classifier with few-shot examples; a keyword pre-check flags quantifiers ("all", "three of", "most", "unlike", "consistently") |
| **Safety rule** | If confidence is low, route up to the stronger check: cross-paper > direct > interpretation > signposting |

**Open-ended** means a sweeping claim with no fixed set of papers ("unlike prior work", "no existing system"). Sweeping claims over a **known** set ("all five frameworks") go to cross-paper counting instead.

### 4.3 Direct path

1. **Cited paper:** retrieve top-k chunks filtered to the cited `paper_id`. An NLI model scores entail / contradict / neutral; an LLM judge confirms borderline cases.
2. **Misattribution:** if not supported, run the same check on every other paper. If one supports it → `MISATTRIBUTED`, with the correct paper named.

### 4.4 Cross-paper path

**Step 1: Resolve set.** Match the claim against the paper registry to get the list of papers it covers.

**Step 2: Extract predicate and quantifier.** An LLM turns the claim into:

```json
{
  "predicate_question": "Does {paper} put an explicit cap on retry, replan or debate rounds?",
  "quantifier": "exactly",
  "claimed_count": 3
}
```

**Step 3: Blind per-paper checks.** For each paper, the checker gets **only** the filled-in question and that paper's chunks. It returns `yes`, `no` or `unknown`, plus the chunk IDs it used. It never sees the original sentence or the claimed count.

**Step 4: Count in code.**

```python
lo, hi = count_range(answers)              # unknowns become a range
fits = [holds(k, n) for k in range(lo, hi + 1)]
```

- all fit → `SUPPORTED`
- none fit → `REFUTED`, or `OVERSTATED` if only the quantifier word is wrong
- some fit → `UNRESOLVED`, with the unclear papers named

**Step 5: Fix.** A template builds the corrected sentence from the true count and the list of supporting papers.

### 4.5 Open-ended path

1. Retrieve chunks from papers the claim **did not cite**, using the claim's predicate as the query.
2. NLI looks for contradiction; an LLM confirms any hit.
3. Confirmed counterexample → `REFUTED`, with the breaking passage attached. None found → `SUPPORTED (no counterexample found)`.

### 4.6 Interpretation path

Search all papers for evidence that contradicts the interpretation. If none is found, the verdict is `INFERENCE`: the claim isn't proven, but nothing in the papers contradicts it.

### 4.7 Verdict

```python
class Verdict(BaseModel):
    claim_id: str
    claim_text: str
    claim_type: Literal["direct", "cross-paper", "open-ended",
                        "interpretation", "signposting"]
    route_confidence: float
    verdict: Literal["SUPPORTED", "REFUTED", "OVERSTATED", "MISATTRIBUTED",
                     "UNRESOLVED", "INFERENCE", "SKIPPED"]
    paper_set: list[str] | None          # cross-paper only
    per_paper: dict[str, str] | None     # paper_id -> yes / no / unknown
    count_range: tuple[int, int] | None
    evidence: list[str]                  # chunk IDs
    fix: str | None                      # suggested corrected sentence
    round: int
```

**Every verdict must carry evidence chunk IDs**, except `SKIPPED`. A verdict without evidence is treated as a bug.

---

## 5. Revision Loop

| Verdict | Reviser action |
|---|---|
| `SUPPORTED`, `SKIPPED` | Keep |
| `INFERENCE` | Keep, phrased as interpretation ("this suggests…") |
| `REFUTED` with a fix | Replace with the template fix |
| `REFUTED` without a fix | Remove the sentence, or rewrite it from the evidence |
| `OVERSTATED` | Replace the quantifier word with one that fits the count |
| `MISATTRIBUTED` | Swap the citation to the correct paper |
| `UNRESOLVED` | Hedge ("at least two of the five…") or remove |

After revising, the changed sentences go back through the checker. The loop stops when nothing needs fixing or after **2 rounds**. Anything still unresolved is flagged in the final check log rather than hidden.

---

## 6. Evaluation Harness (offline)

| Component | What it does |
|---|---|
| **Clean report set** | Reports verified by hand to contain no errors |
| **Error planter** | Inserts known errors at known positions: changed number, swapped citation, quantifier inflation, miscount, false contrast, reversed trend, false universal, fabricated detail. Saves an answer key |
| **Checker runner** | Runs any checker on any report with identical inputs |
| **Checkers** | Standard checker, long-context checker, + claim-type routing, + counting in code, full system, and re-built ClaimVerAgents-, RAGAS- and GSAR-style checkers |
| **Scorer** | Matches flagged claims against the answer key and computes metrics per error type |
| **Stats** | McNemar test / bootstrap 95% CIs across checkers on the same reports |

All checkers implement one interface, so swapping them changes nothing else:

```python
class BaseChecker(Protocol):
    def check(self, report: str, store: KnowledgeStore) -> list[Verdict]: ...
```

---

## 7. Serving and Deployment

### API (FastAPI)

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/papers/ingest` | Ingest a paper set |
| `POST` | `/reports` | Generate a report on a topic (runs the full pipeline) |
| `GET` | `/reports/{id}` | Final report |
| `GET` | `/reports/{id}/checks` | Check log with verdicts and evidence |
| `POST` | `/check` | Check any pasted text against the paper set |
| `POST` | `/eval/run` | Run an evaluation experiment |

### UI (Streamlit)

- Report view with every sentence coloured by verdict
- Click a sentence to see its type, per-paper answers, count range, evidence passages and fix
- Evaluation dashboard: recall and false-alarm rate per checker, per error type

### Containers (Docker Compose)

| Service | Contains |
|---|---|
| `api` | FastAPI, LangGraph pipeline, checker, NLI model, embedding model |
| `qdrant` | Vector store |
| `ui` | Streamlit |

---

## 8. Folder Structure

```
btp-1/
├── ingestion/
│   ├── parse.py            # PDF → sections
│   ├── chunk.py            # section-aware chunking
│   ├── embed.py            # embeddings + Qdrant upload
│   └── registry.json       # paper registry
├── pipeline/
│   ├── graph.py            # LangGraph wiring
│   ├── state.py            # PipelineState
│   ├── planner.py
│   ├── researcher.py
│   ├── synthesizer.py
│   └── reviser.py
├── checker/
│   ├── splitter.py         # claim splitter
│   ├── router.py           # claim types + route-up rule
│   ├── direct.py           # cited-paper check + misattribution
│   ├── cross_paper.py      # set resolution, predicate extraction, blind checks
│   ├── counting.py         # count ranges, quantifier table, verdict rules (pure Python)
│   ├── open_ended.py       # counterexample search
│   ├── interpretation.py   # contradiction search
│   ├── fixes.py            # correction templates
│   └── schemas.py          # Claim, Verdict
├── evaluation/
│   ├── planter.py          # error planting + answer keys
│   ├── baselines/          # standard, long-context, ClaimVerAgents-, RAGAS-, GSAR-style
│   ├── runner.py
│   ├── metrics.py
│   └── stats.py
├── api/main.py             # FastAPI
├── ui/app.py               # Streamlit
├── prompts/                # one file per prompt, versioned
├── tests/                  # counting.py fully unit-tested
└── docker-compose.yml
```

---

## 9. Engineering Rules

| Rule | Why |
|---|---|
| **Counting, quantifier checks and verdict rules live only in `counting.py`, with full unit tests** | The novelty claim is that this logic is exact; tests prove it |
| **Per-paper checks never receive the original sentence** | Keeps the checker blind; enforced by the function signature, not just the prompt |
| **Temperature 0, fixed seeds, LLM responses cached by input hash** | Re-runs give identical results; experiments are cheap to repeat |
| **Prompts stored as versioned files** | Every result can be traced to the exact prompt used |
| **Every verdict carries evidence chunk IDs** | Every decision can be audited in the UI and the report |
| **All checkers share one interface** | Baselines and ablations differ only in the checker, nothing else |
</file>

<file path="docs/roadmap.md">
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
</file>

<file path="docs/report_metrics.md">
# Evaluation Metrics (report section)

*Ready to paste into the report. Fill the blanks (`__`) from `score.py` output.*

---

## 1. Evaluation Setup

The system is evaluated on a pilot test set of **60 hand-built claims** about six multi-agent hallucination-detection papers (Du et al., Yang et al., Tool-MAD, ClaimVerAgents, MARCH, GSAR).

| Claim type | Claims | With a planted error | Error types |
|---|---|---|---|
| Cross-paper | 20 | 9 | Miscount, false universal ("all"/"none"), quantifier inflation ("most") |
| Direct | 20 | 7 | Changed number, changed detail, reversed trend, swapped citation (×3) |
| Interpretation | 10 | 2 | Interpretation contradicted by a paper |
| Signposting | 10 | 0 | n/a (flagging these is a false alarm) |
| **Total** | **60** | **18** | |

One cross-paper claim (C17) is deliberately **unresolvable**: one paper is ambiguous about the property in question, so the true count is a range (1–2 of 6). The correct behaviour is to report `UNRESOLVED`.

Ground truth comes from a **paper × property answer table** (10 properties × 6 papers), built and checked against the full paper texts. Gold verdicts for cross-paper claims are computed from this table with the same counting rules the system uses, so the answer key is internally consistent.

**Two checkers are compared, using the same LLM, retrieval settings and prompts' format:**
- **Standard checker:** each claim is checked against retrieved passages (the cited paper's for direct claims; any paper's otherwise) and labelled supported / refuted / not enough information.
- **Full system:** claim-type routing, then a type-specific check: blind per-paper questions with counting in code for cross-paper claims, a misattribution search for direct claims, a contradiction check for interpretation claims, and no check for signposting.

---

## 2. Definitions

A checker **flags** a claim if its verdict is `REFUTED`, `OVERSTATED` or `MISATTRIBUTED`.

### Main metrics

| Metric | What it measures | Formula | Denominator |
|---|---|---|---|
| **Cross-paper error recall** | Share of erroneous cross-paper claims caught. *The headline metric.* | flagged ÷ cross-paper errors | 9 |
| **Direct error recall** | Share of erroneous direct claims caught (no-regression check) | flagged ÷ direct errors | 7 |
| **Interpretation error recall** | Share of contradicted interpretations caught | flagged ÷ contradicted interpretations | 2 |
| **Overall error recall** | Share of all planted errors caught | flagged ÷ all errors | 18 |
| **False-alarm rate** | Share of correct claims wrongly flagged | flagged ÷ error-free claims | 41 (C17 excluded) |
| **Signposting false alarms** | Non-factual sentences wrongly flagged | flagged ÷ signposting sentences | 10 |
| **Flag precision** | Of all flags raised, the share that are real errors | correct flags ÷ all flags | varies |
| **Misattribution diagnosis** | For swapped citations, the share where the correct source paper is named | correct paper named ÷ swapped citations | 3 |
| **Exact verdict accuracy** | Verdict label matches the gold label exactly | matches ÷ all claims | 60 |
| **Honest uncertainty (C17)** | Whether the ambiguous claim is reported as `UNRESOLVED` | yes / no | 1 |

### Full-system diagnostics

| Diagnostic | What it measures | Formula | Denominator |
|---|---|---|---|
| **Router accuracy** | Claims assigned the correct type | correct types ÷ claims | 60 |
| **Factual claims lost to signposting** | Direct or cross-paper claims routed to "not checked" (the most dangerous router error) | count | 40 |
| **Set resolution accuracy** | Cross-paper claims mapped to the correct set of papers | correct sets ÷ cross-paper claims | 20 |
| **Per-paper answer accuracy** | Blind per-paper yes/no/unknown answers matching the answer table | correct cells ÷ unique (property, paper) cells | 57 |
| **Cost** | LLM calls, tokens and time per claim, per checker | from the call log | n/a |

**Why these metrics:**
- **Recall** shows whether the checker catches errors, broken down by type, because the novelty targets cross-paper errors specifically.
- **False-alarm rate and flag precision** show whether it flags correct text, which is where skipping signposting and counting in code should help.
- **Exact accuracy** rewards giving the *right kind* of verdict (`OVERSTATED` vs `REFUTED`, `MISATTRIBUTED` vs `REFUTED`), not just raising a flag.
- **The diagnostics** locate where errors come from: routing, set resolution or per-paper reading. The counting step itself is exact; it reproduces all 20 gold verdicts when given the true per-paper answers.

---

## 3. Results (fill in)

**Report counts as well as percentages** (e.g. `7/9 (78%)`); the denominators are small.

### Table 1: Main results

| Metric | Standard checker | Full system |
|---|---|---|
| Cross-paper error recall (/9) | __ | __ |
| Direct error recall (/7) | __ | __ |
| Interpretation error recall (/2) | __ | __ |
| Overall error recall (/18) | __ | __ |
| False-alarm rate (/41) ↓ | __ | __ |
| Signposting false alarms (/10) ↓ | __ | __ |
| Flag precision | __ | __ |
| Misattribution diagnosis (/3) | __ | __ |
| Exact verdict accuracy (/60) | __ | __ |
| Honest uncertainty: C17 `UNRESOLVED`? | __ | __ |

↓ = lower is better.

### Table 2: Recall by error type

| Error type | Claims | Standard checker | Full system |
|---|---|---|---|
| Miscount | 3 | __ | __ |
| False universal | 4 | __ | __ |
| Quantifier inflation | 2 | __ | __ |
| Changed number / detail | 3 | __ | __ |
| Reversed trend | 1 | __ | __ |
| Swapped citation | 3 | __ | __ |
| Contradicted interpretation | 2 | __ | __ |

### Table 3: Full-system diagnostics

| Diagnostic | Result |
|---|---|
| Router accuracy (/60) | __ |
| Factual claims lost to signposting (/40) ↓ | __ |
| Set resolution accuracy (/20) | __ |
| Per-paper answer accuracy (/57) | __ |
| Counting step given true per-paper answers (/20) | 20/20 (by construction) |

### Table 4: Cost

| | Standard checker | Full system |
|---|---|---|
| LLM calls (total) | __ | __ |
| Tokens (total) | __ | __ |
| Time (total) | __ | __ |
| LLM calls per claim | __ | __ |

### Worked example (fill from results)

> **Claim C04:** "Four of the six papers use multi-round debate between agents."
> **Route:** cross-paper → set: all six papers → property: multi-round debate → quantifier: exactly 4
> **Blind per-paper answers:** du __, yang __, toolmad __, claimver __, march __, gsar __
> **Count (Python):** __ of 6 → **Verdict:** __
> **Suggested fix:** "__"
> **Standard checker verdict:** __

---

## 4. How to Read the Results

- **Cross-paper recall is the headline.** The main expected gain is here, because a single-passage check cannot confirm or refute a count across papers.
- **Direct recall should be similar for both checkers.** Similar numbers show the routing didn't harm ordinary fact-checking. A drop would be worth explaining.
- **Signposting false alarms should be 0/10 for the full system** whenever the router works, because signposting is never checked.
- **If cross-paper verdicts are wrong, look at Table 3** to see which stage failed: routing, set resolution or per-paper reading. Counting is exact by construction.
- **Small denominators:** one claim can move a metric by 10–50 points. State this, and treat differences of one or two claims as indicative rather than conclusive.

---

## 5. Limitations of This Evaluation (for the report)

- **Pilot scale:** 60 claims about 6 papers, written by the authors rather than taken from generated reports.
- **Authors built the test set:** error types match the targeted weaknesses, so per-type results (Table 2) and false alarms matter more than overall accuracy.
- **Predicate catalogue given:** the property questions and definitions are given to the system; extracting predicates freely is future work.
- **One LLM, no long-context baseline:** a model reading all six papers at once is the strongest competitor and is left for future work.
- **No significance testing:** too few claims for meaningful statistical tests; future work uses ~30 reports with bootstrap confidence intervals.

**Planned for the full evaluation (future work):** long-context and published-checker baselines, recall vs number of papers (5/10/20), the blindness test, natural (unplanted) errors, and annotator agreement on claim types (Cohen's κ).
</file>

---

## Step 6: Verify

Run these checks and include the results in your final report.

**1. Line counts of the documentation files** must match exactly (`wc -l <file>`):

| File | Expected lines |
|---|---|
| `docs/Type_Routed_Claim_Verification.md` | 410 |
| `docs/Architecture.md` | 352 |
| `docs/roadmap.md` | 422 |
| `docs/report_metrics.md` | 147 |

If any count differs, the file wasn't copied exactly: rewrite it from this prompt and check again.

**2. Test set:** `python -c "import json; print(len(json.load(open('data/testset/test_claims.json'))))"` prints `60`.

**3. Papers:** `data/papers/` contains exactly `du.pdf`, `yang.pdf`, `toolmad.pdf`, `claimver.pdf`, `march.pdf`, `gsar.pdf`.

**4. Stubs:** every `.py` file under `src/`, `tests/`, plus `run.py` and `score.py`, contains only its TODO line (or nothing, for `__init__.py`).

**5. Tree:** print the final tree (excluding `.git/`).

---

## Final report

Reply with:
- the final folder tree
- the verification results (line counts, test-set count, PDFs present)
- anything you skipped and why (e.g. missing zip or PDFs)

Then stop. Do not start implementing the code; that will be a separate task following `docs/roadmap.md`.