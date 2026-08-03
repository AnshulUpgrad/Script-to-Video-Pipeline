# Layout Rules

Written against a 1920x1080 frame.

## Safe area

- Minimum outer margin: 80px on every edge.
- Nothing that carries meaning sits within 40px of an edge.
- One dominant visual focus per scene. If two things compete, the scene is
  doing two jobs and should probably be two scenes.

## Spacing

- Base spacing unit: 8px. Gaps are multiples of it.
- Default gap between stacked blocks: 32px.
- Gap between a heading and the content it introduces: 28px.
- Panel padding: 32px. Panel corner radius: 18px.

## Split screens (mixed scenes)

- Allowed splits: 40/60 or 45/55. Nothing else in V1.
- The Manim side is the primary side and takes the larger share.
- The Manim region is rendered at its own pixel width -- a 60% region on a
  1920 frame is rendered by Manim at 1152x1080, not rendered at 1920 and
  cropped. That keeps text in the Manim half at the same optical size as
  text in the Remotion half.
- Keep both split percentages even in pixels. Video encoders reject odd
  dimensions, and 40/60 and 45/55 are chosen partly because they land on
  even numbers at 1920.
- A mixed scene must name its primary side in `scene.json`.
- The two halves must not repeat each other. If the Remotion column has the
  heading, the Manim region does not also draw it.

## Content density

- Maximum 5 bullets on screen at once, 3 preferred.
- Maximum 3 rows plus a header in a comparison table.
- Maximum 3 lines per paragraph.
- A table column label and its content are never split across a scene cut.

## Positioning

- Titles: centred for full-frame scenes, top-left of the column for split
  scenes.
- Kicker sits directly above the title, 22px gap.
- Counters and other hero numerals are centred and are the only element at
  that size in the scene.
- Axis labels are always smaller than plot content. They orient the viewer;
  they are not the point.
