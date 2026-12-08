# multiple.py

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from pagan.graph import Graph
from pagan.score import Scores
from pagan.tree import Tree, Branches
from pagan.utils import leaf_rows
from pagan.alignment.engine import PAGAN, complete
from pagan.alignment.pruning import Pruning


__all__ = [
    'MultipleResults',
    'complete_tree'
]


@dataclass(frozen=True, slots=True)
class MultipleResults:

    rows: dict[str, str]  # the multiple alignment
    steps: list[PAGAN]  # one for every inner node of the tree, the root last


def complete_tree(
    tree: Tree,
    sequences: Mapping[str, str],
    scores: Scores | Callable[[float], Scores],
    alphabet: str,
    pruning: Pruning | None = None,
    branches: Branches | None = None
) -> MultipleResults:
    """Align the sequences along the guide tree, from its leaves to its root.

    ``scores`` are either the same for every step, or a function that gives the
    scores for the distance between the two graphs of a step. With ``branches``,
    the branch lengths of the tree are changed as PAGAN does, and with ``pruning``
    the parents forget old edges and fragments as PAGAN does.
    """
    if sorted(tree.leaves()) != sorted(sequences):
        raise ValueError("the tree and the sequences must have the same names")

    graphs = {name: Graph.plain(sequence, alphabet) for name, sequence in sequences.items()}
    steps: list[PAGAN] = []

    def align(node: Tree) -> tuple[Graph, dict[str, str]]:
        if not node.children:
            return graphs[node.name], {node.name: sequences[node.name]}

        left, right = node.children
        (x, x_rows), (y, y_rows) = align(left), align(right)

        lengths = branch_length(left, branches), branch_length(right, branches)

        step_scores = scores if isinstance(scores, Scores) else scores(distance(*lengths))
        step = complete(
            (x, y), scores=step_scores,
            pruning=pruning, branches=(lengths[0] or 0.0, lengths[1] or 0.0)
        )
        steps.append(step)

        return step.parent, leaf_rows(x_rows, y_rows, step.alignment.columns)

    _, rows = align(tree)

    return MultipleResults(rows={name: rows[name] for name in sequences}, steps=steps)


def distance(left: float | None, right: float | None) -> float:
    """The sum of the two branches to the parent."""
    if left is None or right is None:
        raise ValueError("these scores need a tree with branch lengths")

    return left + right


def branch_length(node: Tree, branches: Branches | None) -> float | None:
    """The branch from the node to its parent, changed by the branch rules if given."""
    return node.branch if branches is None else branches.length(node.branch)
