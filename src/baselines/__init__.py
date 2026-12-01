"""Prompt-only re-implementations of the base papers' checking methods.

Like the standard checker, each one sees only a claim's text and citations, and returns only
SUPPORTED or REFUTED: anything it cannot confirm counts as REFUTED.
"""

RULES = """Use only the passages, never outside knowledge.

- supported: the passages state the claim, including its names, numbers and direction.
- refuted: the passages contradict the claim, or do not confirm it.

A claim with one wrong detail is refuted, even if the rest is right."""


def scope(claim):
    """Papers to search: the cited ones, or None (all papers) for a claim without citations."""
    return list(claim.cited) or None
