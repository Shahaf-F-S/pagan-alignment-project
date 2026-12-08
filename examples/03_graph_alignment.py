# 03_graph_alignment.py

"""Align a graph with a sequence: Figure 1 of the paper, step by step.

Aligning two graphs gives a parent graph, which can itself be aligned again.
Here A and B are aligned first, and their parent is then aligned with C. The
parent keeps the characters that only one child has as a path that can be
jumped over, so a later alignment can choose whether to match them.

Run from the repository root:  python -m examples.03_graph_alignment
"""

from pagan.graph import Graph
from pagan.score import BASES, fixed_bases_scores
from pagan.alignment import complete
from pagan.utils import leaf_rows


def show(title: str, graph: Graph) -> None:
    """The vertices of a graph, with their states and ages, and its edges."""
    print(f"{title}:")

    for v, (states, age) in enumerate(zip(graph.states, graph.ages)):
        name = "start" if v == 0 else "end" if v == graph.n + 1 else "".join(sorted(states))
        print(f"  vertex {v}: {name:5}  age {age}")

    for (k, i), weight in sorted(graph.weights.items()):
        jump = "  (jumps over a vertex)" if i > k + 1 else ""
        print(f"  edge {k} -> {i}: weight {weight}{jump}")


def main() -> None:
    sequences = {"A": "ACGGTG", "B": "ACCG", "C": "GCTG"}
    scores = fixed_bases_scores()

    a, b, c = (Graph.plain(sequence, BASES) for sequence in sequences.values())

    # Step 1: A with B. The parent has a vertex for every column of the alignment.
    ab = complete((a, b), scores=scores)
    ab_rows = leaf_rows({"A": sequences["A"]}, {"B": sequences["B"]}, ab.alignment.columns)

    show("Parent of A and B", ab.parent)

    # Step 2: the parent of A and B with C. The rows of A and B get the new gaps.
    abc = complete((ab.parent, c), scores=scores)
    rows = leaf_rows(ab_rows, {"C": sequences["C"]}, abc.alignment.columns)

    print("Alignment of A, B and C:")

    for name, row in rows.items():
        print(f"  {name}  {row}")

    # Vertices that this alignment jumped over get older; see the ages of the root.
    show("Root", abc.parent)


if __name__ == "__main__":
    main()
