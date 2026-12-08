# alignment.py

from collections import deque
from dataclasses import dataclass, field

from pagan.types import Column, Edge


__all__ = [
    'Alignment'
]


@dataclass
class Alignment:

    columns: deque[Column] = field(default_factory=deque)
    used_x: set[Edge] = field(default_factory=set)
    used_y: set[Edge] = field(default_factory=set)
    jumped_x: set[int] = field(default_factory=set)
    jumped_y: set[int] = field(default_factory=set)
