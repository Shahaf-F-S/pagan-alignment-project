# engine.py

import math
from dataclasses import dataclass
from typing import Iterable

from itertools import product, pairwise

from pagan.constants import TOLERANCE, TABLES, M, GX, GY
from pagan.types import Cell, TableID, Table
from pagan.graph import Graph, Usage
from pagan.score import Scores
from pagan.alignment.alignment import Alignment
from pagan.alignment.pruning import Pruning


__all__ = [
    'RunPAGAN',
    'complete',
    'PAGAN',
    'SearchState',
    'AlignmentState',
    'RunPGANResults'
]


@dataclass(frozen=True, slots=True)
class PAGAN:

    source: tuple[Graph, Graph]
    scores: Scores
    parent: Graph
    alignment: Alignment
    tables: dict[TableID, Table]
    pointers: dict[Cell, Cell]
    pruning: Pruning | None = None
    branches: tuple[float, float] = (0.0, 0.0)

    @property
    def score(self) -> float:
        return self.tables[M][self.source[0].n + 1][self.source[1].n + 1]

    @property
    def search_data(self) -> dict[str, ...]:
        return dict(
            source=self.source, scores=self.scores,
            tables=self.tables, pointers=self.pointers,
        )

    @property
    def align_data(self) -> dict[str, ...]:
        return dict(
            source=self.source, pointers=self.pointers,
            alignment=self.alignment
        )

    @property
    def parent_data(self) -> dict[str, ...]:
        return dict(
            source=self.source, out=self.parent,
            scores=self.scores, alignment=self.alignment,
            pruning=self.pruning, branches=self.branches
        )


@dataclass(slots=True, frozen=True)
class SearchState:

    source: tuple[Graph, Graph]
    scores: Scores
    tables: dict[TableID, Table]
    pointers: dict[Cell, Cell]
    current: tuple[int, int]

    @property
    def is_done(self) -> bool:
        return self.current == (self.source[0].n + 1, self.source[1].n + 1)

    @property
    def score(self) -> float:
        if not self.is_done:
            raise ValueError('`score` cannot be defined before the computation is done.')

        return self.tables[M][self.source[0].n + 1][self.source[1].n + 1]


@dataclass
class AlignmentState:

    source: tuple[Graph, Graph]
    alignment: Alignment
    pointers: dict[Cell, Cell]
    current: tuple[int, int]

    @property
    def is_done(self) -> bool:
        return self.current == (0, 0)


@dataclass
class RunPAGAN:

    @staticmethod
    def _update_greater(
        tables: dict[TableID, Table],
        pointers: dict[Cell, Cell],
        current: Cell,
        previous: Cell,
        added: float
    ) -> bool:
        (table, i, j), (source, k, l) = current, previous
        candidate = tables[source][k][l] + added

        if candidate > tables[table][i][j] + TOLERANCE:
            tables[table][i][j] = candidate
            pointers[current] = previous

            return True

        else:
            return False

    @classmethod
    def search(
        cls,
        source: tuple[Graph, Graph], *,
        scores: Scores,
        tables: dict[TableID, Table] | None = None,
        pointers: dict[Cell, Cell] | None = None,
        row: int = 0,
        column: int = 0
    ) -> Iterable[SearchState]:

        tables = {} if tables is None else tables
        pointers = {} if pointers is None else pointers
        x, y = source

        n, m = x.n, y.n
        end = (n + 1, m + 1)
        x_sources, y_sources = x.sources(), y.sources()

        tables.update(
            {
                table: [[-math.inf] * (m + 2) for _ in range(n + 2)]
                for table in TABLES
            }
        )

        if (row, column) == (0, 0):
            tables[M][0][0] = 0.0

        source: TableID

        for i in range(row, n + 2):
            for j in range(column, m + 2):
                if (1 <= i <= n and 1 <= j <= m) or (i, j) == end:  # match
                    c = 0.0 if (i, j) == end else scores.substitution(x.states[i], y.states[j])

                    for k, l, source in product(x_sources[i], y_sources[j], TABLES):
                        added = x.weights[k, i] + y.weights[l, j] + c

                        cls._update_greater(
                            tables, pointers,
                            (M, i, j), (source, k, l),
                            added
                        )

                if 1 <= i <= n and j <= m:  # x_i against a gap
                    for k, source in product(x_sources[i], TABLES):
                        gap = scores.gap_extend if source == GX else scores.gap_open

                        cls._update_greater(
                            tables, pointers,
                            (GX, i, j), (source, k, j),
                            x.weights[k, i] - gap
                        )

                if 1 <= j <= m and i <= n:  # y_j against a gap
                    for l, source in product(y_sources[j], TABLES):
                        gap = scores.gap_extend if source == GY else scores.gap_open

                        cls._update_greater(
                            tables, pointers,
                            (GY, i, j), (source, i, l),
                            y.weights[l, j] - gap
                        )

                yield SearchState(
                    source=(x, y), scores=scores,
                    tables=tables, pointers=pointers,
                    current=(i, j)
                )

        yield SearchState(
            source=(x, y), scores=scores,
            tables=tables, pointers=pointers,
            current=(n + 1, m + 1)
        )

    @staticmethod
    def align(
        source: tuple[Graph, Graph], *,
        pointers: dict[Cell, Cell],
        alignment: Alignment | None = None,
        current: Cell | None = None
    ) -> Iterable[AlignmentState]:
        """Traceback: the columns, the used edges and the jumped-over vertices."""

        alignment = alignment or Alignment()
        columns = alignment.columns  # collected from the end in reverse.

        x, y = source
        cell: Cell = current or (M, x.n + 1, y.n + 1)

        while cell != (M, 0, 0):
            table, i, j = cell
            cell = pointers[cell]
            source, k, l = cell

            if table != GY:
                alignment.used_x.add((k, i))

            if table != GX:
                alignment.used_y.add((l, j))

            for a in range(i - 1, k, -1):
                columns.appendleft((a, None))
                alignment.jumped_x.add(a)

            for b in range(j - 1, l, -1):
                columns.appendleft((None, b))
                alignment.jumped_y.add(b)

            if cell != (M, 0, 0):
                columns.appendleft(
                    (None if source == GY else k, None if source == GX else l)
                )

            yield AlignmentState(
                source=(x, y), pointers=pointers,
                alignment=alignment, current=(cell[1], cell[2])
            )

    @staticmethod
    def parent(
        source: tuple[Graph, Graph], *,
        out: Graph | None = None,
        scores: Scores,
        alignment: Alignment,
        pruning: Pruning | None = None,  # PAGAN's rules for forgetting old edges and fragments
        branches: tuple[float, float] = (0.0, 0.0)  # of x and y to their parent, for the pruning
    ) -> Graph:
        """BuildParent: the graph Z, with one vertex per column."""

        columns = alignment.columns
        x, y = source

        end = len(columns) + 1
        x_column, y_column = {0: 0, x.n + 1: end}, {0: 0, y.n + 1: end}  # phi_X and phi_Y

        z = out or Graph()

        if z.n > -2:
            raise ValueError('`out` must be an empty graph.')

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
            z.states.append(scores.parent_states(x_states, y_states))

            if a in alignment.jumped_x:
                z.ages.append(x.ages[a] + 1)

            elif b in alignment.jumped_y:
                z.ages.append(y.ages[b] + 1)

            else:
                z.ages.append(0)

        z.states.append(frozenset())
        z.ages.append(0)

        for child, column, used, branch in (  # the children's edges
            (x, x_column, alignment.used_x, branches[0]),
            (y, y_column, alignment.used_y, branches[1]),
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

                if pruning is not None and not pruning.keeps(usage):
                    continue

                z.usage[u, v] = usage

                if z.ages[u] == z.ages[v] and (z.ages[u] > 0 or (k, i) in used):
                    z.weights[u, v] = 0.0

                else:
                    z.weights[u, v] = weight + scores.unused

        for t, ((a, b), (c, d)) in enumerate(pairwise(columns), 2):  # new edges
            # noinspection unreachable-code
            if (b is None and c is None) or (a is None and d is None):
                z.weights[t - 1, t] = 0.0

        if pruning is not None:
            pruning.cut_fragments(z, alignment)

        return z

    @staticmethod
    def load_pagan(pagan: PAGAN) -> RunPGANResults:
        return RunPGANResults(pagan)

    @staticmethod
    def load_data(
        source: tuple[Graph, Graph], *,
        scores: Scores,
        pruning: Pruning | None = None,
        branches: tuple[float, float] = (0.0, 0.0)
    ) -> RunPGANResults:
        return RunPGANResults.load(
            source=source, scores=scores,
            pruning=pruning, branches=branches
        )


@dataclass(slots=True, frozen=True)
class RunPGANResults:

    pagan: PAGAN

    def search(self) -> Iterable[SearchState]:
        yield from RunPAGAN.search(**self.pagan.search_data)

    def align(self) -> Iterable[AlignmentState]:
        yield from RunPAGAN.align(**self.pagan.align_data)

    def parent(self) -> Graph:
        return RunPAGAN.parent(**self.pagan.parent_data)

    def complete_search(self):
        for _ in self.search():
            pass

    def complete_align(self):
        for _ in self.align():
            pass

    def complete(self):
        self.complete_search()
        self.complete_align()
        self.parent()

    @classmethod
    def load(
        cls,
        source: tuple[Graph, Graph], *,
        scores: Scores,
        pruning: Pruning | None = None,
        branches: tuple[float, float] = (0.0, 0.0)
    ) -> RunPGANResults:
        pagan = PAGAN(
            source, scores=scores,
            pruning=pruning, branches=branches,
            tables={}, pointers={},
            parent=Graph(), alignment=Alignment()
        )

        return cls(pagan)


def complete(
    source: tuple[Graph, Graph], *,
    scores: Scores,
    pruning: Pruning | None = None,
    branches: tuple[float, float] = (0.0, 0.0)
) -> PAGAN:
    runner = RunPAGAN.load_data(
        source=source, scores=scores,
        pruning=pruning, branches=branches
    )
    runner.complete()

    return runner.pagan
