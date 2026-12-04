# example.py

from functools import partial

from pagan.tree import Tree
from pagan.utils import frequencies
from pagan.score import (
    AMINO_ACIDS, BASES,
    fixed_bases_scores, evolutionary_bases_scores,
    fixed_protein_scores, evolutionary_protein_scores
)
from pagan.alignment import MultipleResults, complete_tree


def show(name: str, results: MultipleResults) -> None:
    print(f"{name}:", ", ".join(f"{step.score:.3f}" for step in results.steps))

    for leaf, row in results.rows.items():
        print(f"  {leaf}  {row}")


def main() -> None:
    """DNA and protein, each with both scorings."""
    tree = Tree.newick("((A:0.1,B:0.1):0.1,C:0.1);")

    dna = {"A": "ACGGTG", "B": "ACCG", "C": "GCTG"}  # Fig. 1 of the paper
    dna_scores = partial(evolutionary_bases_scores, frequencies=frequencies(dna.values()))

    show("DNA, fixed scores", complete_tree(tree, dna, fixed_bases_scores(), BASES))
    show("DNA, scores of the paper", complete_tree(tree, dna, dna_scores, BASES))

    protein = {"A": "MKTAYIAKQR", "B": "MKTIAKQR", "C": "MRTVAKER"}

    show("Protein, fixed scores", complete_tree(tree, protein, fixed_protein_scores(), AMINO_ACIDS))
    show("Protein, scores of the paper", complete_tree(tree, protein, evolutionary_protein_scores, AMINO_ACIDS))


if __name__ == "__main__":
    main()
