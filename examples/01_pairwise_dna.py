# 01_pairwise_dna.py

"""Align two DNA sequences.

The simplest use of the package: make a graph of each sequence, align the two
graphs, and read the alignment from its columns.

Run from the repository root:  python -m examples.01_pairwise_dna
"""

from pagan.graph import Graph
from pagan.score import BASES, fixed_bases_scores
from pagan.alignment import complete
from pagan.utils import leaf_rows


def main() -> None:
    x_sequence, y_sequence = "ACGGTG", "ACCG"

    # A sequence becomes a graph with one vertex per base, in a line. Vertex 0 is
    # the start, vertex 1 the first base, and vertex n + 1 the end.
    x = Graph.plain(x_sequence, BASES)
    y = Graph.plain(y_sequence, BASES)

    # The fixed scores of Section 3: 2 for a match, 0 for a transition, -1 for a
    # transversion, and a gap costs 3 to open and 1 to extend.
    result = complete((x, y), scores=fixed_bases_scores())

    print("score:", result.score)

    # Every column pairs a vertex of x with a vertex of y, and None is a gap.
    print("columns:", list(result.alignment.columns))

    # leaf_rows turns the columns into the rows of the alignment.
    rows = leaf_rows({"x": x_sequence}, {"y": y_sequence}, result.alignment.columns)

    for name, row in rows.items():
        print(f"  {name}  {row}")


if __name__ == "__main__":
    main()
