"""Unit tests for every counting rule. No LLM, no test-set data."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.counting import agree, count_range, holds, make_fix, verdict  # noqa: E402

Y, N, U = "yes", "no", "unknown"


# --- count_range -----------------------------------------------------------

@pytest.mark.parametrize("answers, expected", [
    ([Y, Y, N, N, N], (2, 2)),
    ([Y, Y, U, N, N], (2, 3)),
    ([U, U, U], (0, 3)),
    ([N, N], (0, 0)),
    ([Y, Y, Y], (3, 3)),
])
def test_count_range(answers, expected):
    assert count_range(answers) == expected


def test_count_range_accepts_dict_values():
    assert count_range({"a": Y, "b": U}.values()) == (1, 2)


@pytest.mark.parametrize("bad", [[], ["maybe"], [True], ["Yes"]])
def test_count_range_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        count_range(bad)


# --- quantifier rules ------------------------------------------------------

@pytest.mark.parametrize("quantifier, claimed, n, true_for", [
    ("exactly", 2, 6, {2}),
    ("exactly", 0, 6, {0}),
    ("only one", None, 6, {1}),
    ("all", None, 6, {6}),
    ("none", None, 6, {0}),
    ("most", None, 6, {4, 5, 6}),        # 3 of 6 is not "most"
    ("most", None, 3, {2, 3}),
    ("most", None, 5, {3, 4, 5}),
    ("some", None, 6, {1, 2, 3, 4, 5, 6}),
])
def test_holds_for_every_count(quantifier, claimed, n, true_for):
    assert {k for k in range(n + 1) if holds(quantifier, k, n, claimed)} == true_for


def test_holds_rejects_bad_quantifiers():
    with pytest.raises(ValueError):
        holds("exactly", 2, 6)
    with pytest.raises(ValueError):
        holds("often", 2, 6)


# --- verdict rules ---------------------------------------------------------

@pytest.mark.parametrize("answers, quantifier, claimed, expected", [
    # every count fits -> SUPPORTED
    ([Y, Y, N], "exactly", 2, "SUPPORTED"),
    ([Y, Y, Y], "all", None, "SUPPORTED"),
    ([N, N, N], "none", None, "SUPPORTED"),
    ([Y, Y, N], "most", None, "SUPPORTED"),
    ([Y, N, N], "some", None, "SUPPORTED"),
    ([Y, N, N], "only one", None, "SUPPORTED"),
    # an unknown that cannot change the outcome is still SUPPORTED
    ([Y, Y, U], "most", None, "SUPPORTED"),
    ([Y, U, U], "some", None, "SUPPORTED"),
    # no count fits, "all"/"most" with a non-zero lowest count -> OVERSTATED
    ([Y, Y, N], "all", None, "OVERSTATED"),
    ([Y, N, N], "most", None, "OVERSTATED"),
    ([Y, U, N], "all", None, "OVERSTATED"),
    ([Y, U, N, N, N], "most", None, "OVERSTATED"),
    # no count fits, lowest count is zero -> REFUTED even for "all"/"most"
    ([N, N, N], "all", None, "REFUTED"),
    ([N, N, N], "most", None, "REFUTED"),
    ([U, N, N], "all", None, "REFUTED"),
    # no count fits, any other quantifier -> REFUTED
    ([Y, Y, N], "exactly", 3, "REFUTED"),
    ([Y, Y, N], "exactly", 1, "REFUTED"),
    ([Y, U, N], "exactly", 3, "REFUTED"),
    ([Y, N, N], "none", None, "REFUTED"),
    ([N, N, N], "some", None, "REFUTED"),
    ([Y, Y, N], "only one", None, "REFUTED"),
    # some counts fit, some don't -> UNRESOLVED
    ([Y, U, N], "exactly", 2, "UNRESOLVED"),
    ([Y, U, N], "exactly", 1, "UNRESOLVED"),
    ([Y, Y, U], "all", None, "UNRESOLVED"),
    ([U, N, N], "none", None, "UNRESOLVED"),
    ([U, N, N], "some", None, "UNRESOLVED"),
    ([Y, U, N], "most", None, "UNRESOLVED"),
])
def test_verdict(answers, quantifier, claimed, expected):
    assert verdict(answers, quantifier, claimed) == expected


# --- fixes -----------------------------------------------------------------

NAMES = {"a": "Alpha", "b": "Beta", "c": "Gamma"}


@pytest.mark.parametrize("answers, predicate, expected", [
    ((Y, Y, N), "limit retries", "Two of the three papers (Alpha, Beta) limit retries."),
    ((Y, N, N), "limit retries", "One of the three papers (Alpha) limits retries."),
    ((Y, Y, N), "limits retries", "Two of the three papers (Alpha, Beta) limit retries."),
    ((Y, Y, Y), "limits retries", "All three papers limit retries."),
    ((N, N, N), "limits retries", "None of the three papers limit retries."),
    ((Y, U, N), "limit retries", "At least one of the three papers (Alpha) limits retries."),
    ((U, U, N), "limit retries", "At most two of the three papers limit retries."),
])
def test_make_fix(answers, predicate, expected):
    per_paper = dict(zip("abc", answers))
    assert make_fix(per_paper, predicate, "papers", NAMES) == expected


@pytest.mark.parametrize("plural, singular", [
    ("use x", "uses x"), ("have x", "has x"), ("are x", "is x"), ("do x", "does x"),
    ("apply x", "applies x"), ("search x", "searches x"), ("deploy x", "deploys x"),
    ("must x", "must x"),
])
def test_agree_round_trip(plural, singular):
    assert agree(plural, plural=False) == singular
    assert agree(singular, plural=True) == plural
    assert agree(plural, plural=True) == plural
    assert agree(singular, plural=False) == singular
