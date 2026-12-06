# fasta.py

from collections.abc import Mapping
from pathlib import Path


__all__ = [
    'read_fasta',
    'write_fasta'
]


LINE_LENGTH = 60


def read_fasta(path: str | Path) -> dict[str, str]:
    """The sequences of a FASTA file by name, which is the first word of the header."""
    start, *records = ("\n" + Path(path).read_text(encoding="utf-8-sig")).split("\n>")

    if start.strip() or not records:
        raise ValueError(f"{path} is not a FASTA file")

    sequences: dict[str, str] = {}

    for record in records:
        header, _, lines = record.partition("\n")
        name = next(iter(header.split()), "")

        if not name or name in sequences:
            raise ValueError(f"missing or repeated name in {path}: {name!r}")

        sequences[name] = "".join(lines.split())

    return sequences


def write_fasta(path: str | Path, sequences: Mapping[str, str]) -> None:
    """Write sequences, or the rows of an alignment, to a FASTA file."""
    lines: list[str] = []

    for name, sequence in sequences.items():
        lines.append(f">{name}")
        lines += (sequence[k:k + LINE_LENGTH] for k in range(0, len(sequence), LINE_LENGTH))

    # other programs may not accept the line ends of Windows
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
