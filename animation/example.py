# example.py

"""The two alignments that the scenes follow, computed by pagan_step.py.

First A = ACGGTG with B = ACCG, which opens a gap. Then their parent graph with
C = GCTG, which jumps over two vertices of the parent.
"""

from dataclasses import dataclass

import pagan_step as step


@dataclass
class Run:
    X: step.Graph
    Y: step.Graph

    def __post_init__(self):
        self.value, self.back = step.fill_tables(self.X, self.Y)
        self.end = ("M", self.X.n + 1, self.Y.n + 1)
        self.path = step.traceback(self.back, self.end)
        self.columns = step.read_columns(self.path)
        self.Z = step.build_parent(self.X, self.Y, self.path, self.columns)
        self.score = self.value[self.end]


SEQ_A, SEQ_B, SEQ_C, SEQ_D = "ACGGTG", "ACCG", "GCTG", "GCGATG"

FIRST = Run(step.plain(SEQ_A), step.plain(SEQ_B))
PARENT = FIRST.Z
SECOND = Run(PARENT, step.plain(SEQ_C))

ROWS_AB = step.leaf_rows({"A": SEQ_A}, {"B": SEQ_B}, FIRST.columns)
ROWS_ABC = step.leaf_rows(ROWS_AB, {"C": SEQ_C}, SECOND.columns)
