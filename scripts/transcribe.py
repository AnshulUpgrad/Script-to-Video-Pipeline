"""
Stage 0b - Word timestamp acquisition.

Reads input/audio.wav and writes input/word_timestamps.json in the shape
defined by transcription/schema.py. Every downstream stage reads only
that file, so switching providers changes nothing else.

Providers:
    service   the external transcription service (details pending)
    local     Windows SAPI engine marks calibrated against real audio

Usage:
    python scripts/transcribe.py
    python scripts/transcribe.py --provider service
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from transcription import local_provider, schema, service_provider  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", default=str(ROOT / "input" / "audio.wav"))
    ap.add_argument("--script", default=str(ROOT / "input" / "script.txt"))
    ap.add_argument("--marks", default=str(ROOT / "input" / "sapi_marks.json"))
    ap.add_argument("--out", default=str(ROOT / "input" / "word_timestamps.json"))
    ap.add_argument("--provider", choices=["service", "local"], default=None)
    args = ap.parse_args()

    cfg = json.loads((ROOT / "transcription" / "config.json").read_text(encoding="utf-8"))
    provider = args.provider or cfg.get("provider", "local")

    audio = Path(args.audio)
    if not audio.exists():
        raise SystemExit(f"missing audio: {audio}\nrun: python scripts/generate_audio.py")

    print(f"transcribing {audio.name} via provider {provider!r}")

    if provider == "service":
        try:
            payload = service_provider.transcribe(audio, cfg["service"])
        except service_provider.NotConfigured as exc:
            raise SystemExit(f"\nservice provider not configured:\n{exc}")
    else:
        payload = local_provider.transcribe(audio, Path(args.script), Path(args.marks))

    schema.write(payload, args.out)

    words = payload["words"]
    print(f"  source   : {payload['source']}")
    print(f"  duration : {payload['audio_duration']:.2f}s")
    print(f"  words    : {payload['word_count']}")
    print(f"  first    : {words[0]['word']!r} @ {words[0]['start']:.2f}s")
    print(f"  last     : {words[-1]['word']!r} @ {words[-1]['start']:.2f}s")
    print(f"  -> {Path(args.out).relative_to(ROOT)}")
    print()
    print("next: python scripts/segment.py")


if __name__ == "__main__":
    main()
