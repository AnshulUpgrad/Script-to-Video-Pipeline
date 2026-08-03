"""
Runs the whole pipeline in order.

Convenience only -- every stage is runnable on its own, and during
iteration you normally want a single stage rather than this.

Usage:
    python scripts/run_pipeline.py
    python scripts/run_pipeline.py --to segment
    python scripts/run_pipeline.py --from segment
    python scripts/run_pipeline.py --quality final
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

from review_plan import approval_error

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable

STAGES = ["audio", "transcribe", "segment", "manim", "timeline"]


def run(label: str, args: list[str]) -> bool:
    print(f"\n{'=' * 70}\n{label}\n{'=' * 70}")
    started = time.monotonic()
    proc = subprocess.run([PY, *args], cwd=str(ROOT))
    took = time.monotonic() - started

    if proc.returncode != 0:
        print(f"\n{label} FAILED after {took:.1f}s (exit {proc.returncode})")
        return False

    print(f"\n{label} ok ({took:.1f}s)")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", choices=STAGES, default="audio")
    ap.add_argument("--to", dest="end", choices=STAGES, default="timeline")
    ap.add_argument("--quality", choices=["preview", "final"], default="preview")
    args = ap.parse_args()

    start = STAGES.index(args.start)
    end = STAGES.index(args.end)
    if start > end:
        ap.error("--from must come before --to")
    todo = STAGES[start:end + 1]

    plan = {
        "audio": ("narration synthesis", ["scripts/generate_audio.py"]),
        "transcribe": ("word timestamps", ["scripts/transcribe.py"]),
        "segment": ("segmentation", ["scripts/segment.py"]),
        "manim": (f"manim assets ({args.quality})",
                  ["scripts/render_manim.py", "--quality", args.quality]),
        "timeline": ("remotion timeline", ["scripts/build_timeline.py"]),
    }

    for stage in todo:
        if stage in ("manim", "timeline"):
            reason = approval_error()
            if reason:
                print(f"\nplanning approval required: {reason}")
                print(f"  review: {PY} scripts/review_plan.py")
                print(f"  resume: {PY} scripts/run_pipeline.py --from {stage}")
                return 2
        label, cmd = plan[stage]
        if not run(label, cmd):
            return 1

    print(f"\n{'=' * 70}")
    print("pipeline complete")
    if args.end == "segment":
        print(f"  review:   {PY} scripts/review_plan.py")
    else:
        print("  preview:  cd remotion && npm run studio")
        print("  render:   cd remotion && npm run render")
    return 0


if __name__ == "__main__":
    sys.exit(main())
