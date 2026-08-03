# Engine Selection

Every scene gets exactly one of: `remotion`, `manim`, `mixed`.

## Remotion

Layouts, text, bullet points, icons, photos, screenshots, UI mockups,
timelines, comparison layouts, lists, tables, simple charts, counters,
backgrounds, transitions, and general motion graphics.

Remotion also owns the composition itself: scene ordering, audio, and the
final render. Manim output is only ever an asset placed inside it.

## Manim

Mathematical notation, equation transformations, geometry, vectors, graphs
with moving values, coordinate systems, algorithms, data structures,
step-by-step technical diagrams, and animated relationships between abstract
objects.

Equations are always Manim, never Remotion text. LaTeX is the reason.

Manim is not for ordinary text animation, simple layouts, screenshots or
standard motion graphics, even though it can technically do them.

## Mixed

Only when a Manim animation and supporting Remotion information must be
visible **at the same time**, and both are independently meaningful.

A scene containing both text and animation is not automatically mixed. Ask:
if the text appeared before the animation instead of beside it, would the
scene still work? If yes, it is not mixed.

Every mixed scene records a written justification in its `scene.json`
(`engine_reason`) explaining what breaks if the two elements are shown in
sequence rather than together. A mixed scene without that justification is
a segmentation bug.

Typical mixed layout:

```
Left  (40%): heading, comparison table, bullets, labels
Right (60%): the Manim technical animation
```

## When uncertain

Choose Remotion.
