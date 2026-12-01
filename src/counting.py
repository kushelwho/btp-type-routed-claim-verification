"""Counting, quantifier rules, verdicts and fixes. Pure Python: no LLM, no I/O."""

import re

ANSWERS = ("yes", "no", "unknown")
QUANTIFIERS = ("exactly", "all", "none", "most", "some")

_NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven",
                 "eight", "nine", "ten", "eleven", "twelve"]
# plural verb -> singular verb, where adding/removing "s" is not enough
_IRREGULAR = {"have": "has", "do": "does", "are": "is", "were": "was"}
_INVARIANT = {"can", "could", "may", "might", "must", "should", "will", "would", "did", "had"}


def count_range(answers):
    """Return (min, max) possible number of "yes"; each "unknown" widens the range."""
    answers = list(answers)
    if not answers:
        raise ValueError("cannot count an empty set of answers")
    bad = [a for a in answers if a not in ANSWERS]
    if bad:
        raise ValueError(f"answers must be one of {ANSWERS}, got {bad}")
    yes = answers.count("yes")
    return yes, yes + answers.count("unknown")


def holds(quantifier, k, n, claimed_count=None):
    """Is the quantified claim true when the property holds for k of n papers?"""
    if quantifier == "only one":
        return k == 1
    if quantifier == "exactly":
        if claimed_count is None:
            raise ValueError("quantifier 'exactly' needs a claimed_count")
        return k == claimed_count
    if quantifier == "all":
        return k == n
    if quantifier == "none":
        return k == 0
    if quantifier == "most":
        return k > n / 2
    if quantifier == "some":
        return k >= 1
    raise ValueError(f"unknown quantifier: {quantifier!r}")


def verdict(answers, quantifier, claimed_count=None):
    """Compare every count the answers allow with the claim."""
    answers = list(answers)
    lo, hi = count_range(answers)
    n = len(answers)
    fits = [holds(quantifier, k, n, claimed_count) for k in range(lo, hi + 1)]
    if all(fits):
        return "SUPPORTED"
    if any(fits):
        return "UNRESOLVED"
    if quantifier in ("all", "most") and lo > 0:
        return "OVERSTATED"
    return "REFUTED"


def number_word(k):
    return _NUMBER_WORDS[k] if 0 <= k < len(_NUMBER_WORDS) else str(k)


def agree(predicate, plural):
    """Make the first verb of a predicate agree with a singular or plural subject.

    Best effort, and only the first word is touched, so the facts cannot change.
    """
    first, _, rest = predicate.strip().partition(" ")
    word = first.lower()
    if word in _INVARIANT:
        new = first
    elif plural:
        singular_to_plural = {v: k for k, v in _IRREGULAR.items()}
        if word in singular_to_plural:
            new = singular_to_plural[word]
        elif re.search(r"(?:sh|ch|ss|x|z)es$", word):
            new = first[:-2]
        elif word.endswith("ies"):
            new = first[:-3] + "y"
        elif word.endswith("s") and not word.endswith("ss"):
            new = first[:-1]
        else:
            new = first
    else:
        if word in _IRREGULAR:
            new = _IRREGULAR[word]
        elif word in _IRREGULAR.values() or (word.endswith("s") and not word.endswith("ss")):
            new = first
        elif re.search(r"(?:sh|ch|ss|x|z)$", word):
            new = first + "es"
        elif re.search(r"[^aeiou]y$", word):
            new = first[:-1] + "ies"
        else:
            new = first + "s"
    return f"{new} {rest}".strip()


def make_fix(per_paper, predicate, group_noun, names=None):
    """Build the corrected sentence from the computed count and the supporting papers.

    per_paper   {paper_id: "yes" | "no" | "unknown"}
    predicate   verb phrase, e.g. "use multi-round debate between agents"
    group_noun  e.g. "papers" or "debate-based papers"
    names       {paper_id: display name}
    """
    names = names or {}
    lo, hi = count_range(per_paper.values())
    n = len(per_paper)
    supporting = [names.get(p, p) for p, a in per_paper.items() if a == "yes"]
    listed = f" ({', '.join(supporting)})" if supporting else ""
    of_set = f"of the {number_word(n)} {group_noun}"

    if lo == hi:
        if lo == 0:
            start, plural = "None", True
        elif lo == n and n > 1:
            # naming every member adds nothing
            return f"All {number_word(n)} {group_noun} {agree(predicate, True)}."
        else:
            start, plural = number_word(lo).capitalize(), lo != 1
    elif lo == 0:
        start, plural = f"At most {number_word(hi)}", hi != 1
    else:
        start, plural = f"At least {number_word(lo)}", lo != 1
    return f"{start} {of_set}{listed} {agree(predicate, plural)}."
