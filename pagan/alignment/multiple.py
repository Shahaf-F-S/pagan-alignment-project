# multiple.py

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from pagan.constants import MIN_BRANCH
from pagan.graph import Graph
from pagan.score import Scores
from pagan.tree import Tree
from pagan.utils import leaf_rows
from pagan.alignment.engine import Results, complete


__all__ = [
    'MultipleResults',
    'complete_tree'
]


@dataclass(frozen=True, slots=True)
class MultipleResults:

    rows: dict[str, str]  # the multiple alignment
    steps: list[Results]  # one for every inner node of the tree, the root last


def complete_tree(
    tree: Tree,
    sequences: Mapping[str, str],
    scores: Scores | Callable[[float], Scores],
    alphabet: str
) -> MultipleResults:
    """Align the sequences along the guide tree, from its leaves to its root.

    ``scores`` are either the same for every step, or a function that gives the
    scores for the distance between the two graphs of a step.
    """
    if sorted(tree.leaves()) != sorted(sequences):
        raise ValueError("the tree and the sequences must have the same names")

    graphs = {name: Graph.plain(sequence, alphabet) for name, sequence in sequences.items()}
    steps: list[Results] = []

    def align(node: Tree) -> tuple[Graph, dict[str, str]]:
        if not node.children:
            return graphs[node.name], {node.name: sequences[node.name]}

        left, right = node.children
        (x, x_rows), (y, y_rows) = align(left), align(right)

        step = complete(x, y, scores if isinstance(scores, Scores) else scores(distance(left, right)))
        steps.append(step)

        return step.parent, leaf_rows(x_rows, y_rows, step.alignment.columns)

    _, rows = align(tree)

    return MultipleResults(rows={name: rows[name] for name in sequences}, steps=steps)


def distance(left: Tree, right: Tree) -> float:
    """The sum of the two branches to the parent."""
    if left.branch is None or right.branch is None:
        raise ValueError("these scores need a tree with branch lengths")

    # noinspection bad-argument-type
    return sum(child.branch if child.branch > 0 else MIN_BRANCH for child in (left, right))
