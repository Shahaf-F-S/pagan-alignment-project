# 06_protein_alignment.py

"""Align many proteins along a guide tree.

Proteins work the same way as DNA, with the alphabet AMINO_ACIDS and protein
scores. One difference from DNA is optional: a parent vertex can keep any
number of amino acids, but PAGAN keeps at most two, chosen by the substitution
rates of the WAG model. max_states sets that limit; it is off by default.

Run from the repository root:  python -m examples.06_protein_alignment
"""

from pagan.tree import Tree
from pagan.score import AMINO_ACIDS, fixed_protein_scores, evolutionary_protein_scores
from pagan.alignment import MultipleResults, complete_tree


def show(title: str, results: MultipleResults) -> None:
    print(f"{title}:")

    for name, row in results.rows.items():
        print(f"  {name}  {row}")

    # The most amino acids that any vertex of the root graph keeps.
    root = results.steps[-1].parent
    print("  most states at a vertex of the root:", max(len(states) for states in root.states))


def main() -> None:
    sequences = {
        "A": "MKTAYIAKQRQISFVKSHFSRQ",
        "B": "MKTAFLAKQRISFVRSHFSRQ",
        "C": "MRTAWIAKERQISFVKNHFSRE",
        "D": "MKSAHIGKQRQLSFIKSHWSRQ",
    }

    tree = Tree.newick("((A:0.1,B:0.1):0.1,(C:0.2,D:0.15):0.1);")

    show("Fixed scores", complete_tree(tree, sequences, fixed_protein_scores(), AMINO_ACIDS))

    # evolutionary_protein_scores is already a function of the distance.
    show("Scores of the paper", complete_tree(tree, sequences, evolutionary_protein_scores, AMINO_ACIDS))

    # PAGAN's limit of two amino acids per vertex. Other options are given the
    # same way: a function that fixes them, and leaves the distance free.
    def pagan_scores(distance: float):
        return evolutionary_protein_scores(distance, max_states=2)

    show("Scores of the paper, at most two states", complete_tree(tree, sequences, pagan_scores, AMINO_ACIDS))


if __name__ == "__main__":
    main()
