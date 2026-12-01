"""Direct check: the claim against its cited paper, then the other papers (misattribution)."""

from typing import Literal

from pydantic import BaseModel, Field

from src.llm import chat
from src.papers import evidence_ids, format_passages, retrieve
from src.registry import papers


class Judgement(BaseModel):
    reason: str = Field(description="one short sentence")
    verdict: Literal["supported", "refuted", "not_enough_info"]
    chunk_ids: list[str] = Field(description="IDs of the passages the verdict rests on")


JUDGE_SYSTEM = """You check one claim against passages from research papers. Use only the passages, never outside knowledge.

- supported: the passages state the claim, including its names, numbers and direction.
- refuted: the passages contradict the claim.
- not_enough_info: the passages neither state nor contradict it.

A claim with one wrong detail is refuted, even if the rest is right."""


def judge(text, chunks):
    """LLM verdict on a claim, given the passages. Also used by the standard checker."""
    answer = chat([
        {"role": "system", "content": JUDGE_SYSTEM},
        {"role": "user", "content": f"Passages:\n\n{format_passages(chunks)}\n\nClaim: {text}"},
    ], schema=Judgement)
    answer["chunk_ids"] = evidence_ids(answer["chunk_ids"], chunks)
    return answer


def check(claim):
    cited = list(claim.cited) or None       # an uncited claim is checked against every paper
    first = judge(claim.text, retrieve(claim.text, paper_ids=cited))
    trace = {"cited_judgement": first["verdict"], "reason": first["reason"]}
    if first["verdict"] == "supported":
        return {"verdict": "SUPPORTED", "evidence": first["chunk_ids"], "trace": trace}

    if cited:
        # most similar paper first, stopping at the first that supports the claim
        best = {p: retrieve(claim.text, paper_ids=[p]) for p in papers() if p not in cited}
        order = _by_similarity(claim.text, best)
        for paper_id in order:
            other = judge(claim.text, best[paper_id])
            if other["verdict"] == "supported":
                trace["misattribution_reason"] = other["reason"]
                return {"verdict": "MISATTRIBUTED", "correct_paper": paper_id,
                        "evidence": other["chunk_ids"], "trace": trace}

    # refuted, or not backed by the cited paper
    return {"verdict": "REFUTED", "evidence": first["chunk_ids"], "trace": trace}


def _by_similarity(text, best):
    """Order papers by their best passage, scored on one scale across all of them."""
    ranked = []
    for chunk in retrieve(text, k=10**6, paper_ids=list(best)):
        if chunk.paper_id not in ranked:
            ranked.append(chunk.paper_id)
    return ranked
