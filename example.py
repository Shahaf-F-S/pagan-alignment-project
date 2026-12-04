
from pagan.graph import Graph
from pagan.utils import frequencies, leaf_rows
from pagan.score import (
    AMINO_ACIDS, BASES, Scores,
    fixed_bases_scores, evolutionary_bases_scores,
    fixed_protein_scores, evolutionary_protein_scores
)
from pagan.alignment import complete


def show(name: str, sequences: dict[str, str], scores: Scores, alphabet: str = BASES) -> None:
    """Align the sequences along the tree ((A, B), C), and print the result."""
    a, b, c = (Graph.plain(sequence, alphabet) for sequence in sequences.values())

    ab = complete(a, b, scores=scores)
    abc = complete(ab.parent, c, scores=scores)

    rows = leaf_rows({"A": sequences["A"]}, {"B": sequences["B"]}, ab.alignment.columns)
    rows = leaf_rows(rows, {"C": sequences["C"]}, abc.alignment.columns)

    print(f"{name}: A with B {ab.score:.3f}, then C {abc.score:.3f}")
    print("\n".join(f"  {leaf}  {row}" for leaf, row in rows.items()))


def main() -> None:
    """DNA and protein, each with both scorings."""
    distance = 2 * 0.1  # every branch of the tree is 0.1

    dna = {"A": "ACGGTG", "B": "ACCG", "C": "GCTG"}  # Fig. 1 of the paper

    show("DNA, fixed scores", dna, fixed_bases_scores())
    show("DNA, scores of the paper", dna, evolutionary_bases_scores(distance, frequencies(dna.values())))

    protein = {"A": "MKTAYIAKQR", "B": "MKTIAKQR", "C": "MRTVAKER"}

    show("Protein, fixed scores", protein, fixed_protein_scores(), AMINO_ACIDS)
    show("Protein, scores of the paper", protein, evolutionary_protein_scores(distance), AMINO_ACIDS)


if __name__ == "__main__":
    main()
