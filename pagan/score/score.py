# score.py

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import product

from pagan.types import States


__all__ = [
    'Scores',
    'TRANSITIONS',
    'BASES'
]


TRANSITIONS = {"AG", "GA", "CT", "TC"}
BASES = "ACGT"


@dataclass(frozen=True)
class Scores:

    bases: Mapping[tuple[str, str], float]  # for a base of X and a base of Y
    gap_open: float  # o
    gap_extend: float  # e
    unused: float  # w_unused

    def substitution(self, x_states: States, y_states: States) -> float:
        """s(a, b): the best score of any base of one set with any of the other."""
        return max(self.bases[pair] for pair in product(x_states, y_states))
