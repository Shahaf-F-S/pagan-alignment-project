# Examples

Each script shows one way to use the `pagan` package. Run them from the
repository root with `python -m`, for example:

```
python -m examples.01_pairwise_dna
```

In PyCharm, run the file itself: the repository root is on the path there.

| Script | What it shows |
| --- | --- |
| [01_pairwise_dna.py](01_pairwise_dna.py) | Align two DNA sequences: graphs, `complete`, columns and rows |
| [02_pairwise_protein.py](02_pairwise_protein.py) | Align two proteins, with fixed scores and with the WAG scores of the paper at several distances |
| [03_graph_alignment.py](03_graph_alignment.py) | Figure 1 of the paper by hand: the parent graph of two sequences, its states, ages and edges, aligned with a third sequence |
| [04_step_by_step.py](04_step_by_step.py) | `RunPAGAN`: the search, the traceback and the parent one at a time, with the table M and every traceback step |
| [05_multiple_alignment.py](05_multiple_alignment.py) | Many DNA sequences along a guide tree, from Newick text or built in code, with fixed scores and with the scores of the paper |
| [06_protein_alignment.py](06_protein_alignment.py) | Many proteins along a guide tree, and PAGAN's optional limit of two amino acids per vertex (`max_states`) |
| [07_fasta_files.py](07_fasta_files.py) | Read sequences from FASTA and the tree from Newick, and write the alignment as FASTA |
| [08_custom_scores.py](08_custom_scores.py) | Other numbers for the scores, any function of the distance, and your own alphabet and score table |
| [09_branch_lengths.py](09_branch_lengths.py) | PAGAN's optional changes to the branch lengths (`Branches`), needed for trees with empty branches |
| [10_pruning.py](10_pruning.py) | PAGAN's optional rules for forgetting unused edges and confirmed insertions (`Pruning`) |
| [11_command_line.py](11_command_line.py) | A command-line tool for your own files, with every option; see `--help` |

The rules that change the data, `max_states`, `Branches` and `Pruning`, are
off unless given, and every one of their numbers can be changed.

The files in [data](data) are simulated sequences and trees, not real ones.
