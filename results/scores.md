# Scores

Model: qwen3:8b

## Table 1: Main results

| Metric | Standard checker | Full system |
|---|---|---|
| Cross-paper error recall (/9) | 7/9 (78%) | 7/9 (78%) |
| Direct error recall (/7) | 6/7 (86%) | 6/7 (86%) |
| Interpretation error recall (/2) | 2/2 (100%) | 2/2 (100%) |
| Overall error recall (/18) | 15/18 (83%) | 15/18 (83%) |
| False-alarm rate (/41) ↓ | 8/41 (20%) | 3/41 (7%) |
| Signposting false alarms (/10) ↓ | 1/10 (10%) | 0/10 (0%) |
| Flag precision | 15/24 (62%) | 15/19 (79%) |
| Misattribution diagnosis (/3) | 0/3 (0%) | 2/3 (67%) |
| Exact verdict accuracy (/60) | 25/60 (42%) | 51/60 (85%) |
| Honest uncertainty: C17 `UNRESOLVED`? | no (REFUTED) | no (REFUTED) |

↓ = lower is better.

## Table 2: Recall by error type

| Error type | Claims | Standard checker | Full system |
|---|---|---|---|
| Miscount | 3 | 2/3 (67%) | 2/3 (67%) |
| False universal | 4 | 3/4 (75%) | 4/4 (100%) |
| Quantifier inflation | 2 | 2/2 (100%) | 1/2 (50%) |
| Changed number / detail | 3 | 3/3 (100%) | 3/3 (100%) |
| Reversed trend | 1 | 0/1 (0%) | 0/1 (0%) |
| Swapped citation | 3 | 3/3 (100%) | 3/3 (100%) |
| Contradicted interpretation | 2 | 2/2 (100%) | 2/2 (100%) |

## Table 3: Full-system diagnostics

| Diagnostic | Result |
|---|---|
| Router accuracy (/60) | 59/60 (98%) |
| Factual claims lost to signposting (/40) ↓ | 0/40 (0%) |
| Set resolution accuracy (/20) | 20/20 (100%) |
| Per-paper answer accuracy (/57) | 52/57 (91%) |
| Per-paper answer accuracy, of the cells it asked about | 52/57 (91%) |
| Property identified (/20) | 20/20 (100%) |
| Counting step given true per-paper answers (/20) | 20/20 (100%) |

## Table 4: Cost

|  | Standard checker | Full system |
|---|---|---|
| LLM calls (total) | 70 | 250 |
| Tokens (total) | 138,763 | 495,801 |
| Time (total) | 215 s of LLM time | 694 s of LLM time |
| LLM calls per claim | 1.17 | 4.17 |

## Worked example

> **Claim C04:** "Four of the six papers use multi-round debate between agents."
> **Route:** cross-paper → set: all six papers → property: multi_round_debate → quantifier: exactly 4
> **Blind per-paper answers:** du yes, yang yes, toolmad yes, claimver no, march no, gsar yes
> **Count (Python):** 4 of 6 → **Verdict:** SUPPORTED
> **Suggested fix:** none
> **Standard checker verdict:** REFUTED

## Error analysis: full system, 9 of 60 verdicts wrong

| Claim | Gold | Got | Cause |
|---|---|---|---|
| C03 | SUPPORTED | REFUTED | wrong per-paper answer, or a retrieval miss: gsar yes (gold no) |
| C04 | REFUTED | SUPPORTED | wrong per-paper answer, or a retrieval miss: gsar yes (gold no) |
| C17 | UNRESOLVED | REFUTED | wrong per-paper answer, or a retrieval miss: yang yes (gold unknown), gsar yes (gold no) |
| C19 | OVERSTATED | SUPPORTED | wrong per-paper answer, or a retrieval miss: gsar yes (gold no) |
| D06 | SUPPORTED | REFUTED | reading or retrieval: compare the evidence with the paper |
| D07 | SUPPORTED | REFUTED | reading or retrieval: compare the evidence with the paper |
| D13 | REFUTED | MISATTRIBUTED | reading or retrieval: compare the evidence with the paper |
| D16 | REFUTED | SUPPORTED | reading or retrieval: compare the evidence with the paper |
| D18 | MISATTRIBUTED | REFUTED | reading or retrieval: compare the evidence with the paper |
