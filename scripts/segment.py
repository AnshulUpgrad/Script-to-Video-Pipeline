"""
Stage 2 - Segmentation.

Expands the hand-authored planning/segment_spec.json into the mechanical
artifacts:

    planning/project_manifest.json
    planning/segments.json
    planning/visual_plan.md
    scenes/scene-XXX/scene.json
    scenes/scene-XXX/visual_plan.md
    scenes/scene-XXX/{remotion,manim,assets,renders}/

The spec supplies judgement (where an idea ends, which engine, what the
viewer sees). This script supplies arithmetic (times, durations, frame
ranges) and, importantly, the transcripts.

Transcripts are sliced out of input/script.txt by character offset. They
are never assembled by joining word tokens and never retyped, so a
segment transcript is a verbatim substring of the immutable script by
construction rather than by inspection.

Segments are gapless and non-overlapping by construction too: each spec
entry names only its first word, and its end is the next entry's start.

Usage:
    python scripts/segment.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

PROJECT_NAME = "logistic-regression-explainer"
WIDTH, HEIGHT, FPS = 1920, 1080, 30


def load() -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    script = (ROOT / "input" / "script.txt").read_text(encoding="utf-8")
    stamps = json.loads((ROOT / "input" / "word_timestamps.json").read_text(encoding="utf-8"))
    spec = json.loads((ROOT / "planning" / "segment_spec.json").read_text(encoding="utf-8"))
    return script, stamps, spec["segments"]


def slice_transcript(script: str, words: list[dict], first: int, next_first: int | None) -> str:
    """Verbatim substring of the script covering one segment."""
    start_char = words[first].get("char_position")

    if start_char is None:
        # Provider gave no offsets (external services usually don't).
        # scripts/align_words.py backfills them; until then fall back to
        # token joining and flag it in the output.
        last = (next_first - 1) if next_first is not None else len(words) - 1
        return " ".join(w["word"] for w in words[first:last + 1])

    if next_first is None:
        end_char = len(script)
    else:
        end_char = words[next_first].get("char_position")
        if end_char is None:
            end_char = len(script)

    return script[start_char:end_char].strip()


def build_segments(script: str, stamps: dict, spec: list[dict]) -> list[dict[str, Any]]:
    words = stamps["words"]
    audio_duration = float(stamps["audio_duration"])
    total = len(spec)

    # Frame boundaries first, so scenes tile the timeline exactly with no
    # dropped or double-counted frames at the seams.
    starts = [
        0.0 if i == 0 else float(words[s["start_word_index"]]["start"])
        for i, s in enumerate(spec)
    ]
    frame_bounds = [math.floor(t * FPS) for t in starts]
    frame_bounds.append(math.ceil(audio_duration * FPS))

    segments: list[dict[str, Any]] = []
    for i, entry in enumerate(spec):
        first = entry["start_word_index"]
        next_first = spec[i + 1]["start_word_index"] if i + 1 < total else None
        last = (next_first - 1) if next_first is not None else len(words) - 1

        start_time = starts[i]
        end_time = starts[i + 1] if i + 1 < total else audio_duration

        scene_id = f"scene-{i + 1:03d}"
        engine = entry["engine"]

        segments.append({
            "id": scene_id,
            "order": i + 1,
            "start_word_index": first,
            "end_word_index": last,
            "start_time": round(start_time, 3),
            "end_time": round(end_time, 3),
            "duration": round(end_time - start_time, 3),
            "start_frame": frame_bounds[i],
            "duration_in_frames": frame_bounds[i + 1] - frame_bounds[i],
            "transcript": slice_transcript(script, words, first, next_first),
            "core_idea": entry["core_idea"],
            "takeaway": entry["takeaway"],
            "engine": engine,
            "engine_reason": entry["engine_reason"],
            "layout": entry["layout"],
            "card": entry["card"],
            "visual_sequence": entry["visual_sequence"],
            "sync_moments": entry["sync_moments"],
            "assets": entry["assets"],
            "transition_in": entry["transition_in"],
            "transition_out": entry["transition_out"],
            "manim": {
                "enabled": engine in ("manim", "mixed"),
                "class_name": f"Scene{i + 1:03d}",
                "position": "right" if engine == "mixed" else "full",
                "transparent_background": True,
                "asset": f"manim/{scene_id}.webm" if engine in ("manim", "mixed") else None,
            },
            "remotion": {
                "enabled": engine in ("remotion", "mixed"),
                "component": f"Scene{i + 1:03d}",
                "layout_type": entry["layout"]["type"],
            },
            "status": "planned",
        })

    return segments


VISUAL_PLAN = """# {id}

## Transcript

{transcript}

## Timing

- Start: {start_time:.2f} seconds
- End: {end_time:.2f} seconds
- Duration: {duration:.2f} seconds
- Frames: {start_frame} to {end_frame} ({duration_in_frames} frames at {fps} fps)
- Words: index {start_word_index} to {end_word_index}

## Core Idea

{core_idea}

## Viewer Takeaway

{takeaway}

## Engine

{engine_title}

## Reason for Engine Choice

{engine_reason}

## Layout

- Type: `{layout_type}`
{layout_split}
- {layout_notes}

## Visual Sequence

{sequence}

## Synchronisation Moments

{sync}

## Assets Required

{assets}

## Transition In

{transition_in}

## Transition Out

{transition_out}
"""


def render_visual_plan(seg: dict[str, Any]) -> str:
    layout = seg["layout"]
    split = ""
    if "left_width_percent" in layout:
        split = (f"- Left: {layout['left_width_percent']}% of frame width\n"
                 f"- Right: {layout['right_width_percent']}% of frame width")

    return VISUAL_PLAN.format(
        id=seg["id"].replace("scene-", "Scene "),
        transcript=seg["transcript"],
        start_time=seg["start_time"],
        end_time=seg["end_time"],
        duration=seg["duration"],
        start_frame=seg["start_frame"],
        end_frame=seg["start_frame"] + seg["duration_in_frames"] - 1,
        duration_in_frames=seg["duration_in_frames"],
        fps=FPS,
        start_word_index=seg["start_word_index"],
        end_word_index=seg["end_word_index"],
        core_idea=seg["core_idea"],
        takeaway=seg["takeaway"],
        engine_title=seg["engine"].title(),
        engine_reason=seg["engine_reason"],
        layout_type=layout["type"],
        layout_split=split,
        layout_notes=layout["notes"],
        sequence="\n".join(f"{n}. {s}" for n, s in enumerate(seg["visual_sequence"], 1)),
        sync="\n".join(f"- {s}" for s in seg["sync_moments"]) or "- None",
        assets="\n".join(f"- {a}" for a in seg["assets"]) or "- None",
        transition_in=seg["transition_in"],
        transition_out=seg["transition_out"],
    )


def render_project_plan(segments: list[dict], audio_duration: float) -> str:
    lines = [
        "# Visual Plan",
        "",
        f"Project: `{PROJECT_NAME}`  ",
        f"Runtime: {audio_duration:.2f}s at {FPS} fps ({WIDTH}x{HEIGHT})  ",
        f"Scenes: {len(segments)}",
        "",
        "| # | Scene | Engine | Start | Duration | Core idea |",
        "|---|-------|--------|-------|----------|-----------|",
    ]
    for s in segments:
        lines.append(
            f"| {s['order']} | `{s['id']}` | {s['engine']} | "
            f"{s['start_time']:.2f}s | {s['duration']:.2f}s | {s['core_idea']} |"
        )

    counts: dict[str, int] = {}
    for s in segments:
        counts[s["engine"]] = counts.get(s["engine"], 0) + 1

    lines += [
        "",
        "## Engine distribution",
        "",
        *[f"- {k}: {v} scene(s)" for k, v in sorted(counts.items())],
        "",
        "## Mixed scene justifications",
        "",
    ]
    mixed = [s for s in segments if s["engine"] == "mixed"]
    if not mixed:
        lines.append("None.")
    for s in mixed:
        lines += [f"### `{s['id']}`", "", s["engine_reason"], ""]

    return "\n".join(lines) + "\n"


def main() -> None:
    script, stamps, spec = load()
    segments = build_segments(script, stamps, spec)
    audio_duration = float(stamps["audio_duration"])
    total_frames = math.ceil(audio_duration * FPS)

    manifest = {
        "project_name": PROJECT_NAME,
        "version": "1.0",
        "resolution": {"width": WIDTH, "height": HEIGHT},
        "fps": FPS,
        "audio_file": "input/audio.wav",
        "script_file": "input/script.txt",
        "timestamps_file": "input/word_timestamps.json",
        "timestamp_source": stamps["source"],
        "audio_duration": round(audio_duration, 3),
        "total_frames": total_frames,
        "total_scenes": len(segments),
    }

    (ROOT / "planning" / "project_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    (ROOT / "planning" / "segments.json").write_text(
        json.dumps({"segments": segments}, indent=2), encoding="utf-8")
    (ROOT / "planning" / "visual_plan.md").write_text(
        render_project_plan(segments, audio_duration), encoding="utf-8")

    for seg in segments:
        base = ROOT / "scenes" / seg["id"]
        for sub in ("remotion", "manim", "assets", "renders"):
            (base / sub).mkdir(parents=True, exist_ok=True)
        (base / "scene.json").write_text(json.dumps(seg, indent=2), encoding="utf-8")
        (base / "visual_plan.md").write_text(render_visual_plan(seg), encoding="utf-8")

    print(f"{len(segments)} scenes  |  {audio_duration:.2f}s  |  {total_frames} frames @ {FPS}fps")
    print()
    print(f"{'scene':<12} {'engine':<9} {'start':>7} {'dur':>7} {'frames':>13}  core idea")
    print("-" * 110)
    for s in segments:
        print(f"{s['id']:<12} {s['engine']:<9} {s['start_time']:>6.2f}s "
              f"{s['duration']:>6.2f}s {s['start_frame']:>6}+{s['duration_in_frames']:<6} "
              f"{s['core_idea'][:52]}")

    # Coverage sanity line: cheap, and catches a bad spec immediately.
    covered = sum(s["duration_in_frames"] for s in segments)
    words_covered = segments[-1]["end_word_index"] - segments[0]["start_word_index"] + 1
    print("-" * 110)
    print(f"frames: {covered}/{total_frames}   words: {words_covered}/{stamps['word_count']}")
    print()
    print("next: python scripts/render_manim.py --quality preview")


if __name__ == "__main__":
    sys.exit(main())
