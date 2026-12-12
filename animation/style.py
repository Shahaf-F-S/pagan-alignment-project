# style.py

"""What every scene is drawn with: colours, text, code panels, graphs and tables."""

import ast
import io
import keyword
import textwrap
import tokenize
from math import inf
from pathlib import Path

from manim import *

import pagan_step as step


# -- Colours and fonts

PAPER = "#FAF8F3"
PANEL = "#F0ECE2"
LINE = "#CFC9BA"
INK = "#1B2333"
BODY = "#4A5164"
MUTED = "#5F6577"
GREY = "#8A8F9C"
TEAL = "#2C6E8E"
TEAL_PALE = "#D5E7F0"
AMBER = "#B5612A"
AMBER_PALE = "#F6E5D8"

CODE_TEXT = "#E4E9F0"
CODE_COLORS = {"keyword": "#8FC1D9", "string": "#F0B58A", "comment": "#9AA6B8", "name": "#FFFFFF"}

SERIF = "Georgia"
SANS = "Segoe UI"
MONO = "Cascadia Mono"

config.background_color = PAPER

LEFT_EDGE = -6.6
RIGHT_EDGE = 6.6
PX = 1 / 135  # one pixel of a 1920 x 1080 frame


# -- Text

def plain(markup: str) -> str:
    """The text without its tags."""
    return "".join(piece.split(">")[-1] for piece in markup.split("<"))


def text(markup: str, px: float = 28, color: str = BODY, font: str = SANS, weight: str = "NORMAL") -> MarkupText:
    """One line of text, with Pango markup: <i>, <b>, <sub>.

    It is drawn large and scaled down, which spaces the letters evenly.
    """
    size = px * 72 / 135
    factor = min(3, max(1, 1700 / (len(plain(markup)) * size * 0.55)))  # Pango wraps lines beyond about 2000 points
    line = MarkupText(markup, font=font, font_size=size * factor, color=color, weight=weight).scale(1 / factor)
    assert line.height < 1.7 * px * PX, f"wrapped: {markup}"
    return line


def mono(string: str, px: float = 24, color: str = INK, weight: str = "NORMAL") -> Text:
    return Text(string, font=MONO, font_size=px * 72 / 135 * 2, color=color, weight=weight,
                disable_ligatures=True).scale(1 / 2)


def tex(*strings: str, px: float = 40, color: str = INK, **options) -> MathTex:
    return MathTex(*strings, font_size=px * 0.68, color=color, **options)


def number(value: float) -> str:
    return "−∞" if value == -inf else str(value).replace("-", "−")


def put(thing: Mobject, left: float | None = None, top: float | None = None, right: float | None = None,
        bottom: float | None = None) -> Mobject:
    """Move something so that the given edges are where they should be."""
    if left is not None:
        thing.shift(RIGHT * (left - thing.get_left()[0]))
    if right is not None:
        thing.shift(RIGHT * (right - thing.get_right()[0]))
    if top is not None:
        thing.shift(UP * (top - thing.get_top()[1]))
    if bottom is not None:
        thing.shift(UP * (bottom - thing.get_bottom()[1]))

    return thing


def stand(line: Mobject, baseline: float, left: float = LEFT_EDGE) -> Mobject:
    """Put a line of text on a baseline. Its first character must not reach below it."""
    return line.shift(UP * (baseline - line.submobjects[0].get_bottom()[1])).shift(RIGHT * (left - line.get_left()[0]))


# -- Code

SOURCE = Path(step.__file__).read_text(encoding="utf-8")
SOURCE_LINES = SOURCE.splitlines()
NODES = {n.name: n for n in ast.walk(ast.parse(SOURCE)) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def whole(name: str) -> str:
    """The source of a function or class of pagan_step.py."""
    node = NODES[name]
    first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
    return textwrap.dedent("\n".join(SOURCE_LINES[first - 1:node.end_lineno]))


def part(first: str, last: str) -> str:
    """The source from the line that starts with ``first`` to the next one that starts with ``last``."""
    start = next(n for n, line in enumerate(SOURCE_LINES) if line.strip().startswith(first))
    stop = next(n for n in range(start, len(SOURCE_LINES)) if SOURCE_LINES[n].strip().startswith(last))
    return textwrap.dedent("\n".join(SOURCE_LINES[start:stop + 1]))


def code_marks(code: str) -> list[tuple[int, int, int, str]]:
    marks, previous = [], ""

    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        kind = None

        if token.type == tokenize.NAME and keyword.iskeyword(token.string):
            kind = "keyword"
        elif token.type == tokenize.NAME and previous in ("def", "class"):
            kind = "name"
        elif token.type == tokenize.STRING:
            kind = "comment" if token.string.startswith('"""') else "string"
        elif token.type == tokenize.COMMENT:
            kind = "comment"

        if kind:
            marks.append((token.start[0], token.start[1], token.end[1], kind))

        previous = token.string

    return marks


class CodePanel(VGroup):
    """A dark panel with a piece of Python, and a bar that marks the lines in use."""

    def __init__(self, code: str, px: float = 24, pad: float = 0.28):
        super().__init__()
        self.code_lines = code.splitlines()
        marks = code_marks(code)
        advance = px * PX * 0.5859375
        self.leading = px * PX * 1.5
        columns = max(map(len, self.code_lines))

        self.box = RoundedRectangle(
            corner_radius=0.12, width=columns * advance + 2 * pad,
            height=len(self.code_lines) * self.leading + 2 * pad * 0.8,
            fill_color=INK, fill_opacity=1, stroke_width=0,
        )
        self.bar = Rectangle(width=self.box.width, height=self.leading, stroke_width=0, fill_color=TEAL, fill_opacity=0)
        self.rows = VGroup()
        corner = self.box.get_corner(UL) + np.array([pad, -pad * 0.8, 0])

        for n, line in enumerate(self.code_lines):
            centre = corner + DOWN * self.leading * (n + 0.5)
            row = VGroup()

            if line.strip():
                glyphs = mono("|" + line, px, CODE_TEXT)  # the bar fixes the baseline, and is then dropped
                rule, glyphs_ = glyphs.submobjects[0], glyphs.submobjects[1:]  # one glyph a character
                assert len(glyphs_) == len(line), (line, len(glyphs_))
                glyphs.shift(centre - rule.get_center() + LEFT * advance / 2)
                kinds = {c: kind for at, a, b, kind in marks if at == n + 1 for c in range(a, b)}

                for c, glyph in enumerate(glyphs_):
                    if not line[c].isspace():
                        row.add(glyph.set_color(CODE_COLORS[kinds[c]]) if c in kinds else glyph)

            self.rows.add(row)

        self.bar.move_to(self._row_centre(0))
        self.bar.set_z_index(1)
        self.rows.set_z_index(2)
        self.add(self.box, self.bar, self.rows)

    def _row_centre(self, n: float) -> np.ndarray:
        top = self.box.get_top()[1] - (self.box.height - len(self.code_lines) * self.leading) / 2
        return np.array([self.box.get_center()[0], top - self.leading * (n + 0.5), 0])

    def scale_to(self, width: float) -> "CodePanel":
        factor = width / self.box.width
        self.leading *= factor
        return self.scale(factor)

    def line(self, start: str, after: int = 0) -> int:
        """The number of the first line (from ``after`` on) that starts with ``start``."""
        return next(n for n in range(after, len(self.code_lines)) if self.code_lines[n].strip().startswith(start))

    def focus(self, first: int | str, last: int | str | None = None) -> AnimationGroup:
        """Mark some lines and dim the others."""
        a = self.line(first) if isinstance(first, str) else first
        b = a if last is None else self.line(last, a) if isinstance(last, str) else last
        bar = self.bar.copy()
        bar.stretch_to_fit_height(self.leading * (b - a + 1)).move_to(self._row_centre((a + b) / 2))
        bar.set_fill(TEAL, opacity=0.55)

        return AnimationGroup(
            Transform(self.bar, bar),
            *(row.animate.set_opacity(1 if a <= n <= b else 0.38) for n, row in enumerate(self.rows) if len(row)),
            run_time=0.5,
        )

    def unfocus(self) -> AnimationGroup:
        return AnimationGroup(
            self.bar.animate.set_fill(opacity=0),
            *(row.animate.set_opacity(1) for row in self.rows if len(row)),
            run_time=0.5,
        )


# -- Graphs

class GraphView(VGroup):
    """A sequence graph: dots for the start and the end, boxes for the characters, arcs for the jumps."""

    def __init__(self, graph: step.Graph, dx: float = 1.15, size: float = 0.6, px: float = 28, color: str = INK,
                 indices: bool = True, arcs: int = 1, name: str | None = None, at: list[float] | None = None):
        super().__init__()
        self.graph, self.size, self.dx, self.arcs = graph, size, dx, arcs
        self.v, self.e, self.idx = {}, {}, {}
        n = graph.n
        places = [RIGHT * dx * x for x in (at or range(n + 2))]

        for i, at in enumerate(places):

            if i in (0, n + 1):
                self.v[i] = VGroup(Dot(at, radius=0.08, color=color))
            else:
                states = graph.states[i]
                label = text("/".join(sorted(states)), px if len(states) == 1 else px * 0.8, color, weight="SEMIBOLD")
                box = RoundedRectangle(corner_radius=0.1, width=size * (1.15 if len(states) == 1 else 1.4), height=size,
                                       color=color, stroke_width=2.2, fill_color="#FFFFFF", fill_opacity=1).move_to(at)
                self.v[i] = VGroup(box.set_z_index(1), label.move_to(at).set_z_index(2))

            if indices:
                self.idx[i] = text(str(i), px * 0.72, MUTED).move_to(at + DOWN * arcs * (size / 2 + 0.24))

        for k, i in sorted(graph.weights):
            self.e[k, i] = self.arrow(k, i, color)

        self.edges = VGroup(*self.e.values())
        self.vertices = VGroup(*self.v.values())
        self.numbers = VGroup(*self.idx.values())
        self.add(self.edges, self.vertices, self.numbers)

        if name:
            self.name = tex(name, px=44).next_to(self.v[0], LEFT, buff=0.35)
            self.add(self.name)

    def arrow(self, k: int, i: int, color: str = INK, width: float = 2.2) -> VMobject:
        a, b = self.v[k], self.v[i]

        if i == k + 1:
            return Arrow(a.get_right(), b.get_left(), buff=0.05, color=color, stroke_width=width * 1.3,
                         tip_length=0.14, max_stroke_width_to_length_ratio=99, max_tip_length_to_length_ratio=0.6)

        up = UP * self.arcs
        start, end = a[0].get_center() + up * self.size / 2, b[0].get_center() + up * self.size / 2
        arc = ArcBetweenPoints(start + up * 0.04, end + up * 0.06, angle=-self.arcs * TAU / 5.2, color=color,
                               stroke_width=width * 1.3)
        arc.add_tip(tip_length=0.15, tip_width=0.14)
        return arc

    def paint(self, *keys, color: str = TEAL, fill: str | None = None, width: float | None = None) -> list[Animation]:
        """Animations that colour vertices (numbers) and edges (pairs)."""
        out = []

        for key in keys:
            if isinstance(key, tuple):
                target = self.e[key]
                out.append(target.animate.set_color(color) if width is None
                           else target.animate.set_color(color).set_stroke(width=width))
            elif key in (0, self.graph.n + 1):
                out.append(self.v[key].animate.set_color(color))
            else:
                box, label = self.v[key]
                new = box.animate.set_stroke(color)
                out += [new.set_fill(fill) if fill else new, label.animate.set_color(color)]

        return out


# -- Tables

NAMES = {"M": "M", "GX": "G_X", "GY": "G_Y"}


def in_domain(T: str, i: int, j: int, n: int, m: int) -> bool:
    if T == "M":
        return (i, j) == (0, 0) or (1 <= i <= n and 1 <= j <= m) or (i, j) == (n + 1, m + 1)

    return (1 <= i <= n and 0 <= j <= m) if T == "GX" else (0 <= i <= n and 1 <= j <= m)


def letters(graph: step.Graph) -> list[str]:
    return ["", *("".join(sorted(graph.states[i])) for i in range(1, graph.n + 1)), ""]


class TableView(VGroup):
    """One of the three tables. Rows are the vertices of X, columns those of Y."""

    def __init__(self, T: str, X: step.Graph, Y: step.Graph, w: float = 0.56, h: float = 0.4, px: float = 20):
        super().__init__()
        self.T, self.w, self.h, self.px = T, w, h, px
        self.n, self.m = X.n, Y.n
        self.cells, self.values = {}, {}
        self.grid = VGroup()

        for i in range(X.n + 2):
            for j in range(Y.n + 2):
                inside = in_domain(T, i, j, X.n, Y.n)
                cell = Rectangle(width=w, height=h, stroke_color=LINE, stroke_width=1.2 if inside else 0.6,
                                 fill_color="#FFFFFF" if inside else PANEL, fill_opacity=1)
                cell.move_to(RIGHT * w * j + DOWN * h * i)
                self.cells[i, j] = cell
                self.grid.add(cell)

        self.heads = VGroup()

        for i, letter in enumerate(letters(X)):
            self.heads.add(self._head(i, letter, X.n).next_to(self.cells[i, 0], LEFT, buff=0.12))

        for j, letter in enumerate(letters(Y)):
            self.heads.add(self._head(j, letter, Y.n).next_to(self.cells[0, j], UP, buff=0.1))

        self.title = tex(NAMES[T], px=px * 2).next_to(self.grid, UP, buff=0.5)
        self.add(self.grid, self.heads, self.title)

    def _head(self, i: int, letter: str, n: int) -> VGroup:
        index = text(str(i), self.px * 0.8, GREY)

        if not letter:
            return VGroup(index)

        return VGroup(index, text(letter, self.px, INK, weight="SEMIBOLD")).arrange(RIGHT, buff=0.06)

    def value(self, i: int, j: int, v: float | str, color: str = INK) -> Text:
        label = mono(v if isinstance(v, str) else number(v), self.px, color)
        limit = self.cells[i, j].width * 0.86

        if label.width > limit:
            label.scale(limit / label.width)

        label.move_to(self.cells[i, j]).set_z_index(3)
        self.values[i, j] = label
        return label

    def fill_values(self, value: dict, skip=()) -> VGroup:
        group = VGroup()

        for i, j in self.cells:
            if in_domain(self.T, i, j, self.n, self.m) and (i, j) not in skip:
                group.add(self.value(i, j, value[self.T, i, j]))

        return group

    def tint(self, i: int, j: int, color: str = TEAL_PALE, stroke: str = TEAL) -> Animation:
        return self.cells[i, j].animate.set_fill(color).set_stroke(stroke, width=2)

    def clear(self, i: int, j: int) -> Animation:
        return self.cells[i, j].animate.set_fill("#FFFFFF").set_stroke(LINE, width=1.2)

    def frame(self, i: int, j: int, color: str = TEAL, width: float = 4) -> Rectangle:
        cell = self.cells[i, j]
        return Rectangle(width=cell.width, height=cell.height, color=color, stroke_width=width).move_to(cell).set_z_index(2)


def pointer(a: Mobject, b: Mobject, color: str = TEAL, width: float = 4, room: float = 0.3) -> Arrow:
    """An arrow between two cells that leaves room for the numbers in the middle of both."""
    way = normalize(b.get_center() - a.get_center())

    def trim(cell: Mobject) -> np.ndarray:
        return way / np.hypot(way[0] / (room * cell.width), way[1] / (room * cell.height))

    return Arrow(a.get_center() + trim(a), b.get_center() - trim(b), buff=0, color=color, stroke_width=width,
                 tip_length=0.16, max_stroke_width_to_length_ratio=99,
                 max_tip_length_to_length_ratio=0.6).set_z_index(4)


def bent(a: Mobject, b: Mobject, color: str = TEAL, width: float = 4, angle: float = 1.6) -> VMobject:
    """A curved arrow down a column of cells, on their left side (or the right, with a negative angle)."""
    side = RIGHT * (-0.36 if angle > 0 else 0.36)
    arc = ArcBetweenPoints(a.get_center() + side * a.width, b.get_center() + side * b.width, angle=angle, color=color,
                           stroke_width=width)
    arc.add_tip(tip_length=0.16, tip_width=0.15)
    return arc.set_z_index(4)


# -- Scenes

class Slide(Scene):
    """A scene with a heading and a line of narration at the bottom."""

    part = ""
    heading = ""

    def setup(self) -> None:
        self.caption: Mobject | None = None
        self.narration: list[str] = []

        if self.heading:
            small = text(self.part.upper(), 24, TEAL, weight="SEMIBOLD")
            large = text(self.heading, 42, INK, SERIF, "BOLD")
            stand(small, 3.44)
            stand(large, 2.92)
            self.head = VGroup(small, large)
            self.add(self.head)

    def say(self, markup: str, *animations: Animation, pause: float | None = None, px: float = 32,
            run_time: float = 0.8) -> None:
        """Change the narration, play the animations with it, and leave time to read it."""
        words = text(markup, px, INK)
        stand(words, -3.6)
        assert words.width < 13.3, (round(words.width, 2), markup)
        change = [FadeIn(words, run_time=0.4)]

        if self.caption is not None:
            change.insert(0, FadeOut(self.caption, run_time=0.25))

        self.caption = words
        self.narration.append(plain(markup))
        self.play(AnimationGroup(AnimationGroup(*change, lag_ratio=0.6), *animations), run_time=run_time)
        self.wait(1.0 + 0.045 * len(plain(markup)) if pause is None else pause)

    def corner(self, code: CodePanel) -> CodePanel:
        """Code stands in the upper right corner, beside the heading and the mathematics."""
        return put(code, right=6.75, top=3.7)

    def finish(self, pause: float = 1.5) -> None:
        self.wait(pause)

    def tear_down(self) -> None:
        """Save the narration beside the clips. The presentation uses it as speaker notes."""
        folder = Path(config.media_dir) / "narration"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{type(self).__name__}.txt").write_text("\n".join(self.narration), encoding="utf-8")
