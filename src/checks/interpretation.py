"""Interpretation check: look only for a passage that contradicts the claim."""

from pydantic import BaseModel, Field

from src.llm import chat
from src.papers import evidence_ids, format_passages, retrieve


class Contradiction(BaseModel):
    reason: str = Field(description="one short sentence")
    contradicted: bool
    chunk_ids: list[str] = Field(description="IDs of the contradicting passages, empty if none")


SYSTEM = """You are given an interpretive statement from a research report and passages from the papers it discusses. Decide whether any passage directly contradicts the statement, using only the passages.

Contradicted means a passage reports a fact, result or conclusion that cannot hold if the statement is right. Missing support is not a contradiction, and neither is a different emphasis or a topic the passages do not cover."""


def check(claim):
    chunks = retrieve(claim.text)
    answer = chat([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Passages:\n\n{format_passages(chunks)}"
                                    f"\n\nStatement: {claim.text}"},
    ], schema=Contradiction)
    return {
        "verdict": "REFUTED" if answer["contradicted"] else "INFERENCE",
        "evidence": evidence_ids(answer["chunk_ids"], chunks),
        "trace": {"reason": answer["reason"]},
    }
