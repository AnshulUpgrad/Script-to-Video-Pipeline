"""
Word -> scene-local frame lookup.

guidelines/animation_rules.md requires that a beat lands on the word that
names it, using the word timestamps rather than a scene-relative time that
happens to look right. Scene code therefore carries frame numbers, and
those numbers have to come from somewhere.

This is where they come from. Remotion's useCurrentFrame() inside a
Sequence is scene-local, and Manim's timeline starts at zero for each
scene, so both engines want the same thing: the offset of a word from the
start of its own scene.

Usage:
    python scripts/sync_frames.py scene-007
    python scripts/sync_frames.py scene-007 "straight line" "plus b"
    python scripts/sync_frames.py --all
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30


def norm(word: str) -> str:
    return re.sub(r"[^a-z0-9]", "", word.lower())


def load():
    stamps = json.loads((ROOT / "input" / "word_timestamps.json").read_text(encoding="utf-8"))
    segments = json.loads((ROOT / "planning" / "segments.json").read_text(encoding="utf-8"))["segments"]
    return stamps["words"], {s["id"]: s for s in segments}


def scene_words(words: list[dict], seg: dict) -> list[tuple[int, str, float, int]]:
    """(word index, word, seconds into scene, frame into scene) for one scene."""
    out = []
    for w in words[seg["start_word_index"]:seg["end_word_index"] + 1]:
        offset = float(w["start"]) - seg["start_time"]
        out.append((w["index"], w["word"], offset, int(round(offset * FPS))))
    return out


def find(rows: list[tuple[int, str, float, int]], phrase: str):
    want = [norm(t) for t in phrase.split() if norm(t)]
    keys = [norm(r[1]) for r in rows]
    for i in range(len(keys) - len(want) + 1):
        if keys[i:i + len(want)] == want:
            return rows[i]
    return None


def report(seg: dict, rows, phrases: list[str]) -> None:
    print(f"{seg['id']}  {seg['engine']}  {seg['duration']:.2f}s  "
          f"{seg['duration_in_frames']} frames")

    if phrases:
        print()
        for phrase in phrases:
            hit = find(rows, phrase)
            if hit is None:
                print(f"  {'NOT FOUND':>8}  {phrase!r}")
            else:
                _, _, secs, frame = hit
                print(f"  frame {frame:>4}  ({secs:>5.2f}s)  {phrase!r}")
        return

    print()
    line = []
    for _, word, _, frame in rows:
        line.append(f"{word}[{frame}]")
        if len(line) == 8:
            print("  " + " ".join(line))
            line = []
    if line:
        print("  " + " ".join(line))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scene", nargs="?", help="e.g. scene-007")
    ap.add_argument("phrases", nargs="*", help="phrases to locate within the scene")
    ap.add_argument("--all", action="store_true", help="every scene, every word")
    args = ap.parse_args()

    words, segments = load()

    if args.all:
        for seg in segments.values():
            report(seg, scene_words(words, seg), [])
            print()
        return 0

    if not args.scene:
        ap.error("give a scene id, or --all")
    if args.scene not in segments:
        raise SystemExit(f"no such scene: {args.scene}")

    seg = segments[args.scene]
    report(seg, scene_words(words, seg), args.phrases)
    return 0


if __name__ == "__main__":
    sys.exit(main())
