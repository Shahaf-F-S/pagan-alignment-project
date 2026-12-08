# 11_command_line.py

"""Align your own files from the command line, like the PAGAN program.

Give a FASTA file of sequences and a Newick file of their guide tree; the
alignment is written as FASTA to --output, or printed. The scores of the paper
are the default, and every rule that changes the data is off unless asked for.

Run from the repository root, for example:

    python -m examples.11_command_line examples/data/dna.fas examples/data/dna.nwk
    python -m examples.11_command_line examples/data/protein.fas examples/data/protein.nwk --protein --max-states 2 --branches --pruning -o aligned.fas
    python -m examples.11_command_line --help
"""

import argparse
from functools import partial
from pathlib import Path

from pagan.fasta import read_fasta, write_fasta
from pagan.tree import Tree, Branches
from pagan.utils import frequencies
from pagan.score import (
    AMINO_ACIDS, BASES,
    fixed_bases_scores, evolutionary_bases_scores,
    fixed_protein_scores, evolutionary_protein_scores
)
from pagan.alignment import Pruning, complete_tree


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Align sequences along a guide tree with PAGAN's algorithm.")

    parser.add_argument("sequences", type=Path, help="FASTA file of the sequences")
    parser.add_argument("tree", type=Path, help="Newick file of the rooted guide tree")
    parser.add_argument("-o", "--output", type=Path, help="FASTA file for the alignment; printed if left out")
    parser.add_argument("--protein", action="store_true", help="the sequences are proteins, not DNA")
    parser.add_argument("--fixed", action="store_true", help="fixed scores instead of the scores of the paper")

    parser.add_argument("--max-states", type=int, help="proteins: most amino acids per parent vertex (PAGAN: 2)")

    branches = parser.add_argument_group("branch lengths", "PAGAN's changes to the tree, off by default")
    branches.add_argument("--branches", action="store_true", help="turn the changes on")
    branches.add_argument("--empty-branch", type=float, default=0.001, help="length of empty branches (%(default)s)")
    branches.add_argument("--longest-branch", type=float, default=0.1, help="longest branch (%(default)s)")

    pruning = parser.add_argument_group("pruning", "PAGAN's rules for forgetting edges, off by default")
    pruning.add_argument("--pruning", action="store_true", help="turn the rules on")
    pruning.add_argument("--max-unused", type=int, default=10, help="alignments an edge may go unused (%(default)s)")
    pruning.add_argument("--max-unused-length", type=float, default=0.5, help="branch length it may go unused (%(default)s)")
    pruning.add_argument("--max-skips", type=int, default=5, help="jumps before a fragment is deleted (%(default)s)")

    return parser.parse_args()


def main() -> None:
    args = arguments()

    sequences = read_fasta(args.sequences)
    tree = Tree.newick(args.tree.read_text())

    if args.protein:
        alphabet = AMINO_ACIDS
        scores = (
            fixed_protein_scores(max_states=args.max_states) if args.fixed
            else partial(evolutionary_protein_scores, max_states=args.max_states)
        )

    else:
        if args.max_states is not None:
            raise SystemExit("--max-states is for proteins")

        alphabet = BASES
        scores = (
            fixed_bases_scores() if args.fixed
            else partial(evolutionary_bases_scores, frequencies=frequencies(sequences.values()))
        )

    branches = Branches(args.empty_branch, args.longest_branch) if args.branches else None
    pruning = Pruning(args.max_unused, args.max_unused_length, args.max_skips) if args.pruning else None

    try:
        results = complete_tree(tree, sequences, scores, alphabet, pruning, branches)

    except ValueError as error:
        raise SystemExit(f"error: {error}")

    if args.output is None:
        for name, row in results.rows.items():
            print(f">{name}\n{row}")

    else:
        write_fasta(args.output, results.rows)
        print(f"wrote {len(results.rows)} rows of {len(next(iter(results.rows.values())))} columns to {args.output}")


if __name__ == "__main__":
    main()
