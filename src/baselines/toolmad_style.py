"""Tool-MAD style: two debaters with different search tools, and a judge if they never agree.

Debater A uses the project's retrieval, debater B plain keyword overlap. As in the paper, both
act at the same time in each round, and each sees the other's answer from the round before.
The paper's stability score (faithfulness and answer relevance) is left out.
"""

import re
from typing import Literal

from pydantic import BaseModel, Field

from src.baselines import RULES, scope
from src.llm import chat
from src.papers import evidence_ids, format_passages, index, retrieve

ROUNDS = 3
PASSAGES = 3

STOPWORDS = frozenset("""a about all also an and any are as at be been between both but by can could
did do does each every for from had has have how in into is it its may more most no not of on one or
other our over same should some such than that the their them then there these they this those
through to two under use used uses using was we were what when where which while who will with
would""".split())


class Query(BaseModel):
    query: str


class Answer(BaseModel):
    reason: str = Field(description="one or two short sentences")
    verdict: Literal["supported", "refuted"]
    chunk_ids: list[str] = Field(description="IDs of the passages the verdict rests on")


QUERY_SYSTEM = """You are a participant in a fact-checking debate about one claim. Write the search query that will find the passages needed to check the claim. Your search tool is {tool}."""

ANSWER_SYSTEM = """You are a participant in a fact-checking debate. The goal is to reach the correct verdict on one claim, using the passages your search found. """ + RULES

JUDGE_SYSTEM = """You are the judge of a fact-checking debate that ended without agreement. Decide whether the claim is correct, using both debaters' final arguments and their passages. """ + RULES


def keyword_search(query, k, paper_ids=None):
    """Top-k chunks by the number of content words they share with the query."""
    words = _content_words(query)
    scored = [(len(words & _content_words(c.text)), c) for c in index()[0]
              if paper_ids is None or c.paper_id in paper_ids]
    scored = [pair for pair in scored if pair[0]]
    scored.sort(key=lambda pair: -pair[0])       # stable: ties stay in document order
    return [c for _, c in scored[:k]]


def _content_words(text):
    return set(re.findall(r"[a-z0-9]+(?:[.\-][a-z0-9]+)*", text.lower())) - STOPWORDS


TOOLS = {
    "A": ("a semantic search engine over research papers: write a short natural-language query",
          retrieve),
    "B": ("a keyword search engine over research papers: write the few words the passages are "
          "most likely to contain", keyword_search),
}


def check(claim):
    last = {"A": None, "B": None}         # each debater's latest turn
    rounds = []
    for _ in range(ROUNDS):
        last = {name: _turn(claim, name, last[name], last["B" if name == "A" else "A"])
                for name in TOOLS}
        rounds.append({name: {k: v for k, v in turn.items() if k != "chunks"}
                       for name, turn in last.items()})
        if last["A"]["verdict"] == last["B"]["verdict"]:
            return _result(last["A"]["verdict"], last, last["A"]["chunk_ids"]
                           + last["B"]["chunk_ids"], {"rounds": rounds, "judge": None})

    ruling = chat([
        {"role": "system", "content": JUDGE_SYSTEM},
        {"role": "user", "content": f"{_arguments(last)}\n\nPassages:\n\n"
                                    f"{_passages(_found(last))}\n\nClaim: {claim.text}"},
    ], schema=Answer)
    return _result(ruling["verdict"], last, ruling["chunk_ids"],
                   {"rounds": rounds, "judge": ruling})


def _turn(claim, name, own, opponent):
    """One debater's turn: rewrite the query, search, answer."""
    tool, search = TOOLS[name]
    context = f"Claim: {claim.text}"
    if opponent:
        context += (f"\n\nYour last query: {own['query']}\n\n{_argument(opponent)}\n\n"
                    "Rewrite your query to find passages that test the other debater's argument.")
    query = chat([
        {"role": "system", "content": QUERY_SYSTEM.format(tool=tool)},
        {"role": "user", "content": context},
    ], schema=Query)["query"]

    chunks = search(query, k=PASSAGES, paper_ids=scope(claim))
    prompt = f"Passages:\n\n{_passages(chunks)}\n\nClaim: {claim.text}"
    if opponent:
        prompt = f"{_argument(opponent)}\n\n{prompt}"
    answer = chat([
        {"role": "system", "content": ANSWER_SYSTEM},
        {"role": "user", "content": prompt},
    ], schema=Answer)
    return {"query": query, **answer, "shown": [c.chunk_id for c in chunks], "chunks": chunks}


def _argument(turn):
    return f"The other debater's last answer: {turn['verdict']}. {turn['reason']}"


def _arguments(last):
    return "\n\n".join(f"Debater {name}'s final answer: {turn['verdict']}. {turn['reason']}"
                       for name, turn in last.items())


def _passages(chunks):
    return format_passages(chunks) or "(the search found nothing)"


def _found(last):
    """The final round's passages from both debaters, without repeats."""
    return list({c.chunk_id: c for turn in last.values() for c in turn["chunks"]}.values())


def _result(verdict, last, named, trace):
    return {"verdict": verdict.upper(), "evidence": evidence_ids(named, _found(last)),
            "trace": trace}
