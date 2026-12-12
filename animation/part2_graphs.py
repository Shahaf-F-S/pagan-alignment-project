# part2_graphs.py

"""Sequence graphs, scores, and the three tables of cells that the step fills."""

from style import *
from example import *

PART = "2 · Graphs and tables"

X, Y = SECOND.X, SECOND.Y


class Session(VGroup):
    """A light panel that shows Python expressions with their values, one after the other."""

    def __init__(self, rows: list[tuple[str, str]], px: float = 24, split: int | None = None):
        super().__init__()
        advance, leading = px * PX * 0.5859375, px * PX * 1.65
        split = split or max(len(a) for a, _ in rows) + 2
        width = (split + max(len(b) for _, b in rows)) * advance + 0.5
        self.box = RoundedRectangle(corner_radius=0.12, width=width, height=leading * len(rows) + 0.3,
                                    fill_color=PANEL, fill_opacity=1, stroke_width=0)
        self.rows = VGroup()
        corner = self.box.get_corner(UL) + np.array([0.25, -0.15, 0])

        for n, (left, right) in enumerate(rows):
            row = VGroup()

            for string, column, color in ((left, 0, INK), (right, split, TEAL)):
                glyphs = mono("|" + string, px, color)
                rule = glyphs.submobjects[0]
                glyphs.shift(corner + DOWN * leading * (n + 0.5) + RIGHT * advance * (column - 0.5) - rule.get_center())
                row.add(VGroup(*glyphs.submobjects[1:]))

            self.rows.add(row)

        self.add(self.box, self.rows)


def python(value) -> str:
    """A value as Python shows it, with sets in alphabetical order."""
    if isinstance(value, set):
        return "{" + ", ".join(repr(v).replace("'", '"') for v in sorted(value)) + "}"

    return repr(value)


class OneStep(Slide):
    part, heading = PART, "One step"

    def construct(self):
        formula = put(tex("(", r"\theta", r",\;", "X", r",\;", "Y", ")", r"\;\longmapsto\;", "(", "Z", r",\;",
                          r"\mathcal{A}", r",\;", r"\mathrm{score}", ")", px=58), LEFT_EDGE, 2.2)
        code = self.corner(CodePanel(part("MATCH", "UNUSED"), px=28))
        blocks = {}

        def block(name: str, words: str, x: float, y: float, w: float = 2.7) -> VGroup:
            box = RoundedRectangle(corner_radius=0.12, width=w, height=1.1, fill_color="#FFFFFF", fill_opacity=1,
                                   stroke_color=LINE, stroke_width=2)
            inside = VGroup(tex(name, px=46, color=TEAL), text(words, 25, BODY)).arrange(DOWN, buff=0.13)
            blocks[name] = VGroup(box, inside.move_to(box)).move_to([x, y, 0])
            return blocks[name]

        machine = VGroup(RoundedRectangle(corner_radius=0.15, width=2.8, height=1.9, fill_color=TEAL, fill_opacity=1,
                                          stroke_width=0), text("one step", 36, "#FFFFFF", SERIF, "BOLD")).move_to([-0.6, -1.2, 0])
        inputs = VGroup(block("X", "a graph", -5.2, -0.5), block("Y", "a graph", -5.2, -1.9))
        outputs = VGroup(block("Z", "their parent graph", 4.4, 0.15, 4.0), block(r"\mathcal{A}", "the alignment", 4.4, -1.2, 4.0),
                         block(r"\mathrm{score}", "a number", 4.4, -2.55, 4.0))
        flow_in = VGroup(*(Arrow(b.get_right(), machine.get_left() + UP * y, buff=0.15, color=INK, stroke_width=4, tip_length=0.18)
                           for b, y in zip(inputs, (0.35, -0.35))))
        flow_out = VGroup(*(Arrow(machine.get_right() + UP * y, b.get_left(), buff=0.15, color=INK, stroke_width=4, tip_length=0.18)
                            for b, y in zip(outputs, (0.5, 0, -0.5))))

        self.say("At each node of the tree, one step takes the graphs <i>X</i> and <i>Y</i> of its two children.",
                 FadeIn(formula), FadeIn(inputs, shift=RIGHT * 0.3), FadeIn(machine), FadeIn(flow_in), run_time=1.1)
        self.say("It gives back their alignment, its score, and a graph <i>Z</i> for the node itself.",
                 FadeIn(outputs, shift=RIGHT * 0.3), FadeIn(flow_out), run_time=1.1)
        self.say("<i>θ</i> stands for six numbers that the user chooses. Here they are in Python.",
                 formula[1].animate.set_color(TEAL), FadeIn(code))
        self.say("Three scores for a match or a mismatch…", code.focus("MATCH", "TRANSVERSION"))
        self.say("…two costs for a gap, and a penalty for edges that an alignment leaves unused.", code.focus("OPEN", "UNUSED"))
        self.finish()


class GraphObject(Slide):
    part, heading = PART, "A sequence graph"

    def construct(self):
        formula = tex("X", "= (", "n", r",\;", r"\sigma_X", r",\;", "E_X", r",\;", "w_X", r",\;", r"\mathrm{age}_X", ")",
                      px=54)
        put(formula, LEFT_EDGE, 2.3)
        graph = put(GraphView(X, dx=1.0, size=0.58, px=28), LEFT_EDGE, 1.2)
        code = self.corner(CodePanel(whole("Graph"), px=24))
        rows = [("X.n", python(X.n)), ("X.states[5]", python(X.states[5])), ("X.weights[2, 5]", python(X.weights[2, 5])),
                ("X.ages[3]", python(X.ages[3])), ("X.sources(5)", python(X.sources(5)))]
        session = put(Session(rows, 27), LEFT_EDGE, -1.05)

        self.say("A sequence graph is five things. On the right, the same five things in Python.",
                 FadeIn(formula), FadeIn(graph), FadeIn(code), run_time=1.2)
        self.play(FadeIn(session.box), run_time=0.4)

        def show(words, index, lines, *animations, row=None, **options):
            glow = [formula[i].animate.set_color(TEAL if i in index else INK) for i in (2, 4, 6, 8, 10)]
            extra = [FadeIn(session.rows[row], shift=RIGHT * 0.2)] if row is not None else []
            self.say(words, *glow, code.focus(*lines), *animations, *extra, **options)

        numbers = VGroup(*(graph.idx[i] for i in range(1, 7)))
        show("<i>n</i> characters, with two more vertices: 0 is the start and <i>n</i> + 1 the end.", [2], ("n: int",),
             numbers.animate.set_color(TEAL).scale(1.15), row=0)
        labels = VGroup(*(graph.v[i][1] for i in range(1, 7)))
        show("States: the set of characters possible at each vertex. It can hold more than one.", [4], ("states",),
             numbers.animate.set_color(MUTED).scale(1 / 1.15), labels.animate.set_color(TEAL),
             graph.v[5][0].animate.set_stroke(TEAL, width=4), row=1)
        show("Edges, which always point forward. In Python they are the keys of one dictionary…", [6], ("weights",),
             labels.animate.set_color(INK), graph.v[5][0].animate.set_stroke(INK, width=2.2),
             *graph.paint(*graph.e, color=TEAL))
        zeros = VGroup()

        for (k, i), edge in graph.e.items():
            w = mono("0", 22, AMBER, "BOLD")
            zeros.add(w.move_to(edge.get_center() + UP * 0.26) if i == k + 1
                      else w.move_to([edge.get_center()[0], edge.get_top()[1] + 0.2, 0]))

        show("…and their weights are its values. This graph’s weights are all still 0.", [8], ("weights",),
             FadeIn(zeros, shift=UP * 0.1), row=2)
        show("Ages count how many alignments in a row have jumped over a vertex.", [10], ("ages",),
             FadeOut(zeros), *graph.paint(*graph.e, color=INK), graph.v[3][0].animate.set_stroke(TEAL, width=4), row=3)
        show("And a helper: the vertices with an edge into <i>i</i>, the largest first.", [], ("def sources", "return sorted"),
             graph.v[3][0].animate.set_stroke(INK, width=2.2), graph.v[5][0].animate.set_stroke(TEAL, width=4),
             *graph.paint((4, 5), (2, 5), color=TEAL, width=5), row=4)
        self.finish()


class PathsAndJumps(Slide):
    part, heading = PART, "Paths and jumps"

    def construct(self):
        graph = GraphView(X, dx=1.6, size=0.84, px=40).move_to([0, 0.75, 0])
        path = tex(r"0 = v_0 < v_1 < \cdots < v_p = n{+}1, \qquad (v_{r-1}, v_r) \in E_X", px=48).move_to([0, -1.35, 0])
        self.say("A path runs from the start to the end, along the edges.", FadeIn(graph), FadeIn(path), run_time=1)

        def walk(vertices: list[int], color: str) -> tuple[Dot, VGroup]:
            dot = Dot(graph.v[0].get_center(), radius=0.15, color=color).set_z_index(5)
            trail = VGroup()
            self.play(FadeIn(dot, scale=2), run_time=0.3)

            for k, i in zip(vertices, vertices[1:]):
                glow = graph.e[k, i].copy().set_color(color).set_stroke(width=7)
                trail.add(glow)
                goal = graph.v[i].get_center()

                if i == k + 1:
                    move = dot.animate.move_to(goal)
                else:
                    arc = ArcBetweenPoints(graph.v[k][0].get_top(), graph.v[i][0].get_top(), angle=-TAU / 5.2)
                    move = MoveAlongPath(dot, arc)

                self.play(move, FadeIn(glow), run_time=0.34 if i == k + 1 else 0.9)

            return dot, trail

        first = walk([0, 1, 2, 3, 4, 5, 6, 7], TEAL)
        self.say("This path spells the characters of A: every vertex in turn.", pause=1.4)
        self.play(FadeOut(first[0]), FadeOut(first[1]), run_time=0.4)
        second = walk([0, 1, 2, 5, 6, 7], AMBER)
        self.say("This one takes the edge (2, 5), as B does.", pause=1.2)
        jump = tex(r"(k, i) \in E_X \;\text{ jumps over }\; k{+}1,\, \dots,\, i{-}1", px=48).move_to([0, -2.3, 0])
        self.say("An edge jumps over every vertex between its two ends: here, 3 and 4.", FadeIn(jump, shift=UP * 0.2),
                 FadeOut(second[0]), *(graph.v[i].animate.set_opacity(0.35) for i in (3, 4)),
                 *(graph.idx[i].animate.set_color(AMBER).scale(1.4) for i in (3, 4)))
        self.finish()


class PlainSequence(Slide):
    part, heading = PART, "A plain sequence is a graph"

    def construct(self):
        graph = put(GraphView(Y, dx=1.1, size=0.68, px=34), LEFT_EDGE + 0.1, 1.95)
        chars = VGroup(*(mono(c, 46, INK, "BOLD").move_to(graph.v[i + 1].get_center()) for i, c in enumerate(SEQ_C)))
        code = self.corner(CodePanel(whole("plain"), px=26))
        rules = VGroup(
            tex(r"\sigma(i) = \lbrace c_i \rbrace", px=46), tex(r"E = \lbrace (i{-}1,\, i) : 1 \le i \le n{+}1 \rbrace", px=46),
            tex(r"w = 0, \qquad \mathrm{age} = 0", px=46),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        put(rules, LEFT_EDGE, -0.35)
        plain = step.plain(SEQ_C)
        session = Session([("plain(\"GCTG\").states", ""), ("  " + "{" + ", ".join(
            f"{i}: {python(v)}" for i, v in plain.states.items()) + "}", "")], 25, split=41)
        put(session, right=6.75, top=-0.35)
        session.rows[1][0].set_color(TEAL)

        self.say("The leaves of the tree are plain sequences.", FadeIn(chars), FadeIn(code), pause=0.8)
        self.say("Every character becomes a vertex, with itself as its only state.",
                 *(TransformFromCopy(chars[i], graph.v[i + 1][1]) for i in range(4)),
                 *(Create(graph.v[i + 1][0]) for i in range(4)), FadeOut(chars), FadeIn(graph.numbers[1:5]),
                 code.focus("states"), FadeIn(rules[0], shift=RIGHT * 0.2), FadeIn(session), run_time=1.4)
        self.say("Edges join neighbours in a line, from the start to the end. All weights are 0.",
                 FadeIn(graph.v[0]), FadeIn(graph.v[5]), FadeIn(graph.numbers[0]), FadeIn(graph.numbers[5]),
                 LaggedStart(*(GrowArrow(graph.e[i, i + 1]) for i in range(5)), lag_ratio=0.3),
                 code.focus("weights"), FadeIn(rules[1], shift=RIGHT * 0.2), run_time=1.6)
        self.say("No alignment has jumped over anything yet, so all ages are 0 as well.",
                 code.focus("ages"), FadeIn(rules[2], shift=RIGHT * 0.2))
        self.say("So the step needs only one kind of input: a graph.", code.unfocus())
        self.finish()


class SubstitutionScore(Slide):
    part, heading = PART, "Matching two vertices"

    def construct(self):
        formula = tex(r"""s(a, b) = \begin{cases}
            s_{\text{match}} & \text{if } a \cap b \neq \emptyset \\[4pt]
            s_{\text{transition}} & \text{else if } \exists\, p \in a,\, q \in b : \lbrace p, q \rbrace \in \mathcal{T} \\[4pt]
            s_{\text{transversion}} & \text{otherwise}
            \end{cases}""", px=40)
        put(formula, LEFT_EDGE, 2.2)
        code = self.corner(CodePanel(whole("s"), px=23))
        values = CodePanel(part("MATCH", "TRANSVERSION") + "\n" + part("TRANSITIONS", "TRANSITIONS"), px=23)
        put(values, code.get_left()[0], code.get_bottom()[1] - 0.2)
        self.say("Matching two vertices scores by their two sets of states.", FadeIn(formula), FadeIn(values), FadeIn(code))

        def chip(states: set[str], x: float) -> VGroup:
            ring = Circle(radius=0.8, color=INK, stroke_width=3, fill_color="#FFFFFF", fill_opacity=0.6)
            inside = VGroup(*(text(c, 48, INK, weight="SEMIBOLD") for c in sorted(states))).arrange(RIGHT, buff=0.22)
            return VGroup(ring, inside).move_to([x, -1.55, 0])

        def case(a: set, b: set, words: str, lines: tuple, shared: set, value_line: str) -> VGroup:
            left, right = chip(a, -5.4), chip(b, -3.1)
            labels = VGroup(tex("a", px=40).next_to(left, LEFT, buff=0.18), tex("b", px=40).next_to(right, RIGHT, buff=0.18))
            result = tex(rf"s(a, b) = {step.s(a, b)}", px=52, color=TEAL).move_to([-0.8, -1.55, 0])
            self.play(FadeIn(left), FadeIn(right), FadeIn(labels), run_time=0.5)
            glow = [g.animate.set_color(TEAL) for states, c in ((a, left), (b, right))
                    for s_, g in zip(sorted(states), c[1]) if s_ in shared]
            self.say(words, *glow, code.focus(*lines), values.focus(value_line), FadeIn(result, shift=RIGHT * 0.2))
            return VGroup(left, right, labels, result)

        shown = case({"C", "T"}, {"T"}, "A shared character makes a match, even if a set holds more.",
                     ("if a & b", "return MATCH"), {"T"}, "MATCH")
        self.play(FadeOut(shown), run_time=0.4)
        shown = case({"A"}, {"G"}, "Nothing shared, but A and G form a transition. So do C and T.",
                     ("pairs", "return TRANSITION"), {"A", "G"}, "TRANSITION =")
        self.play(FadeOut(shown), run_time=0.4)
        case({"A"}, {"C"}, "Every other pair is a transversion.", ("return TRANSVERSION",), set(), "TRANSVERSION")
        self.say("These numbers are only an example. Any scores will do.", code.unfocus(),
                 values.focus("MATCH", "TRANSVERSION"))
        self.finish()


class AffineGap(Slide):
    part, heading = PART, "The cost of a gap"

    def construct(self):
        formula = put(tex("o", "+", "(L - 1)", r"\, e", px=80), LEFT_EDGE, 1.95)
        code = self.corner(CodePanel(part("OPEN", "EXTEND"), px=34))
        self.say("A gap of length <i>L</i> pays once to open, and a little for each further position.",
                 FadeIn(formula), FadeIn(code))
        row, total = VGroup(), None
        start = np.array([-2.25, -0.4, 0])

        for n in range(4):
            cost = step.OPEN if n == 0 else step.EXTEND
            box = RoundedRectangle(corner_radius=0.1, width=1.3, height=1.05, stroke_width=0,
                                   fill_color=AMBER_PALE if n == 0 else PANEL, fill_opacity=1).move_to(start + RIGHT * 1.5 * n)
            dash = Line(LEFT * 0.2, RIGHT * 0.2, color=AMBER if n == 0 else GREY, stroke_width=7).move_to(box)
            price = tex(f"-{cost}", px=42, color=AMBER if n == 0 else BODY).next_to(box, DOWN, buff=0.2)
            new = tex(rf"L = {n + 1}: \quad {step.OPEN} + {n} \cdot {step.EXTEND} = {step.OPEN + n * step.EXTEND}",
                      px=54).move_to([0, -2.3, 0])
            change = [FadeIn(new)] if total is None else [FadeOut(total), FadeIn(new)]
            focus = [code.focus("OPEN" if n == 0 else "EXTEND"),
                     formula[0].animate.set_color(AMBER if n == 0 else INK),
                     formula[2:].animate.set_color(INK if n == 0 else AMBER)] if n < 2 else []
            self.play(FadeIn(box, scale=0.8), FadeIn(dash), FadeIn(price), *change, *focus, run_time=0.8)
            self.wait(0.9 if n < 2 else 0.5)
            row.add(VGroup(box, dash, price))
            total = new

        self.say("One gap of length 4 costs 6. Four gaps of length 1 would cost 12.", code.unfocus(), formula.animate.set_color(INK))
        self.finish()


class ThreeTables(Slide):
    part, heading = PART, "Three tables"

    def construct(self):
        views = VGroup(*(TableView(T, X, Y, 0.6, 0.4, 22) for T in ("M", "GX", "GY"))).arrange(RIGHT, buff=0.5)
        put(views, LEFT_EDGE - 0.1, bottom=-3.1)
        cell = put(tex(r"T(i, j) \in \mathbb{R} \cup \lbrace -\infty \rbrace", px=46), LEFT_EDGE, 2.42)
        back = put(tex(r"B_T(i, j) = (S,\, k,\, l)", px=46), LEFT_EDGE, 1.76)
        code = self.corner(CodePanel(part("value = defaultdict", "value = defaultdict") + "  # value[T, i, j]\n"
                                     + part("back = {}", "back = {}") + "  # back[T, i, j] = (S, k, l)", px=25))

        self.say("The step fills three tables: a row for each vertex of <i>X</i>, a column for each of <i>Y</i>.",
                 FadeIn(views), run_time=1)

        def column(top: str, bottom: str, view: TableView) -> VGroup:
            pair = VGroup(*(
                Line(LEFT * 0.1, RIGHT * 0.1, color=GREY, stroke_width=4) if s == "-" else tex(s, px=34, color=TEAL)
                for s in (top, bottom)
            )).arrange(DOWN, buff=0.1)
            box = RoundedRectangle(corner_radius=0.08, width=0.56, height=0.68, stroke_color=TEAL, stroke_width=2.5)
            return VGroup(box, pair.move_to(box)).next_to(view.title, RIGHT, buff=0.3).shift(UP * 0.13)

        for view, top, bottom, words in (
            (views[0], "x_i", "y_j", "In <i>M</i>, vertex <i>i</i> of <i>X</i> is matched with vertex <i>j</i> of <i>Y</i>."),
            (views[1], "x_i", "-", "In <i>G</i><sub>X</sub>, vertex <i>i</i> of <i>X</i> stands against a gap."),
            (views[2], "-", "y_j", "In <i>G</i><sub>Y</sub>, vertex <i>j</i> of <i>Y</i> stands against a gap."),
        ):
            cells = [view.tint(i, j) for (i, j) in view.cells if in_domain(view.T, i, j, X.n, Y.n)]
            self.say(words, LaggedStart(*cells, lag_ratio=0.02), FadeIn(column(top, bottom, view)), run_time=1.1)

        self.say("The grey cells do not exist. Their value counts as −∞.",
                 *(view.cells[c].animate.set_fill("#DDD6C5") for view in views for c in view.cells
                   if not in_domain(view.T, *c, X.n, Y.n)))
        self.say("Each cell holds a value. In Python, that is a dictionary with the cell (<i>T</i>, <i>i</i>, <i>j</i>) as key.",
                 FadeIn(cell), FadeIn(code), code.focus(0))
        self.say("And a backpointer, the cell that the value came from, in a second dictionary.", FadeIn(back), code.focus(1))
        self.finish()


class Moves(Slide):
    part, heading = PART, "Moves between cells"

    def construct(self):
        w, h = 1.05, 0.88
        origin = np.array([-4.9, 0.95, 0])
        rows, cols = ["k'", "", "k", "i"], ["l'", "", "l", "j"]
        cells = {}
        grid = VGroup()

        for i in range(4):
            for j in range(4):
                cells[i, j] = Rectangle(width=w, height=h, stroke_color=LINE, stroke_width=1.5, fill_color="#FFFFFF",
                                        fill_opacity=1).move_to(origin + RIGHT * w * j + DOWN * h * i)
                grid.add(cells[i, j])

        heads = VGroup(*(tex(s, px=40).next_to(cells[i, 0], LEFT, buff=0.22) for i, s in enumerate(rows) if s),
                       *(tex(s, px=40).next_to(cells[0, j], UP, buff=0.18) for j, s in enumerate(cols) if s))
        sides = VGroup(tex("X", px=40, color=MUTED).next_to(cells[1, 0], LEFT, buff=0.75),
                       tex("Y", px=40, color=MUTED).next_to(cells[0, 1], UP, buff=0.62))
        target = cells[3, 3]
        self.say("A move goes from a predecessor cell (<i>k</i>, <i>l</i>) into the cell (<i>i</i>, <i>j</i>).",
                 FadeIn(grid), FadeIn(heads), FadeIn(sides), target.animate.set_fill(TEAL_PALE).set_stroke(TEAL, width=3))
        target.set_z_index(1)
        left = 0.3
        shown = VGroup()

        def kind(table: str, source: tuple, words: str, gain: str, note: str, y: float, color: str) -> VGroup:
            arrow = pointer(cells[source], target, color, 5)
            title = tex(rf"\text{{into }} {table}", px=46, color=color).move_to([0, y, 0]).align_to([left, 0, 0], LEFT)
            rule = tex(gain, px=43).next_to(title, DOWN, buff=0.16, aligned_edge=LEFT)
            more = text(note, 27, MUTED).next_to(rule, DOWN, buff=0.13, aligned_edge=LEFT)
            self.say(words, GrowArrow(arrow), FadeIn(title), FadeIn(rule), FadeIn(more))
            return VGroup(arrow, title, rule, more)

        shown.add(kind("M", (2, 2), "Into <i>M</i>, both graphs advance along an edge, and the two vertices are matched.",
                       r"\delta = s\big(\sigma_X(i), \sigma_Y(j)\big) + w_X(k, i) + w_Y(l, j)",
                       "along an edge (<i>k</i>, <i>i</i>) of <i>X</i> and an edge (<i>l</i>, <i>j</i>) of <i>Y</i>", 1.85, TEAL))
        shown.add(kind("G_X", (2, 3), "Into <i>G</i><sub>X</sub>, only <i>X</i> advances, and the move pays for a gap.",
                       r"\delta = w_X(k, i) - (o \text{ or } e)",
                       "<i>e</i> if it comes from <i>G</i><sub>X</sub>, otherwise <i>o</i>", 0.05, AMBER))
        shown.add(kind("G_Y", (3, 2), "Into <i>G</i><sub>Y</sub>, only <i>Y</i> advances.",
                       r"\delta = w_Y(l, j) - (o \text{ or } e)",
                       "<i>e</i> if it comes from <i>G</i><sub>Y</sub>, otherwise <i>o</i>", -1.75, AMBER))
        far = VGroup(*(pointer(cells[c], target, color, 4) for c, color in
                       (((0, 0), TEAL), ((0, 2), TEAL), ((2, 0), TEAL), ((0, 3), AMBER), ((3, 0), AMBER))))
        for arrow in far:
            arrow.set_opacity(0.55)

        self.say("An edge that jumps gives more predecessors. With plain sequences there is one for each kind.",
                 LaggedStart(*map(GrowArrow, far), lag_ratio=0.15), run_time=1.5)
        self.finish()


class BestPath(Slide):
    part, heading = PART, "What a cell holds"

    def construct(self):
        formula = tex(r"T(i, j) = \max_{\text{paths } (M,0,0) \to (T,i,j)} \; \sum_{\text{moves}} \delta", px=48)
        put(formula, 0.1, 2.2)
        view = put(TableView("M", X, Y, 0.84, 0.58, 25), LEFT_EDGE - 0.1, 2.4)
        self.say("The value of a cell is the best total gain of any path from the start to it.",
                 FadeIn(view), FadeIn(formula))
        self.play(view.tint(5, 3), run_time=0.4)

        def gain(a: tuple, b: tuple) -> int:
            """What the move from cell a to cell b adds."""
            (S, k, l), (T, i, j) = a, b

            if T == "M":
                return step.s(X.states[i], Y.states[j]) + X.weights[k, i] + Y.weights[l, j]

            cost = step.EXTEND if S == T else step.OPEN
            return (X.weights[k, i] if T == "GX" else Y.weights[l, j]) - cost

        start = [("M", 0, 0), ("M", 1, 1), ("M", 2, 2)]
        stories = (
            ([*start, ("GX", 3, 2), ("GX", 4, 2), ("M", 5, 3)], AMBER, "One path puts the two Gs against a gap."),
            ([*start, ("M", 5, 3)], TEAL, "Another takes the edge (2, 5), and pays for no gap at all."),
        )
        lines = VGroup()

        for n, (path, color, words) in enumerate(stories):
            moves = list(zip(path, path[1:]))
            arrows = [pointer(view.cells[a[1:]], view.cells[b[1:]], color, 4.5) for a, b in moves]
            gains = [gain(a, b) for a, b in moves]
            cells = r" \to ".join(f"{NAMES[T]}({i},{j})" for T, i, j in path[1:])
            total = " ".join(f"{g:+d}" for g in gains).lstrip("+") + f" = {sum(gains)}"
            line = VGroup(tex(cells, px=34), tex(total, px=48, color=color)).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
            put(line, 0.1, 0.35 - 1.6 * n)
            self.say(words, LaggedStart(*map(GrowArrow, arrows), lag_ratio=0.5), FadeIn(line), run_time=2)
            lines.add(line)

        best = SECOND.value["M", 5, 3]
        assert best == sum(gains)
        self.say("The best total over all the paths is the value of the cell.",
                 FadeIn(view.value(5, 3, best, TEAL), scale=1.6),
                 Create(SurroundingRectangle(lines[1], color=TEAL, buff=0.2, corner_radius=0.1)))
        self.say("There are too many paths to list. But each one ends with a move from some predecessor.", pause=3.5)
        self.finish()
