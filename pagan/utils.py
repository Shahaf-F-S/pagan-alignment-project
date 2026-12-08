# utils.py

from typing import Iterable, Mapping
from collections import Counter, deque

from pagan.score import BASES
from pagan.types import Column


__all__ = [
    'frequencies',
    'leaf_rows'
]


def frequencies(sequences: Iterable[str]) -> dict[str, float]:
    """How often each base occurs in the sequences, as PAGAN estimates q."""
    counts = Counter("".join(sequences).upper())
    total = sum(counts[base] for base in BASES)

    if not total:
        raise ValueError("the sequences contain no bases")

    return {base: counts[base] / total for base in BASES}


def leaf_rows(
    x_rows: Mapping[str, str], y_rows: Mapping[str, str], columns: deque[Column]
) -> dict[str, str]:
    """The multiple alignment of the leaves below the parent (Section 8)."""
    rows = {}

    for side, child_rows in enumerate((x_rows, y_rows)):
        for name, row in child_rows.items():
            vertices = (column[side] for column in columns)
            rows[name] = "".join("-" if v is None else row[v - 1] for v in vertices)

    return rows
