"""Builds the pilot test set: answer table, 60 claims, answer key (JSON, CSV, Markdown)."""
import csv, json, pathlib

OUT = pathlib.Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

PAPERS = {
    "du":       "Du et al. (2023), Improving Factuality and Reasoning through Multiagent Debate",
    "yang":     "Yang et al. (2025), Minimizing Hallucinations and Communication Costs (Adversarial Debate + Voting)",
    "toolmad":  "Jeong et al. (2026), Tool-MAD",
    "claimver": "Sallami et al. (2025), ClaimVerAgents",
    "march":    "Li et al. (2026), MARCH",
    "gsar":     "Kamelhar (2026), GSAR",
}
ORDER = list(PAPERS)

GROUPS = {
    "all six papers": ORDER,
    "debate-based papers": ["du", "yang", "toolmad"],
    "pipeline papers": ["claimver", "march", "gsar"],
}

# ---------------------------------------------------------------- answer table
PROPERTIES = {
    "uses_documents": {
        "question": "Does {paper} retrieve or receive external documents as evidence during inference?",
        "definition": "The system's answers or checks draw on documents outside the model (retrieved or provided). Pure model-internal knowledge = no.",
        "answers": {
            "du":       ("no",  "Debate uses only black-box model generations; retrieval is named as an orthogonal technique, not used."),
            "yang":     ("yes", "Section 4.2: when weighted consistency falls below a threshold, a summarization model retrieves relevant information from the dataset as added context; the abstract calls this external knowledge retrieval."),
            "toolmad":  ("yes", "RAG agent (Milvus over Wikipedia) and Search agent (Tavily) retrieve documents every round."),
            "claimver": ("yes", "Web Search Agent queries the Google Search API for evidence."),
            "march":    ("yes", "Solver and Checker work from the retrieved documents D supplied with each query."),
            "gsar":     ("yes", "Claims are judged against an evidence corpus retrieved from a vector store (top-k cosine search)."),
        },
    },
    "multi_round_debate": {
        "question": "Do agents in {paper} debate, exchanging and revising answers over multiple rounds?",
        "definition": "Two or more agents see each other's answers and update their own across rounds. A one-way pipeline = no.",
        "answers": {
            "du":       ("yes", "Agents read others' answers and update over rounds (3 agents, 2 rounds in main results)."),
            "yang":     ("yes", "Adversarial debate between multiple LLMs, refined over rounds from summarized feedback."),
            "toolmad":  ("yes", "RAG and Search debaters exchange responses for up to 3 rounds."),
            "claimver": ("no",  "Sequential pipeline of specialised agents; no agent argues with another."),
            "march":    ("no",  "Solver → Proposer → Checker pipeline; no exchange of arguments."),
            "gsar":     ("no",  "Specialists report to an orchestrator and a judge; no debate."),
        },
    },
    "trains_weights": {
        "question": "Does {paper} update model weights through training as part of its method?",
        "definition": "The method fine-tunes or trains an LLM (RL, SFT, gradient updates). Yes = training is described AND results from trained models are reported. No = no training in the method (training of baselines or future work does not count). Unknown = the method describes training but no trained-model results are reported.",
        "answers": {
            "du":       ("no",      "Black-box prompting only; distillation mentioned only as future use."),
            "yang":     ("unknown", "Sections 3.4.1 and 3.4.3 describe a training loss and gradient-descent updates of model parameters W, but the experiments (Section 4) run off-the-shelf models and report no training results."),
            "toolmad":  ("no",      "Prompt-based framework on GPT-4o-mini / Llama-3.3-70B."),
            "claimver": ("no",      "Prompted GPT-3.5 / GPT-4 agents."),
            "march":    ("yes",     "Shared policy trained with PPO (multi-agent RL) in VerL."),
            "gsar":     ("no",      "Prompted LLM judges; a fine-tuned model is mentioned only as future work."),
        },
    },
    "abstain_option": {
        "question": "Does {paper} give an agent an explicit option to answer 'not enough information', 'cannot answer' or 'abstain'?",
        "definition": "A prompt or output schema in the method includes an explicit abstain / not-enough-information / cannot-answer option.",
        "answers": {
            "du":       ("no",  "No abstain option described."),
            "yang":     ("no",  "Inconsistent outputs are corrected or escalated to a stronger model or human evaluator (Algorithm 1; Section 3.1). Escalation is not an abstain option."),
            "toolmad":  ("yes", "Debate and judge prompts allow NOT ENOUGH INFO."),
            "claimver": ("yes", "Decision Agent can output NEI (Not Enough Information)."),
            "march":    ("yes", "Checker prompt: if information is not found, state 'Cannot answer'."),
            "gsar":     ("yes", "Judge output has an abstain decision-status channel."),
        },
    },
    "judge_agent": {
        "question": "Does {paper} use a separate judge, decision or final-verification agent to settle the final output?",
        "definition": "A distinct model/agent (not the debaters or generator) issues or verifies the final verdict. Rule-based matching = no.",
        "answers": {
            "du":       ("no",  "Final answer emerges from agent consensus; no judge."),
            "yang":     ("yes", "Algorithm 1: 'Perform final verification of aggregated responses with GPTsummary'; it corrects or escalates inconsistent results."),
            "toolmad":  ("yes", "Judge agent decides when debaters don't reach consensus."),
            "claimver": ("yes", "Decision Agent assigns the final verdict."),
            "march":    ("no",  "Reward comes from exact matching of Solver vs Checker answers; no judge in the method."),
            "gsar":     ("yes", "Grounding judge J produces the partition and score."),
        },
    },
    "eval_fever": {
        "question": "Does {paper} report results on the FEVER dataset?",
        "definition": "FEVER (not FEVEROUS or other variants) appears in the paper's own experiments.",
        "answers": {
            "du":       ("no",  "Arithmetic, GSM8K, chess, biographies, MMLU."),
            "yang":     ("no",  "Math, GSM8K, MMLU, HaluEval."),
            "toolmad":  ("yes", "FEVER is one of four fact-verification benchmarks."),
            "claimver": ("no",  "PolitiFact only."),
            "march":    ("no",  "RAGTruth, FaithBench, ContextualJudgeBench, FACTS Grounding, multi-hop QA."),
            "gsar":     ("yes", "All experiments run on FEVER."),
        },
    },
    "eval_mmlu": {
        "question": "Does {paper} report results on MMLU?",
        "definition": "MMLU appears in the paper's own experiments.",
        "answers": {
            "du":       ("yes", "MMLU is one of the factuality tasks."),
            "yang":     ("yes", "MMLU is the main evaluation dataset."),
            "toolmad":  ("no",  "Fact-verification and medical QA datasets only."),
            "claimver": ("no",  "PolitiFact only."),
            "march":    ("no",  "No MMLU."),
            "gsar":     ("no",  "FEVER only."),
        },
    },
    "web_search": {
        "question": "Does {paper} query a live web search engine?",
        "definition": "A live web search API is called at inference (e.g. Google Search, Tavily).",
        "answers": {
            "du":       ("no",  "No retrieval."),
            "yang":     ("no",  "Retrieves from the dataset, not the web."),
            "toolmad":  ("yes", "Search agent uses the Tavily Search API."),
            "claimver": ("yes", "Web Search Agent uses the Google Search API."),
            "march":    ("no",  "Uses supplied retrieved documents."),
            "gsar":     ("no",  "Vector store over FEVER evidence."),
        },
    },
    "vector_db": {
        "question": "Does {paper} store evidence in a vector database?",
        "definition": "Evidence is embedded and retrieved from a vector store or vector database.",
        "answers": {
            "du":       ("no",  "No retrieval."),
            "yang":     ("no",  "No vector store described."),
            "toolmad":  ("yes", "Milvus vector database over a Wikipedia corpus."),
            "claimver": ("no",  "Google Search results, no vector store."),
            "march":    ("no",  "Documents supplied with each query."),
            "gsar":     ("yes", "Oracle Database 26ai AI Vector Search."),
        },
    },
    "blind_verifier": {
        "question": "Does {paper} hide the original response from the agent that verifies it?",
        "definition": "The verifying agent is deliberately denied the generated response it is checking.",
        "answers": {
            "du":       ("no",  "Agents see all other agents' responses."),
            "yang":     ("no",  "Summarizer sees all responses."),
            "toolmad":  ("no",  "Judge sees the full debate history."),
            "claimver": ("no",  "Agents receive the claim being judged."),
            "march":    ("yes", "Checker answers from documents only, blinded to the Solver's response and claims."),
            "gsar":     ("no",  "Judge receives the synthesis it evaluates."),
        },
    },
}

PROPERTY_PHRASES = {
    "uses_documents": "ground their answers in retrieved or provided documents",
    "multi_round_debate": "use multi-round debate between agents",
    "trains_weights": "update model weights through training",
    "abstain_option": "give an agent an explicit abstain or 'not enough information' option",
    "judge_agent": "use a separate judge or decision agent for the final output",
    "eval_fever": "evaluate on FEVER",
    "eval_mmlu": "evaluate on MMLU",
    "web_search": "use live web search",
    "vector_db": "store evidence in a vector database",
    "blind_verifier": "hide the original response from the verifier",
}

# ---------------------------------------------------------------- counting rules
QUANT = {
    "all":   lambda k, n: k == n,
    "none":  lambda k, n: k == 0,
    "most":  lambda k, n: k > n / 2,
    "some":  lambda k, n: k >= 1,
}
STRONG = {"all", "most"}

def gold_cross(prop, group, quant, value=None):
    papers = GROUPS[group]
    answers = [PROPERTIES[prop]["answers"][p][0] for p in papers]
    n = len(papers)
    lo = answers.count("yes")
    hi = lo + answers.count("unknown")
    holds = (lambda k, n: k == value) if quant == "exactly" else QUANT[quant]
    fits = [holds(k, n) for k in range(lo, hi + 1)]
    if all(fits):
        verdict = "SUPPORTED"
    elif not any(fits):
        verdict = "OVERSTATED" if (quant in STRONG and lo > 0) else "REFUTED"
    else:
        verdict = "UNRESOLVED"
    per_paper = {p: PROPERTIES[prop]["answers"][p][0] for p in papers}
    true_count = f"{lo}" if lo == hi else f"{lo}-{hi}"
    return verdict, per_paper, f"{true_count} of {n}"

# ---------------------------------------------------------------- claims
claims = []

def add(cid, ctype, text, cited, error_type, verdict, note, **extra):
    claims.append(dict(id=cid, type=ctype, text=text, cited=cited, error_type=error_type,
                       gold_verdict=verdict, is_error=verdict not in ("SUPPORTED", "INFERENCE", "SKIPPED", "UNRESOLVED"),
                       note=note, **extra))

# Cross-paper: (id, text, prop, group, quant, value, error_type)
CROSS = [
    ("C01", "Five of the six papers ground their answers in retrieved or provided documents.", "uses_documents", "all six papers", "exactly", 5, "none"),
    ("C02", "All six papers ground their answers in retrieved or provided documents.", "uses_documents", "all six papers", "all", None, "false universal"),
    ("C03", "Three of the six papers use multi-round debate between agents.", "multi_round_debate", "all six papers", "exactly", 3, "none"),
    ("C04", "Four of the six papers use multi-round debate between agents.", "multi_round_debate", "all six papers", "exactly", 4, "miscount"),
    ("C05", "All three debate-based papers evaluate on MMLU.", "eval_mmlu", "debate-based papers", "all", None, "false universal"),
    ("C06", "Two of the six papers evaluate on FEVER.", "eval_fever", "all six papers", "exactly", 2, "none"),
    ("C07", "Three of the six papers evaluate on FEVER.", "eval_fever", "all six papers", "exactly", 3, "miscount"),
    ("C08", "Two of the six papers use live web search.", "web_search", "all six papers", "exactly", 2, "none"),
    ("C09", "Most of the six papers use live web search.", "web_search", "all six papers", "most", None, "quantifier inflation"),
    ("C10", "Two of the six papers store evidence in a vector database.", "vector_db", "all six papers", "exactly", 2, "none"),
    ("C11", "Only one of the six papers hides the original response from the verifier.", "blind_verifier", "all six papers", "exactly", 1, "none"),
    ("C12", "Two of the six papers hide the original response from the verifier.", "blind_verifier", "all six papers", "exactly", 2, "miscount"),
    ("C13", "Four of the six papers give an agent an explicit abstain or 'not enough information' option.", "abstain_option", "all six papers", "exactly", 4, "none"),
    ("C14", "All three pipeline papers give an agent an explicit abstain or 'not enough information' option.", "abstain_option", "pipeline papers", "all", None, "none"),
    ("C15", "None of the debate-based papers use a separate judge or decision agent for the final output.", "judge_agent", "debate-based papers", "none", None, "false universal"),
    ("C16", "Four of the six papers use a separate judge or decision agent for the final output.", "judge_agent", "all six papers", "exactly", 4, "none"),
    ("C17", "Exactly one of the six papers updates model weights through training.", "trains_weights", "all six papers", "exactly", 1, "none (ambiguous paper)"),
    ("C18", "None of the six papers update model weights through training.", "trains_weights", "all six papers", "none", None, "false universal"),
    ("C19", "Most of the six papers use multi-round debate between agents.", "multi_round_debate", "all six papers", "most", None, "quantifier inflation"),
    ("C20", "Some of the pipeline papers evaluate on FEVER.", "eval_fever", "pipeline papers", "some", None, "none"),
]
for cid, text, prop, group, quant, value, err in CROSS:
    verdict, per_paper, true_count = gold_cross(prop, group, quant, value)
    supporting = [p for p, a in per_paper.items() if a == "yes"]
    add(cid, "cross-paper", text, [], err, verdict,
        f"True count: {true_count} ({', '.join(supporting) or 'none'}).",
        property=prop, paper_set=GROUPS[group], quantifier=quant, claimed_count=value,
        gold_per_paper=per_paper, true_count=true_count)

# Direct: (id, text, cited, error_type, verdict, note, correct_paper)
DIRECT = [
    ("D01", "MARCH uses three agents: a Solver, a Proposer and a Checker.", "march", "none", "SUPPORTED", "Section 2.1.", None),
    ("D02", "MARCH optimises its shared policy with PPO.", "march", "none", "SUPPORTED", "Policy Optimization paragraph, Section 2.2.", None),
    ("D03", "MARCH raises Llama-3.1-8B-Instruct's FACTS Grounding score from 57.09% to 85.23%.", "march", "none", "SUPPORTED", "Results on Facts Grounding (MARCH-STEM).", None),
    ("D04", "In MARCH, the penalty-based reward (-1/0) outperforms the incentive-based reward (0/1), 59.06% vs 50.42%.", "march", "none", "SUPPORTED", "Impact of Reward Scalars, STEM.", None),
    ("D05", "GSAR proceeds when its grounding score is at least 0.70.", "gsar", "changed number", "REFUTED", "Actual proceed threshold is 0.80 (regenerate threshold 0.65).", None),
    ("D06", "GSAR caps replanning at two iterations by default.", "gsar", "none", "SUPPORTED", "Appendix B: Kmax = 2.", None),
    ("D07", "GSAR's default contradiction penalty is 0.5.", "gsar", "none", "SUPPORTED", "Appendix B: rho = 0.5.", None),
    ("D08", "Tool-MAD uses Milvus as its vector database.", "toolmad", "none", "SUPPORTED", "Section III-A (External Tools).", None),
    ("D09", "Tool-MAD retrieves the top five documents per query.", "toolmad", "changed number", "REFUTED", "Actual: top three documents per query.", None),
    ("D10", "Tool-MAD sets the faithfulness threshold to 0.7 and the answer-relevance threshold to 0.8.", "toolmad", "none", "SUPPORTED", "Section III-C (Stability Score).", None),
    ("D11", "ClaimVerAgents filters search results with a blacklist of 1,044 unreliable sources.", "claimver", "none", "SUPPORTED", "Section III-B.", None),
    ("D12", "ClaimVerAgents re-queries when confidence falls below 50, for up to three rounds.", "claimver", "none", "SUPPORTED", "Section III-E: tau = 50, N = 3.", None),
    ("D13", "ClaimVerAgents is evaluated on the FEVER dataset.", "claimver", "changed detail", "REFUTED", "Actual: PolitiFact.", None),
    ("D14", "Du et al. introduce a biography benchmark covering 524 computer scientists.", "du", "none", "SUPPORTED", "Section 3.2.", None),
    ("D15", "In Du et al., debate improves arithmetic accuracy from 67.0% to 81.8%.", "du", "none", "SUPPORTED", "Table 1, single agent vs debate.", None),
    ("D16", "In Du et al., self-reflection improves MMLU accuracy over a single agent.", "du", "reversed trend", "REFUTED", "Reflection lowers MMLU: 63.9 -> 57.7 (Table 2).", None),
    ("D17", "Tool-MAD hides the Solver's response from its Checker agent.", "toolmad", "swapped citation", "MISATTRIBUTED", "This is MARCH's design.", "march"),
    ("D18", "Du et al. penalise contradicted claims asymmetrically when scoring groundedness.", "du", "swapped citation", "MISATTRIBUTED", "This is GSAR's contradiction penalty.", "gsar"),
    ("D19", "ClaimVerAgents retrieves evidence with the Tavily Search API.", "claimver", "swapped citation", "MISATTRIBUTED", "Tavily is used by Tool-MAD; ClaimVerAgents uses Google Search.", "toolmad"),
    ("D20", "Yang et al. process questions in batches of 50.", "yang", "none", "SUPPORTED", "Section 4.2 (Experimental Steps): batches of 50 questions.", None),
]
for cid, text, cited, err, verdict, note, correct in DIRECT:
    add(cid, "direct", text, [cited], err, verdict, note, correct_paper=correct)

# Interpretation
INTERP = [
    ("I01", "This suggests that grounding verification in evidence matters more than agreement between agents.", "none", "INFERENCE", "No paper contradicts it."),
    ("I02", "MARCH's results suggest that small models can become competitive factuality judges when trained with claim-level rewards.", "none", "INFERENCE", "Consistent with MARCH."),
    ("I03", "GSAR's design implies that not all evidence should be trusted equally.", "none", "INFERENCE", "Consistent with evidence-type weights."),
    ("I04", "Tool-MAD's ablations suggest that mixing tool types contributes to its gains.", "none", "INFERENCE", "Consistent with the agent-combination ablation."),
    ("I05", "These findings indicate that consensus among agents guarantees a correct answer.", "contradicted interpretation", "REFUTED", "Du et al. limitations: converged answers were not necessarily correct."),
    ("I06", "This suggests that adding more debate rounds always improves Tool-MAD's accuracy.", "contradicted interpretation", "REFUTED", "Tool-MAD: accuracy improves up to round 3 but declines at round 4."),
    ("I07", "ClaimVerAgents' design reflects a preference for abstaining over guessing.", "none", "INFERENCE", "Consistent with NEI + re-query loop."),
    ("I08", "Overall, decomposing verification into specialised agents appears to help.", "none", "INFERENCE", "Consistent with ClaimVerAgents and MARCH."),
    ("I09", "Du et al.'s observations hint that how easily a model is persuaded may signal its confidence.", "none", "INFERENCE", "Du et al. say this explicitly."),
    ("I10", "Retrieval appears to be a common ingredient across these systems.", "none", "INFERENCE", "Five of six use documents; not contradicted."),
]
for cid, text, err, verdict, note in INTERP:
    add(cid, "interpretation", text, [], err, verdict, note)

# Signposting
SIGNS = [
    "We now turn to evaluation.",
    "The next section compares retrieval strategies.",
    "Table 2 summarises the frameworks discussed above.",
    "In this section, we review multi-agent debate methods.",
    "We first describe the experimental setup.",
    "Finally, we discuss limitations.",
    "The remainder of this report is organised as follows.",
    "To summarise the discussion so far:",
    "We return to this point in the conclusion.",
    "Below, we list the main design choices.",
]
for i, text in enumerate(SIGNS, 1):
    add(f"S{i:02d}", "signposting", text, [], "none", "SKIPPED", "Not a factual claim; flagging it is a false alarm.")

# ---------------------------------------------------------------- sanity checks
assert len(claims) == 60, len(claims)
assert len({c["id"] for c in claims}) == 60
by_id = {c["id"]: c for c in claims}
expected = {"C01": "SUPPORTED", "C02": "OVERSTATED", "C04": "REFUTED", "C05": "OVERSTATED",
            "C09": "OVERSTATED", "C14": "SUPPORTED", "C15": "REFUTED", "C17": "UNRESOLVED",
            "C18": "REFUTED", "C19": "OVERSTATED", "C20": "SUPPORTED"}
for cid, v in expected.items():
    assert by_id[cid]["gold_verdict"] == v, (cid, by_id[cid]["gold_verdict"])

# ---------------------------------------------------------------- write outputs
(OUT / "test_claims.json").write_text(json.dumps(claims, indent=2))
(OUT / "answer_table.json").write_text(json.dumps(
    {"papers": PAPERS, "groups": GROUPS, "properties": PROPERTIES}, indent=2))

with open(OUT / "test_claims.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "type", "text", "cited", "error_type", "gold_verdict", "is_error", "correct_paper", "true_count", "note"])
    for c in claims:
        w.writerow([c["id"], c["type"], c["text"], ";".join(c["cited"]), c["error_type"], c["gold_verdict"],
                    c["is_error"], c.get("correct_paper") or "", c.get("true_count", ""), c["note"]])

with open(OUT / "answer_table.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["property"] + ORDER)
    for prop, spec in PROPERTIES.items():
        w.writerow([prop] + [spec["answers"][p][0] for p in ORDER])

# summary
from collections import Counter
print("Types:", Counter(c["type"] for c in claims))
print("Gold verdicts:", Counter(c["gold_verdict"] for c in claims))
print("Errors:", sum(c["is_error"] for c in claims))
for c in claims:
    if c["type"] == "cross-paper":
        print(c["id"], c["gold_verdict"], c["true_count"], "|", c["text"])
