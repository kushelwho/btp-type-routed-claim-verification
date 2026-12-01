"""Baseline: every claim against its top passages. No routing, counting or misattribution."""

from src.checks.direct import judge
from src.papers import retrieve

VERDICTS = {
    "supported": "SUPPORTED",
    "refuted": "REFUTED",
    "not_enough_info": "REFUTED",      # unsupported means flagged
}


def check(claim):
    answer = judge(claim.text, retrieve(claim.text, paper_ids=list(claim.cited) or None))
    return {
        "verdict": VERDICTS[answer["verdict"]],
        "evidence": answer["chunk_ids"],
        "trace": {"judgement": answer["verdict"], "reason": answer["reason"]},
    }
