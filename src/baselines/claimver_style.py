"""ClaimVerAgents style: query agent, evidence agent, decision agent, repeated until confident.

As in the paper, the evidence agent judges one passage per call, and each round starts from fresh
evidence. If no round is confident, the last round's decision stands.
"""

from typing import Literal

from pydantic import BaseModel, Field

from src.baselines import scope
from src.llm import chat
from src.papers import evidence_ids, format_passages, retrieve

ROUNDS = 3
MIN_CONFIDENCE = 50

VERDICTS = {"real": "SUPPORTED", "fake": "REFUTED", "not_enough_info": "REFUTED"}
BACKING = {"real": "supports", "fake": "contradicts"}      # labels the evidence is taken from


class Query(BaseModel):
    query: str


class Evidence(BaseModel):
    rationale: str = Field(description="one short sentence")
    label: Literal["supports", "contradicts", "unrelated"]
    confidence: int = Field(ge=0, le=100)


class Decision(BaseModel):
    reason: str = Field(description="one short sentence")
    decision: Literal["real", "fake", "not_enough_info"]
    confidence: int = Field(ge=0, le=100)


QUERY_SYSTEM = """Write a search query that finds passages in research papers which can be used to verify the claim."""

EVIDENCE_SYSTEM = """You compare one passage from a research paper with a claim. Use only the passage, never outside knowledge.

- supports: the passage supports the claim.
- contradicts: the passage negates the claim.
- unrelated: the passage can neither support nor negate the claim. If it does not contradict the claim but lacks supporting information, use unrelated, not contradicts.

Give a confidence from 0 to 100."""

DECISION_SYSTEM = """You determine the veracity of a claim based on multiple pieces of evidence. Use only this evidence, never outside knowledge.

- real: you conclude that the claim is true.
- fake: you conclude that the claim is false.
- not_enough_info: the evidence is mixed or insufficient to decide.

Give a confidence from 0 to 100."""


def check(claim):
    rounds = []
    for _ in range(ROUNDS):
        query = _ask(QUERY_SYSTEM, _query_request(claim.text, rounds), Query)["query"]
        chunks = retrieve(query, paper_ids=scope(claim))
        labels = [_ask(EVIDENCE_SYSTEM, f"Passage:\n\n{format_passages([c])}\n\n"
                                        f"Claim: {claim.text}", Evidence) for c in chunks]
        decision = _ask(DECISION_SYSTEM, f"Claim: {claim.text}\n\nEvidence and analysis:\n\n"
                                         f"{_analyses(chunks, labels)}", Decision)
        rounds.append({"query": query, "decision": decision,
                       "labels": {c.chunk_id: e for c, e in zip(chunks, labels)}})
        if decision["decision"] != "not_enough_info" and decision["confidence"] >= MIN_CONFIDENCE:
            break

    wanted = BACKING.get(decision["decision"])
    named = [c.chunk_id for c, e in zip(chunks, labels) if e["label"] == wanted]
    return {
        "verdict": VERDICTS[decision["decision"]],
        "evidence": evidence_ids(named, chunks),
        "trace": {"rounds": rounds},
    }


def _ask(system, user, schema):
    return chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                schema=schema)


def _query_request(text, rounds):
    request = f"Claim: {text}"
    if rounds:
        tried = "\n".join(f"- {r['query']}" for r in rounds)
        request += (f"\n\nThese queries did not find enough evidence:\n{tried}\n\n"
                    f"The last decision: {rounds[-1]['decision']['reason']}\n\n"
                    "Reinterpret the claim and write a refined query, different from these.")
    return request


def _analyses(chunks, labels):
    return "\n\n".join(f"{format_passages([c])}\nAnalysis: {e['label']} "
                       f"(confidence {e['confidence']}). {e['rationale']}"
                       for c, e in zip(chunks, labels))
