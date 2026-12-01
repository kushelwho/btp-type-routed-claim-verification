"""What the system may know about the test set: claims (id, text, cited), papers, groups,
and the property catalogue (question + definition). Gold fields are dropped on loading."""

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTSET = ROOT / "data" / "testset"

SHORT_NAMES = {
    "du": "Du et al.",
    "yang": "Yang et al.",
    "toolmad": "Tool-MAD",
    "claimver": "ClaimVerAgents",
    "march": "MARCH",
    "gsar": "GSAR",
}


@dataclass(frozen=True)
class Claim:
    id: str
    text: str
    cited: tuple


@dataclass(frozen=True)
class Property:
    question: str        # contains "{paper}"
    definition: str


@lru_cache(maxsize=1)
def load_claims():
    raw = json.loads((TESTSET / "test_claims.json").read_text(encoding="utf-8"))
    return [Claim(c["id"], c["text"], tuple(c["cited"])) for c in raw]


@lru_cache(maxsize=1)
def _table():
    raw = json.loads((TESTSET / "answer_table.json").read_text(encoding="utf-8"))
    return {
        "papers": raw["papers"],
        "groups": raw["groups"],
        "properties": {k: Property(p["question"], p["definition"])
                       for k, p in raw["properties"].items()},
    }


def papers():
    """{paper_id: full title}"""
    return _table()["papers"]


def groups():
    """{group name: [paper_id, ...]}"""
    return _table()["groups"]


def properties():
    """{property_id: Property}"""
    return _table()["properties"]


def short_name(paper_id):
    return SHORT_NAMES[paper_id]


def group_noun(group):
    """"all six papers" -> "papers"; "debate-based papers" -> "debate-based papers"."""
    return re.sub(r"^all \w+ ", "", group)
