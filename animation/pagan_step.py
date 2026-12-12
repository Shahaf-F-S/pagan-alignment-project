# pagan_step.py

"""One PAGAN step in as little Python as it takes.

This is the code shown beside the mathematics in both presentations, and the
animation runs it to get every number it draws. It favours clarity over speed
and checks none of its input: the pagan package is the real implementation.

Run it to align the three sequences of the presentations:

    python pagan_step.py
"""

from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import inf


# -- Parameters

MATCH = 2
TRANSITION = 0
TRANSVERSION = -1
OPEN = 3
EXTEND = 1
UNUSED = -2

TRANSITIONS = [{"A", "G"}, {"C", "T"}]


# -- Sequence graphs

@dataclass
class Graph:
    n: int         # number of characters
    states: dict   # states[i] = set of characters
    weights: dict  # weights[k, i] = weight of edge
    ages: dict     # ages[i] = age of vertex

    def sources(self, i):
        """k of every edge (k, i), largest first"""
        ks = [k for k, v in self.weights if v == i]
        return sorted(ks, reverse=True)


def plain(seq):
    n = len(seq)
    states = {i: {seq[i-1]} for i in range(1, n+1)}
    weights = {(i-1, i): 0 for i in range(1, n+2)}
    ages = {i: 0 for i in range(n+2)}
    return Graph(n, states, weights, ages)


# -- Scores

def s(a, b):
    if a & b:
        return MATCH
    pairs = [{p, q} for p in a for q in b]
    if any(pair in TRANSITIONS for pair in pairs):
        return TRANSITION
    return TRANSVERSION


def argmax(options):
    """The first key with the largest value"""
    return max(options, key=options.get)


# -- The tables

def fill_tables(X, Y):
    value = defaultdict(lambda: -inf)
    back = {}

    value["M", 0, 0] = 0

    def into_M(k, l):
        return {
            "M":  value["M",  k, l],
            "GX": value["GX", k, l],
            "GY": value["GY", k, l],
        }

    def into_GX(k, l):
        return {
            "M":  value["M",  k, l] - OPEN,
            "GX": value["GX", k, l] - EXTEND,
            "GY": value["GY", k, l] - OPEN,
        }

    def into_GY(k, l):
        return {
            "M":  value["M",  k, l] - OPEN,
            "GX": value["GX", k, l] - OPEN,
            "GY": value["GY", k, l] - EXTEND,
        }

    def phi_M(k, l, i, j):
        w = X.weights[k, i] + Y.weights[l, j]
        return w + max(into_M(k, l).values())

    def phi_GX(k, i, j):
        w = X.weights[k, i]
        return w + max(into_GX(k, j).values())

    def phi_GY(l, i, j):
        w = Y.weights[l, j]
        return w + max(into_GY(i, l).values())

    def fill_M(i, j):
        phi = {(k, l): phi_M(k, l, i, j)
               for k in X.sources(i)
               for l in Y.sources(j)}
        k, l = argmax(phi)
        S = argmax(into_M(k, l))
        score = s(X.states[i], Y.states[j])
        value["M", i, j] = score + phi[k, l]
        back["M", i, j] = (S, k, l)

    def fill_GX(i, j):
        phi = {k: phi_GX(k, i, j)
               for k in X.sources(i)}
        k = argmax(phi)
        S = argmax(into_GX(k, j))
        value["GX", i, j] = phi[k]
        back["GX", i, j] = (S, k, j)

    def fill_GY(i, j):
        phi = {l: phi_GY(l, i, j)
               for l in Y.sources(j)}
        l = argmax(phi)
        S = argmax(into_GY(i, l))
        value["GY", i, j] = phi[l]
        back["GY", i, j] = (S, i, l)

    def fill_end(i, j):
        phi = {(k, l): phi_M(k, l, i, j)
               for k in X.sources(i)
               for l in Y.sources(j)}
        k, l = argmax(phi)
        S = argmax(into_M(k, l))
        value["M", i, j] = phi[k, l]
        back["M", i, j] = (S, k, l)

    for i in range(X.n + 1):
        for j in range(Y.n + 1):
            if i > 0 and j > 0:
                fill_M(i, j)
            if i > 0:
                fill_GX(i, j)
            if j > 0:
                fill_GY(i, j)

    fill_end(X.n + 1, Y.n + 1)

    return value, back


# -- The alignment

def traceback(back, end):
    cell = end
    path = [cell]
    while cell != ("M", 0, 0):
        cell = back[cell]
        path.append(cell)
    path.reverse()
    return path


def read_columns(path):
    columns = []
    for (S, k, l), (T, i, j) in pairwise(path):
        for b in range(l+1, j):
            columns.append((None, b))
        for a in range(k+1, i):
            columns.append((a, None))
        if T == "M":
            columns.append((i, j))
        if T == "GX":
            columns.append((i, None))
        if T == "GY":
            columns.append((None, j))
    columns.pop()    # the end cell
    return columns


# -- The parent graph

def build_parent(X, Y, path, columns):
    L = len(columns)

    steps = list(pairwise(path))

    def state(a, b):
        x = X.states.get(a, set())
        y = Y.states.get(b, set())
        return x & y or x | y

    jumped_X = {a for (S, k, l), (T, i, j) in steps
                for a in range(k+1, i)}
    jumped_Y = {b for (S, k, l), (T, i, j) in steps
                for b in range(l+1, j)}

    def age(a, b):
        if a in jumped_X:
            return X.ages[a] + 1
        if b in jumped_Y:
            return Y.ages[b] + 1
        return 0

    states, ages = {}, {0: 0, L+1: 0}
    for t, (a, b) in enumerate(columns, start=1):
        states[t] = state(a, b)
        ages[t] = age(a, b)

    col_X = {0: 0, X.n+1: L+1}
    col_Y = {0: 0, Y.n+1: L+1}
    for t, (a, b) in enumerate(columns, start=1):
        if a is not None:
            col_X[a] = t
        if b is not None:
            col_Y[b] = t

    used_X = {(k, i) for (S, k, l), (T, i, j) in steps
              if T != "GY"}
    used_Y = {(l, j) for (S, k, l), (T, i, j) in steps
              if T != "GX"}

    def weight(u, v, w, used):
        same_age = ages[u] == ages[v]
        if same_age and (used or ages[u] > 0):
            return 0
        return w + UNUSED

    weights = {}
    for (k, i), w in X.weights.items():
        u, v = col_X[k], col_X[i]
        used = (k, i) in used_X
        weights[u, v] = weight(u, v, w, used)
    for (l, j), w in Y.weights.items():
        u, v = col_Y[l], col_Y[j]
        used = (l, j) in used_Y
        if (u, v) not in weights:
            weights[u, v] = weight(u, v, w, used)

    for t in range(2, L+1):
        (a, b), (c, d) = columns[t-2], columns[t-1]
        x_then_y = b is None and c is None
        y_then_x = a is None and d is None
        if x_then_y or y_then_x:
            weights[t-1, t] = 0

    return Graph(L, states, weights, ages)


def leaf_rows(rows_X, rows_Y, columns):
    rows = {}
    for r, row in rows_X.items():
        rows[r] = "".join(
            row[a-1] if a else "-"
            for a, b in columns)
    for r, row in rows_Y.items():
        rows[r] = "".join(
            row[b-1] if b else "-"
            for a, b in columns)
    return rows


# -- One step

def pagan_step(X, Y):
    value, back = fill_tables(X, Y)
    end = ("M", X.n+1, Y.n+1)
    path = traceback(back, end)
    columns = read_columns(path)
    Z = build_parent(X, Y, path, columns)
    return Z, columns, value[end]


def main():
    A, B, C = "ACGGTG", "ACCG", "GCTG"

    X, columns, score = pagan_step(plain(A), plain(B))
    rows = leaf_rows({"A": A}, {"B": B}, columns)
    print(f"A with B: score {score}")

    Z, columns, score = pagan_step(X, plain(C))
    rows = leaf_rows(rows, {"C": C}, columns)
    print(f"their parent with C: score {score}")

    for name, row in rows.items():
        print(f"  {name}  {row}")

    print("edges of the last parent, with their weights:")
    for edge, w in sorted(Z.weights.items()):
        print(f"  {edge}  {w}")


if __name__ == "__main__":
    main()
