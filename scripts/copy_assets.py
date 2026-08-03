"""
Moves per-scene sources and inputs into the Remotion project.

Scene code lives in scenes/scene-XXX/remotion/ so that a scene can be
regenerated on its own without touching anything else. Remotion bundles
from remotion/src/, so authored components are copied in rather than
imported across the tree.

Copies:
    scenes/scene-XXX/remotion/*.tsx  ->  remotion/src/scenes/
    input/audio.wav                  ->  remotion/public/audio/narration.wav

Manim assets are placed directly by scripts/render_manim.py.

Usage:
    python scripts/copy_assets.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SRC_SCENES = ROOT / "remotion" / "src" / "scenes"
PUBLIC_AUDIO = ROOT / "remotion" / "public" / "audio"


def copy_scene_components(verbose: bool = True) -> list[str]:
    SRC_SCENES.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []

    for scene_dir in sorted((ROOT / "scenes").glob("scene-*")):
        for tsx in sorted((scene_dir / "remotion").glob("*.tsx")):
            dest = SRC_SCENES / tsx.name
            if dest.exists() and dest.stat().st_mtime >= tsx.stat().st_mtime:
                continue
            shutil.copy2(tsx, dest)
            copied.append(tsx.name)
            if verbose:
                print(f"  scene component  {tsx.name}")

    return copied


def copy_audio(verbose: bool = True) -> bool:
    src = ROOT / "input" / "audio.wav"
    if not src.exists():
        return False

    PUBLIC_AUDIO.mkdir(parents=True, exist_ok=True)
    dest = PUBLIC_AUDIO / "narration.wav"
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        return True

    shutil.copy2(src, dest)
    if verbose:
        print(f"  narration audio  {src.stat().st_size / 1_000_000:.1f} MB")
    return True


def main() -> None:
    print("copying assets into the remotion project")
    components = copy_scene_components()
    audio_ok = copy_audio()

    if not components:
        print("  scene components up to date")
    if not audio_ok:
        print("  WARNING: input/audio.wav missing -- run scripts/generate_audio.py")

    print()
    print("next: python scripts/build_timeline.py")


if __name__ == "__main__":
    main()
