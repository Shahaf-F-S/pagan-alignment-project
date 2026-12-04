# alignment.py

from dataclasses import dataclass, field

from pagan.types import Column, Edge


__all__ = [
    'Alignment'
]


@dataclass
class Alignment:

    columns: list[Column] = field(default_factory=list)
    used_x: set[Edge] = field(default_factory=set)
    used_y: set[Edge] = field(default_factory=set)
    jumped_x: set[int] = field(default_factory=set)
    jumped_y: set[int] = field(default_factory=set)
