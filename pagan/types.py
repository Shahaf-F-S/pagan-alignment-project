# types.py

from pagan.constants import TableID


__all__ = [
    'TableID',
    'Edge',
    'Cell',
    'Column',
    'States',
    'Tables',
    'Table'
]


type Table = list[list[float]]
type Tables = dict[TableID, Table]
type Edge = tuple[int, int]
type Cell = tuple[TableID, int, int]
type Column = tuple[int | None, int | None]  # a vertex of X and of Y; None is a gap
type States = frozenset[str]
