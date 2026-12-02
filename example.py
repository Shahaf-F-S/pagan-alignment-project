"""
A simplified, educational version of PAGAN's core idea
(Löytynoja, Vilella & Goldman, Bioinformatics 28:1684-1691, 2012).

* Every sequence, extant or ancestral, is a partial-order *sequence graph*.
* Two graphs are aligned with a Gotoh-style (affine gap) dynamic programme in
  which a cell can be reached from *every* incoming edge of a vertex, so the
  path may jump over a fragment through a weighted skip edge.
* The alignment becomes the graph of the parent node, which takes over the
  edges of both children. A character seen in only one child is uncertain
  (insertion or deletion?), so the parent can reach the next vertex through
  it or, over the other child's edge, around it (Fig. 1b). Fragments the path
  jumped over are kept, and the unused edges touching the path are penalised
  and marked unused (Fig. 1c).
* New sequences are added to a target node one after the other, each
  alignment creating a new parent node for the next one (Fig. 2).

``pagan_algorithm.md`` defines exactly what this code computes.

Not the real PAGAN: substitutions get a toy nucleotide score
(match / transition / transversion) instead of the log-odds score of Eq. (1),
and an edge's weight follows the paper's default rule, the number of
alignments since the edge was last used, taken linear with slope
``unused_weight``.
"""

from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import groupby, pairwise
from typing import Literal, NamedTuple, Self

type VertexId = int
type Score = float
type Weight = float
type States = frozenset[str]
type ScoreTable = list[list[Score]]

NEG_INF: Score = float("-inf")
TRANSITIONS: frozenset[States] = frozenset(
    {frozenset("AG"), frozenset("CT")}
)


class State(StrEnum):
    """The three dynamic-programming states (Gotoh, 1982)."""

    MATCH = "M"  # x_i aligned with y_j
    X_VS_GAP = "X"  # x_i aligned with a gap
    GAP_VS_Y = "Y"  # y_j aligned with a gap


@dataclass(frozen=True, slots=True)
class ScoringScheme:

    match: Score = 2.0
    transition: Score = 0.0  # A<->G, C<->T
    transversion: Score = -1.0
    gap_open: Score = 3.0
    gap_extend: Score = 1.0
    # Added to an edge's weight each time an alignment leaves it unused while
    # touching the path; a used edge goes back to 0. Edge weights are added to
    # the score of every path that uses the edge.
    unused_weight: Weight = -2.0

    def substitution(self, x_states: States, y_states: States) -> Score:
        """Toy stand-in for Eq. (1), on sets of possible character states."""

        if x_states & y_states:
            return self.match

        if any(frozenset((a, b)) in TRANSITIONS for a in x_states for b in y_states):
            return self.transition

        return self.transversion

    def gap(self, previous: State, current: State) -> Score:
        """Penalty for a gap step: extending if the gap state continues."""
        return self.gap_extend if previous is current else self.gap_open


DEFAULT_SCHEME = ScoringScheme()


@dataclass(frozen=True, slots=True)
class Edge:

    source: VertexId
    target: VertexId
    weight: Weight = 0.0
    # Left unused, with an end on the path, by the alignment that built this
    # graph ('*' in Fig. 1c; U_Z in Section 7.4).
    unused: bool = False


class SequenceGraph:
    """Partial-order graph of one extant or ancestral sequence.

    Vertices ``1..size`` hold sets of possible character states in
    topological order; ``0`` is a virtual start and ``size + 1`` a virtual end
    (``s`` and ``e`` in Fig. 1). Every edge points forward, so an edge
    ``u -> v`` jumps over exactly the vertices ``u + 1 .. v - 1``. Every
    vertex except the start has an incoming edge and every vertex except the
    end has an outgoing one; there need not be an edge ``v - 1 -> v``.

    The incoming edges of a vertex are kept nearest source first, which makes
    ``fill_tables`` break ties as Section 5 prescribes.

    ``rows`` is the multiple alignment of the leaf sequences below this node:
    one character, or ``'-'``, per vertex for every leaf.
    """

    START: VertexId = 0

    def __init__(
        self,
        states: Sequence[Iterable[str]],
        rows: Mapping[str, str] | None = None
    ) -> None:
        self.states: list[States] = [
            frozenset(),
            *map(lambda s: frozenset(s), states),
            frozenset()
        ]
        self.rows: dict[str, str] = dict(rows or {})
        self._incoming: dict[VertexId, list[Edge]] = {
            vertex: [] for vertex in range(self.end + 1)
        }
        for name, row in self.rows.items():
            if len(row) != self.size:
                raise ValueError(
                    f"row {name!r} has {len(row)} columns, "
                    f"expected {self.size}"
                )

    @classmethod
    def from_sequence(cls, sequence: str, name: str) -> Self:
        """A plain sequence is a linear graph (Supplementary Fig. S1a)."""
        sequence = sequence.upper()
        graph = cls(sequence, rows={name: sequence})

        for vertex in range(1, graph.end + 1):
            graph.add_edge(vertex - 1, vertex)

        return graph

    @property
    def size(self) -> int:
        """Number of character vertices (excludes the virtual start and end)."""
        return len(self.states) - 2

    @property
    def end(self) -> VertexId:
        return len(self.states) - 1

    def add_edge(
        self,
        source: VertexId,
        target: VertexId,
        weight: Weight = 0.0, *,
        unused: bool = False
    ) -> None:
        if not (self.START <= source < target <= self.end):
            raise ValueError(
                f"edge {source} -> {target} is not a "
                f"forward edge of the graph"
            )

        if self.has_edge(source, target):
            raise ValueError(f"edge {source} -> {target} already exists")

        incoming = self._incoming[target]
        incoming.append(Edge(source, target, weight, unused))
        incoming.sort(key=lambda edge: -edge.source)

    def has_edge(self, source: VertexId, target: VertexId) -> bool:
        return any(edge.source == source for edge in self._incoming[target])

    def incoming(self, vertex: VertexId) -> list[Edge]:
        return self._incoming[vertex]

    def edges(self) -> Iterator[Edge]:
        for vertex in range(self.end + 1):
            yield from self._incoming[vertex]

    def label(self, vertex: VertexId) -> str:
        if vertex == self.START:
            return "s"

        if vertex == self.end:
            return "e"

        return iupac_code(self.states[vertex])

    def __str__(self) -> str:
        lines = []

        for vertex in range(1, self.end + 1):
            sources = ", ".join(_format_incoming(edge) for edge in self.incoming(vertex))
            lines.append(f"  {vertex:>2}: {self.label(vertex)}  <- {sources}")

        return "\n".join(lines)

    def __repr__(self) -> str:
        sequence = "".join(self.label(vertex) for vertex in range(1, self.end))
        return f"SequenceGraph({sequence!r}, edges={sum(1 for _ in self.edges())})"


def _format_incoming(edge: Edge) -> str:
    text = "s" if edge.source == SequenceGraph.START else str(edge.source)

    if edge.weight:
        text += f"(w={edge.weight:g})"

    if edge.unused:
        text += "*"

    return text


class Cell(NamedTuple):
    state: State
    x: VertexId
    y: VertexId


START_CELL = Cell(
    State.MATCH, SequenceGraph.START, SequenceGraph.START
)


class Fragment(NamedTuple):
    graph: Literal["x", "y"]
    vertices: tuple[VertexId, ...]


@dataclass(frozen=True, slots=True)
class Column:
    """One column of a pairwise alignment.

    A ``passed_over`` column holds a vertex the path jumped over through a skip
    edge: it is aligned with nothing, but is kept in the parent graph.
    """

    x: VertexId | None
    y: VertexId | None
    passed_over: bool = False


@dataclass(frozen=True, slots=True)
class Alignment:
    score: Score
    columns: tuple[Column, ...]

    @property
    def path(self) -> list[Column]:
        """The columns visited by the alignment path."""
        return [column for column in self.columns if not column.passed_over]

    @property
    def passed_over_fragments(self) -> list[Fragment]:
        fragments: list[Fragment] = []

        for side, group in groupby(self.columns, key=_passed_over_side):
            if side == "x":
                fragments.append(Fragment("x", tuple(c.x for c in group if c.x is not None)))

            elif side == "y":
                fragments.append(Fragment("y", tuple(c.y for c in group if c.y is not None)))

        return fragments


def _passed_over_side(column: Column) -> Literal["x", "y"] | None:
    if not column.passed_over:
        return None

    return "x" if column.x is not None else "y"


def moves_into(
    x: SequenceGraph,
    y: SequenceGraph,
    cell: Cell,
    scheme: ScoringScheme = DEFAULT_SCHEME
) -> Iterator[tuple[Cell, Score]]:
    """Every way to reach ``cell``: a predecessor cell and the score it adds.

    Unlike the standard algorithm, the predecessors are not just the
    neighbouring cells but every cell connected to this one by incoming edges
    of the two graphs, and the edge weights are part of the score.
    """
    state, i, j = cell
    at_x_end, at_y_end = i == x.end, j == y.end

    if state is State.MATCH:
        # The virtual starts are only matched in the initial cell, and the
        # virtual ends only with each other (at no substitution cost).
        if i == x.START or j == y.START or at_x_end != at_y_end:
            return

        substitution = 0.0 if at_x_end else scheme.substitution(x.states[i], y.states[j])

        for x_edge in x.incoming(i):
            for y_edge in y.incoming(j):
                for previous in State:
                    added = substitution + x_edge.weight + y_edge.weight
                    yield Cell(previous, x_edge.source, y_edge.source), added

    elif at_x_end or at_y_end:
        return  # the virtual ends are never aligned with a gap

    elif state is State.X_VS_GAP:
        if i == x.START:
            return

        for x_edge in x.incoming(i):
            for previous in State:
                added = x_edge.weight - scheme.gap(previous, state)
                yield Cell(previous, x_edge.source, j), added

    else:  # State.GAP_VS_Y
        if j == y.START:
            return
        for y_edge in y.incoming(j):
            for previous in State:
                added = y_edge.weight - scheme.gap(previous, state)
                yield Cell(previous, i, y_edge.source), added


def fill_tables(
    x: SequenceGraph, y: SequenceGraph, scheme: ScoringScheme = DEFAULT_SCHEME
) -> tuple[dict[State, ScoreTable], dict[Cell, Cell]]:
    """Fill the three score tables and record the best move into every cell.

    Ties are broken in favour of the first move found by ``moves_into``. As
    incoming edges are kept nearest source first, this is the rule of
    Section 5: the largest k, then the largest l, then M before X before Y.
    """
    tables = {state: [[NEG_INF] * (y.end + 1) for _ in range(x.end + 1)] for state in State}
    backpointers: dict[Cell, Cell] = {}
    tables[State.MATCH][x.START][y.START] = 0.0

    for i in range(x.end + 1):
        for j in range(y.end + 1):
            for state in State:
                cell = Cell(state, i, j)

                for previous, added in moves_into(x, y, cell, scheme):
                    candidate = tables[previous.state][previous.x][previous.y] + added

                    if candidate > tables[state][i][j]:
                        tables[state][i][j] = candidate
                        backpointers[cell] = previous

    return tables, backpointers


def traceback(
    x: SequenceGraph, y: SequenceGraph, backpointers: Mapping[Cell, Cell]
) -> tuple[Column, ...]:
    """Follow the backpointers from the end cell back to the start cell."""
    columns_reversed: list[Column] = []
    cell = Cell(State.MATCH, x.end, y.end)

    while cell != START_CELL:
        previous = backpointers[cell]
        uses_x = cell.state is not State.GAP_VS_Y
        uses_y = cell.state is not State.X_VS_GAP

        if (cell.x, cell.y) != (x.end, y.end):
            columns_reversed.append(
                Column(cell.x if uses_x else None, cell.y if uses_y else None)
            )

        # A move along a skip edge passes over the vertices between its ends.
        if uses_y:
            columns_reversed.extend(
                Column(None, vertex, passed_over=True)
                for vertex in range(cell.y - 1, previous.y, -1)
            )

        if uses_x:
            columns_reversed.extend(
                Column(vertex, None, passed_over=True)
                for vertex in range(cell.x - 1, previous.x, -1)
            )

        cell = previous

    return tuple(reversed(columns_reversed))


def align_graphs(
    x: SequenceGraph, y: SequenceGraph, scheme: ScoringScheme = DEFAULT_SCHEME
) -> Alignment:
    tables, backpointers = fill_tables(x, y, scheme)
    best = tables[State.MATCH][x.end][y.end]
    return Alignment(score=best, columns=traceback(x, y, backpointers))


class EdgeUse(StrEnum):
    """What an alignment did with one edge of a child graph (Section 7.4)."""

    USED = "used"  # on the path: its weight restarts at 0
    UNUSED = "unused"  # off the path but with an end on it: penalised, '*'
    INSIDE = "inside"  # inside a jumped-over fragment: weight unchanged


def build_ancestor(
    x: SequenceGraph,
    y: SequenceGraph,
    alignment: Alignment,
    scheme: ScoringScheme = DEFAULT_SCHEME,
) -> SequenceGraph:
    """The parent graph (Section 7): one vertex per alignment column, and
    every edge of both children carried over to the columns of its ends."""
    states: list[States] = []
    rows: dict[str, list[str]] = {name: [] for name in (*x.rows, *y.rows)}

    for column in alignment.columns:
        if column.x is not None and column.y is not None:
            x_states, y_states = x.states[column.x], y.states[column.y]
            states.append(x_states & y_states or x_states | y_states)  # Fitch parsimony

        else:
            child, vertex = (x, column.x) if column.x is not None else (y, column.y)
            assert vertex is not None
            states.append(child.states[vertex])

        for child, vertex in ((x, column.x), (y, column.y)):
            for name, row in child.rows.items():
                rows[name].append(row[vertex - 1] if vertex is not None else "-")

    parent = SequenceGraph(states, rows={name: "".join(row) for name, row in rows.items()})

    # An edge both children give is added once. A used copy wins outright;
    # otherwise the larger weight is kept.
    copies: defaultdict[tuple[VertexId, VertexId], list[tuple[Weight, EdgeUse]]] = defaultdict(list)

    for child, side in ((x, "x"), (y, "y")):
        for source, target, weight, use in _carry_over(child, side, alignment.columns, scheme):
            copies[source, target].append((weight, use))

    for (source, target), found in copies.items():
        uses = {use for _, use in found}

        if EdgeUse.USED in uses:
            parent.add_edge(source, target)

        else:
            weight = max(weight for weight, _ in found)
            parent.add_edge(source, target, weight, unused=EdgeUse.UNUSED in uses)

    return parent


def _carry_over(
    child: SequenceGraph,
    side: Literal["x", "y"],
    columns: Sequence[Column],
    scheme: ScoringScheme,
) -> Iterator[tuple[VertexId, VertexId, Weight, EdgeUse]]:
    """Every edge of one child, moved to the columns of its ends, with the
    weight it takes in the parent."""
    to_parent = {child.START: SequenceGraph.START, child.end: len(columns) + 1}
    visited = [child.START]

    for column_index, column in enumerate(columns, 1):
        vertex = getattr(column, side)

        if vertex is not None:
            to_parent[vertex] = column_index

            if not column.passed_over:
                visited.append(vertex)

    visited.append(child.end)
    used = set(pairwise(visited))
    on_path = set(visited)
    assert all(child.has_edge(*edge) for edge in used), "the path left the graph"

    for edge in child.edges():
        source, target = to_parent[edge.source], to_parent[edge.target]

        if (edge.source, edge.target) in used:
            yield source, target, 0.0, EdgeUse.USED

        elif edge.source in on_path or edge.target in on_path:
            yield source, target, edge.weight + scheme.unused_weight, EdgeUse.UNUSED

        else:
            yield source, target, edge.weight, EdgeUse.INSIDE


@dataclass(frozen=True, slots=True)
class ProgressiveStep:
    name: str
    query: SequenceGraph
    alignment: Alignment
    parent: SequenceGraph


def add_queries(
    target: SequenceGraph,
    queries: Mapping[str, str],
    scheme: ScoringScheme = DEFAULT_SCHEME,
) -> list[ProgressiveStep]:
    """Align each query r_n against the current node; the alignment creates a
    new parent p_n, against which the next query is aligned."""
    steps = []
    current = target

    for name, sequence in queries.items():
        query = SequenceGraph.from_sequence(sequence, name)
        alignment = align_graphs(current, query, scheme)
        current = build_ancestor(current, query, alignment, scheme)
        steps.append(ProgressiveStep(name, query, alignment, current))

    return steps


IUPAC_CODES: dict[States, str] = {
    frozenset(states): code
    for states, code in {
        "AG": "R", "CT": "Y", "AC": "M", "GT": "K", "CG": "S", "AT": "W",
        "CGT": "B", "AGT": "D", "ACT": "H", "ACG": "V", "ACGT": "N",
    }.items()
}  # fmt: skip


def iupac_code(states: States) -> str:
    if len(states) == 1:
        return next(iter(states))

    return IUPAC_CODES.get(states, "N")


def format_alignment(
    x: SequenceGraph,
    y: SequenceGraph,
    alignment: Alignment,
    names: tuple[str, str] = ("x", "y"),
) -> str:
    """Pairwise alignment; passed-over vertices are shown in lower case."""

    def character(graph: SequenceGraph, vertex: VertexId | None, column: Column) -> str:
        if vertex is None:
            return "-"

        code = iupac_code(graph.states[vertex])
        return code.lower() if column.passed_over else code

    width = max(map(len, names))
    top = "".join(character(x, column.x, column) for column in alignment.columns)
    bottom = "".join(character(y, column.y, column) for column in alignment.columns)
    return f"  {names[0]:<{width}}  {top}\n  {names[1]:<{width}}  {bottom}"


def format_msa(graph: SequenceGraph, ancestor_name: str = "anc") -> str:
    """The leaf sequences below a node, plus the node's own sequence."""
    width = max(len(ancestor_name), *map(len, graph.rows))
    lines = [f"  {name:<{width}}  {row}" for name, row in graph.rows.items()]
    ancestor = "".join(graph.label(vertex) for vertex in range(1, graph.end))
    lines.append(f"  {ancestor_name:<{width}}  {ancestor}")
    return "\n".join(lines)


def main() -> None:
    a, b, c = (
        SequenceGraph.from_sequence(sequence, name)
        for name, sequence in (("A", "ACGGTG"), ("B", "ACCG"), ("C", "GCTG"))
    )

    print("Fig. 1: progressive alignment of A, B and C along the tree ((A,B)X,C)Y")
    alignment_ab = align_graphs(a, b)
    print(f"\n(b) Align A with B: score {alignment_ab.score:g}")
    print(format_alignment(a, b, alignment_ab, ("A", "B")))
    x = build_ancestor(a, b, alignment_ab)
    print("Ancestor X (vertex 5 is reached from 4, or from 2 over a skip edge):")
    print(x)

    alignment_xc = align_graphs(x, c)
    print(f"\n(c) Align X with C: score {alignment_xc.score:g}")
    print(format_alignment(x, c, alignment_xc, ("X", "C")))
    print("  passed over:", alignment_xc.passed_over_fragments or "nothing")
    y = build_ancestor(x, c, alignment_xc)
    print("Ancestor Y ('*' marks the unused edges flanking the passed-over fragment):")
    print(y)
    print("Multiple alignment below Y:")
    print(format_msa(y, "Y"))

    d = SequenceGraph.from_sequence("GCGATG", "D")
    alignment_xd = align_graphs(x, d)
    print(f"\nSupplementary Fig. 3e: align X with D instead: score {alignment_xd.score:g}")
    print(format_alignment(x, d, alignment_xd, ("X", "D")))
    print("Ancestor Z (X's edge from 2 to 5 went unused: it is kept, penalised and marked '*'):")
    print(build_ancestor(x, d, alignment_xd))

    print("\nFig. 2: adding new sequences r1, r2 progressively to the target node X")
    for step_number, step in enumerate(add_queries(x, {"r1": "ACTAG", "r2": "ACGGTAG"}), 1):
        fragments = step.alignment.passed_over_fragments
        print(
            f"\n  r{step_number} -> p{step_number}: score {step.alignment.score:g},"
            f" passed over {fragments or 'nothing'}"
        )
        print(format_msa(step.parent, f"p{step_number}"))


if __name__ == "__main__":
    main()
