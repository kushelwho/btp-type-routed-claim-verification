# Scores

Model: qwen3:8b

## Table 1: Main results

| Metric | Standard checker | Debate-style (Du et al.) | Tool-MAD-style | ClaimVerAgents-style | GSAR-style | Full system |
|---|---|---|---|---|---|---|
| Cross-paper error recall (/9) | 7/9 (78%) | 8/9 (89%) | 9/9 (100%) | 8/9 (89%) | 2/9 (22%) | 7/9 (78%) |
| Direct error recall (/7) | 6/7 (86%) | 6/7 (86%) | 7/7 (100%) | 5/7 (71%) | 5/7 (71%) | 6/7 (86%) |
| Interpretation error recall (/2) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) |
| Overall error recall (/18) | 15/18 (83%) | 16/18 (89%) | 18/18 (100%) | 15/18 (83%) | 9/18 (50%) | 15/18 (83%) |
| False-alarm rate (/41) ↓ | 8/41 (20%) | 13/41 (32%) | 12/41 (29%) | 13/41 (32%) | 4/41 (10%) | 3/41 (7%) |
| Signposting false alarms (/10) ↓ | 1/10 (10%) | 5/10 (50%) | 2/10 (20%) | 2/10 (20%) | 0/10 (0%) | 0/10 (0%) |
| Flag precision | 15/24 (62%) | 16/30 (53%) | 18/31 (58%) | 15/29 (52%) | 9/14 (64%) | 15/19 (79%) |
| Misattribution diagnosis (/3) | 0/3 (0%) | 0/3 (0%) | 0/3 (0%) | 0/3 (0%) | 0/3 (0%) | 2/3 (67%) |
| Exact verdict accuracy (/60) | 25/60 (42%) | 24/60 (40%) | 24/60 (40%) | 20/60 (33%) | 25/60 (42%) | 51/60 (85%) |
| Honest uncertainty: C17 `UNRESOLVED`? | no (REFUTED) | no (REFUTED) | no (REFUTED) | no (REFUTED) | no (REFUTED) | no (REFUTED) |
| LLM calls per claim | 1.17 | 6.00 | 4.77 | 9.60 | 1.00 | 4.17 |

↓ = lower is better.

## Table 2: Recall by error type

| Error type | Claims | Standard checker | Debate-style (Du et al.) | Tool-MAD-style | ClaimVerAgents-style | GSAR-style | Full system |
|---|---|---|---|---|---|---|---|
| Miscount | 3 | 2/3 (67%) | 2/3 (67%) | 3/3 (100%) | 2/3 (67%) | 0/3 (0%) | 2/3 (67%) |
| False universal | 4 | 3/4 (75%) | 4/4 (100%) | 4/4 (100%) | 4/4 (100%) | 2/4 (50%) | 4/4 (100%) |
| Quantifier inflation | 2 | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 0/2 (0%) | 1/2 (50%) |
| Changed number / detail | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 2/3 (67%) | 2/3 (67%) | 3/3 (100%) |
| Reversed trend | 1 | 0/1 (0%) | 0/1 (0%) | 1/1 (100%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) |
| Swapped citation | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Contradicted interpretation | 2 | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) |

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

|  | Standard checker | Debate-style (Du et al.) | Tool-MAD-style | ClaimVerAgents-style | GSAR-style | Full system |
|---|---|---|---|---|---|---|
| LLM calls (total) | 70 | 360 | 286 | 576 | 60 | 250 |
| Tokens (total) | 138,763 | 735,534 | 214,793 | 450,974 | 123,696 | 495,801 |
| Time (total) | 215 s of LLM time | 1021 s of LLM time | 470 s of LLM time | 891 s of LLM time | 209 s of LLM time | 694 s of LLM time |
| LLM calls per claim | 1.17 | 6.00 | 4.77 | 9.60 | 1.00 | 4.17 |

## Table 5: Exact verdict accuracy by claim type

| Claim type | Standard checker | Debate-style (Du et al.) | Tool-MAD-style | ClaimVerAgents-style | GSAR-style | Full system |
|---|---|---|---|---|---|---|
| cross-paper | 9/20 (45%) | 8/20 (40%) | 7/20 (35%) | 5/20 (25%) | 10/20 (50%) | 16/20 (80%) |
| direct | 14/20 (70%) | 14/20 (70%) | 15/20 (75%) | 13/20 (65%) | 13/20 (65%) | 15/20 (75%) |
| interpretation | 2/10 (20%) | 2/10 (20%) | 2/10 (20%) | 2/10 (20%) | 2/10 (20%) | 10/10 (100%) |
| signposting | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | 10/10 (100%) |

Every checker except the full system answers only SUPPORTED or REFUTED, so the most it can match is 34/60: cross-paper 15/20, direct 17/20, interpretation 2/10, signposting 0/10.

## Table 6: Full system vs each other checker (exact McNemar test)

| Compared with | Right or wrong on | Only full system right | Only the other right | p (two-sided) |
|---|---|---|---|---|
| Standard checker | exact verdict (/60) | 28 | 2 | 8.7e-07 |
| Standard checker | flag / no flag (/59) | 7 | 2 | 0.180 |
| Debate-style (Du et al.) | exact verdict (/60) | 29 | 2 | 4.6e-07 |
| Debate-style (Du et al.) | flag / no flag (/59) | 11 | 2 | 0.022 |
| Tool-MAD-style | exact verdict (/60) | 30 | 3 | 1.4e-06 |
| Tool-MAD-style | flag / no flag (/59) | 9 | 3 | 0.146 |
| ClaimVerAgents-style | exact verdict (/60) | 33 | 2 | 3.7e-08 |
| ClaimVerAgents-style | flag / no flag (/59) | 12 | 2 | 0.013 |
| GSAR-style | exact verdict (/60) | 27 | 1 | 2.2e-07 |
| GSAR-style | flag / no flag (/59) | 7 | 0 | 0.016 |

Flag / no flag: right means flagged if and only if the claim has an error; C17 is left out. p-values are not corrected for multiple comparisons.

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
