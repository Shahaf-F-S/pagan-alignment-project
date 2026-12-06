# score.py

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import chain, product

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
    rates: Mapping[tuple[str, str], float] | None = None  # substitution rates, for max_states
    max_states: int | None = None  # the most states a parent keeps; see parent_states

    def __post_init__(self):
        if self.max_states is not None and (self.rates is None or self.max_states < 2):
            raise ValueError("a limit on the states needs rates, and at least two states")

    def substitution(self, x_states: States, y_states: States) -> float:
        """s(a, b): the best score of any character of one set with any of the other."""
        return max(self.pairs[pair] for pair in product(x_states, y_states))

    def parent_states(self, x_states: States, y_states: States) -> States:
        """sigma_Z: the shared states, or all of them if none are shared.

        With ``max_states``, a parent keeps at most that many: the states of the
        pairs of one state of each child with the highest substitution rates.
        PAGAN keeps two for proteins, the pair with the highest rate.
        """
        states = x_states & y_states or x_states | y_states

        if self.max_states is None or len(states) <= self.max_states:
            return states

        pairs = sorted(product(sorted(x_states), sorted(y_states)), key=self.rates.__getitem__, reverse=True)
        kept: list[str] = []

        for state in chain.from_iterable(pairs):
            if state not in kept:
                kept.append(state)

            if len(kept) == self.max_states:
                break

        return frozenset(kept)
