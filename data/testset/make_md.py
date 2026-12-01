import json, pathlib
OUT = pathlib.Path(__file__).parent / "out"
claims = json.loads((OUT / "test_claims.json").read_text())
table = json.loads((OUT / "answer_table.json").read_text())
papers, groups, props = table["papers"], table["groups"], table["properties"]
order = list(papers)
mark = {"yes": "✓", "no": "✗", "unknown": "?"}

L = []
L.append("# Pilot Test Set: Type-Routed Claim Verification\n")
L.append("60 hand-built claims about the six base papers, with an answer key. "
         "Every fact was checked against the full paper texts. The cross-paper verdicts are computed in code from the answer table, so the two always agree.\n")
L.append("**Files:** `test_claims.json` / `test_claims.csv` (claims + answer key), `answer_table.json` / `answer_table.csv` (paper × property), `build.py` (regenerates everything).\n")

L.append("## Contents\n")
L.append("| Claim type | Count | Containing errors | Notes |\n|---|---|---|---|")
L.append("| Cross-paper | 20 | 9 | Miscounts, false universals, quantifier inflation; 1 deliberately unresolved |")
L.append("| Direct | 20 | 7 | Changed numbers/details, reversed trend, 3 swapped citations |")
L.append("| Interpretation | 10 | 2 | 2 are contradicted by a paper |")
L.append("| Signposting | 10 | 0 | Flagging any of these is a false alarm |")
L.append("| **Total** | **60** | **18** | |\n")

L.append("## 1. Papers\n")
L.append("| ID | Paper |\n|---|---|")
for k, v in papers.items():
    L.append(f"| `{k}` | {v} |")
L.append("\n**Groups used in claims:** " + "; ".join(f"*{g}* = {', '.join(m)}" for g, m in groups.items() if g != "all six papers") + "\n")

L.append("## 2. Answer Table (paper × property)\n")
L.append("✓ = yes · ✗ = no · ? = unclear from the paper\n")
L.append("| Property | " + " | ".join(order) + " | Count |")
L.append("|---|" + "---|" * len(order) + "---|")
for p, spec in props.items():
    a = [spec["answers"][x][0] for x in order]
    lo, hi = a.count("yes"), a.count("yes") + a.count("unknown")
    cnt = f"{lo}" if lo == hi else f"{lo}–{hi}"
    L.append(f"| `{p}` | " + " | ".join(mark[v] for v in a) + f" | {cnt} |")

L.append("\n### Property definitions and evidence\n")
for p, spec in props.items():
    L.append(f"**`{p}`**: {spec['definition']}  ")
    L.append(f"*Per-paper question:* {spec['question']}\n")
    for x in order:
        v, why = spec["answers"][x]
        L.append(f"- `{x}` {mark[v]}: {why}")
    L.append("")

def section(title, ctype, cols):
    L.append(f"## {title}\n")
    L.append("| " + " | ".join(h for h, _ in cols) + " |")
    L.append("|" + "---|" * len(cols))
    for c in claims:
        if c["type"] == ctype:
            L.append("| " + " | ".join(str(f(c)) for _, f in cols) + " |")
    L.append("")

section("3. Cross-Paper Claims", "cross-paper", [
    ("ID", lambda c: c["id"]), ("Claim", lambda c: c["text"]),
    ("True count", lambda c: c["true_count"]), ("Error type", lambda c: c["error_type"]),
    ("Gold verdict", lambda c: f"**{c['gold_verdict']}**"),
])
section("4. Direct Claims", "direct", [
    ("ID", lambda c: c["id"]), ("Claim", lambda c: c["text"]), ("Cited", lambda c: c["cited"][0]),
    ("Error type", lambda c: c["error_type"]), ("Gold verdict", lambda c: f"**{c['gold_verdict']}**"),
    ("Note", lambda c: c["note"] + (f" Correct paper: `{c['correct_paper']}`." if c.get("correct_paper") else "")),
])
section("5. Interpretation Claims", "interpretation", [
    ("ID", lambda c: c["id"]), ("Claim", lambda c: c["text"]),
    ("Gold verdict", lambda c: f"**{c['gold_verdict']}**"), ("Note", lambda c: c["note"]),
])
section("6. Signposting", "signposting", [
    ("ID", lambda c: c["id"]), ("Sentence", lambda c: c["text"]), ("Gold verdict", lambda c: f"**{c['gold_verdict']}**"),
])

L.append("""## 7. How to Score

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
""")
(OUT / "test_set.md").write_text("\n".join(L))
print("ok")
