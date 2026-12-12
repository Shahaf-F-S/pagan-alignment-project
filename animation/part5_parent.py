# part5_parent.py

"""Building the parent graph: its states, ages, edges and weights. Then the whole step, and the tree."""

from style import *
from example import *
from part1_motivation import letters_row, named_row
from part4_traceback import column_box

PART = "5 · Producing the parent graph"

X, Y, Z = SECOND.X, SECOND.Y, SECOND.Z


def until(first: str, stop: str) -> str:
    """The source from the line ``first`` up to, but without, the line ``stop``."""
    return "\n".join(part(first, stop).splitlines()[:-1]).rstrip()


def set_label(states: set, px: float) -> VMobject:
    return text("/".join(sorted(states)), px, INK, weight="SEMIBOLD") if states else Line(
        LEFT * 0.12, RIGHT * 0.12, color=GREY, stroke_width=4)


class ParentStates(Slide):
    part, heading = PART, "One vertex for each column"

    def construct(self):
        code = self.corner(CodePanel(whole("state"), px=26))
        formula = tex(r"""\sigma_Z(t) = \begin{cases} \sigma_X(a_t) \cap \sigma_Y(b_t) & \text{if not empty} \\[4pt]
            \sigma_X(a_t) \cup \sigma_Y(b_t) & \text{otherwise} \end{cases}""", px=44)
        put(formula, LEFT_EDGE, 2.2)
        dx, x0 = 1.75, -4.8
        columns = VGroup()

        for n, (a, b) in enumerate(SECOND.columns):
            box = RoundedRectangle(corner_radius=0.1, width=1.2, height=1.45, fill_color="#FFFFFF", fill_opacity=1,
                                   stroke_color=LINE, stroke_width=2).move_to([x0 + dx * n, -0.05, 0])
            pair = VGroup(*(set_label(g.states.get(v, set()), 36).move_to(box.get_center() + UP * y)
                            for g, v, y in ((X, a, 0.36), (Y, b, -0.36))))
            columns.add(VGroup(box.set_z_index(1), pair.set_z_index(2)))

        names = VGroup(tex(r"\sigma_X", px=40, color=MUTED).move_to([x0 - 1.2, 0.31, 0]),
                       tex(r"\sigma_Y", px=40, color=MUTED).move_to([x0 - 1.2, -0.41, 0]))
        graph = GraphView(Z, dx=dx, size=0.8, px=38)
        graph.shift(np.array([x0, -2.1, 0]) - graph.v[1][0].get_center())
        self.say("The parent graph <i>Z</i> of the second alignment gets one vertex for each column.", FadeIn(formula), FadeIn(code),
                 FadeIn(columns), FadeIn(names))

        def make(t: int) -> list[Animation]:
            return [TransformFromCopy(columns[t - 1][1], graph.v[t][1]), FadeIn(graph.v[t][0]), FadeIn(graph.idx[t]),
                    columns[t - 1][0].animate.set_stroke(TEAL, width=4)]

        self.say("If the two sides share a state, only what they share is kept.", *make(2), code.focus("return"), run_time=1)
        self.say("So C or T, matched with T, becomes T.", *make(5), *make(6), run_time=1)
        self.say("If they share nothing, both are kept: A with G becomes A or G.", *make(1), run_time=1)
        self.say("A gap holds no states, so the other side is kept as it is.", *make(3), *make(4), run_time=1)
        self.finish()


class ParentAges(Slide):
    part, heading = PART, "The age of each vertex"

    def construct(self):
        code = self.corner(CodePanel(until("jumped_X", "states, ages"), px=21))
        formula = tex(r"""\mathrm{age}_Z(t) = \begin{cases} \mathrm{age}_X(a_t) + 1 & \text{if jumped over in } X \\[3pt]
            \mathrm{age}_Y(b_t) + 1 & \text{if jumped over in } Y \\[3pt] 0 & \text{otherwise} \end{cases}""", px=40)
        put(formula, LEFT_EDGE, 2.3)
        dx = 1.3
        graph = GraphView(X, dx=dx, size=0.7, px=34)
        put(graph, -4.9, 0.55)
        names = VGroup(tex("X", px=44).move_to([-5.9, graph.v[0].get_center()[1], 0]),
                       tex(r"\mathrm{age}_X", px=40, color=MUTED).move_to([-5.9, -1.75, 0]),
                       tex(r"\mathrm{age}_Z", px=40, color=MUTED).move_to([-5.9, -2.6, 0]))

        def ages(values: dict, y: float, color: str) -> VGroup:
            return VGroup(*(tex(str(values[i]), px=44, color=color).move_to([graph.v[i].get_center()[0], y, 0])
                            for i in range(1, X.n + 1)))

        before, after = ages(X.ages, -1.75, INK), ages(Z.ages, -2.6, INK)
        self.say("The age of a vertex counts how many alignments in a row have jumped over it.", FadeIn(formula), FadeIn(code),
                 FadeIn(graph), FadeIn(names[:2]), FadeIn(before))
        route = [(0, 1), (1, 2), (2, 5), (5, 6), (6, 7)]
        self.say("This is the path that the alignment took through <i>X</i>.", *graph.paint(*route, color=TEAL, width=6))
        self.say("It jumped over vertices 3 and 4. Their age goes up by one.", *graph.paint(3, 4, color=AMBER),
                 FadeIn(names[2]), *(TransformFromCopy(before[i - 1], after[i - 1].set_color(AMBER)) for i in (3, 4)),
                 code.focus("if a in jumped_X", "return X.ages"), run_time=1.1)
        self.say("Every vertex that the path visited gets age 0, whatever its age was before.",
                 *(FadeIn(after[i - 1]) for i in (1, 2, 5, 6)), code.focus("return 0"))
        self.finish()


class Landing(Slide):
    part, heading = PART, "From vertices to columns"

    def construct(self):
        code = self.corner(CodePanel(until("col_X = {0", "used_X"), px=22))
        formula = VGroup(tex(r"\phi_X(i) = t \;\text{ where } a_t = i", px=44),
                         tex(r"\phi_Y(j) = t \;\text{ where } b_t = j", px=44)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        put(formula, LEFT_EDGE, 2.2)
        dx = 1.45
        left = -4.9
        top = GraphView(X, dx=dx, size=0.6, px=30)
        low = GraphView(Y, dx=dx, size=0.6, px=30, arcs=-1)

        for g, y in ((top, 0.35), (low, -2.65)):
            g.remove(g.edges)
            g.shift(np.array([left, y, 0]) - g.v[0].get_center())
            for i, label in g.idx.items():
                label.next_to(g.v[i], UP if g is top else DOWN, buff=0.1)

        slots = VGroup(*(
            VGroup(RoundedRectangle(corner_radius=0.08, width=0.85, height=0.55, fill_color=TEAL_PALE, fill_opacity=1,
                                    stroke_width=0), tex(str(t), px=38, color=TEAL)).move_to([left + dx * t, -1.15, 0])
            for t in range(len(SECOND.columns) + 2)
        ))
        for slot in slots:
            slot[1].move_to(slot[0])

        names = VGroup(tex("X", px=44).move_to([-6.0, 0.35, 0]), text("column", 26, MUTED).move_to([-6.0, -1.15, 0]),
                       tex("Y", px=44).move_to([-6.0, -2.65, 0]))
        self.say("Every vertex of <i>X</i> and <i>Y</i> is now in exactly one column. Note its number.", FadeIn(formula), FadeIn(code),
                 FadeIn(top), FadeIn(low), FadeIn(slots), FadeIn(names))
        col_X = {0: 0, X.n + 1: len(SECOND.columns) + 1} | {a: t for t, (a, b) in enumerate(SECOND.columns, 1) if a}
        col_Y = {0: 0, Y.n + 1: len(SECOND.columns) + 1} | {b: t for t, (a, b) in enumerate(SECOND.columns, 1) if b}

        def link(g: GraphView, i: int, t: int, up: int) -> DashedLine:
            start = g.v[i].get_center() - UP * up * 0.34
            return DashedLine(start, slots[t][0].get_center() + UP * up * 0.3, color=INK, stroke_width=2.6, dash_length=0.08)

        ends = [link(top, 0, 0, 1), link(top, X.n + 1, col_X[X.n + 1], 1), link(low, 0, 0, -1), link(low, Y.n + 1, col_Y[Y.n + 1], -1)]
        self.say("The start and the end are fixed.", *map(Create, ends), code.focus("col_X = {0", "col_Y = {0"))
        self.say("The vertices of <i>X</i>…", LaggedStart(*(Create(link(top, i, col_X[i], 1)) for i in range(1, X.n + 1)), lag_ratio=0.3),
                 code.focus("for t", "col_X[a]"), run_time=1.6, pause=0.8)
        self.say("…and those of <i>Y</i>, where vertex 3 lands in column 5, and vertex 4 in column 6.",
                 LaggedStart(*(Create(link(low, j, col_Y[j], -1)) for j in range(1, Y.n + 1)), lag_ratio=0.3),
                 code.focus("if b is not None", "col_Y[b]"), run_time=1.6)
        self.finish()


class ParentEdges(Slide):
    part, heading = PART, "The edges come along"

    def construct(self):
        code = self.corner(CodePanel(until("weights = {}", "for t in range(2"), px=21))
        formula = VGroup(tex(r"(k, i) \;\mapsto\; \big(\phi_X(k),\, \phi_X(i)\big)", px=44),
                         tex(r"(l, j) \;\mapsto\; \big(\phi_Y(l),\, \phi_Y(j)\big)", px=44)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        put(formula, LEFT_EDGE, 2.2)
        dx, left = 1.3, -4.9
        places = [0, *(t for t, (a, b) in enumerate(SECOND.columns, 1) if b), len(SECOND.columns) + 1]
        top = GraphView(X, dx=dx, size=0.5, px=25, indices=False)
        middle = GraphView(Z, dx=dx, size=0.62, px=30, indices=False)
        low = GraphView(Y, dx=dx, size=0.5, px=25, indices=False, at=places)

        for g, y in ((top, 0.1), (middle, -1.55), (low, -2.75)):
            g.shift(np.array([left, y, 0]) - g.v[0].get_center())

        names = VGroup(*(tex(n, px=44).move_to([-5.7, y, 0]) for n, y in (("X", 0.1), ("Z", -1.55), ("Y", -2.75))))
        self.say("Both graphs, with every vertex at its column, and the vertices of <i>Z</i> between them.", FadeIn(formula),
                 FadeIn(code), FadeIn(top), FadeIn(middle.vertices), FadeIn(low), FadeIn(names))
        assert set(Z.weights) == set(X.weights)
        self.say("An edge of <i>X</i> becomes an edge between the columns of its two ends.",
                 LaggedStart(*(TransformFromCopy(top.e[e], middle.e[e]) for e in sorted(X.weights)), lag_ratio=0.25),
                 code.focus("for (k, i)", "weights[u, v] ="), run_time=2.5)
        column = dict(enumerate(places))
        moved = VGroup(*(low.e[e].copy() for e in low.e))
        goals = [(column[l], column[j]) for l, j in low.e]
        assert all(g in middle.e for g in goals)
        self.say("So does an edge of <i>Y</i>. Often the edge is already there, and then nothing changes.",
                 LaggedStart(*(Transform(m, middle.e[g].copy().set_color(TEAL)) for m, g in zip(moved, goals)), lag_ratio=0.25),
                 code.focus("for (l, j)", "if (u, v) not in"), run_time=2.5)
        self.play(FadeOut(moved), run_time=0.5)
        self.say("Here <i>Y</i> adds no new edge: even its edge from C to T is the one that jumps in <i>X</i>.", *middle.paint((2, 5), color=TEAL, width=5),
                 *low.paint((2, 3), color=TEAL, width=5))
        self.finish()


class NewEdge(Slide):
    part, heading = PART, "One more kind of edge"

    def construct(self):
        code = self.corner(CodePanel(until("for t in range(2", "return Graph(L"), px=23))
        formula = put(tex(r"(t{-}1,\; t) \quad \text{with weight } 0", px=46), LEFT_EDGE, 2.1)
        left, right = step.plain("ACG"), step.plain("ATG")
        path = [("M", 0, 0), ("M", 1, 1), ("GX", 2, 1), ("GY", 2, 2), ("M", 3, 3), ("M", 4, 4)]
        columns = step.read_columns(path)
        both = step.build_parent(left, right, path, columns)
        assert columns == [(1, 1), (2, None), (None, 2), (3, 3)]
        new = (2, 3)
        dx = 1.9
        graph = GraphView(both, dx=dx, size=0.85, px=42, indices=False)
        graph.shift(np.array([-5.2, -2.2, 0]) - graph.v[0].get_center())
        rows = [letters_row(r, dx, 44) for r in step.leaf_rows({"X": "ACG"}, {"Y": "ATG"}, columns).values()]

        for n, row in enumerate(rows):
            row.shift(np.array([-5.2 + dx, 0.35 - 0.6 * n, 0]) - row[0].get_center())

        names = VGroup(*(tex(n, px=44, color=MUTED).move_to([-5.2 + 0.7, 0.35 - 0.6 * r, 0]) for r, n in enumerate("XY")))
        self.say("Another example: here a vertex of <i>X</i> alone is followed directly by a vertex of <i>Y</i> alone.",
                 FadeIn(VGroup(*rows)), FadeIn(names), FadeIn(graph.vertices))
        old = VGroup(*(graph.e[e] for e in graph.e if e != new))
        self.say("The edges of <i>X</i> go around T, and the edges of <i>Y</i> go around C. No edge joins C and T.",
                 LaggedStart(*map(Create, old), lag_ratio=0.2), run_time=1.6)
        self.say("But the alignment does pass from one to the other. So this edge is added.", Create(graph.e[new].set_color(AMBER).set_stroke(width=6)),
                 FadeIn(formula), FadeIn(code), run_time=1.1)
        self.say("It happens when a column without <i>Y</i> and a column without <i>X</i> are neighbours.",
                 code.focus("x_then_y", "y_then_x"))
        self.finish()


class Weights(Slide):
    part, heading = PART, "A price for unused edges"

    def construct(self):
        code = self.corner(CodePanel(until("used_X = {", "used_Y = {") + "\n\n" + whole("weight"), px=22))
        formula = tex(r"""w_Z(u, v) = \begin{cases} 0 & \text{if } \mathrm{age}_Z(u) = \mathrm{age}_Z(v) \text{ and} \\
            & (\text{used, or } \mathrm{age}_Z(u) > 0) \\[5pt] w_X(k, i) + w_{\text{unused}} & \text{otherwise} \end{cases}""", px=40)
        put(formula, LEFT_EDGE, 2.2)
        dx = 1.6
        graph = GraphView(Z, dx=dx, size=0.74, px=36, indices=False)
        graph.shift(np.array([-5.1, -1.65, 0]) - graph.v[0].get_center())
        ages = VGroup(*(tex(str(Z.ages[i]), px=38, color=AMBER if Z.ages[i] else MUTED).move_to([graph.v[i].get_center()[0], -2.5, 0])
                        for i in range(Z.n + 2)))
        name = tex(r"\mathrm{age}_Z", px=38, color=MUTED).move_to([-6.1, -2.5, 0])
        self.say("Last, the weights of the edges of <i>Z</i>.", FadeIn(formula), FadeIn(code), FadeIn(graph), FadeIn(ages), FadeIn(name))

        def price(k: int, i: int, color: str) -> MathTex:
            label = tex(str(Z.weights[k, i]), px=40, color=color)
            middle = graph.e[k, i].get_center()
            return label.move_to(middle + UP * 0.32) if i == k + 1 else label.move_to([middle[0], graph.e[k, i].get_top()[1] + 0.25, 0])

        used = [(k, i) for (S, k, l), (T, i, j) in zip(SECOND.path, SECOND.path[1:])]
        assert all(Z.weights[e] == 0 for e in used)
        self.say("The edges that the path used stay free.", *graph.paint(*used, color=TEAL, width=5),
                 *(FadeIn(price(*e, TEAL), shift=UP * 0.1) for e in used), code.focus("if same_age", "return 0"))
        assert Z.weights[2, 3] == Z.weights[4, 5] == step.UNUSED and Z.weights[3, 4] == 0
        self.say("The edges into and out of the jumped vertices were not used. They get the weight −2.",
                 *graph.paint((2, 3), (4, 5), color=AMBER, width=5), *(FadeIn(price(*e, AMBER), shift=UP * 0.1) for e in ((2, 3), (4, 5))),
                 code.focus("return w + UNUSED"))
        self.say("Between two vertices that were jumped over together, the edge stays free.", FadeIn(price(3, 4, INK), shift=UP * 0.1),
                 graph.e[3, 4].animate.set_stroke(width=5), code.focus("if same_age", "return 0"))
        self.say("So the old branch is still there, but a later path pays to enter it and to leave it.", code.unfocus())
        self.finish()


class LeafRows(Slide):
    part, heading = PART, "Back to the sequences"

    def construct(self):
        code = self.corner(CodePanel(whole("leaf_rows"), px=22))
        formula = tex(r"""R_Z(r)_t = \begin{cases} R_X(r)_{a_t} & \text{if } a_t \neq - \\[4pt] - & \text{otherwise} \end{cases}""", px=44)
        put(formula, LEFT_EDGE, 2.15)
        self.say("A vertex of <i>X</i> stands for a whole column of earlier sequences. So keep one row for each leaf.",
                 FadeIn(formula), FadeIn(code))

        pitch, x0 = 0.62, -5.6
        old = VGroup(*(letters_row(ROWS_AB[name], pitch, 38) for name in "AB"))
        new = letters_row(SEQ_C, pitch, 38)

        for r, row in enumerate(old):
            row.shift(np.array([x0, -0.25 - 0.55 * r, 0]) - row[0].get_center() * RIGHT)
        new.shift(np.array([x0, -2.3, 0]) - new[0].get_center() * RIGHT)

        def names(letters_: str, y: float) -> VGroup:
            return VGroup(*(text(c, 30, TEAL, weight="BOLD").move_to([x0 - 0.6, y - 0.55 * n, 0]) for n, c in enumerate(letters_)))

        left = VGroup(names("AB", -0.25), old, tex(r"R_X", px=38, color=MUTED).move_to([x0 - 0.3, 0.35, 0]))
        low = VGroup(names("C", -2.3), new, tex(r"R_Y", px=38, color=MUTED).move_to([x0 - 0.3, -1.7, 0]))
        self.say("<i>X</i> brings the rows of A and B, and <i>Y</i> brings the row of C.", FadeIn(left), FadeIn(low))

        x1, p = 0.9, 0.78
        head = VGroup(*(
            tex("-" if v is None else str(v), px=32, color=MUTED).move_to([x1 + p * n, -0.4 - 0.4 * r, 0])
            for n, column in enumerate(SECOND.columns) for r, v in enumerate(column)
        ))
        tags = VGroup(*(tex(name, px=34, color=MUTED).move_to([x1 - 0.65, -0.4 - 0.4 * r, 0]) for r, name in enumerate(("a_t", "b_t"))))
        rows = [letters_row(ROWS_ABC[name], p, 40) for name in "ABC"]
        marks = VGroup()

        for r, row in enumerate(rows):
            y = -1.5 - 0.6 * r
            row.shift(np.array([x1, y, 0]) - row[0].get_center() * RIGHT)
            marks.add(text("ABC"[r], 32, TEAL, weight="BOLD").move_to([x1 - 0.65, y, 0]))

        self.say("The new columns say which position to copy.", FadeIn(head), FadeIn(tags), FadeIn(marks), pause=1.5)

        for n, (a, b) in enumerate(SECOND.columns):
            moves = []

            for r, (source, at) in enumerate(((old[0], a), (old[1], a), (new, b))):
                if at is None:
                    moves.append(FadeIn(rows[r][n]))
                else:
                    moves.append(TransformFromCopy(source[at - 1], rows[r][n]))

            glow = [code.focus("for r, row in rows_X", "for a, b")] if n == 0 else []
            self.play(*moves, *glow, run_time=0.8 if n < 3 else 0.5)
            self.wait(0.6 if n < 3 else 0.2)

        self.say("The row of C does the same with <i>b</i><sub>t</sub>. A column without a vertex of <i>Y</i> becomes a gap.", code.focus("for r, row in rows_Y", "return rows"))
        self.say("At the root, these rows are the finished multiple alignment.", code.unfocus())
        self.finish()


class WholeStep(Slide):
    part, heading = PART, "The whole step"

    def construct(self):
        code = self.corner(CodePanel(whole("pagan_step"), px=24))
        formula = put(tex(r"(\theta,\, X,\, Y) \;\longmapsto\; (Z,\, \mathcal{A},\, \mathrm{score})", px=48), LEFT_EDGE, 2.1)
        self.say("One step is these four functions, one after the other.", FadeIn(formula), FadeIn(code))

        def card(name: str, x: float, inside: Mobject, w: float) -> VGroup:
            box = RoundedRectangle(corner_radius=0.12, width=w, height=3.2, fill_color="#FFFFFF", fill_opacity=1, stroke_color=LINE,
                                   stroke_width=2).move_to([x + w / 2, -1.2, 0])
            title = text(name, 27, TEAL, weight="SEMIBOLD").move_to(box.get_top() + DOWN * 0.32)
            room = np.array([w - 0.4, 2.3])
            inside.scale(min(room[0] / inside.width, room[1] / inside.height)).move_to(box.get_center() + DOWN * 0.22)
            return VGroup(box.set_z_index(1), title.set_z_index(2), inside.set_z_index(2))

        table = TableView("M", X, Y, 0.5, 0.34, 18)
        table.remove(table.title, table.heads)
        table.add(table.fill_values(SECOND.value))
        trace = TableView("M", X, Y, 0.5, 0.34, 18)
        trace.remove(trace.title, trace.heads)
        cells = [c[1:] for c in SECOND.path]

        for c in cells:
            trace.cells[c].set_fill(TEAL_PALE)

        trace.add(*(pointer(trace.cells[b], trace.cells[a], AMBER, 3, 0.2) for a, b in zip(cells, cells[1:])))
        columns = VGroup(*(column_box(*c) for c in SECOND.columns)).arrange(RIGHT, buff=0.1)
        graph = GraphView(Z, dx=1.05, size=0.6, px=30, indices=False)
        cards = [card("fill the tables", -6.6, table, 2.6), card("trace back", -3.8, trace, 2.6), card("read the columns", -1.0, columns, 3.2),
                 card("build the parent graph", 2.4, graph, 4.2)]
        focus = (("value, back",), ("end =", "path ="), ("columns =",), ("Z = build",))
        words = ("Fill three tables with the best value and the backpointer of every cell.", "Follow the backpointers from the end cell.",
                 "Turn the path into columns.", "And build the graph that the next step will align.")

        for c, f, w in zip(cards, focus, words):
            self.say(w, FadeIn(c, shift=RIGHT * 0.3), code.focus(*f), pause=2.2)

        self.say("The result: the parent graph, the alignment, and its score.", code.focus("return Z"))
        self.finish()


class UpTheTree(Slide):
    part, heading = PART, "Up the tree"

    def construct(self):
        leaf = {"A": np.array([-5.0, -2.5, 0]), "B": np.array([-2.2, -2.5, 0]), "C": np.array([3.4, -2.5, 0])}
        one, two = np.array([-3.6, -0.5, 0]), np.array([0.2, 1.6, 0])
        rows = {name: named_row(name, seq, 0.36, 32) for name, seq in (("A", SEQ_A), ("B", SEQ_B), ("C", SEQ_C))}

        for name, row in rows.items():
            row.move_to(leaf[name])

        def node(label: str, at: np.ndarray) -> VGroup:
            return VGroup(Circle(radius=0.26, color=TEAL, fill_color=TEAL, fill_opacity=1), text(label, 28, "#FFFFFF", weight="BOLD")
                          ).move_to(at).set_z_index(2)

        def branch(a: np.ndarray, b: np.ndarray, width: float = 3, color: str = INK) -> Line:
            return Line(a, b, color=color, stroke_width=width)

        feet = {n: p + UP * 0.35 for n, p in leaf.items()}
        edges = {"A": branch(one, feet["A"]), "B": branch(one, feet["B"]), "C": branch(two, feet["C"]), "1": branch(two, one)}
        nodes = {"1": node("1", one), "2": node("2", two)}
        self.say("The step runs once at every inner node, children first.", FadeIn(VGroup(*edges.values())), FadeIn(VGroup(*nodes.values())),
                 FadeIn(VGroup(*rows.values())))
        first = GraphView(PARENT, dx=0.62, size=0.37, px=19, indices=False)
        first.move_to(one + RIGHT * 2.75 + UP * 0.1)

        def rise(*names: str) -> list[Animation]:
            return [edges[n].animate.set_color(TEAL).set_stroke(width=6) for n in names]

        self.say("At node 1, the step aligns A with B, and leaves their parent graph there.", *rise("A", "B"),
                 FadeIn(first, shift=UP * 0.4), run_time=1.2)
        self.say("That graph is an input of the next step, like any plain sequence.", *rise("1", "C"), run_time=1)
        final = VGroup(*(named_row(n, ROWS_ABC[n], 0.46, 38) for n in "ABC")).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        final.move_to(two + RIGHT * 3.6 + DOWN * 0.1)
        self.say("After the root, the rows of the leaves are the multiple alignment.", FadeIn(final, shift=UP * 0.3), run_time=1.2)
        self.finish(3)
