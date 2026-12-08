# 02_pairwise_protein.py

"""Align two proteins, with fixed scores and with the scores of the paper.

The scores of the paper depend on how far apart the two sequences are: the
distance is the expected number of substitutions per site between them. For
proteins they come from the WAG model, with PAGAN's gap parameters.

Run from the repository root:  python -m examples.02_pairwise_protein
"""

from pagan.graph import Graph
from pagan.score import AMINO_ACIDS, Scores, fixed_protein_scores, evolutionary_protein_scores
from pagan.alignment import complete
from pagan.utils import leaf_rows


def align(x_sequence: str, y_sequence: str, scores: Scores) -> None:
    x = Graph.plain(x_sequence, AMINO_ACIDS)
    y = Graph.plain(y_sequence, AMINO_ACIDS)

    result = complete((x, y), scores=scores)
    rows = leaf_rows({"x": x_sequence}, {"y": y_sequence}, result.alignment.columns)

    print(f"  score {result.score:.3f}, gap open {scores.gap_open:.3f}, gap extend {scores.gap_extend:.3f}")

    for name, row in rows.items():
        print(f"    {name}  {row}")


def main() -> None:
    x_sequence = "MKTAYIAKQRQISFVKSHFSRQ"
    y_sequence = "MKTAYLAKQRISFVRSHFSRQ"

    print("Fixed scores, where every mismatch costs the same:")
    align(x_sequence, y_sequence, fixed_protein_scores())

    # The further apart the sequences are, the cheaper a gap and a mismatch.
    for distance in (0.1, 0.5, 1.0):
        print(f"Scores of the paper at distance {distance}:")
        align(x_sequence, y_sequence, evolutionary_protein_scores(distance))


if __name__ == "__main__":
    main()
