# PAGAN pairwise step: mathematical definition

One step of the phylogeny-aware graph alignment (Löytynoja, Vilella & Goldman, *Bioinformatics* 28:1684, 2012) with a rule-based scoring scheme. Given the parameters $\theta$ and two sequence graphs $X$ and $Y$, the step produces a unique parent graph $Z$:

$$
(\theta,\; X,\; Y) \;\longmapsto\; (Z,\; \mathcal{A},\; \mathrm{score})
$$

where $\mathcal{A}$ is the alignment of $X$ and $Y$ that $Z$ is built from. Every choice is fixed below, including ties, so the result is unique.

---

## 1. Parameters

$$
\theta = \big(s_{\text{match}},\; s_{\text{transition}},\; s_{\text{transversion}},\; o,\; e,\; w_{\text{unused}}\big) \in \mathbb{R}^6
$$

| Symbol | Meaning |
|---|---|
| $s_{\text{match}}$ | substitution score when the two state sets share a character |
| $s_{\text{transition}}$ | substitution score for a transition (A↔G or C↔T) |
| $s_{\text{transversion}}$ | substitution score for any other pair |
| $o$ | gap-open penalty |
| $e$ | gap-extend penalty |
| $w_{\text{unused}}$ | weight added to an edge each time an alignment leaves it unused (Section 7.4) |

The last is needed only for the weights of $Z$. The alphabet is $\Sigma = \lbrace A, C, G, T \rbrace$, and the transition pairs are $\mathcal{T} = \big\lbrace \lbrace A, G \rbrace, \lbrace C, T \rbrace \big\rbrace$.

---

## 2. Input: sequence graphs

A **sequence graph** with $n \ge 0$ characters is a tuple

$$
X = (n,\; \sigma_X,\; E_X,\; w_X)
$$

- **Vertices** $V_X = \lbrace 0, 1, \dots, n{+}1 \rbrace$: $0$ is the start, $n{+}1$ the end, and $1, \dots, n$ are characters.
- **States** $\sigma_X : \lbrace 1, \dots, n \rbrace \to 2^{\Sigma} \setminus \lbrace \emptyset \rbrace$: the set of possible characters at each vertex.
- **Edges** $E_X \subseteq \lbrace (k, i) : 0 \le k < i \le n{+}1 \rbrace$, such that every vertex except $0$ has an incoming edge and every vertex except $n{+}1$ has an outgoing edge.
- **Weights** $w_X : E_X \to \mathbb{R}$.

All edges point forward, so a path from $0$ to $n{+}1$ is an increasing vertex sequence. Such a path always exists: following incoming edges back from $n{+}1$ must end at $0$. An edge $(k, i)$ jumps over exactly the vertices $k{+}1, \dots, i{-}1$.

The second input is $Y = (m, \sigma_Y, E_Y, w_Y)$, with indices $j$ and $l$.

**A plain sequence** $c_1 c_2 \dots c_n \in \Sigma^n$ is the graph $\big(n,\; i \mapsto \lbrace c_i \rbrace,\; \lbrace (i{-}1, i) \rbrace_{i=1}^{n+1},\; 0\big)$.

The output $Z$ of Section 7 is again a sequence graph, so the step can be repeated along a guide tree.

---

## 3. Scores

**Substitution score** of two state sets $a, b \subseteq \Sigma$:

$$
s(a, b) =
\begin{cases}
s_{\text{match}} & \text{if } a \cap b \neq \emptyset \\[2pt]
s_{\text{transition}} & \text{if } a \cap b = \emptyset \text{ and } \exists\, p \in a,\; q \in b : \lbrace p, q \rbrace \in \mathcal{T} \\[2pt]
s_{\text{transversion}} & \text{otherwise}
\end{cases}
$$

**Gaps** are affine: a gap of length $L$ costs $o + (L - 1)\,e$, that is $o$ for its first position and $e$ for each further one.

---

## 4. The alignment problem

**Cells.** A cell is a triple $(T, i, j)$ with table $T \in \lbrace M, G_X, G_Y \rbrace$ and $(i, j)$ in the table's domain:

| Table | Domain $D_T$ | The last column of the alignment is… |
|---|---|---|
| $M$ | $\lbrace (0, 0) \rbrace \;\cup\; \lbrace 1..n \rbrace \times \lbrace 1..m \rbrace \;\cup\; \lbrace (n{+}1, m{+}1) \rbrace$ | $x_i$ matched with $y_j$ |
| $G_X$ | $\lbrace 1..n \rbrace \times \lbrace 0..m \rbrace$ | $x_i$ against a gap |
| $G_Y$ | $\lbrace 0..n \rbrace \times \lbrace 1..m \rbrace$ | $y_j$ against a gap |

**Moves.** A move $(S, k, l) \to (T, i, j)$ between cells exists, with gain $\delta$, exactly in these cases. Both cells must lie in their domains, and where a case does not restrict $S$, it can be any of $M, G_X, G_Y$.

$$
\begin{array}{lll}
T = M,\; (i, j) \neq (n{+}1, m{+}1): & (k, i) \in E_X,\;\; (l, j) \in E_Y, & \delta = s\big(\sigma_X(i), \sigma_Y(j)\big) + w_X(k, i) + w_Y(l, j) \\[4pt]
T = M,\; (i, j) = (n{+}1, m{+}1): & (k, i) \in E_X,\;\; (l, j) \in E_Y, & \delta = w_X(k, i) + w_Y(l, j) \\[4pt]
T = G_X,\; S \in \lbrace M, G_Y \rbrace: & (k, i) \in E_X,\;\; l = j, & \delta = w_X(k, i) - o \quad \text{(gap opens)} \\[4pt]
T = G_X,\; S = G_X: & (k, i) \in E_X,\;\; l = j, & \delta = w_X(k, i) - e \quad \text{(gap extends)} \\[4pt]
T = G_Y,\; S \in \lbrace M, G_X \rbrace: & (l, j) \in E_Y,\;\; k = i, & \delta = w_Y(l, j) - o \quad \text{(gap opens)} \\[4pt]
T = G_Y,\; S = G_Y: & (l, j) \in E_Y,\;\; k = i, & \delta = w_Y(l, j) - e \quad \text{(gap extends)}
\end{array}
$$

Every move strictly increases $i + j$, so the cells and moves form a directed acyclic graph. It has a unique source, $(M, 0, 0)$, and a unique sink, $(M, n{+}1, m{+}1)$. The sink is reachable from the source. One way is to take a path from $0$ to $n{+}1$ in $X$ and one in $Y$ (Section 2), put every vertex of the first against a gap, then every vertex of the second, and finally match the two end vertices.

**Value of a cell.** The best total gain of any path from the source to that cell:

$$
T(i, j) = \max_{\text{paths } (M,0,0) \,\to\, (T,i,j)} \;\sum_{\text{moves}} \delta,
\qquad \max \emptyset = -\infty
$$

**Score of the alignment:**

$$
\mathrm{score}(X, Y) = M(n{+}1, m{+}1)
$$

---

## 5. Computing cell $(i, j)$: values and backpointers

Each cell gets a value $T(i, j)$ and, when the value is finite, a **backpointer**

$$
B_T(i, j) = (S, k, l)
$$

the table $S$ and cell $(k, l)$ of the predecessor through which the value is attained. Both are computed in the same step, following the two levels of each formula:

- **Outer level, over edges:** the best predecessor cell. On a tie, take the largest $k$, then the largest $l$, so the shortest jump wins.
- **Inner level, over tables:** at that predecessor cell, the best table. On a tie, take the first in the order $M,\; G_X,\; G_Y$.

Because the graph of cells is acyclic, the values satisfy the recurrences below, with every value outside its domain taken as $-\infty$. Any order of evaluation that computes a cell after all cells with a smaller $i + j$ is valid. $\operatorname{arg\,max}$ denotes the **set** of all maximizers.

### 5.1 Value of a step and predecessor table

The value of a step from predecessor cell $(k, l)$ to cell $(i, j)$ is the best score that reaches $(i, j)$ through $(k, l)$: the edge weights plus the best of the three tables at $(k, l)$. The substitution score is left out, because it does not depend on the predecessor.

**Into $M$**, along $(k, i) \in E_X$ and $(l, j) \in E_Y$:

$$
\Phi_M\big((k, l) \to (i, j)\big) = w_X(k, i) + w_Y(l, j) + \max\big\lbrace M(k, l),\;\; G_X(k, l),\;\; G_Y(k, l) \big\rbrace
$$

**Into $G_X$**, along $(k, i) \in E_X$. Only $X$ advances, so $l = j$:

$$
\Phi_{G_X}\big((k, j) \to (i, j)\big) = w_X(k, i) + \max\big\lbrace M(k, j) - o,\;\; G_X(k, j) - e,\;\; G_Y(k, j) - o \big\rbrace
$$

**Into $G_Y$**, along $(l, j) \in E_Y$. Only $Y$ advances, so $k = i$:

$$
\Phi_{G_Y}\big((i, l) \to (i, j)\big) = w_Y(l, j) + \max\big\lbrace M(i, l) - o,\;\; G_X(i, l) - o,\;\; G_Y(i, l) - e \big\rbrace
$$

**Predecessor table.** In each $\Phi_T$ above, the max is over one term per source table $S$:

$$
\varphi_T(S;\, k, l) = S(k, l) - \gamma_T(S),
\qquad
\gamma_T(S) =
\begin{cases}
0 & \text{if } T = M \\
e & \text{if } T \neq M \text{ and } S = T \quad \text{(gap extends)} \\
o & \text{if } T \neq M \text{ and } S \neq T \quad \text{(gap opens)}
\end{cases}
$$

Once the predecessor cell $(k^*, l^*)$ of a cell in table $T$ is fixed (Sections 5.3–5.6), the predecessor table is the first table, in the order $M, G_X, G_Y$, whose term attains the max there:

$$
S^* = \text{the first of } M,\, G_X,\, G_Y \text{ in } \operatorname*{arg\,max}_{S \in \lbrace M, G_X, G_Y \rbrace} \varphi_T(S;\, k^*, l^*)
$$

### 5.2 Initialization

$$
M(0, 0) = 0
$$

The start cell has no backpointer.

### 5.3 Match, for $1 \le i \le n$ and $1 \le j \le m$

**Value:**

$$
M(i, j) = s\big(\sigma_X(i), \sigma_Y(j)\big) + \max_{\substack{(k, i) \in E_X \\ (l, j) \in E_Y}} \Phi_M\big((k, l) \to (i, j)\big)
$$

**Predecessor cell.** The largest $k$, then the largest $l$, among the maximizing pairs:

$$
A_M(i, j) = \operatorname*{arg\,max}_{\substack{(k, i) \in E_X \\ (l, j) \in E_Y}} \Phi_M\big((k, l) \to (i, j)\big)
$$

$$
k^* = \max \big\lbrace k : (k, l) \in A_M(i, j) \big\rbrace, \qquad
l^* = \max \big\lbrace l : (k^*, l) \in A_M(i, j) \big\rbrace
$$

**Predecessor table.** $S^*$ as in 5.1, with $T = M$.

**Backpointer:**

$$
B_M(i, j) = (S^*,\; k^*,\; l^*)
$$

### 5.4 $x_i$ against a gap, for $1 \le i \le n$ and $0 \le j \le m$

**Value:**

$$
G_X(i, j) = \max_{(k, i) \in E_X} \Phi_{G_X}\big((k, j) \to (i, j)\big)
$$

**Predecessor cell.** The largest maximizing $k$:

$$
k^* = \max\, \operatorname*{arg\,max}_{(k, i) \in E_X} \Phi_{G_X}\big((k, j) \to (i, j)\big)
$$

**Predecessor table.** $S^*$ as in 5.1, with $T = G_X$ and $l^* = j$.

**Backpointer:**

$$
B_{G_X}(i, j) = (S^*,\; k^*,\; j)
$$

### 5.5 $y_j$ against a gap, for $0 \le i \le n$ and $1 \le j \le m$

**Value:**

$$
G_Y(i, j) = \max_{(l, j) \in E_Y} \Phi_{G_Y}\big((i, l) \to (i, j)\big)
$$

**Predecessor cell.** The largest maximizing $l$:

$$
l^* = \max\, \operatorname*{arg\,max}_{(l, j) \in E_Y} \Phi_{G_Y}\big((i, l) \to (i, j)\big)
$$

**Predecessor table.** $S^*$ as in 5.1, with $T = G_Y$ and $k^* = i$.

**Backpointer:**

$$
B_{G_Y}(i, j) = (S^*,\; i,\; l^*)
$$

### 5.6 End cell $(n{+}1, m{+}1)$

**Value.** The two end vertices are matched only with each other, at no substitution cost:

$$
M(n{+}1, m{+}1) = \max_{\substack{(k, n+1) \in E_X \\ (l, m+1) \in E_Y}} \Phi_M\big((k, l) \to (n{+}1, m{+}1)\big)
$$

**Backpointer.** $k^*$, $l^*$ and $S^*$ as in 5.3, with $i = n{+}1$ and $j = m{+}1$:

$$
B_M(n{+}1, m{+}1) = (S^*,\; k^*,\; l^*)
$$

### 5.7 Notes

- A backpointer is defined only for a cell whose value is finite. Cells with value $-\infty$ are never reached by the traceback.
- The tie-breaking rules make every backpointer unique. Among equally good moves, the one that jumps over the fewest vertices of $X$ wins, then the fewest of $Y$, then the source table $M$ before $G_X$ before $G_Y$.
- If $X$ and $Y$ are plain sequences, the only edges are $(i{-}1, i)$ and $(j{-}1, j)$ with weight $0$. Every predecessor set then has one element, only the table rule can break ties, and the recurrences reduce to Gotoh's (1982).

---

## 6. Traceback and the alignment $\mathcal{A}$

**Path.** Follow the backpointers from the sink to the source:

$$
c_P = (M, n{+}1, m{+}1), \qquad c_{q-1} = B_T(i, j) \;\text{ where } c_q = (T, i, j), \qquad c_0 = (M, 0, 0)
$$

The path is finite because $i + j$ strictly decreases.

**Columns.** An alignment column is a triple $(a, b, \pi)$:

- $a \in \lbrace 1..n \rbrace \cup \lbrace - \rbrace$ is a vertex of $X$, or none;
- $b \in \lbrace 1..m \rbrace \cup \lbrace - \rbrace$ is a vertex of $Y$, or none;
- $\pi \in \lbrace 0, 1 \rbrace$ is $1$ for a vertex the path jumped over through a skip edge.

Each move $c_{q-1} = (S, k, l) \to c_q = (T, i, j)$ contributes this block of columns, in this order:

$$
\mathrm{block}_q =
\underbrace{(k{+}1, -, 1), \dots, (i{-}1, -, 1)}_{\text{only if } T \in \lbrace M, G_X \rbrace}\;,\;
\underbrace{(-, l{+}1, 1), \dots, (-, j{-}1, 1)}_{\text{only if } T \in \lbrace M, G_Y \rbrace}\;,\;
\mathrm{col}(T, i, j)
$$

$$
\mathrm{col}(M, i, j) = (i, j, 0), \qquad
\mathrm{col}(G_X, i, j) = (i, -, 0), \qquad
\mathrm{col}(G_Y, i, j) = (-, j, 0)
$$

The column $\mathrm{col}$ is omitted for the final move into $(M, n{+}1, m{+}1)$. Empty ranges contribute nothing.

**The alignment** is the concatenation of the blocks:

$$
\mathcal{A} = \mathrm{block}_1 \,\Vert\, \mathrm{block}_2 \,\Vert\, \cdots \,\Vert\, \mathrm{block}_P = \big((a_t, b_t, \pi_t)\big)_{t=1}^{L}
$$

Every vertex $1..n$ of $X$ appears in exactly one column, in increasing order, and so does every vertex $1..m$ of $Y$.

---

## 7. Output: the parent graph $Z$

$$
Z = (L,\; \sigma_Z,\; E_Z,\; w_Z)
$$

Vertex $t \in \lbrace 1, \dots, L \rbrace$ of $Z$ stands for column $t$ of $\mathcal{A}$, and $0$ and $L{+}1$ are its start and end. As in the paper's Supplementary Material (Section 3), $Z$ takes over the edges of both children, and an edge's weight records how long ago the edge was last used.

### 7.1 Vertex maps

Each vertex of a child goes to the column that holds it:

$$
\phi_X(0) = 0, \qquad \phi_X(n{+}1) = L{+}1, \qquad \phi_X(a_t) = t \;\text{ for every column } t \text{ with } a_t \neq -
$$

and likewise $\phi_Y$ with $b_t$. Both maps are strictly increasing, because every vertex of a child appears in exactly one column, in increasing order (Section 6).

### 7.2 States

Fitch parsimony on matched columns. A column with one character keeps that character's states, whether it is a gap or was jumped over:

$$
\sigma_Z(t) =
\begin{cases}
\sigma_X(a_t) \cap \sigma_Y(b_t) & \text{if } a_t \neq -,\; b_t \neq - \text{ and } \sigma_X(a_t) \cap \sigma_Y(b_t) \neq \emptyset \\
\sigma_X(a_t) \cup \sigma_Y(b_t) & \text{if } a_t \neq -,\; b_t \neq - \text{ and } \sigma_X(a_t) \cap \sigma_Y(b_t) = \emptyset \\
\sigma_X(a_t) & \text{if } b_t = - \\
\sigma_Y(b_t) & \text{if } a_t = -
\end{cases}
$$

### 7.3 Edges

Every edge of either child is carried over to the columns of its ends. An edge that both children give is kept once:

$$
E_Z = \phi_X(E_X) \,\cup\, \phi_Y(E_Y),
\qquad
\phi_X(E_X) = \big\lbrace (\phi_X(k), \phi_X(i)) : (k, i) \in E_X \big\rbrace
$$

and likewise $\phi_Y(E_Y)$.

- **No edge is created around a gap.** The other child's edge across that position becomes it. In Supplementary Fig. 3c, the edge of $B$ from its vertex 2 to its vertex 3 becomes the edge $(2, 5)$ of $X$, around vertices 3 and 4 of $A$.
- **$Z$ is again a sequence graph** (Section 2). Every vertex of a child has an incoming and an outgoing edge, and the maps keep both, so every vertex of $Z$ has them too. The paper's fallback of adding an edge to a neighbouring vertex is therefore never needed.
- **No edge is removed.** The paper offers two removals as options, which this definition does not use: pruning an edge after a threshold of alignments, and leaving out the edge around an end gap caused by missing data.

### 7.4 Weights

The paper's default makes an edge's weight a function of the number of alignments since the edge was last used. This definition takes that function to be linear, with slope $w_{\text{unused}}$.

**Used edges** are the edges of $X$ and of $Y$ along the path of Section 6:

$$
\begin{aligned}
P_X &= \big\lbrace (k, i) : c_{q-1} = (S, k, l),\;\; c_q = (T, i, j),\;\; T \in \lbrace M, G_X \rbrace,\;\; 1 \le q \le P \big\rbrace \\
P_Y &= \big\lbrace (l, j) : c_{q-1} = (S, k, l),\;\; c_q = (T, i, j),\;\; T \in \lbrace M, G_Y \rbrace,\;\; 1 \le q \le P \big\rbrace
\end{aligned}
$$

**Unused edges that touch the path.** The path visits these vertices of $X$:

$$
V_X^{\circ} = \lbrace 0, n{+}1 \rbrace \,\cup\, \lbrace a_t : a_t \neq -,\; \pi_t = 0 \rbrace
$$

and jumps over the rest. The unused edges with at least one end on the path are

$$
N_X = \big\lbrace (k, i) \in E_X \setminus P_X : k \in V_X^{\circ} \text{ or } i \in V_X^{\circ} \big\rbrace
$$

and likewise $V_Y^{\circ}$ and $N_Y$. Every other unused edge lies inside a jumped-over fragment. As in the paper, those edges keep their weight, so that the penalty does not grow with the length of the fragment.

**Weight.** A used edge restarts at $0$. Otherwise each child's copy of the edge takes that child's weight, plus $w_{\text{unused}}$ if it touched the path, and the larger of the (at most two) copies is kept:

$$
w_Z(u, v) =
\begin{cases}
0 & \text{if } (u, v) \in \phi_X(P_X) \cup \phi_Y(P_Y) \\[2pt]
\max\big( W_X(u, v) \,\cup\, W_Y(u, v) \big) & \text{otherwise}
\end{cases}
$$

$$
W_X(u, v) = \big\lbrace w_X(k, i) + w_{\text{unused}} \cdot \mathbf{1}\big[(k, i) \in N_X\big] : (k, i) \in E_X,\;\; \phi_X(k) = u,\;\; \phi_X(i) = v \big\rbrace
$$

and likewise $W_Y$. Each set has at most one element, because $\phi_X$ and $\phi_Y$ are one-to-one. In a graph built up from plain sequences every edge starts at weight $0$, so $w_Z(u, v)$ is $w_{\text{unused}}$ times the number of alignments, since the edge was last used, in which it touched the path.

**Unused edges of $Z$.** These are the edges marked unused ($*$) in the paper's Fig. 1c and Supplementary Fig. 3d–e:

$$
U_Z = \big( \phi_X(N_X) \cup \phi_Y(N_Y) \big) \setminus \big( \phi_X(P_X) \cup \phi_Y(P_Y) \big)
$$

**Check against Supplementary Fig. 3.**

- **3c**, $A = $ `ACGGTG` with $B = $ `ACCG`: both are plain, the path uses all their edges, and every weight is $0$. $X$ has the edges $(t{-}1, t)$ plus the edge $(2, 5)$ taken from $B$.
- **3d**, $X$ with $C = $ `GCTG`: the path takes the edge $(2, 5)$ of $X$. The edges $(2, 3)$ and $(4, 5)$ touch the path unused and get $w_{\text{unused}}$ (the asterisks). The edge $(3, 4)$ lies inside the fragment and keeps $0$, and the used edge $(2, 5)$ has $0$.
- **3e**, $X$ with $D = $ `GCGATG`: every vertex is matched, and the edge $(2, 5)$ of $X$ is the only unused one. It stays in $Z$ with weight $w_{\text{unused}}$ (the asterisk over the arc).

---

## 8. Summary of the output

$$
\big(Z,\; \mathcal{A},\; \mathrm{score}\big) = \Big(\big(L, \sigma_Z, E_Z, w_Z\big),\; \big((a_t, b_t, \pi_t)\big)_{t=1}^{L},\; M(n{+}1, m{+}1)\Big)
$$

**The multiple alignment of the leaves.** Each leaf $r$ with sequence $c_1 \dots c_n$ has the row $R(r) = c_1 \dots c_n$. For a leaf $r$ below $X$, and likewise below $Y$ with $b_t$:

$$
R_Z(r)_t =
\begin{cases}
R_X(r)_{a_t} & \text{if } a_t \neq - \\
- & \text{otherwise}
\end{cases}
$$

$Z$ alone, with only states, edges and weights, does not determine $\mathcal{A}$: aligning $X = $ `A` with $Y = $ `A` as `A-`/`-A` or as `-A`/`A-` gives the same $Z$. The maps $(a_t, b_t)$ must be kept with $Z$ to recover the multiple alignment.
