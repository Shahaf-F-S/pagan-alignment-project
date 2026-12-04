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
| $w_{\text{unused}}$ | weight added to an edge each time an alignment leaves it unused (Section 7.3) |

The last is needed only for the weights of $Z$. The alphabet is $\Sigma = \lbrace A, C, G, T \rbrace$, and the transition pairs are $\mathcal{T} = \big\lbrace \lbrace A, G \rbrace, \lbrace C, T \rbrace \big\rbrace$.

---

## 2. Input: sequence graphs

A **sequence graph** with $n \ge 0$ characters is a tuple

$$
X = (n,\; \sigma_X,\; E_X,\; w_X,\; \mathrm{age}_X)
$$

- **Vertices** $V_X = \lbrace 0, 1, \dots, n{+}1 \rbrace$: $0$ is the start, $n{+}1$ the end, and $1, \dots, n$ are characters.
- **States** $\sigma_X : \lbrace 1, \dots, n \rbrace \to 2^{\Sigma} \setminus \lbrace \emptyset \rbrace$: the set of possible characters at each vertex.
- **Edges** $E_X \subseteq \lbrace (k, i) : 0 \le k < i \le n{+}1 \rbrace$, such that every vertex except $0$ has an incoming edge and every vertex except $n{+}1$ has an outgoing edge.
- **Weights** $w_X : E_X \to \mathbb{R}$.
- **Ages** $\mathrm{age}_X : V_X \to \lbrace 0, 1, 2, \dots \rbrace$: how many alignments in a row have jumped over each vertex. They are needed only for the weights of $Z$.

All edges point forward, so a path from $0$ to $n{+}1$ is an increasing vertex sequence. Such a path always exists: following incoming edges back from $n{+}1$ must end at $0$. An edge $(k, i)$ jumps over exactly the vertices $k{+}1, \dots, i{-}1$.

The second input is $Y = (m, \sigma_Y, E_Y, w_Y, \mathrm{age}_Y)$, with indices $j$ and $l$.

**A plain sequence** $c_1 c_2 \dots c_n \in \Sigma^n$ is the graph $\big(n,\; i \mapsto \lbrace c_i \rbrace,\; \lbrace (i{-}1, i) \rbrace_{i=1}^{n+1},\; 0,\; 0\big)$, with every weight and age $0$.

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

**Predecessor table.** Once the predecessor cell $(k^*, l^*)$ is fixed (Sections 5.3–5.6), the predecessor table is the one with the largest value there, after the gap penalty. There is one definition for each matrix.

**For $M$:**

$$
S^*_{M, (k^*, l^*)} = \operatorname*{arg\,max}_{M,\, G_X,\, G_Y} \big\lbrace M(k^*, l^*),\;\; G_X(k^*, l^*),\;\; G_Y(k^*, l^*) \big\rbrace
$$

**For $G_X$**, where $l^* = j$:

$$
S^*_{G_X, (k^*, l^*)} = \operatorname*{arg\,max}_{M,\, G_X,\, G_Y} \big\lbrace M(k^*, l^*) - o,\;\; G_X(k^*, l^*) - e,\;\; G_Y(k^*, l^*) - o \big\rbrace
$$

**For $G_Y$**, where $k^* = i$:

$$
S^*_{G_Y, (k^*, l^*)} = \operatorname*{arg\,max}_{M,\, G_X,\, G_Y} \big\lbrace M(k^*, l^*) - o,\;\; G_X(k^*, l^*) - o,\;\; G_Y(k^*, l^*) - e \big\rbrace
$$

On a tie, take the first of the tied tables in the order $M, G_X, G_Y$.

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

**Predecessor table.** $S^*_{M, (k^*, l^*)}$ as in 5.1.

**Backpointer:**

$$
B_M(i, j) = \big(S^*_{M, (k^*, l^*)},\; k^*,\; l^*\big)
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

**Predecessor table.** $S^*_{G_X, (k^*, l^*)}$ as in 5.1, with $l^* = j$.

**Backpointer:**

$$
B_{G_X}(i, j) = \big(S^*_{G_X, (k^*, l^*)},\; k^*,\; j\big)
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

**Predecessor table.** $S^*_{G_Y, (k^*, l^*)}$ as in 5.1, with $k^* = i$.

**Backpointer:**

$$
B_{G_Y}(i, j) = \big(S^*_{G_Y, (k^*, l^*)},\; i,\; l^*\big)
$$

### 5.6 End cell $(n{+}1, m{+}1)$

**Value.** The two end vertices are matched only with each other, at no substitution cost:

$$
M(n{+}1, m{+}1) = \max_{\substack{(k, n+1) \in E_X \\ (l, m+1) \in E_Y}} \Phi_M\big((k, l) \to (n{+}1, m{+}1)\big)
$$

**Backpointer.** $k^*$, $l^*$ and $S^*_{M, (k^*, l^*)}$ as in 5.3, with $i = n{+}1$ and $j = m{+}1$:

$$
B_M(n{+}1, m{+}1) = \big(S^*_{M, (k^*, l^*)},\; k^*,\; l^*\big)
$$

### 5.7 Notes

- A backpointer is defined only for a cell whose value is finite. Cells with value $-\infty$ are never reached by the traceback.
- The tie-breaking rules make every backpointer unique. Among equally good moves, the one that jumps over the fewest vertices of $X$ wins, then the fewest of $Y$, then the source table $M$ before $G_X$ before $G_Y$.
- If $X$ and $Y$ are plain sequences, the only edges are $(i{-}1, i)$ and $(j{-}1, j)$ with weight $0$. Every predecessor set then has one element, only the table rule can break ties, and the recurrences reduce to Gotoh's (1982).

---

## 6. Traceback and the alignment $\mathcal{A}$

**Path.** Follow the backpointers from the end cell $(M, n{+}1, m{+}1)$ to the start cell $(M, 0, 0)$. The path is finite because $i + j$ strictly decreases.

**Visited columns.** Each cell on the path, except the start and end cells, gives one column of the alignment:

| Cell | Column |
|---|---|
| $M(i, j)$ | $(i, j)$ |
| $G_X(i, j)$ | $(i, -)$ |
| $G_Y(i, j)$ | $(-, j)$ |

**Jumped-over columns.** When the path takes an edge $(k, i)$ of $X$, it jumps over the vertices $k{+}1, \dots, i{-}1$. Each of them gets a column of its own, just before the column of $i$, and likewise for $Y$. If one move jumps over vertices of both graphs, those of $Y$ come first.

**The alignment** is the list of all columns in path order:

$$
\mathcal{A} = \big((a_t, b_t)\big)_{t=1}^{L}
$$

Every vertex $1..n$ of $X$ is in exactly one column, in increasing order, and so is every vertex $1..m$ of $Y$.

For example, if the path goes from $M(2, 2)$ to $M(5, 3)$, it jumps over vertices 3 and 4 of $X$, and the columns are $(2, 2), (3, -), (4, -), (5, 3)$.

---

## 7. Output: the parent graph $Z$

$$
Z = (L,\; \sigma_Z,\; E_Z,\; w_Z,\; \mathrm{age}_Z)
$$

Vertex $t$ of $Z$ is column $t$ of $\mathcal{A}$, and $0$ and $L{+}1$ are the start and end.

### 7.1 States and ages

**States** follow Fitch parsimony, where a gap has no states, $\sigma_X(-) = \sigma_Y(-) = \emptyset$:

$$
\sigma_Z(t) =
\begin{cases}
\sigma_X(a_t) \cap \sigma_Y(b_t) & \text{if this is not empty} \\
\sigma_X(a_t) \cup \sigma_Y(b_t) & \text{otherwise}
\end{cases}
$$

**Ages** count how many alignments in a row have jumped over a vertex:

$$
\mathrm{age}_Z(t) =
\begin{cases}
\mathrm{age}_X(a_t) + 1 & \text{if the path jumped over } a_t \\
\mathrm{age}_Y(b_t) + 1 & \text{if the path jumped over } b_t \\
0 & \text{otherwise, and for the start and end}
\end{cases}
$$

### 7.2 Edges

Let $\phi_X(i)$ be the column that holds vertex $i$ of $X$, with $\phi_X(0) = 0$ and $\phi_X(n{+}1) = L{+}1$, and likewise $\phi_Y$. The edges of $Z$ are:

1. every edge $(k, i)$ of $X$, as $(\phi_X(k), \phi_X(i))$;
2. every edge $(l, j)$ of $Y$, as $(\phi_Y(l), \phi_Y(j))$;
3. an edge $(t{-}1, t)$ wherever one of these two columns holds only a vertex of $X$ and the other only a vertex of $Y$.

An edge that both children give is kept once, as the copy from $X$. Every vertex keeps the incoming and outgoing edges it had in its child, so $Z$ is again a sequence graph (Section 2).

### 7.3 Weights

The path **used** the edge $(k, i)$ of $X$ if it visits $k$ and $i$ but no vertex of $X$ between them. The start and end count as visited. An edge $(k, i)$ of $X$ that becomes $(u, v)$ in $Z$ has the weight

$$
w_Z(u, v) =
\begin{cases}
0 & \text{if } \mathrm{age}_Z(u) = \mathrm{age}_Z(v), \text{ and the path used } (k, i) \text{ or } \mathrm{age}_Z(u) > 0 \\
w_X(k, i) + w_{\text{unused}} & \text{otherwise}
\end{cases}
$$

and likewise for an edge of $Y$. The edges added by rule 3 have weight $0$.

So an edge on the path costs nothing, and neither does an edge inside a fragment that was jumped over as a whole. The other edges are penalised: those that lead into or out of such a fragment, and those that the path could have taken but did not. They are the edges marked unused ($*$) in the paper's Fig. 1c and Supplementary Fig. 3d–e.

**Check against Supplementary Fig. 3.**

- **3c**, $A = $ `ACGGTG` with $B = $ `ACCG`: the path uses every edge, so every weight is $0$. $X$ has the edges $(t{-}1, t)$ plus the edge $(2, 5)$ taken from $B$.
- **3d**, $X$ with $C = $ `GCTG`: the path takes the edge $(2, 5)$ of $X$ and jumps over vertices 3 and 4, which get age 1. The edges $(2, 3)$ and $(4, 5)$ join different ages and get $w_{\text{unused}}$ (the asterisks). The edges $(3, 4)$ and $(2, 5)$ have weight $0$.
- **3e**, $X$ with $D = $ `GCGATG`: every vertex is matched, and the edge $(2, 5)$ of $X$ is the only unused one. It gets $w_{\text{unused}}$ (the asterisk over the arc).

### 7.4 Differences from the PAGAN program

For the same path, Sections 6 and 7 follow the code of PAGAN 0.33, the version used in the paper, which has $w_{\text{unused}} = \ln 0.2$. The program differs in three ways:

- **It removes old edges.** By default, it drops an edge that has been unused for more than 10 alignments or more than 0.5 of branch length, and has a similar limit for jumped-over fragments.
- **It also measures age in branch length.** Two vertices jumped over equally often can therefore differ in age.
- **It misses one used edge.** When an alignment ends in a gap, it treats the last edge of the gapped sequence as unused. Later versions fix this.

---

## 8. Summary of the output

$$
\big(Z,\; \mathcal{A},\; \mathrm{score}\big) = \Big(\big(L, \sigma_Z, E_Z, w_Z, \mathrm{age}_Z\big),\; \big((a_t, b_t)\big)_{t=1}^{L},\; M(n{+}1, m{+}1)\Big)
$$

**The multiple alignment of the leaves.** Each leaf $r$ with sequence $c_1 \dots c_n$ has the row $R(r) = c_1 \dots c_n$. For a leaf $r$ below $X$, and likewise below $Y$ with $b_t$:

$$
R_Z(r)_t =
\begin{cases}
R_X(r)_{a_t} & \text{if } a_t \neq - \\
- & \text{otherwise}
\end{cases}
$$

$Z$ alone does not determine $\mathcal{A}$: aligning $X = $ `A` with $Y = $ `A` as `A-`/`-A` or as `-A`/`A-` gives the same $Z$. The maps $(a_t, b_t)$ must be kept with $Z$ to recover the multiple alignment.

---

## 9. Pseudocode

The whole step, from two graphs to the parent graph. Edges into a vertex are always tried from the largest start vertex to the smallest, and tables in the order $M, G_X, G_Y$. Together with the strict inequality in $\mathrm{Try}$, this gives the tie-breaking rules of Section 5.

$$
\begin{array}{l}
\hline
\mathbf{PaganStep}(X, Y) \\
\hline
\mathrm{FillTables}(X, Y) \\
\mathcal{A} \leftarrow \mathrm{Traceback}(X, Y) \\
Z \leftarrow \mathrm{BuildParent}(X, Y, \mathcal{A}) \\
\textbf{return } Z, \mathcal{A}, M(n{+}1, m{+}1) \\
\hline
\end{array}
$$

**Fill the tables** (Section 5). $\mathrm{Try}$ keeps a move if it is better than the best one so far:

$$
\begin{array}{l}
\hline
\mathbf{FillTables}(X, Y) \\
\hline
M(i, j), G_X(i, j), G_Y(i, j) \leftarrow -\infty \text{ for all } i, j \\
M(0, 0) \leftarrow 0 \\
\textbf{for } i = 0, \dots, n{+}1 \textbf{ do} \\
\quad \textbf{for } j = 0, \dots, m{+}1 \textbf{ do} \\
\quad\quad \textbf{if } (1 \le i \le n \text{ and } 1 \le j \le m) \text{ or } (i, j) = (n{+}1, m{+}1) \textbf{ then} \quad \triangleright \text{ match} \\
\quad\quad\quad c \leftarrow 0 \text{ if } (i, j) = (n{+}1, m{+}1), \text{ else } s\big(\sigma_X(i), \sigma_Y(j)\big) \\
\quad\quad\quad \textbf{for each } (k, i) \in E_X, \text{ each } (l, j) \in E_Y, \text{ each table } S \textbf{ do} \\
\quad\quad\quad\quad \mathrm{Try}\big(M, i, j, S, k, l, S(k, l) + w_X(k, i) + w_Y(l, j) + c\big) \\
\quad\quad \textbf{if } 1 \le i \le n \text{ and } j \le m \textbf{ then} \quad \triangleright \text{ } x_i \text{ against a gap} \\
\quad\quad\quad \textbf{for each } (k, i) \in E_X, \text{ each table } S \textbf{ do} \\
\quad\quad\quad\quad g \leftarrow e \text{ if } S = G_X, \text{ else } o \\
\quad\quad\quad\quad \mathrm{Try}\big(G_X, i, j, S, k, j, S(k, j) + w_X(k, i) - g\big) \\
\quad\quad \textbf{if } 1 \le j \le m \text{ and } i \le n \textbf{ then} \quad \triangleright \text{ } y_j \text{ against a gap} \\
\quad\quad\quad \textbf{for each } (l, j) \in E_Y, \text{ each table } S \textbf{ do} \\
\quad\quad\quad\quad g \leftarrow e \text{ if } S = G_Y, \text{ else } o \\
\quad\quad\quad\quad \mathrm{Try}\big(G_Y, i, j, S, i, l, S(i, l) + w_Y(l, j) - g\big) \\
\hline
\end{array}
$$

$$
\begin{array}{l}
\hline
\mathbf{Try}(T, i, j, S, k, l, v) \\
\hline
\textbf{if } v \gt T(i, j) \textbf{ then} \\
\quad T(i, j) \leftarrow v \\
\quad B_T(i, j) \leftarrow (S, k, l) \\
\hline
\end{array}
$$

**Read off the alignment** (Section 6). This also marks the jumped-over vertices and the used edges, which the next part needs:

$$
\begin{array}{l}
\hline
\mathbf{Traceback}(X, Y) \\
\hline
\mathcal{A} \leftarrow \text{empty list} \\
(T, i, j) \leftarrow (M, n{+}1, m{+}1) \\
\textbf{while } (T, i, j) \neq (M, 0, 0) \textbf{ do} \\
\quad (S, k, l) \leftarrow B_T(i, j) \\
\quad \textbf{if } T \neq G_Y \textbf{ then } \text{mark the edge } (k, i) \text{ of } X \text{ as used} \\
\quad \textbf{if } T \neq G_X \textbf{ then } \text{mark the edge } (l, j) \text{ of } Y \text{ as used} \\
\quad \textbf{for } a = i{-}1 \text{ down to } k{+}1 \textbf{ do} \\
\quad\quad \text{put } (a, -) \text{ at the front of } \mathcal{A} \text{ and mark } a \text{ of } X \text{ as jumped over} \\
\quad \textbf{for } b = j{-}1 \text{ down to } l{+}1 \textbf{ do} \\
\quad\quad \text{put } (-, b) \text{ at the front of } \mathcal{A} \text{ and mark } b \text{ of } Y \text{ as jumped over} \\
\quad \textbf{if } S = M \text{ and } (k, l) \neq (0, 0) \textbf{ then } \text{put } (k, l) \text{ at the front of } \mathcal{A} \\
\quad \textbf{if } S = G_X \textbf{ then } \text{put } (k, -) \text{ at the front of } \mathcal{A} \\
\quad \textbf{if } S = G_Y \textbf{ then } \text{put } (-, l) \text{ at the front of } \mathcal{A} \\
\quad (T, i, j) \leftarrow (S, k, l) \\
\textbf{return } \mathcal{A} \\
\hline
\end{array}
$$

**Build the parent graph** (Section 7):

$$
\begin{array}{l}
\hline
\mathbf{BuildParent}(X, Y, \mathcal{A}) \\
\hline
L \leftarrow \text{number of columns in } \mathcal{A} \\
\phi_X(0), \phi_Y(0) \leftarrow 0 \quad \text{and} \quad \phi_X(n{+}1), \phi_Y(m{+}1) \leftarrow L{+}1 \\
\mathrm{age}_Z(0), \mathrm{age}_Z(L{+}1) \leftarrow 0 \\
\textbf{for } t = 1, \dots, L \textbf{ do} \quad \triangleright \text{ vertices} \\
\quad (a, b) \leftarrow \text{column } t \text{ of } \mathcal{A} \\
\quad \textbf{if } a \neq - \textbf{ then } \phi_X(a) \leftarrow t \\
\quad \textbf{if } b \neq - \textbf{ then } \phi_Y(b) \leftarrow t \\
\quad \sigma_Z(t) \leftarrow \sigma_X(a) \cap \sigma_Y(b) \quad \triangleright \text{ a gap has no states} \\
\quad \textbf{if } \sigma_Z(t) = \emptyset \textbf{ then } \sigma_Z(t) \leftarrow \sigma_X(a) \cup \sigma_Y(b) \\
\quad \textbf{if } a \text{ is jumped over} \textbf{ then } \mathrm{age}_Z(t) \leftarrow \mathrm{age}_X(a) + 1 \\
\quad \textbf{else if } b \text{ is jumped over} \textbf{ then } \mathrm{age}_Z(t) \leftarrow \mathrm{age}_Y(b) + 1 \\
\quad \textbf{else } \mathrm{age}_Z(t) \leftarrow 0 \\
\textbf{for } C = X, \text{ then } Y \textbf{ do} \quad \triangleright \text{ the children's edges} \\
\quad \textbf{for each } (k, i) \in E_C \textbf{ do} \\
\quad\quad (u, v) \leftarrow \big(\phi_C(k), \phi_C(i)\big) \\
\quad\quad \textbf{if } (u, v) \notin E_Z \textbf{ then} \\
\quad\quad\quad \text{add } (u, v) \text{ to } E_Z \\
\quad\quad\quad \textbf{if } \mathrm{age}_Z(u) = \mathrm{age}_Z(v) \text{ and } \big(\mathrm{age}_Z(u) \gt 0 \text{ or } (k, i) \text{ is used}\big) \textbf{ then} \\
\quad\quad\quad\quad w_Z(u, v) \leftarrow 0 \\
\quad\quad\quad \textbf{else } w_Z(u, v) \leftarrow w_C(k, i) + w_{\text{unused}} \\
\textbf{for } t = 2, \dots, L \textbf{ do} \quad \triangleright \text{ new edges} \\
\quad \textbf{if } \text{one of the columns } t{-}1, t \text{ is } (a, -) \text{ and the other is } (-, b) \textbf{ then} \\
\quad\quad \text{add } (t{-}1, t) \text{ to } E_Z \text{ with } w_Z(t{-}1, t) \leftarrow 0 \\
\textbf{return } Z \\
\hline
\end{array}
$$

**Complexity.** Filling the tables takes $O(|E_X| \cdot |E_Y|)$ time and $O(n m)$ space. The traceback and the parent graph then take only $O(|E_X| + |E_Y|)$ time and space.
