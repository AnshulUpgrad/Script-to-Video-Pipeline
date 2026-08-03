"""
Local word-timestamp provider (prototype fallback).

Used until the external transcription service is wired up. It does not
guess at timings: it reads the Windows SAPI engine's own SpeakProgress
marks, which already say which word was spoken at which engine position.

The catch is that SAPI reports AudioPosition on a timebase that does not
match the written WAV, and the drift is not a constant factor (measured
0.717 - 0.755 over one 68s narration). A single scale factor would put
words more than a second out of place.

So we calibrate. A handful of prefixes of the script are re-synthesized,
their trailing silence trimmed, and their real durations measured. Those
give true (engine_position -> real_time) anchor pairs, and everything
between anchors is interpolated linearly. Drift inside one ~4s anchor
span is negligible.

Calibration is cached against a hash of the script + voice + rate, so it
runs once per script rather than once per invocation.
"""

from __future__ import annotations

import array
import hashlib
import json
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

from . import schema

ROOT = Path(__file__).resolve().parent.parent
PS1 = ROOT / "tts" / "synthesize.ps1"
CACHE = ROOT / "input" / ".calibration.json"

TARGET_ANCHORS = 16
SILENCE_THRESHOLD = 0.012  # fraction of full scale counted as speech


def _speech_end(path: Path) -> float:
    """Duration up to the last non-silent sample, in seconds."""
    with wave.open(str(path), "rb") as w:
        rate = w.getframerate()
        width = w.getsampwidth()
        channels = w.getnchannels()
        frames = w.readframes(w.getnframes())

    if width != 2:
        return len(frames) / float(rate * width * channels)

    samples = array.array("h")
    samples.frombytes(frames)
    cutoff = int(32768 * SILENCE_THRESHOLD)

    i = len(samples) - 1
    while i >= 0 and abs(samples[i]) < cutoff:
        i -= 1
    if i < 0:
        return 0.0

    return (i // channels + 1) / float(rate)


def _synth_prefix(text: str, voice: str, rate: int, workdir: Path, tag: str) -> float:
    """Synthesize a prefix of the script and return its trimmed duration."""
    src = workdir / f"prefix_{tag}.txt"
    wav = workdir / f"prefix_{tag}.wav"
    marks = workdir / f"prefix_{tag}.json"
    src.write_text(text, encoding="utf-8")

    subprocess.run(
        [
            "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
            "-File", str(PS1),
            "-ScriptPath", str(src),
            "-OutWav", str(wav),
            "-OutMarks", str(marks),
            "-VoiceName", voice,
            "-Rate", str(rate),
        ],
        capture_output=True,
        check=True,
    )
    return _speech_end(wav)


def _cache_key(script: str, voice: str, rate: int, marks_count: int) -> str:
    h = hashlib.sha256()
    h.update(script.encode("utf-8"))
    h.update(f"|{voice}|{rate}|{marks_count}".encode("utf-8"))
    return h.hexdigest()


def _anchors(
    marks: list[dict[str, Any]],
    script: str,
    voice: str,
    rate: int,
    audio_duration: float,
    verbose: bool,
) -> list[tuple[float, float]]:
    """Build (sapi_position, real_time) pairs, cached per script."""
    key = _cache_key(script, voice, rate, len(marks))
    if CACHE.exists():
        cached = json.loads(CACHE.read_text(encoding="utf-8"))
        if cached.get("key") == key:
            if verbose:
                print(f"  calibration: cached ({len(cached['anchors'])} anchors)")
            return [(a[0], a[1]) for a in cached["anchors"]]

    stride = max(1, len(marks) // TARGET_ANCHORS)
    indices = list(range(stride, len(marks), stride))

    if verbose:
        print(f"  calibration: synthesizing {len(indices)} prefixes "
              f"(one-time, cached afterwards)")

    pairs: list[tuple[float, float]] = [(0.0, 0.0)]
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        for n, i in enumerate(indices, 1):
            mark = marks[i]
            prefix = script[: mark["char_position"]]
            if not prefix.strip():
                continue
            real = _synth_prefix(prefix, voice, rate, workdir, str(i))
            pairs.append((float(mark["audio_position"]), real))
            if verbose:
                print(f"    anchor {n}/{len(indices)}  "
                      f"{mark['word']!r:>14} sapi={mark['audio_position']:6.2f}s "
                      f"-> real={real:6.2f}s")

    # Close the far end so the tail of the narration cannot drift.
    last_sapi = float(marks[-1]["audio_position"])
    pairs.append((last_sapi + 1.0, audio_duration))
    pairs.sort(key=lambda p: p[0])

    CACHE.write_text(
        json.dumps({"key": key, "anchors": [list(p) for p in pairs]}, indent=2),
        encoding="utf-8",
    )
    return pairs


def _interpolate(pos: float, anchors: list[tuple[float, float]]) -> float:
    if pos <= anchors[0][0]:
        return anchors[0][1]
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        if pos <= x1:
            if x1 == x0:
                return y1
            t = (pos - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return anchors[-1][1]


def transcribe(
    audio_path: Path,
    script_path: Path,
    marks_path: Path,
    verbose: bool = True,
) -> dict[str, Any]:
    script = script_path.read_text(encoding="utf-8")
    raw = json.loads(marks_path.read_text(encoding="utf-8"))
    marks = raw["marks"]
    audio_duration = schema.wav_duration(audio_path)

    anchors = _anchors(
        marks, script, raw.get("voice_used", ""), int(raw.get("rate", 0)),
        audio_duration, verbose,
    )

    words: list[dict[str, Any]] = []
    for i, m in enumerate(marks):
        start = _interpolate(float(m["audio_position"]), anchors)
        if i + 1 < len(marks):
            end = _interpolate(float(marks[i + 1]["audio_position"]), anchors)
        else:
            end = audio_duration
        words.append({
            "word": m["word"],
            "start": start,
            "end": end,
            "char_position": m["char_position"],
            "char_count": m["char_count"],
        })

    return schema.build(words, "local-sapi", audio_duration)
