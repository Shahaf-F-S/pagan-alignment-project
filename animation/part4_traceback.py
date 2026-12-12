# part4_traceback.py

"""Tracing the path back from the end cell, and reading the alignment off it."""

from style import *
from example import *
from part1_motivation import letters_row

PART = "4 · Recovering the alignment"

TABLES = ("M", "GX", "GY")


def chip(cell: tuple, px: float = 34, color: str = INK) -> VGroup:
    """A cell of the path on a small card."""
    T, i, j = cell
    name = tex(rf"{NAMES[T]}({i},{j})", px=px, color=color)
    box = RoundedRectangle(corner_radius=0.1, width=1.45, height=0.62, fill_color="#FFFFFF", fill_opacity=1,
                           stroke_color=LINE, stroke_width=2)
    return VGroup(box.set_z_index(1), name.move_to(box).set_z_index(2))


class Traceback(Slide):
    part, heading = PART, "Following the backpointers"

    def construct(self):
        run = FIRST
        code = self.corner(CodePanel(whole("traceback"), px=23))
        formula = tex(r"(M, n{+}1, m{+}1) \to B_M(n{+}1, m{+}1) \to \cdots \to (M, 0, 0)", px=40)
        put(formula, LEFT_EDGE, 2.15)
        views = VGroup(*(TableView(T, run.X, run.Y, 0.6, 0.39, 22) for T in TABLES)).arrange(RIGHT, buff=0.5)
        put(views, LEFT_EDGE - 0.1, bottom=-3.1)
        of = dict(zip(TABLES, views))

        for view in views:
            view.add(view.fill_values(run.value))

        self.say("Here are the filled tables for A = ACGGTG and B = ACCG. The path starts in the end cell.",
                 FadeIn(formula), FadeIn(views), FadeIn(code))
        spot = of["M"].frame(*run.end[1:], AMBER, 6).set_z_index(5)
        cells = VGroup()
        back = list(reversed(run.path))

        def list_path() -> None:
            VGroup(*cells).arrange(LEFT, buff=0.12)
            put(cells, LEFT_EDGE, 1.35)

        self.play(Create(spot), of["M"].tint(*run.end[1:]), code.focus("cell = end", "path = [cell]"), run_time=0.7)
        self.wait(0.8)
        sayings = {
            1: "Its backpointer gives the cell before it, and that cell has one too.",
            4: "Here the pointer leads into <i>G</i><sub>X</sub>: two characters of A stand against a gap.",
            6: "And back to <i>M</i>.",
        }

        for n, (here, there) in enumerate(zip(back, back[1:]), start=1):
            a, b = of[here[0]].cells[here[1:]], of[there[0]].cells[there[1:]]

            if here[0] == there[0]:
                arrow = pointer(a, b, AMBER, 5)
            else:
                lift = 1 if a.get_center()[0] < b.get_center()[0] else -1
                arrow = ArcBetweenPoints(a.get_center() + UP * 0.12, b.get_center() + UP * 0.12, angle=-lift * 0.7, color=AMBER,
                                         stroke_width=5)
                arrow.add_tip(tip_length=0.18, tip_width=0.17)
                arrow.set_z_index(4)

            steps = [Create(arrow), spot.animate.move_to(b), of[there[0]].tint(*there[1:])]

            if n in sayings:
                self.say(sayings[n], AnimationGroup(*steps), *([code.focus("while", "path.append")] if n == 1 else []),
                         run_time=1, pause=2.2)
            else:
                self.play(*steps, run_time=0.7)
                self.wait(0.35)

        self.play(FadeOut(spot), run_time=0.3)
        self.say("The path is complete at (<i>M</i>, 0, 0). Turned around, it runs from the start to the end.",
                 code.focus("path.reverse", "return path"))
        self.finish()


class PathCells(Slide):
    """Shared by the two scenes that turn a path into columns."""

    part = PART
    run = FIRST

    def lay_out(self, y: float, gap: float = 0.16) -> VGroup:
        chips = VGroup(*(chip(c) for c in self.run.path)).arrange(RIGHT, buff=gap)
        links = VGroup(*(
            Line(a.get_right(), b.get_left(), color=GREY, stroke_width=3) for a, b in zip(chips, chips[1:])
        ))
        self.chips = chips
        return put(VGroup(links, chips), LEFT_EDGE, y)


def column_box(a: int | None, b: int | None, px: float = 40) -> VGroup:
    """A column of the alignment: a vertex of X over a vertex of Y."""
    def entry(v: int | None) -> VMobject:
        return Line(LEFT * 0.11, RIGHT * 0.11, color=GREY, stroke_width=4) if v is None else tex(str(v), px=px)

    box = RoundedRectangle(corner_radius=0.1, width=0.82, height=1.35, fill_color="#FFFFFF", fill_opacity=1, stroke_color=LINE,
                           stroke_width=2)
    top, bottom = entry(a).move_to(box.get_center() + UP * 0.33), entry(b).move_to(box.get_center() + DOWN * 0.33)
    return VGroup(box.set_z_index(1), VGroup(top, bottom).set_z_index(2))


class Columns(PathCells):
    heading = "Every cell gives a column"
    run = FIRST

    def construct(self):
        code = self.corner(CodePanel(whole("read_columns"), px=21))
        rules = VGroup(tex(r"M(i, j) \;\mapsto\; (i,\, j)", px=44), tex(r"G_X(i, j) \;\mapsto\; (i,\, -)", px=44),
                       tex(r"G_Y(i, j) \;\mapsto\; (-,\, j)", px=44)).arrange(DOWN, buff=0.26, aligned_edge=LEFT)
        put(rules, LEFT_EDGE, 2.3)
        path = self.lay_out(-0.45)
        labels = VGroup(tex("X", px=40, color=MUTED), tex("Y", px=40, color=MUTED))
        self.say("The path of A and B again, now from left to right.", FadeIn(path), FadeIn(code))
        self.say("The start cell is the beginning of the alignment. It gives no column.", pause=2, *(
            [self.chips[0].animate.set_opacity(0.35)]))

        x0, y = -5.75, -2.25
        boxes = VGroup()
        sayings = {1: ("A cell of <i>M</i> matches its two vertices.", 'if T == "M"', "columns.append((i, j))", 0),
                   3: ("A cell of <i>G</i><sub>X</sub> puts its vertex of <i>X</i> against a gap.", 'if T == "GX"',
                       "columns.append((i, None))", 1)}

        for n, column in enumerate(self.run.columns, start=1):
            box = column_box(*column).move_to([x0 + 1.0 * n, y, 0])
            mark = self.chips[n][0]
            steps = [mark.animate.set_stroke(TEAL, width=4).set_fill(TEAL_PALE),
                     TransformFromCopy(self.chips[n][1], box[1]), FadeIn(box[0])]

            if n == 1:
                labels[0].move_to([x0 + 0.25, y + 0.33, 0])
                labels[1].move_to([x0 + 0.25, y - 0.33, 0])
                steps.append(FadeIn(labels))

            if n in sayings:
                words, first, last, rule = sayings[n]
                self.say(words, *steps, code.focus(first, last), FadeIn(rules[rule]), run_time=1)
            else:
                back = [code.focus('if T == "M"', "columns.append((i, j))")] if n == 5 else []
                self.play(*steps, *back, run_time=0.8)
                self.wait(0.5)

            boxes.add(box)

        self.say("A cell of <i>G</i><sub>Y</sub> would do the same for a vertex of <i>Y</i>.",
                 code.focus('if T == "GY"', "columns.append((None, j))"), FadeIn(rules[2]))
        self.say("The end cell gives no column either, so the code drops the last one.", code.focus("columns.pop"),
                 self.chips[-1].animate.set_opacity(0.35))

        rows = [letters_row(ROWS_AB[name], 1.0, 40) for name in "AB"]
        changes = []

        for r, row in enumerate(rows):
            for n, glyph in enumerate(row):
                old = boxes[n][1][r]
                glyph.move_to(old).set_z_index(2)
                changes.append(Transform(old, glyph))

        self.say("With the characters in place of the vertex numbers, this is the alignment.", *changes, code.unfocus(), run_time=1.2)
        self.finish()


class JumpedColumns(PathCells):
    heading = "Columns for jumped vertices"
    run = SECOND

    def construct(self):
        code = self.corner(CodePanel(part("for (S, k, l), (T, i, j) in pairwise", "columns.append((a, None))"), px=23))
        formula = put(tex(r"(k{+}1,\, -),\; \dots,\; (i{-}1,\, -),\;\; (i,\, j)", px=46), LEFT_EDGE, 2.15)
        path = self.lay_out(-0.55)
        graph = put(GraphView(SECOND.X, dx=0.92, size=0.52, px=25), LEFT_EDGE, 1.35)
        self.say("In the second alignment, <i>X</i> is the parent graph of A and B, and <i>Y</i> is GCTG.", FadeIn(path),
                 FadeIn(graph), FadeIn(code))
        link = VGroup(self.chips[2][0], self.chips[3][0])
        self.say("Between <i>M</i>(2, 2) and <i>M</i>(5, 3), the path takes the edge (2, 5), and jumps over vertices 3 and 4.",
                 *(box.animate.set_stroke(AMBER, width=4) for box in link), *graph.paint((2, 5), color=AMBER, width=5))
        x0, y = -5.75, -2.3
        labels = VGroup(tex("X", px=40, color=MUTED).move_to([x0 + 0.25, y + 0.33, 0]),
                        tex("Y", px=40, color=MUTED).move_to([x0 + 0.25, y - 0.33, 0]))
        boxes = VGroup(*(column_box(*c).move_to([x0 + 1.0 * n, y, 0]) for n, c in enumerate(self.run.columns, start=1)))
        self.say("They are in <i>X</i>, so they must appear in the alignment. Each gets a column of its own…", FadeIn(formula),
                 FadeIn(labels), FadeIn(boxes[0]), FadeIn(boxes[1]), code.focus("for a in range", "columns.append((a"))

        for n, vertex in ((2, 3), (3, 4)):
            boxes[n][0].set_stroke(AMBER, width=3)
            self.play(TransformFromCopy(graph.v[vertex][1], boxes[n][1][0]), FadeIn(boxes[n][0]), FadeIn(boxes[n][1][1]),
                      graph.v[vertex][0].animate.set_stroke(AMBER), run_time=0.8)

        self.wait(1)
        self.say("…and then comes the column of the cell itself.", FadeIn(boxes[4], shift=UP * 0.2), pause=1)
        self.play(FadeIn(boxes[5], shift=UP * 0.2), run_time=0.5)
        self.say("Jumped vertices of <i>Y</i> come first, then those of <i>X</i>.", code.focus("for b in range", "columns.append((None"))
        self.say("They look like a gap in the alignment, but the path paid nothing for them.", code.unfocus())
        self.finish()
