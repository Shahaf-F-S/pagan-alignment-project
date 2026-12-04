
from pagan.graph import Graph
from pagan.utils import frequencies, leaf_rows
from pagan.score import fixed_scores, evolutionary_scores
from pagan.alignment import complete


def main() -> None:
    """Fig. 1 of the paper: the tree ((A, B), C), with both scorings."""
    sequences = {"A": "ACGGTG", "B": "ACCG", "C": "GCTG"}

    branch = 0.1  # every branch of the tree

    a, b, c = map(Graph.plain, sequences.values())
    freq = frequencies(sequences.values())

    for name, scores in (
        ("Fixed scores", fixed_scores()),
        ("Scores of the paper", evolutionary_scores(2 * branch, freq)),
    ):
        ab = complete(a, b, scores=scores)
        abc = complete(ab.parent, c, scores=scores)

        rows = leaf_rows({"A": sequences["A"]}, {"B": sequences["B"]}, ab.alignment.columns)
        rows = leaf_rows(rows, {"C": sequences["C"]}, abc.alignment.columns)

        print(f"{name}: A with B {ab.score:.3f}, then C {abc.score:.3f}")
        print("\n".join(f"  {leaf}  {row}" for leaf, row in rows.items()))


if __name__ == "__main__":
    main()
