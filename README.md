# Script to Explainer Video

Turns a written narration script into a scene-based explainer video.
Remotion composes and renders; Manim supplies transparent technical
animations; the narration is synthesised locally and timed word by word.

The script is never modified. Scene transcripts are sliced out of it by
character offset, so "unchanged" is a property of the build rather than
something to be checked afterwards.

## Prototype status

Working end to end on the sample script (`input/script.txt`, 68.3s,
9 scenes, 3 Remotion / 4 Manim / 2 Mixed).

**Narration** is generated with the built-in Microsoft SAPI voice.

**Word timestamps** are meant to come from the external transcription
service. Its connection details have not been supplied yet, so
`transcription/config.json` is set to `provider: "local"`, which reads the
SAPI engine's own word marks and calibrates them against the real audio.
Wiring the service up means filling in that config file and flipping the
provider -- nothing downstream changes, because everything reads
`input/word_timestamps.json` and that file has one shape either way.

## Requirements

Required on Windows:

- Python 3.11
- Node.js LTS
- MiKTeX (`latex` and `dvisvgm` on PATH)
- FFmpeg on PATH

For a fresh clone, create the ignored virtual environment and install both
Python and Remotion dependencies with:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
```

Python packages are declared in `requirements.txt`; Node packages remain
locked by `remotion/package-lock.json`.

## Run it

```bash
./.venv/Scripts/python.exe scripts/generate_audio.py
```

```bash
./.venv/Scripts/python.exe scripts/transcribe.py
```

```bash
./.venv/Scripts/python.exe scripts/segment.py
```

```bash
./.venv/Scripts/python.exe scripts/review_plan.py
```

Approve every detailed scene card in the browser. Approvals and comments are
saved to `planning/plan_review.json`; changing the plan invalidates them.

```bash
./.venv/Scripts/python.exe scripts/render_manim.py --quality preview
```

```bash
./.venv/Scripts/python.exe scripts/build_timeline.py
```

```bash
cd remotion && npm run studio
```

Final output:

```bash
./.venv/Scripts/python.exe scripts/render_manim.py --quality final
```

```bash
cd remotion && npm run render
```

## Iterating on one scene

```bash
./.venv/Scripts/python.exe scripts/render_manim.py --quality preview --scene scene-007 --force
```

```bash
./.venv/Scripts/python.exe scripts/build_timeline.py
```

Every scene is also registered as its own composition in Remotion Studio,
with the narration offset to that scene's start, so a single scene can be
scrubbed without playing the whole timeline.

The convenience runner exposes the same review gate:

```bash
./.venv/Scripts/python.exe scripts/run_pipeline.py --to segment
./.venv/Scripts/python.exe scripts/review_plan.py
./.venv/Scripts/python.exe scripts/run_pipeline.py --from manim
```

## Layout

```
input/          script, generated audio, word timestamps
guidelines/     palette, typography, layout, animation, engine selection
planning/       segment_spec.json (hand-authored) + generated manifest,
                segments.json and visual plans
scenes/         one folder per scene: scene.json, visual_plan.md,
                manim/scene.py, remotion/SceneXXX.tsx, renders/
manim_lib/      shared Manim theme and duration-aware base scene
remotion/       the Remotion project (src/generated/ is generated)
transcription/  provider layer: local SAPI calibration + service client
scripts/        the pipeline stages
output/         previews, scene renders, final video
status/         pipeline status
```

## Notes worth knowing

- Manim builds under `%LOCALAPPDATA%\explainer-manim`, not in the project.
  LaTeX cannot handle the `~` in Windows short paths or the parentheses in
  this project's own folder name.
- Manim renders `.mov` and ffmpeg converts to VP9 WebM with alpha. Manim's
  WebM writer drops the alpha channel silently.
- Scene assets are rendered one to two frames longer than their segment on
  purpose: Remotion clips a long asset invisibly, but a short one leaves a
  visible hole.

See `CLAUDE.md` for the rules the generation stages follow.
