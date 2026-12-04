# fixed.py

from itertools import product

from pagan.score.score import Scores, TRANSITIONS, BASES


__all__ = [
    'fixed_scores'
]


def fixed_scores(
    match: float = 2.0,
    transition: float = 0.0,
    transversion: float = -1.0,
    gap_open: float = 3.0,
    gap_extend: float = 1.0,
    unused: float = -2.0,
) -> Scores:
    """The fixed scores of Section 3."""
    if not match >= transition >= transversion:
        raise ValueError("expected match >= transition >= transversion")

    bases = {
        (a, b): match if a == b else transition if a + b in TRANSITIONS else transversion
        for a, b in product(BASES, repeat=2)
    }
    return Scores(bases, gap_open, gap_extend, unused)
