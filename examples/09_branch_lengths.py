# 09_branch_lengths.py

"""Change the branch lengths of the guide tree as PAGAN does, if you choose to.

The scores of the paper need a positive distance at every step, so a tree with
a branch of length zero, or with no length, cannot be used with them as it is.
PAGAN gives such branches a short length (0.001), and shortens long branches
to 0.1. Branches applies these rules; they are off unless you pass it, and
both numbers can be changed, or left out with None.

Run from the repository root:  python -m examples.09_branch_lengths
"""

from functools import partial

from pagan.tree import Tree, Branches
from pagan.utils import frequencies
from pagan.score import BASES, fixed_bases_scores, evolutionary_bases_scores
from pagan.alignment import MultipleResults, complete_tree


def show(title: str, results: MultipleResults) -> None:
    print(f"{title}:")

    for name, row in results.rows.items():
        print(f"  {name}  {row}")

    # The two branch lengths that each step used, the root last.
    print("  branches of the steps:", ", ".join(f"{x:g} + {y:g}" for x, y in (step.branches for step in results.steps)))


def main() -> None:
    sequences = {"A": "ACGTTGCAGGTA", "B": "ACGTTGCAGTA", "C": "ACGATGCAAGGTA", "D": "ACGTGCAGGTA"}

    # A has a branch of length zero, B none at all, and D a long one.
    tree = Tree.newick("((A:0,B):0.3,(C:0.02,D:0.5):0.1);")

    print("What Branches() does to some lengths:")

    for length in (None, 0.0, 0.02, 0.1, 0.5):
        print(f"  {length} -> {Branches().length(length)}")

    # Fixed scores do not use the lengths, so any tree works with them.
    show("Fixed scores", complete_tree(tree, sequences, fixed_bases_scores(), BASES))

    # The scores of the paper cannot use this tree as it is.
    scores = partial(evolutionary_bases_scores, frequencies=frequencies(sequences.values()))

    try:
        complete_tree(tree, sequences, scores, BASES)

    except ValueError as error:
        print("Scores of the paper, the tree as it is:", error)

    # PAGAN's rules, with its numbers.
    show("Scores of the paper, Branches()", complete_tree(tree, sequences, scores, BASES, branches=Branches()))

    # Other numbers, and no shortening of long branches.
    show(
        "Scores of the paper, Branches(empty=0.01, longest=None)",
        complete_tree(tree, sequences, scores, BASES, branches=Branches(empty=0.01, longest=None))
    )


if __name__ == "__main__":
    main()
