# score.py

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import product

from pagan.types import States


__all__ = [
    'Scores',
    'TRANSITIONS',
    'BASES',
    'AMINO_ACIDS'
]


TRANSITIONS = {"AG", "GA", "CT", "TC"}
BASES = "ACGT"
AMINO_ACIDS = "ARNDCQEGHILKMFPSTWYV"


@dataclass(frozen=True)
class Scores:

    pairs: Mapping[tuple[str, str], float]  # for a character of X and a character of Y
    gap_open: float  # o
    gap_extend: float  # e
    unused: float  # w_unused
    rates: Mapping[tuple[str, str], float] | None = None  # for proteins, see parent_states

    def substitution(self, x_states: States, y_states: States) -> float:
        """s(a, b): the best score of any character of one set with any of the other."""
        return max(self.pairs[pair] for pair in product(x_states, y_states))

    def parent_states(self, x_states: States, y_states: States) -> States:
        """sigma_Z: the shared states, or all of them if none are shared.

        A protein keeps at most two, as in the paper: one of each child, the
        pair with the highest substitution rate.
        """
        states = x_states & y_states or x_states | y_states

        if self.rates is None or len(states) <= 2:
            return states

        return frozenset(max(product(x_states, y_states), key=self.rates.__getitem__))
