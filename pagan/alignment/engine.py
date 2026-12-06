# engine.py

import math
from dataclasses import dataclass, field

from itertools import product, pairwise

from pagan.constants import TOLERANCE, TABLES, M, GX, GY
from pagan.types import Cell, TableID, Table
from pagan.graph import Graph, Usage
from pagan.score import Scores
from pagan.alignment.alignment import Alignment
from pagan.alignment.pruning import Pruning


__all__ = [
    'Engine',
    'complete',
    'Results'
]


@dataclass(frozen=True, slots=True)
class Results:

    source: tuple[Graph, Graph]
    scores: Scores
    parent: Graph
    alignment: Alignment
    score: float


@dataclass
class Engine:

    scores: Scores
    x: Graph
    y: Graph
    pruning: Pruning | None = None  # PAGAN's rules for forgetting old edges and fragments
    branches: tuple[float, float] = (0.0, 0.0)  # of x and y to their parent, for the pruning
    z: Graph = field(default_factory=Graph)
    tables: dict[TableID, Table] = field(default_factory=dict)
    pointers: dict[Cell, Cell] = field(default_factory=dict)
    alignment: Alignment = field(default_factory=Alignment)
    score: float = 0.0

    def _update_greater(self, cell: Cell, previous: Cell, added: float) -> bool:
        tables = self.tables

        (table, i, j), (source, k, l) = cell, previous
        candidate = tables[source][k][l] + added

        if candidate > tables[table][i][j] + TOLERANCE:
            tables[table][i][j] = candidate
            self.pointers[cell] = previous

            return True

        else:
            return False

    def search(self) -> float:

        tables = self.tables
        pointers = self.pointers
        scores = self.scores
        x, y = self.x, self.y

        pointers.clear()
        tables.clear()

        n, m = x.n, y.n
        end = (n + 1, m + 1)
        x_sources, y_sources = x.sources(), y.sources()

        tables.update(
            {
                table: [[-math.inf] * (m + 2) for _ in range(n + 2)]
                for table in TABLES
            }
        )
        tables[M][0][0] = 0.0

        source: TableID

        for i in range(n + 2):
            for j in range(m + 2):
                if (1 <= i <= n and 1 <= j <= m) or (i, j) == end:  # match
                    c = 0.0 if (i, j) == end else scores.substitution(x.states[i], y.states[j])

                    for k, l, source in product(x_sources[i], y_sources[j], TABLES):
                        added = x.weights[k, i] + y.weights[l, j] + c

                        self._update_greater((M, i, j), (source, k, l), added)

                if 1 <= i <= n and j <= m:  # x_i against a gap
                    for k, source in product(x_sources[i], TABLES):
                        gap = scores.gap_extend if source == GX else scores.gap_open

                        self._update_greater((GX, i, j), (source, k, j), x.weights[k, i] - gap)

                if 1 <= j <= m and i <= n:  # y_j against a gap
                    for l, source in product(y_sources[j], TABLES):
                        gap = scores.gap_extend if source == GY else scores.gap_open

                        self._update_greater((GY, i, j), (source, i, l), y.weights[l, j] - gap)

        self.score = score = tables[M][n + 1][m + 1]

        return score

    def align(self) -> Alignment:
        """Traceback: the columns, the used edges and the jumped-over vertices."""

        self.alignment = Alignment()

        alignment = self.alignment
        columns = alignment.columns  # collected from the end, and reversed at the end
        cell: Cell = (M, self.x.n + 1, self.y.n + 1)

        while cell != (M, 0, 0):
            table, i, j = cell
            cell = self.pointers[cell]
            source, k, l = cell

            if table != GY:
                alignment.used_x.add((k, i))

            if table != GX:
                alignment.used_y.add((l, j))

            for a in range(i - 1, k, -1):
                columns.append((a, None))
                alignment.jumped_x.add(a)

            for b in range(j - 1, l, -1):
                columns.append((None, b))
                alignment.jumped_y.add(b)

            if cell != (M, 0, 0):
                columns.append((None if source == GY else k, None if source == GX else l))

        columns.reverse()

        return alignment

    def graph(self) -> Graph:
        """BuildParent: the graph Z, with one vertex per column."""

        alignment = self.alignment
        columns = alignment.columns
        x, y = self.x, self.y

        end = len(columns) + 1
        x_column, y_column = {0: 0, x.n + 1: end}, {0: 0, y.n + 1: end}  # phi_X and phi_Y

        z = self.z = Graph()
        z.states.append(frozenset())
        z.ages.append(0)

        a: int
        b: int

        for t, (a, b) in enumerate(columns, 1):  # vertices
            if a is not None:
                x_column[a] = t

            if b is not None:
                y_column[b] = t

            x_states = x.states[a] if a is not None else frozenset()
            y_states = y.states[b] if b is not None else frozenset()
            z.states.append(self.scores.parent_states(x_states, y_states))

            if a in alignment.jumped_x:
                z.ages.append(x.ages[a] + 1)

            elif b in alignment.jumped_y:
                z.ages.append(y.ages[b] + 1)

            else:
                z.ages.append(0)

        z.states.append(frozenset())
        z.ages.append(0)

        for child, column, used, branch in (  # the children's edges
            (x, x_column, alignment.used_x, self.branches[0]),
            (y, y_column, alignment.used_y, self.branches[1]),
        ):
            for (k, i), weight in child.weights.items():
                u, v = column[k], column[i]

                if (u, v) in z.weights:
                    continue

                if (k, i) in used:
                    usage = Usage()

                else:
                    old = child.usage.get((k, i), Usage())
                    usage = Usage(old.unused + 1, old.length + branch, old.skipped)

                if self.pruning is not None and not self.pruning.keeps(usage):
                    continue

                z.usage[u, v] = usage

                if z.ages[u] == z.ages[v] and (z.ages[u] > 0 or (k, i) in used):
                    z.weights[u, v] = 0.0

                else:
                    z.weights[u, v] = weight + self.scores.unused

        for t, ((a, b), (c, d)) in enumerate(pairwise(columns), 2):  # new edges
            if (b is None and c is None) or (a is None and d is None):
                z.weights[t - 1, t] = 0.0

        if self.pruning is not None:
            self.pruning.cut_fragments(z, alignment)

        return z

    def complete(self) -> Results:
        self.search()
        self.align()
        self.graph()

        return Results(
            source=(self.x, self.y), scores=self.scores,
            parent=self.z, score=self.score, alignment=self.alignment
        )


def complete(
    x: Graph,
    y: Graph,
    scores: Scores,
    pruning: Pruning | None = None,
    branches: tuple[float, float] = (0.0, 0.0)
) -> Results:
    return Engine(scores=scores, x=x, y=y, pruning=pruning, branches=branches).complete()
