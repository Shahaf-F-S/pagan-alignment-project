# part1_motivation.py

"""Why align graphs? The guide tree, and gaps whose history is unknown."""

from style import *
from example import *

PART = "1 · Motivation"


def letters_row(string: str, pitch: float = 0.42, px: float = 34, color: str = INK) -> VGroup:
    """The characters of a sequence, evenly spaced. A gap is a grey dash."""
    row = VGroup()

    for n, char in enumerate(string):
        glyph = Line(LEFT * 0.09, RIGHT * 0.09, color=GREY, stroke_width=3.5) if char == "-" else mono(char, px, color)
        row.add(glyph.move_to(RIGHT * pitch * n))

    return row


def named_row(name: str, string: str, pitch: float = 0.42, px: float = 34) -> VGroup:
    row = letters_row(string, pitch, px)
    size = px * PX * 1.25
    chip = VGroup(RoundedRectangle(corner_radius=size * 0.3, width=size, height=size, stroke_width=0, fill_color=TEAL,
                                   fill_opacity=1), text(name, px * 0.8, "#FFFFFF", weight="BOLD"))
    chip.next_to(row, LEFT, buff=0.3)
    return VGroup(chip, row)


class Opening(Slide):
    def construct(self):
        self.camera.background_color = INK
        light = "#F4F1EA"
        xs = [RIGHT * 1.15 * i for i in range(11)]
        dots = VGroup(*(
            Dot(x, radius=0.09, color=light) if i in (0, 10)
            else Circle(radius=0.2, color=light, stroke_width=2.5).move_to(x) for i, x in enumerate(xs)
        ))
        lines = VGroup(*(
            Line(dots[i].get_right(), dots[i + 1].get_left(), color="#7F8BA0", stroke_width=2.5) for i in range(10)
        ))

        def arc(a, b, side, color):
            return ArcBetweenPoints(xs[a] + side * 0.24, xs[b] + side * 0.24, angle=-side[1] * TAU / 5, color=color,
                                    stroke_width=4)

        arcs = VGroup(arc(1, 4, UP, "#E08A50"), arc(3, 7, DOWN, "#8FC1D9"), arc(6, 9, UP, "#8FC1D9"))
        VGroup(dots, lines, arcs).move_to(UP * 1.5)

        title = text("Phylogeny-aware graph alignment", 78, light, SERIF, "BOLD").move_to(DOWN * 1.1)
        under = text("PAGAN’s pairwise step, animated: the mathematics, the Python, and what they do", 30,
                     "#C9D3E0").next_to(title, DOWN, buff=0.45)
        source = text("After Löytynoja, Vilella &amp; Goldman, <i>Bioinformatics</i> 28:1684 (2012)", 24,
                      "#9AA6B8").next_to(under, DOWN, buff=0.5)

        self.play(LaggedStart(*(
            AnimationGroup(FadeIn(dots[i], scale=0.5), *([Create(lines[i - 1])] if i else [])) for i in range(11)
        ), lag_ratio=0.25), run_time=2.5)
        self.play(LaggedStart(*map(Create, arcs), lag_ratio=0.4), FadeIn(title, shift=UP * 0.2), run_time=1.8)
        self.play(FadeIn(under), FadeIn(source), run_time=1)
        self.finish(2.5)


class GuideTree(Slide):
    part, heading = PART, "Alignment follows a guide tree"

    def construct(self):
        spots = {"A": [-5.2, -1.9, 0], "B": [-1.6, -1.9, 0], "C": [3.6, -1.9, 0]}
        one, two = np.array([-3.4, 0.15, 0]), np.array([0.3, 2.0, 0])
        rows = {}

        for name, seq in (("A", SEQ_A), ("B", SEQ_B), ("C", SEQ_C)):
            rows[name] = named_row(name, seq).move_to(spots[name]).shift(DOWN * 0.35)

        def branch(a, b):
            return Line(a, b, color=INK, stroke_width=3)

        tops = {k: np.array(p) for k, p in spots.items()}
        branches = {
            "A": branch(tops["A"], one), "B": branch(tops["B"], one),
            "C": branch(tops["C"], two), "1": branch(one, two),
        }
        knots = {
            k: VGroup(Circle(radius=0.27, stroke_width=0, fill_color=TEAL, fill_opacity=1),
                      text(k, 26, "#FFFFFF", weight="BOLD")).move_to(at).set_z_index(2)
            for k, at in (("1", one), ("2", two))
        }

        self.say("Three related sequences…", *(FadeIn(r, shift=UP * 0.2) for r in rows.values()), pause=1)
        self.say("…and the tree that joins them.", *(Create(b) for b in branches.values()),
                 *(FadeIn(k, scale=0.5) for k in knots.values()), run_time=1.4)

        pair = VGroup(named_row("A", ROWS_AB["A"]), named_row("B", ROWS_AB["B"])).arrange(DOWN, buff=0.16,
                                                                                         aligned_edge=RIGHT)
        pair.move_to([-0.75, 0.12, 0])
        self.say("At node 1, A and B are aligned.",
                 branches["A"].animate.set_color(TEAL).set_stroke(width=6),
                 branches["B"].animate.set_color(TEAL).set_stroke(width=6),
                 TransformFromCopy(rows["A"], pair[0]), TransformFromCopy(rows["B"], pair[1]), run_time=1.6)

        three = VGroup(*(named_row(n, r) for n, r in ROWS_ABC.items())).arrange(DOWN, buff=0.16, aligned_edge=RIGHT)
        three.move_to([4.2, 1.75, 0])
        self.say("At node 2, their result is aligned with C.",
                 branches["1"].animate.set_color(TEAL).set_stroke(width=6),
                 branches["C"].animate.set_color(TEAL).set_stroke(width=6),
                 TransformFromCopy(pair, three[:2]), TransformFromCopy(rows["C"], three[2]), run_time=1.6)
        self.say("Every node passes its result up the tree. So what exactly should a node pass on?")
        self.finish()


class GapHistory(Slide):
    part, heading = PART, "A gap hides its history"

    def construct(self):
        top = VGroup(named_row("A", ROWS_AB["A"], 0.62, 48), named_row("B", ROWS_AB["B"], 0.62, 48))
        top.arrange(DOWN, buff=0.26, aligned_edge=RIGHT).move_to([0, 1.65, 0])
        self.say("Two characters of A have no partner in B.", FadeIn(top), pause=0.6)
        gap = SurroundingRectangle(VGroup(top[0][1][2:4], top[1][1][2:4]), color=AMBER, stroke_width=4, buff=0.14,
                                   corner_radius=0.08)
        self.play(Create(gap), top[0][1][2:4].animate.set_color(AMBER), run_time=0.8)
        self.wait(1)

        def story(x: float, ancestor: str, event: str, side: int) -> tuple[VGroup, VGroup]:
            root = letters_row(ancestor, 0.36, 30).move_to([x, 0.1, 0])
            left = named_row("A", SEQ_A, 0.36, 30).move_to([x - 1.35, -1.85, 0])
            right = named_row("B", SEQ_B, 0.36, 30).move_to([x + 1.35, -1.85, 0])
            lines = VGroup(Line(root.get_bottom() + DOWN * 0.12, left.get_top() + UP * 0.12, color=INK, stroke_width=3),
                           Line(root.get_bottom() + DOWN * 0.12, right.get_top() + UP * 0.12, color=INK, stroke_width=3))
            note = text(event, 26, AMBER, weight="SEMIBOLD")
            note.next_to(lines[side].get_center(), LEFT if side == 0 else RIGHT, buff=0.35)
            return VGroup(root, left, right, lines), note

        first, first_note = story(-3.5, SEQ_B, "+ GG", 0)
        second, second_note = story(3.5, SEQ_A, "− GG", 1)
        for part_ in (first[1][1][2:4], second[0][2:4], second[1][1][2:4]):
            part_.set_color(AMBER)

        self.say("Perhaps the ancestor did not have them, and they were inserted on the way to A.",
                 FadeIn(first, shift=UP * 0.2), FadeIn(first_note))
        self.say("Or the ancestor had them, and they were deleted on the way to B.",
                 FadeIn(second, shift=UP * 0.2), FadeIn(second_note))
        question = text("?", 110, AMBER, SERIF, "BOLD").move_to([0, -0.8, 0])
        self.say("Two sequences alone cannot tell the two histories apart.", FadeIn(question, scale=0.6))
        self.finish()


class KeepBoth(Slide):
    part, heading = PART, "Keep both histories"

    def construct(self):
        pitch = 1.45
        rows = VGroup(*(named_row(n, ROWS_AB[n], pitch, 44) for n in "AB")).arrange(DOWN, buff=0.35, aligned_edge=RIGHT)
        graph = GraphView(PARENT, dx=pitch, size=0.78, px=36)
        graph.move_to([0, -1.15, 0])
        rows.move_to([0, 1.6, 0])
        rows.shift(RIGHT * (graph.v[1].get_center()[0] - rows[0][1][0].get_center()[0]))

        self.say("The aligned pair has six columns.", FadeIn(rows), pause=0.8)

        def drop(i: int) -> AnimationGroup:
            """The characters of a column fall together, and become a vertex."""
            pair = VGroup(rows[0][1][i].copy(), rows[1][1][i].copy())
            vertex = graph.v[i + 1]
            self.add(pair)
            return AnimationGroup(*(c.animate.move_to(vertex).set_opacity(0) for c in pair), FadeIn(vertex, shift=DOWN * 0.3))

        self.say("Make one vertex for every column, with the characters found there.",
                 LaggedStart(*map(drop, range(6)), lag_ratio=0.2), FadeIn(graph.v[0]), FadeIn(graph.v[7]), run_time=2.4)
        self.say("The fifth column holds T and C, so its vertex keeps both.",
                 graph.v[5][0].animate.set_stroke(TEAL, width=5), pause=1.2)
        self.play(graph.v[5][0].animate.set_stroke(INK, width=2.2), run_time=0.4)

        line = [(i, i + 1) for i in range(7)]
        self.say("The path of A goes through every vertex.", rows[0][0].animate.scale(1.25),
                 LaggedStart(*(GrowArrow(graph.e[e]) for e in line), lag_ratio=0.3), run_time=2, pause=0.8)
        graph.e[2, 5].set_color(AMBER)
        chip = rows[1][0].copy().scale(1.25)
        chip[0].set_fill(AMBER)
        self.say("The path of B goes over the two Gs, along one extra edge.",
                 rows[0][0].animate.scale(0.8), Transform(rows[1][0], chip), Create(graph.e[2, 5]), run_time=1.2)
        self.say("Both histories are now in the graph, and neither has been chosen.")
        self.finish()


class NextStep(Slide):
    part, heading = PART, "Let the next sequence decide"

    def construct(self):
        graph = GraphView(PARENT, dx=1.5, size=0.78, px=36).move_to([0, 1.1, 0])
        self.add(graph)
        self.wait(0.6)

        def align(seq: str, words: str, closing: str, color: str, last: bool = False) -> None:
            run = Run(PARENT, step.plain(seq))
            assert all(b is None or a is not None for a, b in run.columns)
            cols = [(a, b) for a, b in run.columns if b]
            boxes, links = VGroup(), VGroup()

            for a, b in cols:
                at = graph.v[a].get_center() * RIGHT + DOWN * 1.75
                box = RoundedRectangle(corner_radius=0.1, width=0.9, height=0.78, color=INK, stroke_width=2.2,
                                       fill_color="#FFFFFF", fill_opacity=1).move_to(at)
                boxes.add(VGroup(box, text(seq[b - 1], 36, INK, weight="SEMIBOLD").move_to(at)))
                links.add(DashedLine(graph.v[a][0].get_bottom() + DOWN * 0.45, box.get_top() + UP * 0.08, color=color,
                                     stroke_width=3.5, dash_length=0.1))

            path = [a for a, _ in cols]
            edges = list(zip([0, *path], [*path, 7]))
            glow = [graph.e[e].animate.set_color(color).set_stroke(width=6) for e in edges]
            self.say(words, LaggedStart(*(FadeIn(b, shift=UP * 0.3) for b in boxes), lag_ratio=0.15), pause=1)
            self.say(closing, *glow, LaggedStart(*map(Create, links), lag_ratio=0.15), run_time=1.6)

            if last:
                return

            self.play(FadeOut(boxes), FadeOut(links),
                      *(graph.e[e].animate.set_color(INK).set_stroke(width=2.9) for e in edges), run_time=0.7)

        align(SEQ_C, "Now align this graph with a third sequence, GCTG.",
              "It has nothing to match the two Gs, so its best path takes the edge that jumps over them.", AMBER)
        align(SEQ_D, "Another sequence, GCGATG, has two characters there.",
              "Its best path goes through the vertices instead.", TEAL, last=True)
        self.say("So PAGAN aligns graphs, and lets later sequences pick the history.", pause=2.5)
        self.finish()
