# constants.py

from typing import Literal, Final

__all__ = [
    'TABLES',
    'TOLERANCE',
    'MIN_BRANCH',
    'M',
    'GX',
    'GY',
    'TableID'
]


M: Final = "M"
GX: Final = "GX"
GY: Final = "GY"

type TableID = Literal[M, GX, GY]

TABLES: tuple[TableID, ...] = (M, GX, GY)  # in tie-breaking order

# Scores of equally good paths can differ by a rounding error. A move must be
# better by more than this, so that ties are broken as Section 5 says.
TOLERANCE = 1e-9

# The length of an empty branch in a guide tree, as in PAGAN.
MIN_BRANCH = 0.001
