# 08_custom_scores.py

"""Change the scores, or bring your own scores and alphabet.

Every number of the scores is a parameter, and Scores itself can be built from
any table of pairs. The alignment only needs a score for every pair of
characters of the alphabet, and the costs of gaps and unused edges.

Run from the repository root:  python -m examples.08_custom_scores
"""

from functools import partial
from itertools import product

from pagan.graph import Graph
from pagan.tree import Tree
from pagan.utils import frequencies
from pagan.score import BASES, Scores, fixed_bases_scores, evolutionary_bases_scores
from pagan.alignment import MultipleResults, complete_tree


def show(title: str, results: MultipleResults) -> None:
    print(f"{title}:")

    for name, row in results.rows.items():
        print(f"  {name}  {row}")


def main() -> None:
    tree = Tree.newick("((A:0.1,B:0.1):0.1,C:0.2);")
    dna = {"A": "ACGTTGCAGGTACCA", "B": "ACGTTGCATACCA", "C": "ACGATGCAAGGTCCA"}

    show("Fixed scores, defaults", complete_tree(tree, dna, fixed_bases_scores(), BASES))

    # 1. Other numbers for the fixed scores: here gaps cost more.
    show("Fixed scores, expensive gaps", complete_tree(tree, dna, fixed_bases_scores(gap_open=6, gap_extend=2), BASES))

    # 2. Other parameters of the model of the paper: more transitions per
    # transversion (kappa) and more insertions and deletions (indel_rate).
    scores = partial(
        evolutionary_bases_scores,
        frequencies=frequencies(dna.values()), kappa=4.0, indel_rate=0.05
    )
    show("Scores of the paper, other parameters", complete_tree(tree, dna, scores, BASES))

    # 3. Any function of the distance: here the fixed scores, with gaps that
    # cost less between graphs that are further apart.
    def distant_gaps(distance: float) -> Scores:
        return fixed_bases_scores(gap_open=3 / (1 + 10 * distance))

    show("Gaps cheaper with distance", complete_tree(tree, dna, distant_gaps, BASES))

    # 4. Your own alphabet and scores: RNA, with a table of all pairs.
    rna_alphabet = "ACGU"
    pairs = {(a, b): 1.0 if a == b else -1.0 for a, b in product(rna_alphabet, repeat=2)}
    rna_scores = Scores(pairs, gap_open=2.0, gap_extend=0.5, unused=-1.0)

    rna = {"A": "ACGUUGCAGGUACCA", "B": "ACGUUGCAUACCA", "C": "ACGAUGCAAGGUCCA"}
    show("RNA, own scores", complete_tree(tree, rna, rna_scores, rna_alphabet))

    # A character outside the alphabet is an error, not silently dropped.
    try:
        Graph.plain("ACGN", BASES)

    except ValueError as error:
        print("Graph.plain('ACGN', BASES):", error)


if __name__ == "__main__":
    main()
