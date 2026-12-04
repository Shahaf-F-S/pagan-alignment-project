# constants.py

from pagan.types import TableID, GY, GX, M


__all__ = [
    'TABLES',
    'TOLERANCE',
    'M',
    'GX',
    'GY'
]


TABLES: tuple[TableID, ...] = (M, GX, GY)  # in tie-breaking order

# Scores of equally good paths can differ by a rounding error. A move must be
# better by more than this, so that ties are broken as Section 5 says.
TOLERANCE = 1e-9