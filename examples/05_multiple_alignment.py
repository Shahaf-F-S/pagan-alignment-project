# 05_multiple_alignment.py

"""Align many DNA sequences along a guide tree.

complete_tree aligns the sequences from the leaves of the tree to its root, as
PAGAN does: at every inner node, the graphs of its two children are aligned,
and their parent graph goes up the tree.

Run from the repository root:  python -m examples.05_multiple_alignment
"""

from functools import partial

from pagan.tree import Tree
from pagan.utils import frequencies
from pagan.score import BASES, fixed_bases_scores, evolutionary_bases_scores
from pagan.alignment import MultipleResults, complete_tree


def show(title: str, results: MultipleResults) -> None:
    print(f"{title}:")

    for name, row in results.rows.items():  # in the order of the input
        print(f"  {name}  {row}")

    # One step for every inner node of the tree, the root last.
    print("  scores of the steps:", ", ".join(f"{step.score:.2f}" for step in results.steps))


def main() -> None:
    sequences = {
        "A": "ACGTTGCAGGTACCA",
        "B": "ACGTTGCAGTACCA",
        "C": "ACGATGCAAGGTACGA",
        "D": "ACGATGCAGGTCA",
    }

    # A tree from Newick text. It must be rooted, with two children at every inner node.
    tree = Tree.newick("((A:0.1,B:0.1):0.05,(C:0.15,D:0.1):0.05);")

    # The same tree, built in code.
    same_tree = Tree(children=[
        Tree(children=[Tree("A", 0.1), Tree("B", 0.1)], branch=0.05),
        Tree(children=[Tree("C", 0.15), Tree("D", 0.1)], branch=0.05),
    ])

    assert tree == same_tree

    # Fixed scores are the same at every step; the branch lengths are not used.
    show("Fixed scores", complete_tree(tree, sequences, fixed_bases_scores(), BASES))

    # The scores of the paper depend on the distance between the two graphs of a
    # step: the sum of their two branches. So complete_tree is given a function
    # of the distance, and calls it at every step. The base frequencies are
    # estimated from the sequences, as PAGAN does.
    scores = partial(evolutionary_bases_scores, frequencies=frequencies(sequences.values()))

    show("Scores of the paper", complete_tree(tree, sequences, scores, BASES))


if __name__ == "__main__":
    main()
