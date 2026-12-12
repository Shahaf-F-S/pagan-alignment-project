# part3_recurrences.py

"""The exact value and backpointer of every cell, and the final score."""

from style import *
from example import *

PART = "3 · The recurrences"

TABLES = ("M", "GX", "GY")


def options(run: Run, T: str, k: int, l: int) -> dict[str, float]:
    """What a move into table T gets from each of the three tables at (k, l), without the edge weights."""
    cost = {S: 0 if T == "M" else step.EXTEND if S == T else step.OPEN for S in TABLES}
    return {S: run.value[S, k, l] - cost[S] for S in TABLES}


class Cards(VGroup):
    """Three cards: the value of each table at (k, l), and what is left of it after the cost of the move."""

    def __init__(self, run: Run, T: str, k: int, l: int, w: float = 2.0, h: float = 1.15):
        super().__init__()
        self.left_over = options(run, T, k, l)
        self.best = step.argmax(self.left_over)
        self.card = {}

        for S in TABLES:
            box = RoundedRectangle(corner_radius=0.1, width=w, height=h, fill_color="#FFFFFF", fill_opacity=1,
                                   stroke_color=LINE, stroke_width=2)
            value = run.value[S, k, l]
            name = tex(rf"{NAMES[S]}({k},{l})", px=32, color=MUTED)

            if T == "M":
                inside = VGroup(name, tex(str(value), px=48))
            else:
                cost = step.EXTEND if S == T else step.OPEN
                inside = VGroup(name, tex(str(value), "-", str(cost), px=42))
                inside[1][1:].set_color(TEAL if S == T else AMBER)

            self.card[S] = VGroup(box.set_z_index(1), inside.arrange(DOWN, buff=0.16).move_to(box).set_z_index(2))
            self.add(self.card[S])

        self.arrange(RIGHT, buff=0.22)

    def pick(self) -> list[Animation]:
        return [self.card[S][0].animate.set_stroke(TEAL, width=4).set_fill(TEAL_PALE) if S == self.best
                else self.card[S].animate.set_opacity(0.35) for S in TABLES]


def move_row(run: Run, T: str, source: tuple, target: tuple) -> tuple[VGroup, Cards, MathTex, int]:
    """The move between two positions: its name, the three cards, and the result."""
    (k, l), (i, j) = source, target
    cards = Cards(run, T, k, l)
    name = tex(rf"({k},{l}) \to ({i},{j})", px=44)
    phi = cards.left_over[cards.best]

    if T in ("M", "GX"):
        phi += run.X.weights[k, i]
    if T in ("M", "GY"):
        phi += run.Y.weights[l, j]

    weights = "0 + 0" if T == "M" else "0"
    result = tex(rf"{weights} + \max = ", str(phi), px=44)
    result[1].set_color(TEAL)
    row = VGroup(name, cards, result).arrange(RIGHT, buff=0.5)
    return row, cards, result, phi


class StepIntoM(Slide):
    part, heading = PART, "A move into M"

    def construct(self):
        code = self.corner(CodePanel(whole("into_M") + "\n\n" + whole("phi_M"), px=24))
        first = tex(r"\Phi_M\big((k, l) \to (i, j)\big) =", px=44)
        second = tex("w_X(k, i) + w_Y(l, j)", r"\; + \;", r"\max\big\lbrace M(k, l),\, G_X(k, l),\, G_Y(k, l) \big\rbrace", px=44)
        put(first, LEFT_EDGE, 2.1)
        put(second, LEFT_EDGE, 1.3)
        self.say("<i>Φ</i> is the best that a move from (<i>k</i>, <i>l</i>) can bring, before the score of the match.",
                 FadeIn(first), FadeIn(second), FadeIn(code))

        for n, source in enumerate(((2, 2), (4, 2))):
            row, cards, result, phi = move_row(SECOND, "M", source, (5, 3))
            put(row, LEFT_EDGE, -0.15 - 1.5 * n)
            assert phi == {(2, 2): 2, (4, 2): -2}[source]

            if n == 0:
                self.say("The path can be in any of the three tables at (<i>k</i>, <i>l</i>), so there are three values…",
                         FadeIn(row[0]), LaggedStart(*(FadeIn(c, shift=UP * 0.2) for c in cards.card.values()), lag_ratio=0.3),
                         code.focus("def into_M", "}"), second[2].animate.set_color(TEAL), run_time=1.2)
                self.say("…and the best of them counts, plus the weights of the two edges.", *cards.pick(),
                         FadeIn(result, shift=RIGHT * 0.2), code.focus("def phi_M", "return w"))
            else:
                self.say("Another predecessor of the same cell. Here the best value comes from <i>G</i><sub>X</sub>.",
                         FadeIn(row[0]), FadeIn(cards), run_time=0.8, pause=1.2)
                self.play(*cards.pick(), FadeIn(result, shift=RIGHT * 0.2), run_time=0.7)
                self.wait(2.5)

        self.finish()


class StepIntoGap(Slide):
    """The moves into G_X and those into G_Y look the same, with X and Y exchanged."""

    part = PART
    table = "GX"

    def construct(self):
        T = self.table
        into_x = T == "GX"
        run = FIRST if into_x else SECOND
        code = self.corner(CodePanel(whole("into_" + T) + "\n\n" + whole("phi_" + T), px=24))
        pos, edge = ("k, j", "w_X(k, i)") if into_x else ("i, l", "w_Y(l, j)")
        costs = ("o", "e", "o") if into_x else ("o", "o", "e")
        first = tex(rf"\Phi_{{{NAMES[T]}}}\big(({pos}) \to (i, j)\big) = {edge} \; + ", px=44)
        second = tex(r"\max\big\lbrace", *(
            piece for S, cost in zip(TABLES, costs) for piece in (rf"{NAMES[S]}({pos})", "-", cost, r",\;")
        ), px=44)
        second.submobjects[-1].become(tex(r"\big\rbrace", px=44).next_to(second[-2], RIGHT, buff=0.06))
        second[-1].match_y(second[0])
        put(first, LEFT_EDGE, 2.1)
        put(second, LEFT_EDGE, 1.3)
        graph, other = ("X", "Y") if into_x else ("Y", "X")
        self.say(f"Into <i>G</i><sub>{graph}</sub>, only <i>{graph}</i> advances. The position in <i>{other}</i> stays the same.",
                 FadeIn(first), FadeIn(second), FadeIn(code))
        stories = (
            (((2, 2), (3, 2)), ((3, 2), (4, 2))) if into_x else (((2, 2), (2, 3)), ((2, 3), (2, 4)))
        )

        for n, (source, target) in enumerate(stories):
            row, cards, result, phi = move_row(run, T, source, target)
            put(row, LEFT_EDGE, -0.15 - 1.5 * n)
            assert phi == run.value[T, *target]

            if n == 0:
                opening = [second[i].animate.set_color(AMBER) for S, i in zip(TABLES, (3, 7, 11)) if S != T]
                at = {"GX": 7, "GY": 11}[T]
                self.say("A move from another table opens a gap, and costs <i>o</i>.", FadeIn(row[0]), FadeIn(cards), *opening,
                         code.focus('"M":'))
                self.say(f"A move from <i>G</i><sub>{graph}</sub> itself extends a gap, and costs only <i>e</i>.",
                         second[at].animate.set_color(TEAL), code.focus(f'"{T}":'))
                self.say("Here the best is to open a gap after a match.", *cards.pick(),
                         FadeIn(result, shift=RIGHT * 0.2), code.focus("def phi_", "return w"))
            else:
                assert cards.best == T and source == stories[0][1]
                self.say("And one position further, to extend it.", FadeIn(row[0]), FadeIn(cards), pause=1.0)
                self.play(*cards.pick(), FadeIn(result, shift=RIGHT * 0.2), run_time=0.7)
                self.wait(2)

        self.finish()


class StepIntoGX(StepIntoGap):
    heading, table = "A move into G<sub>X</sub>", "GX"


class StepIntoGY(StepIntoGap):
    heading, table = "A move into G<sub>Y</sub>", "GY"


class PredecessorTable(Slide):
    part, heading = PART, "Which table did it come from?"

    def construct(self):
        code = self.corner(CodePanel(whole("argmax") + "\n\n" + part("S = argmax(into_M", "S = argmax(into_M"), px=26))
        formula = tex(r"S^* = \operatorname*{arg\,max}_{M,\, G_X,\, G_Y} \big\lbrace M(k, l),\;\; G_X(k, l),\;\; G_Y(k, l) \big\rbrace", px=46)
        put(formula, LEFT_EDGE, 1.35)
        self.say("The backpointer also needs the table that gave the best value.", FadeIn(formula), FadeIn(code))

        for n, (run, k, l) in enumerate(((SECOND, 4, 2), (FIRST, 4, 3))):
            cards = Cards(run, "M", k, l)
            result = tex("S^* = ", NAMES[cards.best], px=50)
            result[1].set_color(TEAL)
            row = put(VGroup(cards, result).arrange(RIGHT, buff=0.6), LEFT_EDGE, -0.15 - 1.5 * n)

            if n == 0:
                self.say("That is the table with the largest of the three options.", FadeIn(row[0]), code.focus("S ="), pause=1)
                self.play(*cards.pick(), FadeIn(result, shift=RIGHT * 0.2), run_time=0.7)
                self.wait(2)
            else:
                values = list(cards.left_over.values())
                assert values[0] == values[1] > values[2]
                self.say("Sometimes two options are equal. Then the order is <i>M</i>, <i>G</i><sub>X</sub>, <i>G</i><sub>Y</sub>, and the first one wins.",
                         FadeIn(row[0]), pause=1)
                self.play(*cards.pick(), FadeIn(result, shift=RIGHT * 0.2), run_time=0.7)
                self.wait(1.5)

        self.say("In Python, max returns the first key with the largest value, so the order of the dictionary decides.",
                 code.focus("def argmax", "return max"))
        self.finish()


def best_of_three(run: Run, source: tuple, target: tuple) -> VGroup:
    """Phi_M of one predecessor, written out with the values of the three tables. All edge weights are 0 here."""
    (k, l), (i, j) = source, target
    assert run.X.weights[k, i] == run.Y.weights[l, j] == 0
    values = options(run, "M", k, l)
    three = r",\, ".join(str(values[S]).replace("-inf", r"-\infty") for S in TABLES)
    return tex(rf"\Phi_M\big(({k},{l}) \to ({i},{j})\big) = \max\lbrace {three} \rbrace =", str(max(values.values())), px=40)


class CellScene(Slide):
    """Shared by the scenes that fill one cell of one table."""

    part = PART

    def table(self, run: Run, T: str, until: tuple, w: float = 0.74, h: float = 0.44, px: float = 23) -> TableView:
        """The table as it is just before the cell ``until`` is filled."""
        view = TableView(T, run.X, run.Y, w, h, px)
        view.title.scale(0.85).move_to(view.grid.get_corner(UL) + LEFT * 0.3 + UP * 0.24)
        put(view, LEFT_EDGE - 0.1, bottom=-3.12)
        done = VGroup()

        for i, j in view.cells:
            if in_domain(T, i, j, run.X.n, run.Y.n) and (i, j) < until:
                done.add(view.value(i, j, run.value[T, i, j]))

        view.add(done)
        return view


class MatchCell(CellScene):
    heading = "A cell of M"

    def construct(self):
        code = self.corner(CodePanel(whole("fill_M"), px=23))
        value = tex(r"M(i, j) =", r"s\big(\sigma_X(i), \sigma_Y(j)\big)", "+", r"\max_{\substack{(k, i) \in E_X \\ (l, j) \in E_Y}} \Phi_M\big((k, l) \to (i, j)\big)", px=42)
        back = tex(r"B_M(i, j) = \big(S^*,\; k^*,\; l^*\big)", px=42)
        put(value, LEFT_EDGE, 2.25)
        put(back, LEFT_EDGE, 1.35)
        view = self.table(SECOND, "M", (5, 3), h=0.4)
        i, j = 5, 3
        self.say("Now one cell of <i>M</i> in full: the row of vertex 5, the column of T.",
                 FadeIn(value), FadeIn(back), FadeIn(code), FadeIn(view))
        self.play(view.tint(i, j), run_time=0.4)

        phi = [(4, 2), (2, 2)]
        arrows = {c: pointer(view.cells[c], view.cells[i, j], GREY, 4) for c in phi}
        x = -0.6
        lines = VGroup(*(best_of_three(SECOND, c, (i, j)) for c in phi))
        put(lines.arrange(DOWN, buff=0.28, aligned_edge=LEFT), x, 0.45)
        self.say("Two edges of <i>X</i> lead into vertex 5, so the cell has two predecessors.",
                 *map(GrowArrow, arrows.values()), *(view.cells[c].animate.set_stroke(INK, width=3) for c in phi),
                 code.focus("phi =", "for l"))
        self.say("Each gives a value of <i>Φ</i>.", *(FadeIn(line, shift=RIGHT * 0.2) for line in lines), pause=1.2)
        self.say("The larger one wins.", arrows[2, 2].animate.set_color(TEAL), lines[1][1].animate.set_color(TEAL),
                 arrows[4, 2].animate.set_opacity(0.3), lines[0].animate.set_opacity(0.4), code.focus("k, l ="), pause=1.5)

        score = put(tex(r"s\big(\lbrace C, T \rbrace, \lbrace T \rbrace\big) =", str(step.s({"C", "T"}, {"T"})), px=42), x, lines.get_bottom()[1] - 0.3)
        total = put(tex("M(5, 3) =", "2", "+", "2", "=", str(SECOND.value["M", 5, 3]), px=46), x, score.get_bottom()[1] - 0.35)
        total[-1].set_color(TEAL)
        self.say("The score of the match is added once.", FadeIn(score, shift=RIGHT * 0.2), code.focus("score ="), pause=1.2)
        self.play(FadeIn(total, shift=RIGHT * 0.2), FadeIn(view.value(i, j, SECOND.value["M", i, j], TEAL), scale=1.8),
                  code.focus('value["M"'), run_time=0.8)
        self.wait(1.5)
        S, k, l = SECOND.back["M", i, j]
        pointer_line = put(tex(rf"B_M(5, 3) = \big({NAMES[S]},\; {k},\; {l}\big)", px=46, color=TEAL), x, total.get_bottom()[1] - 0.35)
        self.say("And the backpointer remembers where the value came from: cell (2, 2) of <i>M</i>.",
                 FadeIn(pointer_line, shift=RIGHT * 0.2), FadeOut(arrows[4, 2]), code.focus('back["M"'))
        self.finish()


class Ties(CellScene):
    heading = "Equal predecessors"

    def construct(self):
        code = self.corner(CodePanel(part("phi = {(k, l): phi_M", "k, l = argmax") + "\n\n" + whole("sources"), px=24))
        rules = VGroup(
            tex(r"k^* = \max \lbrace k : (k, l) \text{ is a best one} \rbrace", px=42),
            tex(r"l^* = \max \lbrace l : (k^*, l) \text{ is a best one} \rbrace", px=42),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        put(rules, LEFT_EDGE, 2.2)
        view = self.table(SECOND, "M", (5, 2), h=0.4)
        i, j = 5, 2
        phi = [(4, 1), (2, 1)]
        arrows = {c: pointer(view.cells[c], view.cells[i, j], GREY, 4) for c in phi}
        self.say("One column to the left, the two predecessors are equally good.",
                 FadeIn(view), FadeIn(code), view.tint(i, j), *map(GrowArrow, arrows.values()))
        x = -0.6
        lines = VGroup(*(best_of_three(SECOND, c, (i, j)) for c in phi))
        assert lines[0][1].tex_string == lines[1][1].tex_string
        put(lines.arrange(DOWN, buff=0.28, aligned_edge=LEFT), x, -0.2)
        self.play(FadeIn(lines), run_time=0.6)
        self.wait(1)
        self.say("Then the largest <i>k</i> wins, and after it the largest <i>l</i>.", FadeIn(rules),
                 arrows[4, 1].animate.set_color(TEAL), lines[0].animate.set_color(TEAL),
                 arrows[2, 1].animate.set_opacity(0.3), lines[1].animate.set_opacity(0.4))
        self.say("The code lists the largest <i>k</i> and <i>l</i> first, and argmax takes the first of the best.",
                 code.focus("phi =", "k, l"))
        S, k, l = SECOND.back["M", i, j]
        assert (k, l) == (4, 1)
        result = put(tex(rf"B_M(5, 2) = \big({NAMES[S]},\; {k},\; {l}\big)", px=46, color=TEAL), x, lines.get_bottom()[1] - 0.45)
        self.say("With these rules, the same input always gives the same alignment.", FadeIn(result, shift=RIGHT * 0.2),
                 FadeIn(view.value(i, j, SECOND.value["M", i, j], TEAL), scale=1.8))
        self.finish()


class GapCellX(CellScene):
    heading = "A cell of G<sub>X</sub>"

    def construct(self):
        code = self.corner(CodePanel(whole("fill_GX"), px=25))
        value = tex(r"G_X(i, j) = \max_{(k, i) \in E_X} \Phi_{G_X}\big((k, j) \to (i, j)\big)", px=42)
        back = tex(r"B_{G_X}(i, j) = \big(S^*,\; k^*,\; j\big)", px=42)
        put(value, LEFT_EDGE, 2.25)
        put(back, LEFT_EDGE, 1.35)
        view = self.table(SECOND, "GX", (5, 2), h=0.4)
        i, j = 5, 2
        self.say("A cell of <i>G</i><sub>X</sub> looks only up its own column, along the edges of <i>X</i>.",
                 FadeIn(value), FadeIn(back), FadeIn(code), FadeIn(view), view.tint(i, j))
        phi = {k: max(options(SECOND, "GX", k, j).values()) for k in (4, 2)}
        arrows = {4: bent(view.cells[4, j], view.cells[i, j], GREY, angle=-1.2), 2: bent(view.cells[2, j], view.cells[i, j], GREY)}
        x = -0.6
        lines = VGroup(
            tex(rf"\Phi_{{G_X}}\big((4,2) \to (5,2)\big) = G_X(4,2) - e =", str(phi[4]), px=40),
            tex(rf"\Phi_{{G_X}}\big((2,2) \to (5,2)\big) = M(2,2) - o =", str(phi[2]), px=40),
        )
        put(lines.arrange(DOWN, buff=0.28, aligned_edge=LEFT), x, 0.2)
        self.say("From vertex 4, the best is to extend the gap that is open there.", Create(arrows[4]),
                 FadeIn(lines[0], shift=RIGHT * 0.2), code.focus("phi =", "for k"))
        self.say("From vertex 2, along the edge that jumps, the best is to open one after the match.", Create(arrows[2]),
                 FadeIn(lines[1], shift=RIGHT * 0.2))
        best = SECOND.value["GX", i, j]
        S, k, l = SECOND.back["GX", i, j]
        assert (best, S, k, l) == (phi[2], "M", 2, 2)
        result = VGroup(tex(rf"G_X(5, 2) = {best}", px=46, color=TEAL),
                        tex(rf"B_{{G_X}}(5, 2) = \big({NAMES[S]},\; {k},\; {l}\big)", px=46, color=TEAL)).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        put(result, x, lines.get_bottom()[1] - 0.4)
        self.say("Opening wins here: it leaves one character against a gap instead of three.",
                 arrows[2].animate.set_color(TEAL), arrows[4].animate.set_opacity(0.3), lines[0].animate.set_opacity(0.4),
                 lines[1][1].animate.set_color(TEAL), FadeIn(result, shift=RIGHT * 0.2),
                 FadeIn(view.value(i, j, best, TEAL), scale=1.8), code.focus("k = argmax", 'back["GX"'))
        self.finish()


class GapCellY(CellScene):
    heading = "A cell of G<sub>Y</sub>"

    def construct(self):
        code = self.corner(CodePanel(whole("fill_GY"), px=25))
        value = tex(r"G_Y(i, j) = \max_{(l, j) \in E_Y} \Phi_{G_Y}\big((i, l) \to (i, j)\big)", px=42)
        back = tex(r"B_{G_Y}(i, j) = \big(S^*,\; i,\; l^*\big)", px=42)
        put(value, LEFT_EDGE, 2.25)
        put(back, LEFT_EDGE, 1.35)
        view = self.table(SECOND, "GY", (5, 4), h=0.4)
        i, j = 5, 4
        arrow = pointer(view.cells[i, 3], view.cells[i, j], TEAL, 4)
        self.say("A cell of <i>G</i><sub>Y</sub> looks along its own row, along the edges of <i>Y</i>.",
                 FadeIn(value), FadeIn(back), FadeIn(code), FadeIn(view), view.tint(i, j))
        best = SECOND.value["GY", i, j]
        S, k, l = SECOND.back["GY", i, j]
        assert (best, S, k, l) == (1, "M", 5, 3)
        x = -0.6
        line = put(tex(r"\Phi_{G_Y}\big((5,3) \to (5,4)\big) = M(5,3) - o =", str(best), px=40), x, 0.0)
        result = VGroup(tex(rf"G_Y(5, 4) = {best}", px=46, color=TEAL),
                        tex(rf"B_{{G_Y}}(5, 4) = \big({NAMES[S]},\; {k},\; {l}\big)", px=46, color=TEAL)).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        put(result, x, line.get_bottom()[1] - 0.4)
        self.say("<i>Y</i> is a plain sequence here, so there is a single predecessor.", GrowArrow(arrow),
                 FadeIn(line, shift=RIGHT * 0.2), code.focus("phi =", "for l"))
        self.say("The rest is the same, with the two graphs exchanged.", FadeIn(result, shift=RIGHT * 0.2),
                 FadeIn(view.value(i, j, best, TEAL), scale=1.8), code.focus("l = argmax", 'back["GY"'))
        self.finish()


class Filling(Slide):
    part, heading = PART, "Filling the tables"

    def construct(self):
        run = SECOND
        n, m = run.X.n, run.Y.n
        code = self.corner(CodePanel(part('value["M", 0, 0]', 'value["M", 0, 0]') + "\n\n" + part("for i in range(X.n", "fill_GY(i, j)"), px=21))
        rules = VGroup(tex("M(0, 0) = 0", px=44), tex(r"k + l \;<\; i + j", px=44)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        put(rules, LEFT_EDGE, 2.2)
        views = VGroup(*(TableView(T, run.X, run.Y, 0.6, 0.39, 22) for T in TABLES)).arrange(RIGHT, buff=0.5)
        put(views, LEFT_EDGE - 0.1, bottom=-3.1)
        self.say("Filling starts from a single cell, with the value 0.", FadeIn(views), FadeIn(code), code.focus(0),
                 FadeIn(rules[0]), FadeIn(views[0].value(0, 0, 0), scale=1.8))
        self.say("Every move makes <i>i</i> + <i>j</i> larger. So row by row, each predecessor is ready in time.", FadeIn(rules[1]),
                 code.focus("for i", "fill_GY"))

        marks = {}

        for i in range(n + 1):
            for j in range(m + 1):
                for view in views:
                    marks[view.T] = marks.get(view.T) or view.frame(0, 0, AMBER, 4)
                    inside = in_domain(view.T, i, j, n, m)

                    if inside:
                        self.add(marks[view.T].move_to(view.cells[i, j]))

                        if (view.T, i, j) != ("M", 0, 0):
                            self.add(view.value(i, j, run.value[view.T, i, j], TEAL))
                    else:
                        self.remove(marks[view.T])

                self.wait(0.45 if i == 0 else 0.3 if i == 1 else 0.16)

        self.remove(*marks.values())
        self.say("Every cell now has its value, and its backpointer. Only the end cell of <i>M</i> is still empty.", code.unfocus(),
                 views[0].tint(n + 1, m + 1))
        self.finish()


class EndCell(CellScene):
    heading = "The end cell and the score"

    def construct(self):
        code = self.corner(CodePanel(whole("fill_end"), px=23))
        value = tex(r"M(n{+}1, m{+}1) =", r"\max_{(k, l)} \Phi_M\big((k, l) \to (n{+}1, m{+}1)\big)", px=40)
        score = tex(r"\mathrm{score}(X, Y) = M(n{+}1, m{+}1)", px=42)
        put(value, LEFT_EDGE, 2.2)
        put(score, LEFT_EDGE, 1.35)
        n, m = SECOND.X.n, SECOND.Y.n
        view = self.table(SECOND, "M", (n + 1, 0), h=0.4)
        arrow = pointer(view.cells[n, m], view.cells[n + 1, m + 1], TEAL, 4)
        self.say("The end vertices hold no characters, so the last move adds no score.", FadeIn(value), FadeIn(code),
                 FadeIn(view), view.tint(n + 1, m + 1))
        x = -0.4
        best = SECOND.score
        line = put(tex(rf"\Phi_M\big((6,4) \to (7,5)\big) = M(6,4) =", str(best), px=42), x, 0.0)
        self.say("Its only predecessor here is the pair of last characters.", GrowArrow(arrow), FadeIn(line, shift=RIGHT * 0.2),
                 code.focus("phi =", "for l"))
        total = put(tex(rf"\mathrm{{score}}(X, Y) = {best}", px=60, color=TEAL), x, line.get_bottom()[1] - 0.5)
        self.say("Its value is the score of the whole alignment.", FadeIn(view.value(n + 1, m + 1, best, TEAL), scale=1.8),
                 code.focus('value["M"', 'back["M"'), FadeIn(score), FadeIn(total, shift=RIGHT * 0.2))
        self.finish()


class PlainCase(Slide):
    part, heading = PART, "With two plain sequences"

    def construct(self):
        w, h = 1.5, 1.15
        origin = np.array([-5.1, 0.3, 0])
        cells = {(r, c): Rectangle(width=w, height=h, stroke_color=LINE, stroke_width=2, fill_color="#FFFFFF", fill_opacity=1)
                 .move_to(origin + RIGHT * w * c + DOWN * h * r) for r in range(2) for c in range(2)}
        grid = VGroup(*cells.values())
        heads = VGroup(tex("i{-}1", px=40).next_to(cells[0, 0], LEFT, buff=0.2), tex("i", px=40).next_to(cells[1, 0], LEFT, buff=0.3),
                       tex("j{-}1", px=40).next_to(cells[0, 0], UP, buff=0.2), tex("j", px=40).next_to(cells[0, 1], UP, buff=0.2))
        arrows = [pointer(cells[c], cells[1, 1], color, 6, 0.22) for c, color in (((0, 0), TEAL), ((0, 1), AMBER), ((1, 0), AMBER))]
        rows = VGroup(
            tex(r"""\begin{aligned} M(i, j) &= s\big(\sigma_X(i), \sigma_Y(j)\big) \\
                &\quad {} + \max\big\lbrace M(i{-}1, j{-}1),\; G_X(i{-}1, j{-}1),\; G_Y(i{-}1, j{-}1) \big\rbrace \end{aligned}""", px=38),
            tex(r"G_X(i, j) = \max\big\lbrace M(i{-}1, j) - o,\; G_X(i{-}1, j) - e,\; G_Y(i{-}1, j) - o \big\rbrace", px=38),
            tex(r"G_Y(i, j) = \max\big\lbrace M(i, j{-}1) - o,\; G_X(i, j{-}1) - o,\; G_Y(i, j{-}1) - e \big\rbrace", px=38),
        ).arrange(DOWN, buff=0.8, aligned_edge=LEFT)
        put(rows, -1.7, 1.5)
        self.say("In a plain sequence, the only edge into <i>i</i> comes from <i>i</i> − 1. Each kind of move has one predecessor.",
                 FadeIn(grid), FadeIn(heads), cells[1, 1].animate.set_fill(TEAL_PALE))
        cells[1, 1].set_z_index(1)

        for arrow, row, words in zip(arrows, rows, (
            "The formula of <i>M</i> loses its maximum over the edges…", "…and so do those of <i>G</i><sub>X</sub>…", "…and <i>G</i><sub>Y</sub>.",
        )):
            self.say(words, GrowArrow(arrow), FadeIn(row, shift=RIGHT * 0.2), pause=1.8)

        self.say("What is left is the classic alignment of two sequences with affine gaps.", pause=3.5)
        self.finish()
