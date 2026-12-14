from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import inf
from typing import Final, Literal

__all__ = ["Graph", "leaf_rows", "pagan_step", "plain"]

type Edge = tuple[int, int]
type Table = Literal["M", "GX", "GY"]
type Cell = tuple[Table, int, int]
type Column = tuple[int | None, int | None]

MATCH: Final[float] = 2
TRANSITION: Final[float] = 0
TRANSVERSION: Final[float] = -1
OPEN: Final[float] = 3
EXTEND: Final[float] = 1
UNUSED: Final[float] = -2

TRANSITIONS: Final[list[set[str]]] = [{"A", "G"}, {"C", "T"}]


@dataclass
class Graph:
	n: int  # number of characters
	states: dict[int, set[str]]  # states[i] = set of characters
	weights: dict[Edge, float]  # weights[k, i] = weight of edge
	ages: dict[int, int]  # ages[i] = age of vertex

	def __post_init__(self) -> None:
		self.into: defaultdict[int, list[int]] = defaultdict(list)

		for k, i in sorted(self.weights)[::-1]:
			self.into[i].append(k)

	def sources(self, i: int) -> list[int]:
		"""k of every edge (k, i), largest first"""
		return self.into[i]


def plain(seq: str) -> Graph:
	n = len(seq)
	states = {i: {seq[i - 1]} for i in range(1, n + 1)}
	weights: dict[Edge, float] = {(i - 1, i): 0 for i in range(1, n + 2)}
	ages = {i: 0 for i in range(n + 2)}

	return Graph(n, states, weights, ages)


def s(a: set[str], b: set[str]) -> float:
	if a & b:
		return MATCH

	pairs = [{p, q} for p in a for q in b]

	if any(pair in TRANSITIONS for pair in pairs):
		return TRANSITION

	return TRANSVERSION


def argmax[Key](options: dict[Key, float]) -> Key:
	"""The first key with the largest value"""
	return max(options, key=options.__getitem__)


def fill_tables(X: Graph, Y: Graph) -> tuple[dict[Cell, float], dict[Cell, Cell]]:
	value: defaultdict[Cell, float] = defaultdict(lambda: -inf)
	back: dict[Cell, Cell] = {}

	value["M", 0, 0] = 0

	def into_M(k: int, l: int) -> dict[Table, float]:
		return {
			"M": value["M", k, l],
			"GX": value["GX", k, l],
			"GY": value["GY", k, l],
		}

	def into_GX(k: int, l: int) -> dict[Table, float]:
		return {
			"M": value["M", k, l] - OPEN,
			"GX": value["GX", k, l] - EXTEND,
			"GY": value["GY", k, l] - OPEN,
		}

	def into_GY(k: int, l: int) -> dict[Table, float]:
		return {
			"M": value["M", k, l] - OPEN,
			"GX": value["GX", k, l] - OPEN,
			"GY": value["GY", k, l] - EXTEND,
		}

	def phi_M(k: int, l: int, i: int, j: int) -> float:
		w = X.weights[k, i] + Y.weights[l, j]
		return w + max(into_M(k, l).values())

	def phi_GX(k: int, i: int, j: int) -> float:
		w = X.weights[k, i]
		return w + max(into_GX(k, j).values())

	def phi_GY(l: int, i: int, j: int) -> float:
		w = Y.weights[l, j]
		return w + max(into_GY(i, l).values())

	def fill_M(i: int, j: int) -> None:
		phi = {
			(k, l): phi_M(k, l, i, j)
			for k in X.sources(i)
			for l in Y.sources(j)
		}
		k, l = argmax(phi)
		S = argmax(into_M(k, l))
		score = s(X.states[i], Y.states[j])
		value["M", i, j] = score + phi[k, l]
		back["M", i, j] = (S, k, l)

	def fill_GX(i: int, j: int) -> None:
		phi = {k: phi_GX(k, i, j) for k in X.sources(i)}
		k = argmax(phi)
		S = argmax(into_GX(k, j))
		value["GX", i, j] = phi[k]
		back["GX", i, j] = (S, k, j)

	def fill_GY(i: int, j: int) -> None:
		phi = {l: phi_GY(l, i, j) for l in Y.sources(j)}
		l = argmax(phi)
		S = argmax(into_GY(i, l))
		value["GY", i, j] = phi[l]
		back["GY", i, j] = (S, i, l)

	def fill_end(i: int, j: int) -> None:
		phi = {
			(k, l): phi_M(k, l, i, j)
			for k in X.sources(i)
			for l in Y.sources(j)
		}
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


def traceback(back: dict[Cell, Cell], end: Cell) -> list[Cell]:
	cell = end
	path = [cell]

	while cell != ("M", 0, 0):
		cell = back[cell]
		path.append(cell)

	path.reverse()

	return path


def read_columns(path: list[Cell]) -> list[Column]:
	columns: list[Column] = []

	for (S, k, l), (T, i, j) in pairwise(path):
		for b in range(l + 1, j):
			columns.append((None, b))

		for a in range(k + 1, i):
			columns.append((a, None))

		if T == "M":
			columns.append((i, j))

		if T == "GX":
			columns.append((i, None))

		if T == "GY":
			columns.append((None, j))

	columns.pop()  # the end cell

	return columns


def parent_states(X: Graph, Y: Graph, columns: list[Column]) -> dict[int, set[str]]:
	states: dict[int, set[str]] = {}

	for t, (a, b) in enumerate(columns, start=1):
		x = X.states[a] if a else set()
		y = Y.states[b] if b else set()
		states[t] = x & y or x | y

	return states


def jumped_vertices(path: list[Cell]) -> tuple[set[int], set[int]]:
	jumped_X: set[int] = set()
	jumped_Y: set[int] = set()

	for (S, k, l), (T, i, j) in pairwise(path):
		jumped_X.update(range(k + 1, i))
		jumped_Y.update(range(l + 1, j))

	return jumped_X, jumped_Y


def parent_ages(
	X: Graph,
	Y: Graph,
	path: list[Cell],
	columns: list[Column],
) -> dict[int, int]:
	jumped_X, jumped_Y = jumped_vertices(path)
	ages = {0: 0, len(columns) + 1: 0}

	for t, (a, b) in enumerate(columns, start=1):
		if a in jumped_X:
			ages[t] = X.ages[a] + 1

		elif b in jumped_Y:
			ages[t] = Y.ages[b] + 1

		else:
			ages[t] = 0

	return ages


def vertex_columns(
	X: Graph,
	Y: Graph,
	columns: list[Column],
) -> tuple[dict[int, int], dict[int, int]]:
	L = len(columns)
	col_X = {0: 0, X.n + 1: L + 1}
	col_Y = {0: 0, Y.n + 1: L + 1}

	for t, (a, b) in enumerate(columns, start=1):
		if a is not None:
			col_X[a] = t

		if b is not None:
			col_Y[b] = t

	return col_X, col_Y


def used_edges(path: list[Cell]) -> tuple[set[Edge], set[Edge]]:
	used_X: set[Edge] = set()
	used_Y: set[Edge] = set()

	for (S, k, l), (T, i, j) in pairwise(path):
		if T in ("M", "GX"):
			used_X.add((k, i))

		if T in ("M", "GY"):
			used_Y.add((l, j))

	return used_X, used_Y


def weight(u: int, v: int, w: float, used: bool, ages: dict[int, int]) -> float:
	same_age = ages[u] == ages[v]

	if same_age and (used or ages[u] > 0):
		return 0

	return w + UNUSED


def child_edges(
	child: Graph,
	col: dict[int, int],
	used_child: set[Edge],
	ages: dict[int, int],
) -> dict[Edge, float]:
	edges: dict[Edge, float] = {}

	for (k, i), w in child.weights.items():
		u, v = col[k], col[i]
		used = (k, i) in used_child
		edges[u, v] = weight(u, v, w, used, ages)

	return edges


def new_edges(columns: list[Column]) -> dict[Edge, float]:
	edges: dict[Edge, float] = {}

	for t in range(2, len(columns) + 1):
		(a, b), (c, d) = columns[t - 2], columns[t - 1]
		x_then_y = b is None and c is None
		y_then_x = a is None and d is None

		if x_then_y or y_then_x:
			edges[t - 1, t] = 0

	return edges


def build_parent(X: Graph, Y: Graph, path: list[Cell], columns: list[Column]) -> Graph:
	L = len(columns)
	states = parent_states(X, Y, columns)
	ages = parent_ages(X, Y, path, columns)
	col_X, col_Y = vertex_columns(X, Y, columns)
	used_X, used_Y = used_edges(path)
	edges_X = child_edges(X, col_X, used_X, ages)
	edges_Y = child_edges(Y, col_Y, used_Y, ages)
	edges_new = new_edges(columns)
	weights = edges_Y | edges_X | edges_new

	return Graph(L, states, weights, ages)


def leaf_rows(
	rows_X: dict[str, str],
	rows_Y: dict[str, str],
	columns: list[Column],
) -> dict[str, str]:
	rows: dict[str, str] = {}

	for r, row in rows_X.items():
		rows[r] = "".join(row[a - 1] if a else "-" for a, b in columns)

	for r, row in rows_Y.items():
		rows[r] = "".join(row[b - 1] if b else "-" for a, b in columns)

	return rows


def pagan_step(
	X: Graph,
	Y: Graph,
) -> tuple[dict[Cell, float], dict[Cell, Cell], list[Cell], list[Column], Graph]:
	value, back = fill_tables(X, Y)
	end: Cell = ("M", X.n + 1, Y.n + 1)
	path = traceback(back, end)
	columns = read_columns(path)
	Z = build_parent(X, Y, path, columns)

	return value, back, path, columns, Z


def print_tables(value: dict[Cell, float], back: dict[Cell, Cell], end: Cell) -> None:
	_, last_i, last_j = end
	tables: list[Table] = ["M", "GX", "GY"]

	for T in tables:
		print(f"{T}, with the backpointer of each cell:")

		for i in range(last_i + 1):
			for j in range(last_j + 1):
				S, k, l = back.get((T, i, j), ("", "", ""))
				print(f"{value.get((T, i, j), -inf):>5} {S:>2} {k:1} {l:1}", end=" |")

			print()


def main() -> None:
	A, B, C = "ACGGTG", "ACCG", "GCTG"

	# step 1: A with B
	value, back, path, columns, AB = pagan_step(plain(A), plain(B))
	rows = leaf_rows({"A": A}, {"B": B}, columns)
	score = value[path[-1]]

	print("Step 1: A with B")
	print_tables(value, back, path[-1])
	print(f"{score = }")
	print(f"{path = }")
	print(f"{columns = }")
	print(f"{rows = }")
	print(f"{AB = }")
	print()

	# step 2: their parent with C
	value, back, path, columns, ABC = pagan_step(AB, plain(C))
	rows = leaf_rows(rows, {"C": C}, columns)
	score = value[path[-1]]

	print("Step 2: AB with C")
	print_tables(value, back, path[-1])
	print(f"{score = }")
	print(f"{path = }")
	print(f"{columns = }")
	print(f"{rows = }")
	print(f"{ABC = }")


if __name__ == "__main__":
	main()
