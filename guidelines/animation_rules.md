# Animation Rules

## Vocabulary

Permitted: fade, slide (short), scale-in, draw-on (`Create`, `Write`),
highlight, and value interpolation.

Not permitted: bounce, elastic or overshoot easing, spin, random motion,
decorative particles, parallax, anything that moves without explaining.

## Durations

At 30fps:

| Kind | Frames | Seconds |
|------|--------|---------|
| Fast (labels, small reveals) | 8 | 0.27 |
| Normal (most entrances) | 14 | 0.47 |
| Slow (hero elements, curve draws) | 22 | 0.73 |
| Minimum hold on a final state | 12 | 0.40 |

## Easing

- Remotion: ease-out cubic for entrances. Springs only for numeric counters,
  and configured so they settle rather than overshoot.
- Manim: `ease_in_out_sine` for motion along a path, defaults elsewhere.
- The same easing is used for the same kind of move in every scene. A fade
  in scene 3 and a fade in scene 9 take the same time.

## Rules

- Every animation explains something or directs attention. If it does
  neither, delete it.
- Never animate every element at once. Stagger by 10-12 frames so the eye
  is led rather than flooded.
- Important final states hold for at least 12 frames before the scene cuts.
- Nothing reflows once the viewer might be reading it. Lay out the final
  arrangement first and reveal parts of it, rather than adding elements that
  push existing ones around.
- Motion is timed to the word that names it. The animation and the narration
  land together, using the word timestamps -- not at a scene-relative time
  that happens to look right.

## Duration contract

A Manim asset's length must match its segment. `ExplainerScene.hold()` pads
the tail to the planned duration and overshoots by two frames, because
Remotion has already reserved an exact frame range: a slightly long asset is
clipped invisibly, a slightly short one leaves a visible hole.

Every `self.play()` in a scene draws its `run_time` from a single
`self.budget(...)` call. Mixing budgeted run_times with hardcoded ones is
what makes a scene overrun.
