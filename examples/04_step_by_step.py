# 04_step_by_step.py

"""Run the three stages of an alignment one at a time, and look inside them.

complete() runs everything at once. RunPAGAN runs the stages separately, and
the search and the traceback yield a state after every step, for teaching,
debugging or drawing the algorithm:

1. search: fill the tables M, GX and GY, one cell at a time.
2. align: follow the pointers back from the end and collect the columns.
3. parent: build the parent graph from the columns.

Run from the repository root:  python -m examples.04_step_by_step
"""

import math

from pagan.constants import M
from pagan.graph import Graph
from pagan.score import BASES, fixed_bases_scores
from pagan.alignment import RunPAGAN


def main() -> None:
    x_sequence, y_sequence = "ACGGTG", "ACCG"
    x, y = Graph.plain(x_sequence, BASES), Graph.plain(y_sequence, BASES)

    runner = RunPAGAN.load_data((x, y), scores=fixed_bases_scores())

    # 1. The search. Every state is one cell (i, j) of the tables, filled in.
    search_states = list(runner.search())
    print(f"search: {len(search_states)} states, score {search_states[-1].score}")

    print("table M (rows: vertices of x, columns: vertices of y; '.' cannot be reached):")
    print("      " + "".join(f"{name:>6}" for name in ["start", *y_sequence, "end"]))

    for name, row in zip(["start", *x_sequence, "end"], runner.pagan.tables[M]):
        print(f"{name:>6}" + "".join(f"{'.' if value == -math.inf else value:>6}" for value in row))

    # 2. The traceback. Every state is one move back, with the columns found so far.
    print("traceback, from the end:")

    for state in runner.align():
        print(f"  at cell {state.current}: {list(state.alignment.columns)}")

    # 3. The parent graph. Like everything else, it is also kept in runner.pagan.
    parent = runner.parent()
    print("parent states:", ["".join(sorted(states)) for states in parent.states[1:-1]])
    print("parent edges:", sorted(parent.weights))


if __name__ == "__main__":
    main()
