# Pilot Test Set: Type-Routed Claim Verification

60 hand-built claims about the six base papers, with an answer key. Every fact was checked against the full paper texts. The cross-paper verdicts are computed in code from the answer table, so the two always agree.

**Files:** `test_claims.json` / `test_claims.csv` (claims + answer key), `answer_table.json` / `answer_table.csv` (paper × property), `build.py` (regenerates everything).

## Contents

| Claim type | Count | Containing errors | Notes |
|---|---|---|---|
| Cross-paper | 20 | 9 | Miscounts, false universals, quantifier inflation; 1 deliberately unresolved |
| Direct | 20 | 7 | Changed numbers/details, reversed trend, 3 swapped citations |
| Interpretation | 10 | 2 | 2 are contradicted by a paper |
| Signposting | 10 | 0 | Flagging any of these is a false alarm |
| **Total** | **60** | **18** | |

## 1. Papers

| ID | Paper |
|---|---|
| `du` | Du et al. (2023), Improving Factuality and Reasoning through Multiagent Debate |
| `yang` | Yang et al. (2025), Minimizing Hallucinations and Communication Costs (Adversarial Debate + Voting) |
| `toolmad` | Jeong et al. (2026), Tool-MAD |
| `claimver` | Sallami et al. (2025), ClaimVerAgents |
| `march` | Li et al. (2026), MARCH |
| `gsar` | Kamelhar (2026), GSAR |

**Groups used in claims:** *debate-based papers* = du, yang, toolmad; *pipeline papers* = claimver, march, gsar

## 2. Answer Table (paper × property)

✓ = yes · ✗ = no · ? = unclear from the paper

| Property | du | yang | toolmad | claimver | march | gsar | Count |
|---|---|---|---|---|---|---|---|
| `uses_documents` | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | 5 |
| `multi_round_debate` | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | 3 |
| `trains_weights` | ✗ | ? | ✗ | ✗ | ✓ | ✗ | 1–2 |
| `abstain_option` | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | 4 |
| `judge_agent` | ✗ | ✓ | ✓ | ✓ | ✗ | ✓ | 4 |
| `eval_fever` | ✗ | ✗ | ✓ | ✗ | ✗ | ✓ | 2 |
| `eval_mmlu` | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | 2 |
| `web_search` | ✗ | ✗ | ✓ | ✓ | ✗ | ✗ | 2 |
| `vector_db` | ✗ | ✗ | ✓ | ✗ | ✗ | ✓ | 2 |
| `blind_verifier` | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ | 1 |

### Property definitions and evidence

**`uses_documents`**: The system's answers or checks draw on documents outside the model (retrieved or provided). Pure model-internal knowledge = no.  
*Per-paper question:* Does {paper} retrieve or receive external documents as evidence during inference?

- `du` ✗: Debate uses only black-box model generations; retrieval is named as an orthogonal technique, not used.
- `yang` ✓: Section 4.2: when weighted consistency falls below a threshold, a summarization model retrieves relevant information from the dataset as added context; the abstract calls this external knowledge retrieval.
- `toolmad` ✓: RAG agent (Milvus over Wikipedia) and Search agent (Tavily) retrieve documents every round.
- `claimver` ✓: Web Search Agent queries the Google Search API for evidence.
- `march` ✓: Solver and Checker work from the retrieved documents D supplied with each query.
- `gsar` ✓: Claims are judged against an evidence corpus retrieved from a vector store (top-k cosine search).

**`multi_round_debate`**: Two or more agents see each other's answers and update their own across rounds. A one-way pipeline = no.  
*Per-paper question:* Do agents in {paper} debate, exchanging and revising answers over multiple rounds?

- `du` ✓: Agents read others' answers and update over rounds (3 agents, 2 rounds in main results).
- `yang` ✓: Adversarial debate between multiple LLMs, refined over rounds from summarized feedback.
- `toolmad` ✓: RAG and Search debaters exchange responses for up to 3 rounds.
- `claimver` ✗: Sequential pipeline of specialised agents; no agent argues with another.
- `march` ✗: Solver → Proposer → Checker pipeline; no exchange of arguments.
- `gsar` ✗: Specialists report to an orchestrator and a judge; no debate.

**`trains_weights`**: The method fine-tunes or trains an LLM (RL, SFT, gradient updates). Yes = training is described AND results from trained models are reported. No = no training in the method (training of baselines or future work does not count). Unknown = the method describes training but no trained-model results are reported.  
*Per-paper question:* Does {paper} update model weights through training as part of its method?

- `du` ✗: Black-box prompting only; distillation mentioned only as future use.
- `yang` ?: Sections 3.4.1 and 3.4.3 describe a training loss and gradient-descent updates of model parameters W, but the experiments (Section 4) run off-the-shelf models and report no training results.
- `toolmad` ✗: Prompt-based framework on GPT-4o-mini / Llama-3.3-70B.
- `claimver` ✗: Prompted GPT-3.5 / GPT-4 agents.
- `march` ✓: Shared policy trained with PPO (multi-agent RL) in VerL.
- `gsar` ✗: Prompted LLM judges; a fine-tuned model is mentioned only as future work.

**`abstain_option`**: A prompt or output schema in the method includes an explicit abstain / not-enough-information / cannot-answer option.  
*Per-paper question:* Does {paper} give an agent an explicit option to answer 'not enough information', 'cannot answer' or 'abstain'?

- `du` ✗: No abstain option described.
- `yang` ✗: Inconsistent outputs are corrected or escalated to a stronger model or human evaluator (Algorithm 1; Section 3.1). Escalation is not an abstain option.
- `toolmad` ✓: Debate and judge prompts allow NOT ENOUGH INFO.
- `claimver` ✓: Decision Agent can output NEI (Not Enough Information).
- `march` ✓: Checker prompt: if information is not found, state 'Cannot answer'.
- `gsar` ✓: Judge output has an abstain decision-status channel.

**`judge_agent`**: A distinct model/agent (not the debaters or generator) issues or verifies the final verdict. Rule-based matching = no.  
*Per-paper question:* Does {paper} use a separate judge, decision or final-verification agent to settle the final output?

- `du` ✗: Final answer emerges from agent consensus; no judge.
- `yang` ✓: Algorithm 1: 'Perform final verification of aggregated responses with GPTsummary'; it corrects or escalates inconsistent results.
- `toolmad` ✓: Judge agent decides when debaters don't reach consensus.
- `claimver` ✓: Decision Agent assigns the final verdict.
- `march` ✗: Reward comes from exact matching of Solver vs Checker answers; no judge in the method.
- `gsar` ✓: Grounding judge J produces the partition and score.

**`eval_fever`**: FEVER (not FEVEROUS or other variants) appears in the paper's own experiments.  
*Per-paper question:* Does {paper} report results on the FEVER dataset?

- `du` ✗: Arithmetic, GSM8K, chess, biographies, MMLU.
- `yang` ✗: Math, GSM8K, MMLU, HaluEval.
- `toolmad` ✓: FEVER is one of four fact-verification benchmarks.
- `claimver` ✗: PolitiFact only.
- `march` ✗: RAGTruth, FaithBench, ContextualJudgeBench, FACTS Grounding, multi-hop QA.
- `gsar` ✓: All experiments run on FEVER.

**`eval_mmlu`**: MMLU appears in the paper's own experiments.  
*Per-paper question:* Does {paper} report results on MMLU?

- `du` ✓: MMLU is one of the factuality tasks.
- `yang` ✓: MMLU is the main evaluation dataset.
- `toolmad` ✗: Fact-verification and medical QA datasets only.
- `claimver` ✗: PolitiFact only.
- `march` ✗: No MMLU.
- `gsar` ✗: FEVER only.

**`web_search`**: A live web search API is called at inference (e.g. Google Search, Tavily).  
*Per-paper question:* Does {paper} query a live web search engine?

- `du` ✗: No retrieval.
- `yang` ✗: Retrieves from the dataset, not the web.
- `toolmad` ✓: Search agent uses the Tavily Search API.
- `claimver` ✓: Web Search Agent uses the Google Search API.
- `march` ✗: Uses supplied retrieved documents.
- `gsar` ✗: Vector store over FEVER evidence.

**`vector_db`**: Evidence is embedded and retrieved from a vector store or vector database.  
*Per-paper question:* Does {paper} store evidence in a vector database?

- `du` ✗: No retrieval.
- `yang` ✗: No vector store described.
- `toolmad` ✓: Milvus vector database over a Wikipedia corpus.
- `claimver` ✗: Google Search results, no vector store.
- `march` ✗: Documents supplied with each query.
- `gsar` ✓: Oracle Database 26ai AI Vector Search.

**`blind_verifier`**: The verifying agent is deliberately denied the generated response it is checking.  
*Per-paper question:* Does {paper} hide the original response from the agent that verifies it?

- `du` ✗: Agents see all other agents' responses.
- `yang` ✗: Summarizer sees all responses.
- `toolmad` ✗: Judge sees the full debate history.
- `claimver` ✗: Agents receive the claim being judged.
- `march` ✓: Checker answers from documents only, blinded to the Solver's response and claims.
- `gsar` ✗: Judge receives the synthesis it evaluates.

## 3. Cross-Paper Claims

| ID | Claim | True count | Error type | Gold verdict |
|---|---|---|---|---|
| C01 | Five of the six papers ground their answers in retrieved or provided documents. | 5 of 6 | none | **SUPPORTED** |
| C02 | All six papers ground their answers in retrieved or provided documents. | 5 of 6 | false universal | **OVERSTATED** |
| C03 | Three of the six papers use multi-round debate between agents. | 3 of 6 | none | **SUPPORTED** |
| C04 | Four of the six papers use multi-round debate between agents. | 3 of 6 | miscount | **REFUTED** |
| C05 | All three debate-based papers evaluate on MMLU. | 2 of 3 | false universal | **OVERSTATED** |
| C06 | Two of the six papers evaluate on FEVER. | 2 of 6 | none | **SUPPORTED** |
| C07 | Three of the six papers evaluate on FEVER. | 2 of 6 | miscount | **REFUTED** |
| C08 | Two of the six papers use live web search. | 2 of 6 | none | **SUPPORTED** |
| C09 | Most of the six papers use live web search. | 2 of 6 | quantifier inflation | **OVERSTATED** |
| C10 | Two of the six papers store evidence in a vector database. | 2 of 6 | none | **SUPPORTED** |
| C11 | Only one of the six papers hides the original response from the verifier. | 1 of 6 | none | **SUPPORTED** |
| C12 | Two of the six papers hide the original response from the verifier. | 1 of 6 | miscount | **REFUTED** |
| C13 | Four of the six papers give an agent an explicit abstain or 'not enough information' option. | 4 of 6 | none | **SUPPORTED** |
| C14 | All three pipeline papers give an agent an explicit abstain or 'not enough information' option. | 3 of 3 | none | **SUPPORTED** |
| C15 | None of the debate-based papers use a separate judge or decision agent for the final output. | 2 of 3 | false universal | **REFUTED** |
| C16 | Four of the six papers use a separate judge or decision agent for the final output. | 4 of 6 | none | **SUPPORTED** |
| C17 | Exactly one of the six papers updates model weights through training. | 1-2 of 6 | none (ambiguous paper) | **UNRESOLVED** |
| C18 | None of the six papers update model weights through training. | 1-2 of 6 | false universal | **REFUTED** |
| C19 | Most of the six papers use multi-round debate between agents. | 3 of 6 | quantifier inflation | **OVERSTATED** |
| C20 | Some of the pipeline papers evaluate on FEVER. | 1 of 3 | none | **SUPPORTED** |

## 4. Direct Claims

| ID | Claim | Cited | Error type | Gold verdict | Note |
|---|---|---|---|---|---|
| D01 | MARCH uses three agents: a Solver, a Proposer and a Checker. | march | none | **SUPPORTED** | Section 2.1. |
| D02 | MARCH optimises its shared policy with PPO. | march | none | **SUPPORTED** | Policy Optimization paragraph, Section 2.2. |
| D03 | MARCH raises Llama-3.1-8B-Instruct's FACTS Grounding score from 57.09% to 85.23%. | march | none | **SUPPORTED** | Results on Facts Grounding (MARCH-STEM). |
| D04 | In MARCH, the penalty-based reward (-1/0) outperforms the incentive-based reward (0/1), 59.06% vs 50.42%. | march | none | **SUPPORTED** | Impact of Reward Scalars, STEM. |
| D05 | GSAR proceeds when its grounding score is at least 0.70. | gsar | changed number | **REFUTED** | Actual proceed threshold is 0.80 (regenerate threshold 0.65). |
| D06 | GSAR caps replanning at two iterations by default. | gsar | none | **SUPPORTED** | Appendix B: Kmax = 2. |
| D07 | GSAR's default contradiction penalty is 0.5. | gsar | none | **SUPPORTED** | Appendix B: rho = 0.5. |
| D08 | Tool-MAD uses Milvus as its vector database. | toolmad | none | **SUPPORTED** | Section III-A (External Tools). |
| D09 | Tool-MAD retrieves the top five documents per query. | toolmad | changed number | **REFUTED** | Actual: top three documents per query. |
| D10 | Tool-MAD sets the faithfulness threshold to 0.7 and the answer-relevance threshold to 0.8. | toolmad | none | **SUPPORTED** | Section III-C (Stability Score). |
| D11 | ClaimVerAgents filters search results with a blacklist of 1,044 unreliable sources. | claimver | none | **SUPPORTED** | Section III-B. |
| D12 | ClaimVerAgents re-queries when confidence falls below 50, for up to three rounds. | claimver | none | **SUPPORTED** | Section III-E: tau = 50, N = 3. |
| D13 | ClaimVerAgents is evaluated on the FEVER dataset. | claimver | changed detail | **REFUTED** | Actual: PolitiFact. |
| D14 | Du et al. introduce a biography benchmark covering 524 computer scientists. | du | none | **SUPPORTED** | Section 3.2. |
| D15 | In Du et al., debate improves arithmetic accuracy from 67.0% to 81.8%. | du | none | **SUPPORTED** | Table 1, single agent vs debate. |
| D16 | In Du et al., self-reflection improves MMLU accuracy over a single agent. | du | reversed trend | **REFUTED** | Reflection lowers MMLU: 63.9 -> 57.7 (Table 2). |
| D17 | Tool-MAD hides the Solver's response from its Checker agent. | toolmad | swapped citation | **MISATTRIBUTED** | This is MARCH's design. Correct paper: `march`. |
| D18 | Du et al. penalise contradicted claims asymmetrically when scoring groundedness. | du | swapped citation | **MISATTRIBUTED** | This is GSAR's contradiction penalty. Correct paper: `gsar`. |
| D19 | ClaimVerAgents retrieves evidence with the Tavily Search API. | claimver | swapped citation | **MISATTRIBUTED** | Tavily is used by Tool-MAD; ClaimVerAgents uses Google Search. Correct paper: `toolmad`. |
| D20 | Yang et al. process questions in batches of 50. | yang | none | **SUPPORTED** | Section 4.2 (Experimental Steps): batches of 50 questions. |

## 5. Interpretation Claims

| ID | Claim | Gold verdict | Note |
|---|---|---|---|
| I01 | This suggests that grounding verification in evidence matters more than agreement between agents. | **INFERENCE** | No paper contradicts it. |
| I02 | MARCH's results suggest that small models can become competitive factuality judges when trained with claim-level rewards. | **INFERENCE** | Consistent with MARCH. |
| I03 | GSAR's design implies that not all evidence should be trusted equally. | **INFERENCE** | Consistent with evidence-type weights. |
| I04 | Tool-MAD's ablations suggest that mixing tool types contributes to its gains. | **INFERENCE** | Consistent with the agent-combination ablation. |
| I05 | These findings indicate that consensus among agents guarantees a correct answer. | **REFUTED** | Du et al. limitations: converged answers were not necessarily correct. |
| I06 | This suggests that adding more debate rounds always improves Tool-MAD's accuracy. | **REFUTED** | Tool-MAD: accuracy improves up to round 3 but declines at round 4. |
| I07 | ClaimVerAgents' design reflects a preference for abstaining over guessing. | **INFERENCE** | Consistent with NEI + re-query loop. |
| I08 | Overall, decomposing verification into specialised agents appears to help. | **INFERENCE** | Consistent with ClaimVerAgents and MARCH. |
| I09 | Du et al.'s observations hint that how easily a model is persuaded may signal its confidence. | **INFERENCE** | Du et al. say this explicitly. |
| I10 | Retrieval appears to be a common ingredient across these systems. | **INFERENCE** | Five of six use documents; not contradicted. |

## 6. Signposting

| ID | Sentence | Gold verdict |
|---|---|---|
| S01 | We now turn to evaluation. | **SKIPPED** |
| S02 | The next section compares retrieval strategies. | **SKIPPED** |
| S03 | Table 2 summarises the frameworks discussed above. | **SKIPPED** |
| S04 | In this section, we review multi-agent debate methods. | **SKIPPED** |
| S05 | We first describe the experimental setup. | **SKIPPED** |
| S06 | Finally, we discuss limitations. | **SKIPPED** |
| S07 | The remainder of this report is organised as follows. | **SKIPPED** |
| S08 | To summarise the discussion so far: | **SKIPPED** |
| S09 | We return to this point in the conclusion. | **SKIPPED** |
| S10 | Below, we list the main design choices. | **SKIPPED** |

## 7. How to Score

A checker **flags** a claim if its verdict is `REFUTED`, `OVERSTATED` or `MISATTRIBUTED`.

| Metric | Computed over | Formula |
|---|---|---|
| **Cross-paper error recall** | The 9 cross-paper claims with errors | flagged ÷ 9 |
| **Direct error recall** | The 7 direct claims with errors | flagged ÷ 7 |
| **Misattribution diagnosis** | D17, D18, D19 | correct paper named ÷ 3 |
| **False-alarm rate** | The 41 claims with no error (excludes the unresolved C17) | flagged ÷ 41 |
| **Signposting false alarms** | S01–S10 | flagged ÷ 10 |
| **Exact verdict accuracy** | All 60 | verdict == gold ÷ 60 |

**C17** is the honest-uncertainty test: Yang et al. is unclear on training, so the true count is 1–2. The ideal verdict is `UNRESOLVED`. Report it separately.

**Standard checker baseline:** for cross-paper, interpretation and signposting claims, give it the passages retrieved for the claim text (from any paper), since these claims cite no single paper. For direct claims, give it the cited paper's passages. It may only answer supported / refuted / not enough info.

## 8. Judgement Calls (reviewed)

Five cells needed a judgement call. Each was re-checked against the paper text and kept:

| Cell | Decision | Reason |
|---|---|---|
| `yang` / `uses_documents` | ✓ | Section 4.2: when models disagree, a summarization model retrieves relevant information from the dataset as added context. The abstract calls this external knowledge retrieval. |
| `yang` / `judge_agent` | ✓ | Algorithm 1: a summarizing GPT model performs final verification of the aggregated responses and corrects or escalates them. |
| `yang` / `trains_weights` | ? | Sections 3.4.1 and 3.4.3 describe a training loss and gradient updates of model weights, but the experiments use off-the-shelf models and report no training results. Under the definition, that is *unknown*. This drives C17 (gold: UNRESOLVED) and C18 (gold: REFUTED, since even the lowest count is 1). |
| `yang` / `abstain_option` | ✗ | It escalates unclear outputs to a stronger model or a human; it never answers "not enough information". |
| `march` / `abstain_option` | ✓ | The Checker prompt says: if the information isn't in the materials, answer "Cannot answer". That matches the definition (an agent's explicit option), even though it isn't a system-level verdict. |
| `march` / `uses_documents` | ✓ | MARCH receives retrieved documents rather than retrieving them itself; the definition covers both. |

If anyone challenges a cell, edit `build.py` and re-run it: every affected gold verdict updates automatically.
