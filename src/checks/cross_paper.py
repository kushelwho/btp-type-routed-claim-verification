"""Cross-paper check: resolve the set, ask each paper blind, count in code."""

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field, create_model, model_validator

from src import counting
from src.llm import chat, max_workers
from src.papers import evidence_ids, format_passages, retrieve
from src.registry import group_noun, groups, papers, properties, short_name


class NotCountable(Exception):
    """The claim fits no registered group or property, so there is nothing to count."""


# --- reading the claim -----------------------------------------------------

class _ParsedClaim(BaseModel):
    reason: str = Field(description="one short sentence")
    quantifier: Literal[counting.QUANTIFIERS]
    claimed_count: int | None = Field(description="only for 'exactly', otherwise null")
    predicate: str = Field(description="what is said of the papers, copied word for word from the "
                                       "claim and starting at its verb")

    @model_validator(mode="after")
    def _count_only_for_exactly(self):
        if self.quantifier != "exactly":
            self.claimed_count = None
        elif self.claimed_count is None:
            raise ValueError("quantifier 'exactly' needs a claimed_count")
        return self


@lru_cache(maxsize=1)
def _claim_schema():
    return create_model(
        "ParsedClaim", __base__=_ParsedClaim,
        group=(Literal[(*groups(), "none")], ...),
        property=(Literal[(*properties(), "none")], ...),
    )


PARSE_SYSTEM = """You turn a claim about a set of papers into a structured query. Do not judge whether the claim is true.

group: the set of papers the claim is about, from the list. Use "none" if no group fits.
property: the catalogue entry the claim is about. Use "none" if no entry fits.
quantifier:
- exactly: a specific number ("two of the four", "only one", "a single"). Put the number in claimed_count.
- all: every member of the set ("all", "every", "each", "both")
- none: no member ("none", "no", "neither")
- most: more than half ("most", "the majority")
- some: at least one ("some", "a few", "at least one")"""


def parse_claim(text):
    """Resolve the set of papers, the property, the quantifier and the claimed count."""
    group_list = "\n".join(f"- {name}: {', '.join(short_name(p) for p in members)}"
                           for name, members in groups().items())
    property_list = "\n".join(
        f"- {pid}: {p.question.format(paper='the paper')} ({p.definition})"
        for pid, p in properties().items())
    return chat([
        {"role": "system", "content": PARSE_SYSTEM},
        {"role": "user", "content": f"Groups:\n{group_list}\n\nProperty catalogue:\n{property_list}"
                                    f"\n\nClaim: {text}"},
    ], schema=_claim_schema())


# --- blind per-paper check -------------------------------------------------

class PaperAnswer(BaseModel):
    reason: str = Field(description="one short sentence")
    answer: Literal[counting.ANSWERS]
    chunk_ids: list[str] = Field(description="IDs of the passages the answer rests on")


PAPER_SYSTEM = """You answer one yes/no question about one research paper, using only the passages given from it.

The definition decides what counts; if it says when to answer unknown, follow it. Answer yes if the passages show that the paper meets the definition.

Rules:
1. Judge only the paper's OWN method and experiments. Related work, baselines it compares against, and future work do not count; answer no for those.
2. Apply the definition literally. Something that merely resembles the property (e.g. repeated rounds of one pipeline vs. multiple agents exchanging answers) does not count.
3. If the passages describe the paper's method or experiments and do not show the property, answer no. Answer unknown ONLY if the paper itself is ambiguous or contradictory about it. Missing information in the passages alone is not a reason for unknown.
4. For a yes, cite the chunk ID that shows it."""

PAPER_TOP_K = 8        # this check only; every other check uses papers.TOP_K


def ask_paper(property_id, paper_id):
    """One blind check. It takes only two registry keys, so no claim text, quantifier or
    claimed count can reach the model."""
    prop = properties()[property_id]
    question = prop.question.format(paper=short_name(paper_id))
    chunks = retrieve(f"{question} {prop.definition}", k=PAPER_TOP_K, paper_ids=[paper_id])
    answer = chat([
        {"role": "system", "content": PAPER_SYSTEM},
        {"role": "user", "content": f"Passages from {short_name(paper_id)} ({papers()[paper_id]}):"
                                    f"\n\n{format_passages(chunks)}"
                                    f"\n\nDefinition: {prop.definition}\nQuestion: {question}"},
    ], schema=PaperAnswer)
    return answer["answer"], evidence_ids(answer["chunk_ids"], chunks)


# --- the check -------------------------------------------------------------

def check(claim):
    parsed = parse_claim(claim.text)
    group, prop = parsed["group"], parsed["property"]
    trace = {k: parsed[k] for k in ("group", "property", "quantifier", "claimed_count")}
    if group == "none" or prop == "none":
        raise NotCountable(trace)

    paper_set = groups()[group]
    with ThreadPoolExecutor(max_workers=max_workers()) as pool:
        replies = list(pool.map(lambda p: ask_paper(prop, p), paper_set))
    per_paper = {p: answer for p, (answer, _) in zip(paper_set, replies)}

    # from here on there is no LLM
    verdict = counting.verdict(per_paper.values(), parsed["quantifier"], parsed["claimed_count"])
    return {
        "verdict": verdict,
        "per_paper": per_paper,
        "count_range": list(counting.count_range(per_paper.values())),
        "fix": None if verdict == "SUPPORTED" else _fix(claim, parsed, per_paper),
        "evidence": [c for _, ids in replies for c in ids],
        "trace": trace,
    }


def _fix(claim, parsed, per_paper):
    predicate = parsed["predicate"].strip().rstrip(".")
    if not predicate or predicate.lower() not in claim.text.lower():
        # not the claim's own words, so do not put it in a corrected sentence
        return None
    return counting.make_fix(per_paper, predicate, group_noun(parsed["group"]),
                             {p: short_name(p) for p in per_paper})
