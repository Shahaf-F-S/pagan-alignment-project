# engine.py

import math
from dataclasses import dataclass, field

from itertools import product, pairwise

from pagan.constants import TOLERANCE, TABLES, M, GX, GY
from pagan.types import Cell, TableID, Table
from pagan.graph import Graph
from pagan.score import Scores
from pagan.alignment.alignment import Alignment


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
    z: Graph = field(default_factory=Graph)
    tables: dict[TableID, Table] = field(default_factory=dict)
    pointers: dict[Cell, Cell] = field(default_factory=dict)
    alignment: Alignment = field(default_factory=Alignment)
    score: float = 0.0

    def _try_move(self, cell: Cell, previous: Cell, added: float):
        (table, i, j), (source, k, l) = cell, previous
        candidate = self.tables[source][k][l] + added

        if candidate > self.tables[table][i][j] + TOLERANCE:
            self.tables[table][i][j] = candidate
            self.pointers[cell] = previous

    def search(self) -> float:
        """FillTables: the score of the best alignment, and the backpointers."""

        self.pointers.clear()
        self.tables.clear()

        n, m = self.x.n, self.y.n
        end = (n + 1, m + 1)
        x_sources, y_sources = self.x.sources(), self.y.sources()

        self.tables.update(
            {
                table: [[-math.inf] * (m + 2) for _ in range(n + 2)]
                for table in TABLES
            }
        )
        self.tables[M][0][0] = 0.0

        source: TableID

        for i in range(n + 2):
            for j in range(m + 2):
                if (1 <= i <= n and 1 <= j <= m) or (i, j) == end:  # match
                    c = 0.0 if (i, j) == end else self.scores.substitution(self.x.states[i], self.y.states[j])

                    for k, l, source in product(x_sources[i], y_sources[j], TABLES):
                        added = self.x.weights[k, i] + self.y.weights[l, j] + c

                        self._try_move((M, i, j), (source, k, l), added)

                if 1 <= i <= n and j <= m:  # x_i against a gap
                    for k, source in product(x_sources[i], TABLES):
                        gap = self.scores.gap_extend if source == GX else self.scores.gap_open

                        self._try_move((GX, i, j), (source, k, j), self.x.weights[k, i] - gap)

                if 1 <= j <= m and i <= n:  # y_j against a gap
                    for l, source in product(y_sources[j], TABLES):
                        gap = self.scores.gap_extend if source == GY else self.scores.gap_open

                        self._try_move((GY, i, j), (source, i, l), self.y.weights[l, j] - gap)

        self.score = self.tables[M][n + 1][m + 1]

        return self.score

    def align(self) -> Alignment:
        """Traceback: the columns, the used edges and the jumped-over vertices."""

        self.alignment = Alignment()  # a new one, so that earlier results stay as they are

        columns = self.alignment.columns  # collected from the end, and reversed at the end
        cell: Cell = (M, self.x.n + 1, self.y.n + 1)

        while cell != (M, 0, 0):
            table, i, j = cell
            cell = self.pointers[cell]
            source, k, l = cell

            if table != GY:
                self.alignment.used_x.add((k, i))

            if table != GX:
                self.alignment.used_y.add((l, j))

            for a in range(i - 1, k, -1):
                columns.append((a, None))
                self.alignment.jumped_x.add(a)

            for b in range(j - 1, l, -1):
                columns.append((None, b))
                self.alignment.jumped_y.add(b)

            if cell != (M, 0, 0):
                columns.append((None if source == GY else k, None if source == GX else l))

        columns.reverse()

        return self.alignment

    def graph(self) -> Graph:
        """BuildParent: the graph Z, with one vertex per column."""
        columns = self.alignment.columns

        end = len(columns) + 1
        x_column, y_column = {0: 0, self.x.n + 1: end}, {0: 0, self.y.n + 1: end}  # phi_X and phi_Y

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

            x_states = self.x.states[a] if a is not None else frozenset()
            y_states = self.y.states[b] if b is not None else frozenset()
            z.states.append(x_states & y_states or x_states | y_states)

            if a in self.alignment.jumped_x:
                z.ages.append(self.x.ages[a] + 1)

            elif b in self.alignment.jumped_y:
                z.ages.append(self.y.ages[b] + 1)

            else:
                z.ages.append(0)

        z.states.append(frozenset())
        z.ages.append(0)

        for child, column, used in (  # the children's edges
            (self.x, x_column, self.alignment.used_x),
            (self.y, y_column, self.alignment.used_y),
        ):
            for (k, i), weight in child.weights.items():
                u, v = column[k], column[i]

                if (u, v) in z.weights:
                    continue

                if z.ages[u] == z.ages[v] and (z.ages[u] > 0 or (k, i) in used):
                    z.weights[u, v] = 0.0
                else:
                    z.weights[u, v] = weight + self.scores.unused

        for t, ((a, b), (c, d)) in enumerate(pairwise(columns), 2):  # new edges
            if (b is None and c is None) or (a is None and d is None):
                z.weights[t - 1, t] = 0.0

        return z

    def complete(self) -> Results:
        self.search()
        self.align()
        self.graph()

        return Results(
            source=(self.x, self.y), scores=self.scores,
            parent=self.z, score=self.score, alignment=self.alignment
        )


def complete(x: Graph, y: Graph, scores: Scores) -> Results:
    return Engine(scores=scores, x=x, y=y).complete()
