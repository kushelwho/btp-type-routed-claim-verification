"""Answer-key check: given the true per-paper answers, counting.py reproduces every gold verdict.

This is the only place outside score.py that reads gold fields. It never touches the system.
"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.counting import count_range, verdict  # noqa: E402

CLAIMS = json.loads((ROOT / "data/testset/test_claims.json").read_text(encoding="utf-8"))
CROSS_PAPER = [c for c in CLAIMS if c["type"] == "cross-paper"]


def test_there_are_twenty_cross_paper_claims():
    assert len(CROSS_PAPER) == 20


@pytest.mark.parametrize("claim", CROSS_PAPER, ids=lambda c: c["id"])
def test_counting_reproduces_gold_verdict(claim):
    answers = claim["gold_per_paper"]
    assert set(answers) == set(claim["paper_set"])
    assert verdict(answers.values(), claim["quantifier"], claim["claimed_count"]) == claim["gold_verdict"]


@pytest.mark.parametrize("claim", CROSS_PAPER, ids=lambda c: c["id"])
def test_count_range_matches_true_count(claim):
    lo, hi = count_range(claim["gold_per_paper"].values())
    counted = str(lo) if lo == hi else f"{lo}-{hi}"
    assert f"{counted} of {len(claim['paper_set'])}" == claim["true_count"]
