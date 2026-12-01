"""Full system: route each claim, then run the check for its type."""

from src.checks import cross_paper, direct, interpretation
from src.router import route


def check(claim):
    routed = route(claim.text, claim.cited)
    trace = {"route": routed, "check_applied": routed["type"]}

    if routed["type"] == "signposting":
        result = {"verdict": "SKIPPED", "evidence": []}
    elif routed["type"] == "interpretation":
        result = interpretation.check(claim)
    elif routed["type"] == "direct":
        result = direct.check(claim)
    else:
        result = _cross_paper(claim, routed, trace)

    return {**result, "predicted_type": routed["type"],
            "trace": {**trace, **result.get("trace", {})}}


def _cross_paper(claim, routed, trace):
    try:
        return cross_paper.check(claim)
    except cross_paper.NotCountable as exc:
        trace["not_countable"] = exc.args[0]

    # A claim that was pushed up here but has nothing to count gets its next strongest check.
    if claim.cited or routed["llm_type"] == "direct":
        trace["check_applied"] = "direct"
        return direct.check(claim)
    if routed["llm_type"] in ("interpretation", "signposting"):
        trace["check_applied"] = "interpretation"
        return interpretation.check(claim)
    return {"verdict": "UNRESOLVED", "evidence": []}
