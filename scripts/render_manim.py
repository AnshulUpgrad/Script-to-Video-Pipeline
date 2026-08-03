"""
Stage 6 - Manim asset rendering.

Renders each Manim / Mixed scene to a transparent WebM and copies it into
remotion/public/manim/ so Remotion Studio can play it as a video layer.

Two things this script exists to handle:

1. Build location. This project's own path contains a space and
   parentheses, and Windows temp paths contain a "~1" short name. LaTeX
   treats "~" as an active character and chokes on unbalanced parens in
   filenames, so Manim cannot build inside either. Everything is built
   under a clean path (BUILD_DIR) and only the finished .webm is copied
   back into the project, where spaces and parens are harmless.

2. Mixed-scene geometry. A full-frame scene renders 1920x1080. A mixed
   scene renders only its region of the frame, at that region's pixel
   size, so Manim's own frame_width matches what the viewer will see and
   nothing has to be letterboxed or cropped later.

3. Alpha. Manim's WebM writer sets config.transparent correctly but its
   PyAV encoder still emits yuv420p, silently dropping the alpha channel.
   Its QuickTime path does not have that problem (qtrle/argb keeps alpha
   losslessly), so scenes render to .mov and ffmpeg converts to VP9 WebM
   with alpha_mode set. That is the form Chromium -- and therefore
   Remotion -- can composite transparently.

Failures are per scene. One scene that will not render leaves its log
behind, is recorded as failed in status/pipeline_status.json, and does not
stop the others -- Remotion shows a placeholder in its place.

Usage:
    python scripts/render_manim.py --quality preview
    python scripts/render_manim.py --quality final
    python scripts/render_manim.py --quality preview --scene scene-007
    python scripts/render_manim.py --quality preview --force
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_MANIM = ROOT / "remotion" / "public" / "manim"

# Deliberately outside the project: no spaces, no parens, no "~".
# .resolve() matters here -- gettempdir() hands back the 8.3 short name
# ("ANSHUL~1"), and the "~" is exactly what LaTeX cannot parse.
BUILD_DIR = Path(tempfile.gettempdir()).resolve().parent / "explainer-manim"

PREVIEW_SCALE = 0.5


def even(n: float) -> int:
    """Video encoders need even pixel dimensions."""
    return int(round(n / 2.0)) * 2


def resolution_for(seg: dict[str, Any], manifest: dict[str, Any],
                   quality: str) -> tuple[int, int]:
    full_w = manifest["resolution"]["width"]
    full_h = manifest["resolution"]["height"]

    if seg["engine"] == "mixed":
        pct = seg["layout"]["right_width_percent"] / 100.0
        w, h = full_w * pct, full_h
    else:
        w, h = full_w, full_h

    if quality == "preview":
        w, h = w * PREVIEW_SCALE, h * PREVIEW_SCALE

    return even(w), even(h)


def find_output(class_name: str) -> Path | None:
    hits = sorted(
        (BUILD_DIR / "videos").rglob(f"{class_name}.mov"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return hits[0] if hits else None


def to_alpha_webm(src: Path, dest: Path, quality: str) -> subprocess.CompletedProcess:
    """
    qtrle/argb .mov -> VP9 WebM carrying alpha.

    -auto-alt-ref 0 is required: VP9's alternate reference frames are
    incompatible with the alpha layer and the alpha is dropped silently
    if it is left enabled.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    crf = "34" if quality == "preview" else "26"
    return subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src),
            "-c:v", "libvpx-vp9",
            "-pix_fmt", "yuva420p",
            "-auto-alt-ref", "0",
            "-b:v", "0", "-crf", crf,
            "-row-mt", "1",
            "-an",
            str(dest),
        ],
        capture_output=True, text=True,
    )


def render_scene(seg: dict[str, Any], manifest: dict[str, Any],
                 quality: str, force: bool) -> dict[str, Any]:
    scene_id = seg["id"]
    class_name = seg["manim"]["class_name"]
    scene_py = ROOT / "scenes" / scene_id / "manim" / "scene.py"
    renders = ROOT / "scenes" / scene_id / "renders"
    renders.mkdir(parents=True, exist_ok=True)

    dest_public = PUBLIC_MANIM / f"{scene_id}.webm"
    dest_local = renders / f"{scene_id}.{quality}.webm"

    result: dict[str, Any] = {"id": scene_id, "quality": quality}

    if not scene_py.exists():
        result["status"] = "missing-source"
        result["detail"] = str(scene_py.relative_to(ROOT))
        return result

    if dest_local.exists() and not force:
        if dest_local.stat().st_mtime > scene_py.stat().st_mtime:
            shutil.copy2(dest_local, dest_public)
            result["status"] = "cached"
            return result

    width, height = resolution_for(seg, manifest, quality)

    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")

    cmd = [
        sys.executable, "-m", "manim", "render",
        "--format", "mov",          # keeps alpha; see module docstring
        "--transparent",
        "--fps", str(manifest["fps"]),
        "-r", f"{width},{height}",
        "--media_dir", str(BUILD_DIR),
        "--verbosity", "WARNING",
        "--disable_caching",
        str(scene_py),
        class_name,
    ]

    started = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env,
                          capture_output=True, text=True)
    took = time.monotonic() - started

    log = renders / f"render.{quality}.log"
    log.write_text(
        f"$ {' '.join(cmd)}\n\nexit={proc.returncode}\n\n"
        f"--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}",
        encoding="utf-8",
    )

    if proc.returncode != 0:
        result["status"] = "failed"
        result["detail"] = f"see {log.relative_to(ROOT)}"
        result["seconds"] = round(took, 1)
        return result

    produced = find_output(class_name)
    if produced is None:
        result["status"] = "failed"
        result["detail"] = f"manim exited 0 but produced no {class_name}.mov"
        return result

    conv = to_alpha_webm(produced, dest_local, quality)
    if conv.returncode != 0:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(f"\n--- ffmpeg alpha conversion failed ---\n{conv.stderr}")
        result["status"] = "failed"
        result["detail"] = f"alpha conversion failed, see {log.relative_to(ROOT)}"
        return result

    PUBLIC_MANIM.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dest_local, dest_public)

    result["status"] = "rendered"
    result["resolution"] = f"{width}x{height}"
    result["seconds"] = round(took, 1)
    result["size_mb"] = round(dest_public.stat().st_size / 1_000_000, 2)

    # Surface the duration contract from manim_lib.base.
    if "overran its segment" in proc.stdout:
        line = next((l for l in proc.stdout.splitlines() if "overran" in l), "")
        result["warning"] = line.strip()

    return result


def update_status(results: list[dict[str, Any]], quality: str) -> None:
    path = ROOT / "status" / "pipeline_status.json"
    path.parent.mkdir(parents=True, exist_ok=True)

    status = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    status["current_stage"] = f"manim_render_{quality}"
    status["project_status"] = "in_progress"
    scenes = status.setdefault("scenes", {})

    for r in results:
        entry = scenes.setdefault(r["id"], {})
        entry["manim_render"] = r["status"]
        entry[f"manim_{quality}"] = r["status"]
        if r.get("warning"):
            entry["manim_warning"] = r["warning"]
        if r["status"] in ("rendered", "cached"):
            entry.setdefault("preview_render", "complete")

    path.write_text(json.dumps(status, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", choices=["preview", "final"], default="preview")
    ap.add_argument("--scene", default=None, help="render one scene, e.g. scene-007")
    ap.add_argument("--force", action="store_true", help="ignore cached renders")
    args = ap.parse_args()

    manifest = json.loads((ROOT / "planning" / "project_manifest.json").read_text(encoding="utf-8"))
    segments = json.loads((ROOT / "planning" / "segments.json").read_text(encoding="utf-8"))["segments"]

    targets = [s for s in segments if s["manim"]["enabled"]]
    if args.scene:
        targets = [s for s in targets if s["id"] == args.scene]
        if not targets:
            raise SystemExit(f"no manim scene named {args.scene}")

    print(f"manim {args.quality} render  |  {len(targets)} scene(s)  |  build dir {BUILD_DIR}")
    print()

    results = []
    for seg in targets:
        w, h = resolution_for(seg, manifest, args.quality)
        print(f"  {seg['id']}  {seg['engine']:<8} {w}x{h}  {seg['duration']:.2f}s ... ",
              end="", flush=True)
        r = render_scene(seg, manifest, args.quality, args.force)
        results.append(r)

        if r["status"] == "rendered":
            print(f"ok  {r['seconds']}s  {r['size_mb']}MB")
        elif r["status"] == "cached":
            print("cached")
        else:
            print(f"FAILED  ({r.get('detail', '')})")
        if r.get("warning"):
            print(f"      warning: {r['warning']}")

    update_status(results, args.quality)

    failed = [r for r in results if r["status"] not in ("rendered", "cached")]
    print()
    print(f"{len(results) - len(failed)}/{len(results)} rendered"
          + (f", {len(failed)} failed" if failed else ""))
    if failed:
        print("failed scenes keep their Python source and render log; "
              "Remotion shows a placeholder for them.")
    print()
    print("next: python scripts/build_timeline.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
