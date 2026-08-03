# Typography

Sizes assume a 1920x1080 frame. Scale proportionally if the project
resolution changes.

## Families

- Headings and body: `Inter`, falling back to
  `-apple-system, "Segoe UI", system-ui, sans-serif`
- Mathematical notation: rendered by Manim with LaTeX (Computer Modern).
  Never set equations as Remotion text.
- Code and identifiers: `"JetBrains Mono", "Cascadia Code", monospace`

One family for all Remotion text. Do not introduce a second display face
for a single scene.

## Scale

| Role | Size | Weight | Line height |
|------|------|--------|-------------|
| Scene title | 64px | 700 | 1.1 |
| Section heading | 44px | 600 | 1.2 |
| Body / bullet | 34px | 400 | 1.45 |
| Table cell | 30px | 400 | 1.3 |
| Label / caption | 24px | 500 | 1.3 |
| Kicker / eyebrow | 22px | 600, tracked +0.08em, uppercase | 1.2 |

## Rules

- Minimum on-screen size is 24px. Nothing smaller, ever.
- Headings stay visually consistent across scenes: same size, same
  weight, same position, so cuts between scenes do not jump.
- No paragraph longer than three lines on screen.
- Line length caps at roughly 46 characters for body text.
- Never put the whole narration on screen. On-screen text names the idea;
  the audio carries the sentence.
- Numerals in tables and charts use tabular figures
  (`font-variant-numeric: tabular-nums`) so columns do not shift as
  values animate.
- Sentence case for headings and bullets. No title case, no trailing
  periods on bullets.
