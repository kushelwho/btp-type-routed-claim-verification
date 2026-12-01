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
