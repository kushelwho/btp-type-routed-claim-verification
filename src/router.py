"""Sort each claim by the kind of check it needs, routing up to the stronger check when unsure."""

import re
from typing import Literal

from pydantic import BaseModel, Field

from src.llm import chat

# weakest to strongest check
STRENGTH = ["signposting", "interpretation", "direct", "cross-paper"]
CONFIDENCE_THRESHOLD = 0.7
KEYWORD_PENALTY = 0.25

ClaimType = Literal["direct", "cross-paper", "interpretation", "signposting"]

_NUMBER = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)"
QUANTIFIER_PATTERN = re.compile(
    rf"\b(?:all|every|none|(?<!at )most|majority|some)\b"
    rf"|\bonly\s+{_NUMBER}\b"
    rf"|\b{_NUMBER}\s+(?:out\s+)?of\b",
    re.I,
)


class Route(BaseModel):
    reason: str = Field(description="one short sentence")
    type: ClaimType
    confidence: float = Field(ge=0, le=1, description="probability that type is right")
    second_choice: ClaimType = Field(description="the most likely type if the first is wrong")


SYSTEM = """You sort sentences from a research report by the kind of fact check they need.

Types:
- direct: a factual statement about one paper, method or result, which a passage of that paper could confirm or refute.
- cross-paper: a factual statement about a set of papers, usually counting or comparing across them ("all", "none", "most", "two of the four"). No single passage could settle it.
- interpretation: the author's inference, opinion, explanation or judgement rather than a reported fact.
- signposting: tells the reader about the report itself (what comes next, how it is organised). It states nothing about any paper's content.

Judge the sentence by what it says. The citations are only context: a cited sentence can still be an interpretation, and a claim about a set of papers may carry many citations or none.
Give a lower confidence when two types fit."""

# Written for this prompt, about papers that are not in the test set.
EXAMPLES = [
    ("DocReader cuts each article into 200-word windows before indexing.", "lee",
     "direct", 0.97, "interpretation", "A checkable detail of one system."),
    ("On TriviaQA the retrieval variant reaches 71.4% accuracy.", "none",
     "direct", 0.94, "interpretation", "A reported result of one system."),
    ("Two of the four summarisation toolkits release their code.", "lee, khan, ortiz, wu",
     "cross-paper", 0.97, "direct", "A count over a set of works."),
    ("None of the surveyed parsers handles nested tables.", "none",
     "cross-paper", 0.95, "direct", "A universal statement over a set of works."),
    ("This pattern hints that label noise, rather than model size, limits the gains.", "khan",
     "interpretation", 0.95, "direct", "An inference drawn by the author."),
    ("Taken together, latency looks like the main obstacle to deployment.", "none",
     "interpretation", 0.94, "cross-paper", "A judgement, not a reported fact."),
    ("The next section introduces the datasets.", "none",
     "signposting", 0.98, "interpretation", "Only describes the report's structure."),
    ("Before comparing the toolkits, we summarise how each one is built.", "none",
     "signposting", 0.96, "interpretation", "Only says what the report will do."),
]


def _question(text, cited):
    return f"Sentence: {text}\nCitations: {cited}"


def _messages(text, cited):
    shown = []
    for sentence, cites, kind, confidence, second, reason in EXAMPLES:
        answer = Route(reason=reason, type=kind, confidence=confidence, second_choice=second)
        shown += [{"role": "user", "content": _question(sentence, cites)},
                  {"role": "assistant", "content": answer.model_dump_json()}]
    return ([{"role": "system", "content": SYSTEM}] + shown
            + [{"role": "user", "content": _question(text, ", ".join(cited) or "none")}])


def has_quantifier(text):
    return bool(QUANTIFIER_PATTERN.search(text))


def route_up(claim_type, confidence, second_choice):
    """Below the threshold, take whichever of the two candidates gets the stronger check."""
    if confidence >= CONFIDENCE_THRESHOLD:
        return claim_type
    return max(claim_type, second_choice, key=STRENGTH.index)


def route(text, cited):
    """Return {"type", "llm_type", "confidence", "keyword_hit"}."""
    answer = chat(_messages(text, cited), schema=Route)
    confidence, second = answer["confidence"], answer["second_choice"]
    keyword_hit = has_quantifier(text) and answer["type"] != "cross-paper"
    if keyword_hit:
        confidence, second = max(0.0, confidence - KEYWORD_PENALTY), "cross-paper"
    return {
        "type": route_up(answer["type"], confidence, second),
        "llm_type": answer["type"],
        "confidence": round(confidence, 3),
        "keyword_hit": keyword_hit,
    }
