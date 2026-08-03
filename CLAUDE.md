# Script-to-Explainer Video Pipeline

A narration script becomes a scene-based explainer video. Claude plans and
generates; Remotion composes and renders; Manim supplies procedural
technical animation as transparent assets.

Everything is local and file-based. Read the files rather than assuming
state.

## The one rule

**The narration script is immutable.**

`input/script.txt` is never rewritten, paraphrased, shortened, expanded,
grammar-corrected, de-duplicated, or reordered. No narration is ever
invented. Words are never moved between segments.

Segment transcripts are *sliced* out of the script by character offset in
`scripts/segment.py` -- never retyped, never rebuilt by joining word
tokens. That is deliberate: it makes "the script was not modified" a
property of how the file is produced rather than something to be checked
afterwards.

If a scene would be better with different narration, say so. Do not change
the script.

## Pipeline

```
input/script.txt
  -> scripts/generate_audio.py     Windows SAPI narration -> input/audio.wav
  -> scripts/transcribe.py         word timestamps -> input/word_timestamps.json
  -> planning/segment_spec.json    Claude's semantic decisions (hand-authored)
  -> scripts/segment.py            -> segments.json, scene folders, visual plans
  -> scripts/review_plan.py        detailed browser cards -> planning approval
  -> scene code                    scenes/scene-XXX/{manim,remotion}/
  -> scripts/render_manim.py       transparent WebM assets
  -> scripts/build_timeline.py     -> remotion/src/generated/*
  -> cd remotion && npm run studio  preview
  -> cd remotion && npm run render  final video
```

Run everything through the venv: `./.venv/Scripts/python.exe scripts/...`

## Where timing comes from

Word timestamps are the only source of scene timing. Nothing is eyeballed.

The authoritative source is the external transcription service. It is not
wired up yet -- `transcription/config.json` has `provider: "local"` and slots
waiting for its connection details. The local provider reads the Windows
SAPI engine's own word marks and calibrates them against the real audio,
because SAPI reports positions on a timebase that drifts against the written
WAV (measured 0.717-0.755 over one 68s narration; a single scale factor puts
words more than a second out of place).

When the service details arrive: fill in `transcription/config.json`, set
`provider: "service"`, and change nothing else. Everything downstream reads
`input/word_timestamps.json`, which has one shape regardless of provider.

Animation beats are timed to the word that names them. Each scene's
`visual_plan.md` lists its synchronisation moments, and scene code carries
the frame numbers those words fall on.

## Segmentation

`planning/segment_spec.json` is the only hand-authored planning file. It
holds judgement: where an idea ends, which engine serves it, what the viewer
should see. It contains no transcripts, times or durations -- those are
derived.

Each entry names only its **first** word index. A segment runs until the next
segment's first word, so coverage is gapless and non-overlapping by
construction rather than by validation.

Guidance, not hard limits: about 3s minimum, 5-15s target, 25s maximum. One
core idea per segment. Prefer semantic completeness over sentence
boundaries; a long idea may stay long if splitting it would damage clarity.

## Engine choice

See `guidelines/engine_selection.md`. Short version: Remotion for layout and
text, Manim for mathematics and procedural animation, Mixed only when both
must be on screen simultaneously. **When uncertain, choose Remotion.**

Every Mixed scene needs a written justification in its `engine_reason`
saying what breaks if the two halves are shown in sequence instead of
together.

## Before planning any scene

Read the guidelines. They are short and they are binding:

- `guidelines/color_palette.md`
- `guidelines/typography.md`
- `guidelines/layout_rules.md`
- `guidelines/animation_rules.md`
- `guidelines/engine_selection.md`

`manim_lib/theme.py` and `remotion/src/styles/theme.ts` hold the same values
for the two engines. Change one and you must change the other, or a mixed
scene will show a Manim graph on one palette beside a Remotion panel on
another.

## Scene isolation

Scene code lives in `scenes/scene-XXX/`. A scene is regenerated on its own:

```bash
./.venv/Scripts/python.exe scripts/render_manim.py --quality preview --scene scene-007
./.venv/Scripts/python.exe scripts/build_timeline.py
```

Do not edit a scene that is already approved unless asked. Do not touch
unrelated scenes while fixing one.

`remotion/src/generated/` is generated. Never hand-edit it.
`MainComposition.tsx` is not regenerated and does not need editing when
scenes are added -- the registry handles that.

## Failure handling

One broken scene never stops the project.

- Manim render fails -> Python source and `renders/render.*.log` are kept,
  Remotion shows a labelled placeholder, the rest of the timeline still
  previews.
- Remotion scene throws -> `SceneErrorBoundary` replaces it with a card
  naming the scene id.
- Missing asset -> `assetPresent: false` in the generated timeline, and the
  placeholder appears instead.

Attempt one straightforward correction. Report the exact failing command and
file. Do not rewrite unrelated scenes to work around a failure.

## Duration contract

A Manim asset must match its segment's duration, because Remotion has
already reserved that frame range. `ExplainerScene.hold()` pads the tail and
overshoots by two frames. Every `self.play()` draws its `run_time` from one
`self.budget(...)` call -- mixing budgeted and hardcoded run_times is what
makes scenes overrun. Overruns are reported by the renderer, not silently
clipped.

## Environment notes

These are real constraints on this machine, not preferences:

- Manim builds under `%LOCALAPPDATA%\explainer-manim`, never inside the
  project. LaTeX treats `~` as an active character and chokes on unbalanced
  parentheses in paths -- this project's own path has a space and
  parentheses, and Windows temp paths contain `ANSHUL~1`. Only the finished
  `.webm` is copied back.
- Manim renders to `.mov` (qtrle/argb) and ffmpeg converts to VP9 WebM.
  Manim's own WebM writer sets `config.transparent` correctly but its PyAV
  encoder still emits `yuv420p`, silently dropping alpha.
- VP9 alpha requires `-auto-alt-ref 0`. With alt-ref frames on, the alpha
  layer is dropped without an error.
- Python is `py -3.11` / the project venv. `python` on PATH is the Windows
  Store alias and will not work.

## After making changes

1. Re-run the affected stage.
2. `./.venv/Scripts/python.exe scripts/build_timeline.py` -- it reports
   whether the timeline is still contiguous and which assets are missing.
3. `cd remotion && npx tsc --noEmit`.
4. Update `status/pipeline_status.json` (the scripts do this for their own
   stages).

Keep V1 simple. Avoid adding dependencies.
