# tree.py

import re
from dataclasses import dataclass, field


__all__ = [
    'Tree',
    'Branches'
]


@dataclass
class Tree:
    """A node of the guide tree, with everything below it. Leaves have no children."""

    name: str = ""
    branch: float | None = None  # length of the branch to the parent
    children: list[Tree] = field(default_factory=list)

    def leaves(self) -> list[str]:
        if not self.children:
            return [self.name]

        return [name for child in self.children for name in child.leaves()]

    @classmethod
    def newick(cls, text: str) -> Tree:
        """The tree of a Newick text, such as ``((A:0.1,B:0.1):0.1,C:0.2);``."""
        text = re.sub(r"\[.*?]", "", text)  # comments

        node = cls()
        parents: list[Tree] = []

        for token in re.findall(r"[(),]|:[^(),:;]*|[^(),:;]+", text):
            if token in (",", ")") and not parents:
                raise ValueError("the parentheses of the tree do not match")

            if token == "(":
                parents.append(node)

            if token == ")":
                node = parents.pop()

                if len(node.children) != 2:
                    raise ValueError("the tree must be rooted, with two children at every inner node")

            elif token in ("(", ","):
                node = cls()
                parents[-1].children.append(node)

            elif token.startswith(":"):
                node.branch = float(token[1:])

            else:
                node.name = token.strip()

        if parents:
            raise ValueError("the parentheses of the tree do not match")

        return node


@dataclass(frozen=True)
class Branches:
    """PAGAN's changes to the branch lengths of a guide tree, with its defaults.

    A branch of length zero, or with no length, gets the length ``empty``, and a
    branch longer than ``longest`` is shortened to it. Leave either out with None.
    """

    empty: float | None = 0.001
    longest: float | None = 0.1

    def length(self, branch: float | None) -> float | None:
        """The length that the alignment uses for a branch of the tree."""
        if self.empty is not None and (branch is None or branch <= 0):
            branch = self.empty

        if self.longest is not None and branch is not None:
            branch = min(branch, self.longest)

        return branch
