"""Score results/*.json against the answer key: every metric in docs/report_metrics.md.

This is the only program that reads the gold fields.

    python score.py        # prints the tables, writes results/scores.md and results/scores.json
"""

import json
from collections import Counter
from math import comb
from pathlib import Path

from src.counting import verdict as counted_verdict

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
TESTSET = ROOT / "data" / "testset"

STANDARD, FULL = "standard_checker", "full_system"
# table columns, in this order, for the checkers that have a results file
COLUMNS = {
    STANDARD: "Standard checker",
    "debate_style": "Debate-style (Du et al.)",
    "toolmad_style": "Tool-MAD-style",
    "claimver_style": "ClaimVerAgents-style",
    "gsar_style": "GSAR-style",
    FULL: "Full system",
}
TWO_VERDICTS = {"SUPPORTED", "REFUTED"}      # all that the checkers other than FULL can answer
CLAIM_TYPES = ["cross-paper", "direct", "interpretation", "signposting"]
FLAGS = {"REFUTED", "OVERSTATED", "MISATTRIBUTED"}
AMBIGUOUS = "C17"
WORKED_EXAMPLE = "C04"

# table label -> error_type values in the answer key
ERROR_TYPES = {
    "Miscount": ["miscount"],
    "False universal": ["false universal"],
    "Quantifier inflation": ["quantifier inflation"],
    "Changed number / detail": ["changed number", "changed detail"],
    "Reversed trend": ["reversed trend"],
    "Swapped citation": ["swapped citation"],
    "Contradicted interpretation": ["contradicted interpretation"],
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Ratio:
    def __init__(self, hits, total):
        self.hits, self.total = hits, total

    def __str__(self):
        if not self.total:
            return f"{self.hits}/{self.total} (n/a)"
        return f"{self.hits}/{self.total} ({round(100 * self.hits / self.total)}%)"

    def as_dict(self):
        return {"hits": self.hits, "total": self.total}


def share(items, test):
    items = list(items)
    return Ratio(sum(1 for x in items if test(x)), len(items))


# --- loading ---------------------------------------------------------------

def load_gold():
    gold = {c["id"]: c for c in read_json(TESTSET / "test_claims.json")}
    # the denominators promised in report_metrics.md
    errors = Counter(c["type"] for c in gold.values() if c["is_error"])
    clean = [c for c in gold.values() if not c["is_error"] and c["id"] != AMBIGUOUS]
    expected = {"cross-paper": 9, "direct": 7, "interpretation": 2}
    if len(gold) != 60 or dict(errors) != expected or len(clean) != 41:
        raise SystemExit(f"the test set does not match report_metrics.md: {len(gold)} claims, "
                         f"errors {dict(errors)}, {len(clean)} clean")
    return gold


def load_checker(name, gold):
    path = RESULTS / f"{name}.json"
    if not path.exists():
        return None
    results = {r["id"]: r for r in read_json(path)}
    if set(results) != set(gold):
        raise SystemExit(f"{path.name} does not cover exactly the {len(gold)} claims")
    trace = read_json(RESULTS / f"{name}_trace.json")
    return {"results": results, "trace": {t["id"]: t for t in trace["claims"]}, "run": trace}


# --- metrics ---------------------------------------------------------------

def main_metrics(gold, results):
    claims = gold.values()

    def flagged(c):
        return results[c["id"]]["verdict"] in FLAGS

    def errors(kind=None):
        return [c for c in claims if c["is_error"] and kind in (None, c["type"])]

    return {
        "Cross-paper error recall (/9)": share(errors("cross-paper"), flagged),
        "Direct error recall (/7)": share(errors("direct"), flagged),
        "Interpretation error recall (/2)": share(errors("interpretation"), flagged),
        "Overall error recall (/18)": share(errors(), flagged),
        "False-alarm rate (/41) ↓": share(
            (c for c in claims if not c["is_error"] and c["id"] != AMBIGUOUS), flagged),
        "Signposting false alarms (/10) ↓": share(
            (c for c in claims if c["type"] == "signposting"), flagged),
        "Flag precision": share(filter(flagged, claims), lambda c: c["is_error"]),
        "Misattribution diagnosis (/3)": share(
            (c for c in claims if c["error_type"] == "swapped citation"),
            lambda c: results[c["id"]]["correct_paper"] == c["correct_paper"]),
        "Exact verdict accuracy (/60)": share(
            claims, lambda c: exact(c, results)),
        f"Honest uncertainty: {AMBIGUOUS} `UNRESOLVED`?": honest_uncertainty(results[AMBIGUOUS]),
    }


def honest_uncertainty(result):
    if result["verdict"] != "UNRESOLVED":
        return f"no ({result['verdict']})"
    if not result["per_paper"]:
        return "no (`UNRESOLVED`, but only because the claim could not be parsed)"
    return "yes"


def exact(claim, results):
    return results[claim["id"]]["verdict"] == claim["gold_verdict"]


def exact_by_claim_type(gold, results):
    return {kind: share((c for c in gold.values() if c["type"] == kind),
                        lambda c: exact(c, results)) for kind in CLAIM_TYPES}


def reachable_note(gold):
    """How many gold verdicts a SUPPORTED/REFUTED checker could match at best."""
    by_type = {kind: share((c for c in gold.values() if c["type"] == kind),
                           lambda c: c["gold_verdict"] in TWO_VERDICTS) for kind in CLAIM_TYPES}
    total = share(gold.values(), lambda c: c["gold_verdict"] in TWO_VERDICTS)
    return (f"Every checker except the full system answers only SUPPORTED or REFUTED, so the most "
            f"it can match is {total.hits}/{total.total}: "
            + ", ".join(f"{kind} {r.hits}/{r.total}" for kind, r in by_type.items()) + ".")


def mcnemar(full, other):
    """(only full right, only other right, two-sided exact p) for paired True/False outcomes."""
    full_only = sum(1 for f, o in zip(full, other) if f and not o)
    other_only = sum(1 for f, o in zip(full, other) if o and not f)
    n = full_only + other_only
    tail = sum(comb(n, k) for k in range(min(full_only, other_only) + 1)) / 2 ** n
    return full_only, other_only, min(1.0, 2 * tail)


def mcnemar_rows(gold, checkers):
    """Full system vs each other checker: on the exact verdict, and on flagging errors only."""
    def verdict_right(results):
        return [exact(c, results) for c in gold.values()]

    def flag_right(results):
        return [(results[c["id"]]["verdict"] in FLAGS) == c["is_error"]
                for c in gold.values() if c["id"] != AMBIGUOUS]

    rows = []
    for name, checker in checkers.items():
        if name != FULL:
            for label, right in (("exact verdict (/60)", verdict_right),
                                 ("flag / no flag (/59)", flag_right)):
                a, b, p = mcnemar(right(checkers[FULL]["results"]), right(checker["results"]))
                rows.append([COLUMNS[name], label, a, b, f"{p:.2g}" if p < 0.001 else f"{p:.3f}"])
    return rows


def recall_by_error_type(gold, results):
    return {label: share((c for c in gold.values() if c["error_type"] in kinds and c["is_error"]),
                         lambda c: results[c["id"]]["verdict"] in FLAGS)
            for label, kinds in ERROR_TYPES.items()}


def gold_cells(gold):
    return {(c["property"], paper): answer for c in gold.values() if c["type"] == "cross-paper"
            for paper, answer in c["gold_per_paper"].items()}


def read_cells(checker):
    """{(property, paper): set of answers given}. One blind answer per cell is expected."""
    cells = {}
    for claim_id, result in checker["results"].items():
        for paper, answer in (result["per_paper"] or {}).items():
            key = (checker["trace"][claim_id]["property"], paper)
            cells.setdefault(key, set()).add(answer)
    return cells


def diagnostics(gold, checker):
    results = checker["results"]
    cross = [c for c in gold.values() if c["type"] == "cross-paper"]
    cells, answered = gold_cells(gold), read_cells(checker)
    read = [k for k in cells if k in answered]
    correct = [k for k in read if answered[k] == {cells[k]}]
    return {
        "Router accuracy (/60)": share(
            gold.values(), lambda c: results[c["id"]]["predicted_type"] == c["type"]),
        "Factual claims lost to signposting (/40) ↓": share(
            (c for c in gold.values() if c["type"] in ("direct", "cross-paper")),
            lambda c: results[c["id"]]["predicted_type"] == "signposting"),
        "Set resolution accuracy (/20)": share(
            cross, lambda c: set(results[c["id"]]["per_paper"] or {}) == set(c["paper_set"])),
        "Per-paper answer accuracy (/57)": Ratio(len(correct), len(cells)),
        "Per-paper answer accuracy, of the cells it asked about": Ratio(len(correct), len(read)),
        "Property identified (/20)": share(
            cross, lambda c: checker["trace"][c["id"]].get("property") == c["property"]),
        "Counting step given true per-paper answers (/20)": share(
            cross, lambda c: counted_verdict(c["gold_per_paper"].values(), c["quantifier"],
                                             c["claimed_count"]) == c["gold_verdict"]),
    }


def cost(checker):
    """Calls, tokens and time of the scored run. Each distinct call counts once; a cached
    call counts with what it originally cost."""
    calls = {}
    path = RESULTS / "llm_calls.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            call = json.loads(line)
            if call["run_id"] == checker["run"]["run_id"]:
                calls[call["key"]] = call
    total = sum(c["api_calls"] for c in calls.values())
    tokens = sum(c["prompt_tokens"] + c["completion_tokens"] for c in calls.values())
    seconds = sum(c["seconds"] for c in calls.values())
    return {
        "LLM calls (total)": str(total),
        "Tokens (total)": f"{tokens:,}",
        "Time (total)": f"{seconds:.0f} s of LLM time",
        "LLM calls per claim": f"{total / len(checker['results']):.2f}",
    }


# --- error analysis (roadmap Step 10) --------------------------------------

def cause(claim, result, trace):
    if trace.get("error"):
        return f"LLM error: {trace['error']}"
    if result["predicted_type"] != claim["type"]:
        return f"wrong route: {result['predicted_type']} instead of {claim['type']}"
    if claim["type"] != "cross-paper":
        return "reading or retrieval: compare the evidence with the paper"
    if set(result["per_paper"] or {}) != set(claim["paper_set"]):
        return f"wrong set: {trace.get('group') or trace.get('not_countable')}"
    if trace["property"] != claim["property"]:
        return f"wrong property: {trace['property']} instead of {claim['property']}"
    if (trace["quantifier"], trace["claimed_count"]) != (claim["quantifier"], claim["claimed_count"]):
        return f"wrong quantifier: {trace['quantifier']} {trace['claimed_count'] or ''}".strip()
    wrong = [f"{p} {result['per_paper'][p]} (gold {a})"
             for p, a in claim["gold_per_paper"].items() if result["per_paper"][p] != a]
    return "wrong per-paper answer, or a retrieval miss: " + ", ".join(wrong)


def error_analysis(gold, checker):
    rows = []
    for claim_id, claim in gold.items():
        result = checker["results"][claim_id]
        if result["verdict"] != claim["gold_verdict"]:
            rows.append([claim_id, claim["gold_verdict"], result["verdict"] or "(error)",
                         cause(claim, result, checker["trace"][claim_id])])
    return rows


def worked_example(gold, checkers):
    full, standard = checkers.get(FULL), checkers.get(STANDARD)
    claim = gold[WORKED_EXAMPLE]
    result, trace = full["results"][WORKED_EXAMPLE], full["trace"][WORKED_EXAMPLE]
    lines = [f'> **Claim {WORKED_EXAMPLE}:** "{claim["text"]}"']
    if result["per_paper"]:
        lo, hi = result["count_range"]
        answers = ", ".join(f"{p} {a}" for p, a in result["per_paper"].items())
        lines += [
            f"> **Route:** {result['predicted_type']} → set: {trace['group']} → property: "
            f"{trace['property']} → quantifier: {trace['quantifier']} {trace['claimed_count'] or ''}".rstrip(),
            f"> **Blind per-paper answers:** {answers}",
            f"> **Count (Python):** {lo if lo == hi else f'{lo}-{hi}'} of {len(result['per_paper'])} "
            f"→ **Verdict:** {result['verdict']}",
            f'> **Suggested fix:** "{result["fix"]}"' if result["fix"] else "> **Suggested fix:** none",
        ]
    else:
        lines.append(f"> **Route:** {result['predicted_type']} → **Verdict:** {result['verdict']}")
    if standard:
        lines.append(f"> **Standard checker verdict:** {standard['results'][WORKED_EXAMPLE]['verdict']}")
    return "\n".join(lines)


# --- output ----------------------------------------------------------------

def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
    return "\n".join(lines)


def comparison(first, per_checker, labels):
    """One row per label, one column per checker that has results."""
    return table([*first, *(COLUMNS[name] for name in per_checker)],
                 [[*label, *(c[label[0]] for c in per_checker.values())] for label in labels])


def main():
    gold = load_gold()
    checkers = {n: c for n in COLUMNS if (c := load_checker(n, gold))}
    if not checkers:
        raise SystemExit("no results yet: run `python run.py all` first")

    main_, by_type, exact_types, costs = {}, {}, {}, {}
    for name, checker in checkers.items():
        costs[name] = cost(checker)
        main_[name] = {**main_metrics(gold, checker["results"]),
                       "LLM calls per claim": costs[name]["LLM calls per claim"]}
        by_type[name] = recall_by_error_type(gold, checker["results"])
        exact_types[name] = exact_by_claim_type(gold, checker["results"])
    any_name = next(iter(checkers))
    type_sizes = {label: r.total for label, r in by_type[any_name].items()}

    out = ["# Scores", ""]
    models = {c["run"]["model"] for c in checkers.values()}
    out.append(f"Model: {', '.join(sorted(models))}")
    if len(models) > 1:
        out.append("\n**WARNING: the checkers used different models, so they are not comparable.**")
    for name, checker in checkers.items():
        if checker["run"]["errors"]:
            out.append(f"\n**WARNING: {name} has no verdict for {', '.join(checker['run']['errors'])} "
                       f"(LLM errors). They count as wrong, and as not flagged.**")
    out += ["", "## Table 1: Main results", "",
            comparison(["Metric"], main_, [[m] for m in main_[any_name]]),
            "", "↓ = lower is better.",
            "", "## Table 2: Recall by error type", "",
            comparison(["Error type", "Claims"], by_type, [[t, n] for t, n in type_sizes.items()])]
    diag = analysis = None
    if FULL in checkers:
        diag = diagnostics(gold, checkers[FULL])
        out += ["", "## Table 3: Full-system diagnostics", "",
                table(["Diagnostic", "Result"], diag.items())]
    out += ["", "## Table 4: Cost", "",
            comparison([""], costs, [[m] for m in costs[any_name]]),
            "", "## Table 5: Exact verdict accuracy by claim type", "",
            comparison(["Claim type"], exact_types, [[t] for t in CLAIM_TYPES]),
            "", reachable_note(gold)]
    tests = mcnemar_rows(gold, checkers) if FULL in checkers else []
    if tests:
        out += ["", "## Table 6: Full system vs each other checker (exact McNemar test)", "",
                table(["Compared with", "Right or wrong on", "Only full system right",
                       "Only the other right", "p (two-sided)"], tests),
                "", f"Flag / no flag: right means flagged if and only if the claim has an error; "
                    f"{AMBIGUOUS} is left out. p-values are not corrected for multiple comparisons."]
    if FULL in checkers:
        analysis = error_analysis(gold, checkers[FULL])
        out += ["", "## Worked example", "", worked_example(gold, checkers),
                "", f"## Error analysis: full system, {len(analysis)} of {len(gold)} verdicts wrong", "",
                table(["Claim", "Gold", "Got", "Cause"], analysis) if analysis else "None."]

    text = "\n".join(out) + "\n"
    print(text)
    (RESULTS / "scores.md").write_text(text, encoding="utf-8")
    (RESULTS / "scores.json").write_text(json.dumps(
        {"main": main_, "by_error_type": by_type, "exact_by_claim_type": exact_types,
         "mcnemar": tests, "diagnostics": diag, "cost": costs},
        indent=1, ensure_ascii=False, default=Ratio.as_dict) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
