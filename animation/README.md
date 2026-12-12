# The animated presentation

Scenes made with [Manim Community](https://www.manim.community/) that teach one PAGAN step: the
mathematics, the same thing in a few lines of Python beside it, and the process itself on a small example.

| File | What is in it |
| --- | --- |
| `pagan_step.py` | One step in as little Python as it takes. This is the code on the slides. |
| `example.py` | The two alignments that the scenes follow, computed by `pagan_step.py`. |
| `style.py` | Colours, text, code panels, graphs and tables. |
| `part1_motivation.py` … `part5_parent.py` | The scenes, one for each slide. |
| `render.py` | Renders the scenes in order. |

The code on a slide is cut out of `pagan_step.py`, and the numbers come from running it. So a change there
shows up in the scenes. Some of them also check that their narration still fits the numbers.

`pagan_step.py` needs nothing but Python, and runs on its own:

```
python pagan_step.py
```

## Rendering

Manim needs Python 3.11 or newer, and LaTeX for the formulas (MiKTeX or TeX Live). The text uses three
fonts that come with Windows 11: Georgia, Segoe UI and Cascadia Mono.

```
pip install manim
python render.py                 # every scene, 1920 x 1080
python render.py Filling Ties    # only these
python render.py --draft         # small and fast, to try a change
```

The result goes to `media/`, which git ignores:

- `media/clips/` has one clip for each slide, with a picture of its last frame and its narration.
- `media/pagan_animated.mp4` is all of them in one film.
- `media/draft/` has what `--draft` made, so the finished clips stay as they are.
