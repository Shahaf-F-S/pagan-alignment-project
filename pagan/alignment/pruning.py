# pruning.py

from dataclasses import dataclass, replace

from pagan.constants import TOLERANCE
from pagan.graph import Graph, Usage
from pagan.types import Column, Edge
from pagan.alignment.alignment import Alignment


__all__ = [
    'Pruning'
]


START, MATCHED, GAPPED, JUMPED, END = range(5)  # what a vertex of the parent was in the alignment


@dataclass(frozen=True)
class Pruning:
    """PAGAN's rules for forgetting the past of a graph, with its defaults.

    An edge that has gone unused in more than ``max_unused`` alignments in a row,
    or over more than ``max_unused_length`` of branch length, is not taken over
    by the parent. A fragment jumped over in more than ``max_skips`` alignments,
    between matched characters, is taken to be an insertion: its edges are
    deleted, and later alignments always jump over it.
    """

    max_unused: int = 10
    max_unused_length: float = 0.5
    max_skips: int | float = 5

    def keeps(self, usage: Usage) -> bool:
        """Whether the parent takes over an edge with this history."""
        return usage.unused <= self.max_unused and usage.length <= self.max_unused_length + TOLERANCE

    def cut_fragments(self, z: Graph, alignment: Alignment) -> None:
        """Count the jumps over every fragment of Z, and delete those jumped too often."""
        kinds = [START, *(kind(column, alignment) for column in alignment.columns), END]
        before, after = nearest(z)

        for v, current in enumerate(kinds):  # the edges into and out of each fragment
            if current != JUMPED:
                continue

            if v in before and kinds[before[v]] in (MATCHED, START):
                count_skip(z, (before[v], v))

            if v in after and kinds[after[v]] in (MATCHED, END):
                count_skip(z, (v, after[v]))

        def too_often(edge: Edge) -> bool:
            return z.usage.get(edge, Usage()).skipped > self.max_skips

        start = None  # the first vertex of a fragment that was entered too often
        running = False  # inside a run of jumped vertices

        for v, current in enumerate(kinds):
            if current == JUMPED and not running:
                running = True
                start = v if v in before and too_often((before[v], v)) else None

            if current == MATCHED and start is not None:
                exits = [k for k, i in z.weights if i == v and too_often((k, i))]

                if exits:
                    delete_range(z, start, max(exits))
                    before, after = nearest(z)

            if current in (MATCHED, GAPPED):
                running = False
                start = None


def kind(column: Column, alignment: Alignment) -> int:
    a, b = column

    if a in alignment.jumped_x or b in alignment.jumped_y:
        return JUMPED

    return MATCHED if a is not None and b is not None else GAPPED


def nearest(z: Graph) -> tuple[dict[int, int], dict[int, int]]:
    """For every vertex, the nearest start of an edge into it, and end of an edge out of it."""
    before: dict[int, int] = {}
    after: dict[int, int] = {}

    for k, i in z.weights:
        before[i] = max(before.get(i, k), k)
        after[k] = min(after.get(k, i), i)

    return before, after


def count_skip(z: Graph, edge: Edge) -> None:
    usage = z.usage.get(edge, Usage())
    z.usage[edge] = replace(usage, skipped=usage.skipped + 1)


def delete_range(z: Graph, first: int, last: int) -> None:
    """Delete every edge into or out of the vertices first, ..., last."""
    for edge in [(k, i) for k, i in z.weights if first <= k <= last or first <= i <= last]:
        del z.weights[edge]
        z.usage.pop(edge, None)
