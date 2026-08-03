"""
The one word-timestamp shape the rest of the pipeline understands.

Every provider (local SAPI fallback, external transcription service) must
emit this shape. Nothing downstream of here knows or cares where the
timings came from.

    {
      "source": "local-sapi" | "service:<name>",
      "audio_duration": 68.32,
      "words": [
        {"index": 0, "word": "A", "start": 0.0, "end": 0.12,
         "char_position": 0, "char_count": 1}
      ]
    }

char_position / char_count are offsets into the immutable script.txt.
They are what lets a segment prove its transcript is an exact substring
of the original script rather than a re-typed approximation. Providers
that cannot supply them (most external services) leave them null, and
scripts/align_words.py fills them in by matching against script.txt.
"""

from __future__ import annotations

import json
import wave
from pathlib import Path
from typing import Any


def wav_duration(path: str | Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def build(
    words: list[dict[str, Any]],
    source: str,
    audio_duration: float,
) -> dict[str, Any]:
    """Normalize a provider's word list, forcing monotonic non-overlapping times."""
    out: list[dict[str, Any]] = []
    prev_end = 0.0

    for i, w in enumerate(words):
        start = max(float(w["start"]), prev_end)
        end = float(w["end"]) if w.get("end") is not None else start
        if end <= start:
            end = start + 0.04
        end = min(end, audio_duration)
        start = min(start, end)

        out.append({
            "index": i,
            "word": w["word"],
            "start": round(start, 3),
            "end": round(end, 3),
            "char_position": w.get("char_position"),
            "char_count": w.get("char_count"),
        })
        prev_end = end

    return {
        "source": source,
        "audio_duration": round(audio_duration, 3),
        "word_count": len(out),
        "words": out,
    }


def write(payload: dict[str, Any], path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
