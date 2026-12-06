# graph.py

from dataclasses import dataclass, field

from itertools import pairwise

from pagan.types import States, Edge


__all__ = [
    'Graph',
    'Usage'
]


@dataclass(frozen=True, slots=True)
class Usage:
    """The history of an edge, for the rules of pagan.alignment.pruning."""

    unused: int = 0  # alignments in a row that left the edge unused
    length: float = 0.0  # the branch length of those alignments
    skipped: int = 0  # alignments that jumped over a fragment the edge leads into or out of


@dataclass
class Graph:
    """A sequence graph (Section 2). Vertex 0 is the start, n + 1 the end."""

    states: list[States] = field(default_factory=list)  # sigma; empty for the start and end
    ages: list[int] = field(default_factory=list)
    weights: dict[Edge, float] = field(default_factory=dict)  # E and w
    usage: dict[Edge, Usage] = field(default_factory=dict)

    @property
    def n(self) -> int:
        return len(self.states) - 2

    def sources(self) -> list[list[int]]:
        """For every vertex, the start vertices of its incoming edges, largest first."""
        sources: list[list[int]] = [[] for _ in self.states]

        for k, i in sorted(self.weights, reverse=True):
            sources[i].append(k)

        return sources

    @classmethod
    def plain(cls, sequence: str, alphabet: str) -> Graph:
        """The graph of a sequence: one vertex per character, in a line.

        For a protein, the alphabet is AMINO_ACIDS.
        """
        sequence = sequence.upper()

        if unknown := set(sequence) - set(alphabet):
            raise ValueError(f"unknown characters: {', '.join(sorted(unknown))}")

        # noinspection bad-argument-type
        states = [frozenset(), *map(frozenset, sequence), frozenset()]

        return cls(
            states=states,
            ages=[0] * len(states),
            weights={edge: 0.0 for edge in pairwise(range(len(states)))}
        )
