"""GSAR style: one judge call labels the claim and its evidence type, Python computes the score.

GSAR scores a whole report of many claims. Scored one claim at a time, the claim's weight cancels:
S is 1 for grounded or complementary and 0 otherwise, whatever the evidence type.
"""

from typing import Literal

from pydantic import BaseModel, Field

from src.baselines import scope
from src.llm import chat
from src.papers import evidence_ids, format_passages, retrieve

WEIGHTS = {"tool_match": 1.0, "direct_quote": 0.95, "inference": 0.6}
CONTRADICTION_PENALTY = 0.5
THRESHOLD = 0.80


class Grounding(BaseModel):
    reason: str = Field(description="one short sentence")
    label: Literal["grounded", "ungrounded", "contradicted", "complementary"]
    evidence_type: Literal["tool_match", "direct_quote", "inference"]
    chunk_ids: list[str] = Field(description="IDs of the passages the label rests on")


SYSTEM = """You are a grounding judge. You label one claim against passages from research papers. Use only the passages, never outside knowledge.

Label:
- grounded: the passages support the claim, including its names, numbers and direction.
- ungrounded: the passages do not support the claim and do not contradict it.
- contradicted: the passages conflict with the claim.
- complementary: the claim is a valid alternative perspective that is not stated in the passages and conflicts with none of them.

Evidence type, what the label rests on:
- tool_match: a result or value in the passages matches the claim directly.
- direct_quote: the passages say it in words.
- inference: it has to be inferred from the passages, or nothing in them bears on it."""


def check(claim):
    chunks = retrieve(claim.text, paper_ids=scope(claim))
    answer = chat([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Passages:\n\n{format_passages(chunks)}\n\n"
                                    f"Claim: {claim.text}"},
    ], schema=Grounding)
    s = score([(answer["label"], answer["evidence_type"])])
    return {
        "verdict": "SUPPORTED" if s >= THRESHOLD else "REFUTED",
        "evidence": evidence_ids(answer["chunk_ids"], chunks),
        "trace": {"label": answer["label"], "evidence_type": answer["evidence_type"],
                  "score": s, "reason": answer["reason"]},
    }


def score(claims):
    """S = (W(G) + W(K)) / (W(G) + W(U) + 0.5 W(X) + W(K)) over (label, evidence type) pairs."""
    w = dict.fromkeys(("grounded", "ungrounded", "contradicted", "complementary"), 0.0)
    for label, evidence_type in claims:
        w[label] += WEIGHTS[evidence_type]
    backed = w["grounded"] + w["complementary"]
    return backed / (backed + w["ungrounded"] + CONTRADICTION_PENALTY * w["contradicted"])
