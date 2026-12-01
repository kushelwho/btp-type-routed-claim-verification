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

*Base papers: Du et al. (Multiagent Debate, 2023); Yang et al. (Adversarial Debate and Voting, Applied Sciences 2025); Jeong et al. (Tool-MAD, 2026); Sallami et al. (ClaimVerAgents, IEEE AICCSA 2025); Li et al. (MARCH, 2026); Kamelhar (GSAR, 2026). Additional: Pan et al. (ProgramFC, 2023).*# Type-Routed Claim Verification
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