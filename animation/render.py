# render.py

"""Render every scene of the animated presentation, in order.

    python render.py                 all scenes, 1920 x 1080, 30 frames a second
    python render.py Filling Ties    only these
    python render.py --draft         small and fast, to try a change

The clips go to media/clips, one for each slide, with a picture of the last frame
of each. When all of them are there, they are also joined into
media/pagan_animated.mp4. Drafts go to media/draft instead.
"""

import argparse
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import av

HERE = Path(__file__).parent
MEDIA = HERE / "media"

SCENES = {
    "part1_motivation": ["Opening", "GuideTree", "GapHistory", "KeepBoth", "NextStep"],
    "part2_graphs": ["OneStep", "GraphObject", "PathsAndJumps", "PlainSequence", "SubstitutionScore", "AffineGap", "ThreeTables",
                     "Moves", "BestPath"],
    "part3_recurrences": ["StepIntoM", "StepIntoGX", "StepIntoGY", "PredecessorTable", "MatchCell", "Ties", "GapCellX", "GapCellY",
                          "Filling", "EndCell", "PlainCase"],
    "part4_traceback": ["Traceback", "Columns", "JumpedColumns"],
    "part5_parent": ["ParentStates", "ParentAges", "Landing", "ParentEdges", "NewEdge", "Weights", "LeafRows", "WholeStep",
                     "UpTheTree"],
}

ORDER = [(module, scene) for module, scenes in SCENES.items() for scene in scenes]


def clip_name(scene: str) -> str:
    return f"{[s for _, s in ORDER].index(scene) + 1:02d}-{scene}"


def render(module: str, scene: str, clips: Path, draft: bool) -> str:
    quality = ["-ql"] if draft else ["-qh", "--frame_rate", "30"]
    work = MEDIA / "work" / scene  # its own folder, so that scenes can render side by side
    result = subprocess.run(
        [sys.executable, "-m", "manim", *quality, "--disable_caching", "--progress_bar", "none", "--media_dir", str(work),
         f"{module}.py", scene],
        cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )

    if result.returncode:
        raise RuntimeError(f"{scene} failed:\n{result.stderr[-3000:]}")

    clip = clips / f"{clip_name(scene)}.mp4"
    shutil.copy(next(work.glob(f"videos/{module}/*/{scene}.mp4")), clip)
    shutil.copy(work / "narration" / f"{scene}.txt", clip.with_suffix(".txt"))
    shutil.rmtree(work)

    with av.open(str(clip)) as video:
        for frame in video.decode(video=0):
            last = frame

        seconds = float(video.duration / av.time_base)

    last.to_image().save(clip.with_suffix(".png"))
    return f"{clip.name}: {seconds:.0f} s, {clip.stat().st_size / 1e6:.1f} MB"


def join(clips: list[Path], target: Path) -> None:
    """Put the clips one after the other, without encoding them again."""
    with av.open(str(target), "w") as out:
        stream, offset = None, 0

        for clip in clips:
            with av.open(str(clip)) as video:
                source = video.streams.video[0]
                stream = stream or out.add_stream_from_template(source)
                end = offset

                for packet in video.demux(source):
                    if packet.dts is None:
                        continue

                    packet.pts += offset
                    packet.dts += offset
                    end = max(end, packet.pts + packet.duration)
                    packet.stream = stream
                    out.mux(packet)

                offset = end


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the scenes of the animated presentation.")
    parser.add_argument("scenes", nargs="*", help="names of scenes (default: all)")
    parser.add_argument("--draft", action="store_true", help="480p at 15 frames a second")
    args = parser.parse_args()

    if unknown := set(args.scenes) - {scene for _, scene in ORDER}:
        parser.error(f"no such scene: {', '.join(sorted(unknown))}")

    clips = MEDIA / ("draft" if args.draft else "clips")
    clips.mkdir(parents=True, exist_ok=True)
    chosen = [(module, scene) for module, scene in ORDER if not args.scenes or scene in args.scenes]

    with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
        for line in pool.map(lambda pair: render(*pair, clips, args.draft), chosen):
            print(line, flush=True)

    film = [clips / f"{clip_name(scene)}.mp4" for _, scene in ORDER]

    if not args.draft and all(clip.exists() for clip in film):
        join(film, MEDIA / "pagan_animated.mp4")
        print("joined: media/pagan_animated.mp4")


if __name__ == "__main__":
    main()
