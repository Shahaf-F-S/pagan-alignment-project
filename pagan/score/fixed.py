# fixed.py

from itertools import product

from pagan.score.score import Scores, TRANSITIONS, BASES, AMINO_ACIDS
from pagan.score.wag import RATES


__all__ = [
    'fixed_bases_scores',
    'fixed_protein_scores'
]


def fixed_bases_scores(
    match: float = 2.0,
    transition: float = 0.0,
    transversion: float = -1.0,
    gap_open: float = 3.0,
    gap_extend: float = 1.0,
    unused: float = -2.0,
) -> Scores:
    """The fixed scores of Section 3, for DNA."""
    if not match >= transition >= transversion:
        raise ValueError("expected match >= transition >= transversion")

    pairs = {
        (a, b): match if a == b else transition if a + b in TRANSITIONS else transversion
        for a, b in product(BASES, repeat=2)
    }

    return Scores(pairs, gap_open, gap_extend, unused)


def fixed_protein_scores(
    match: float = 2.0,
    mismatch: float = -1.0,
    gap_open: float = 3.0,
    gap_extend: float = 1.0,
    unused: float = -2.0,
    max_states: int | None = None,
) -> Scores:
    """Fixed scores for proteins, where every mismatch counts the same.

    ``max_states=2`` limits the amino acids of a parent as PAGAN does.
    """
    if not match >= mismatch:
        raise ValueError("expected match >= mismatch")

    pairs = {(a, b): match if a == b else mismatch for a, b in product(AMINO_ACIDS, repeat=2)}

    return Scores(pairs, gap_open, gap_extend, unused, RATES, max_states)
