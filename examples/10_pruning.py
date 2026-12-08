# 10_pruning.py

"""Let the graphs forget old edges and confirmed insertions, if you choose to.

Without pruning, a parent graph keeps every edge of its children, so the graphs
only grow on the way to the root. PAGAN forgets the past with two rules, which
Pruning applies; they are off unless you pass it, and every number can be
changed:

* An edge that went unused in more than max_unused alignments in a row (10),
  or over more than max_unused_length of branch length (0.5), is dropped.
* A fragment that was jumped over in more than max_skips alignments (5),
  between matched characters, is taken to be an insertion, and its edges are
  deleted. Its characters stay in the graph, and later alignments jump them.

Here one sequence has an insertion, GGGG, that none of the others have, and the
tree adds the other sequences one at a time, so every step jumps the insertion.

Run from the repository root:  python -m examples.10_pruning
"""

import math

from pagan.graph import Graph
from pagan.tree import Tree
from pagan.score import BASES, fixed_bases_scores
from pagan.alignment import Pruning, MultipleResults, complete_tree


def edges_into_insertion(graph: Graph) -> int:
    """The edges that lead into or out of the vertices that were jumped over.

    At step 1 the insertion is aligned with gaps, not jumped, so it shows from step 2.
    """
    jumped = {v for v, age in enumerate(graph.ages) if age > 0}

    return sum((k in jumped) != (i in jumped) for k, i in graph.weights)


def show(title: str, results: MultipleResults) -> None:
    print(f"{title}:")
    print(
        "  edges of each parent:         ",
        " ".join(f"{len(step.parent.weights):2}" for step in results.steps)
    )
    print(
        "  of them, into the insertion:  ",
        " ".join(f"{edges_into_insertion(step.parent):2}" for step in results.steps)
    )


def main() -> None:
    core = "ACGTTGCAAC"
    sequences = {"s0": core[:5] + "GGGG" + core[5:]} | {f"s{k}": core for k in range(1, 12)}

    newick = "s0"

    for k in range(1, 12):
        newick = f"({newick}:0.05,s{k}:0.05)"

    tree = Tree.newick(newick + ";")
    scores = fixed_bases_scores()

    without = complete_tree(tree, sequences, scores, BASES)
    show("Without pruning", without)

    # The insertion is jumped at steps 2, 3, ..., so after its sixth jump, more
    # than five, its edges are deleted.
    show("Pruning()", complete_tree(tree, sequences, scores, BASES, pruning=Pruning()))

    # Other numbers: a stricter rule for fragments.
    show("Pruning(max_skips=2)", complete_tree(tree, sequences, scores, BASES, pruning=Pruning(max_skips=2)))

    # A rule with no limit is off: here only the rule for unused edges is left,
    # and its edges into the insertion go unused once too often at step 5.
    only_unused = Pruning(max_unused=3, max_unused_length=math.inf, max_skips=math.inf)
    show("Pruning(max_unused=3), no other rules", complete_tree(tree, sequences, scores, BASES, pruning=only_unused))

    # The rows are the same: the pruning makes the graphs smaller, not different.
    pruned = complete_tree(tree, sequences, scores, BASES, pruning=Pruning())
    print("same rows with and without pruning:", pruned.rows == without.rows)
    print("  s0 ", pruned.rows["s0"])
    print("  s1 ", pruned.rows["s1"])


if __name__ == "__main__":
    main()
