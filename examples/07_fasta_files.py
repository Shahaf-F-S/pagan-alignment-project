# 07_fasta_files.py

"""Read sequences from a FASTA file and a tree from a Newick file, and write the
alignment to a FASTA file, as PAGAN does.

The name of a sequence is the first word of its header line. The data in
examples/data are simulated, not real sequences.

Run from the repository root:  python -m examples.07_fasta_files
"""

from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from pagan.fasta import read_fasta, write_fasta
from pagan.tree import Tree
from pagan.utils import frequencies
from pagan.score import BASES, evolutionary_bases_scores
from pagan.alignment import complete_tree


DATA = Path(__file__).parent / "data"


def main() -> None:
    sequences = read_fasta(DATA / "dna.fas")
    tree = Tree.newick((DATA / "dna.nwk").read_text())

    print(f"read {len(sequences)} sequences:", ", ".join(sequences))

    scores = partial(evolutionary_bases_scores, frequencies=frequencies(sequences.values()))
    results = complete_tree(tree, sequences, scores, BASES)

    # Write the rows to a FASTA file. A temporary folder keeps the repository
    # clean here; give write_fasta any path of your own instead.
    with TemporaryDirectory() as folder:
        path = Path(folder) / "aligned.fas"
        write_fasta(path, results.rows)

        print(f"wrote {path.name}:")
        print(path.read_text())

        # Reading the file back gives the same rows.
        assert read_fasta(path) == results.rows


if __name__ == "__main__":
    main()
