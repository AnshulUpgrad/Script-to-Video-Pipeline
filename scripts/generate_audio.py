"""
Stage 0 - Narration synthesis.

Speaks the immutable input/script.txt with the default built-in Microsoft
voice and writes:

    input/audio.wav                 narration audio
    input/sapi_marks.json           raw SAPI SpeakProgress marks (fallback timing)

The script text is never modified. It is passed to the engine verbatim.

Usage:
    python scripts/generate_audio.py
    python scripts/generate_audio.py --rate 0 --voice "Microsoft David Desktop"
    python scripts/generate_audio.py --list-voices
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PS1 = ROOT / "tts" / "synthesize.ps1"


def powershell(args: list[str]) -> str:
    cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass"] + args
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout + "\n" + proc.stderr + "\n")
        raise SystemExit(f"powershell failed (exit {proc.returncode})")
    return proc.stdout


def list_voices() -> None:
    out = powershell([
        "-Command",
        "Add-Type -AssemblyName System.Speech;"
        "(New-Object System.Speech.Synthesis.SpeechSynthesizer)"
        ".GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name }",
    ])
    print(out.strip())


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", default=str(ROOT / "input" / "script.txt"))
    ap.add_argument("--out", default=str(ROOT / "input" / "audio.wav"))
    ap.add_argument("--marks", default=str(ROOT / "input" / "sapi_marks.json"))
    ap.add_argument("--voice", default="", help="SAPI voice name; empty = engine default")
    ap.add_argument("--rate", type=int, default=0, help="-10 (slow) .. 10 (fast)")
    ap.add_argument("--list-voices", action="store_true")
    args = ap.parse_args()

    if args.list_voices:
        list_voices()
        return

    script_path = Path(args.script)
    if not script_path.exists():
        raise SystemExit(f"missing script: {script_path}")

    out_wav = Path(args.out)
    out_marks = Path(args.marks)

    print(f"synthesizing {script_path.name} -> {out_wav.name}")
    powershell([
        "-File", str(PS1),
        "-ScriptPath", str(script_path),
        "-OutWav", str(out_wav),
        "-OutMarks", str(out_marks),
        "-VoiceName", args.voice,
        "-Rate", str(args.rate),
    ])

    marks = json.loads(out_marks.read_text(encoding="utf-8"))
    duration = wav_duration(out_wav)

    print(f"  voice     : {marks['voice_used']}")
    print(f"  rate      : {marks['rate']}")
    print(f"  duration  : {duration:.2f}s")
    print(f"  word marks: {len(marks['marks'])}")
    print(f"  available : {', '.join(marks['installed_voices'])}")
    print()
    print("next: python scripts/transcribe.py")


if __name__ == "__main__":
    main()
