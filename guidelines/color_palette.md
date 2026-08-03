# Color Palette

Every Remotion scene and every Manim scene draws from this list only.
Manim scenes import the same values from `manim_lib/theme.py`, so a graph
rendered by Manim sits on the same palette as the Remotion panel beside it.

## Background

- Main: `#0B0D12`
- Secondary panel: `#151923`
- Panel border: `#232A38`

## Text

- Primary: `#F5F7FA`
- Secondary: `#AAB2C0`
- Muted / captions: `#6B7484`

## Accent

- Primary accent: `#6C8CFF`
- Secondary accent: `#52D3A5`

## Semantic

- Success: `#52D3A5`
- Warning: `#F5B851`
- Danger: `#F26B6B`

## Chart series

In order. Never reorder them between scenes; series 1 always means the
same thing visually.

1. `#6C8CFF`
2. `#52D3A5`
3. `#F5B851`
4. `#F26B6B`
5. `#B98CFF`

## Rules

- Use the primary accent for the scene's main idea. One thing per scene
  gets it.
- No more than two accent colors in one scene.
- Maintain strong text contrast: body text is never dimmer than
  `#AAB2C0` on the main background.
- No decorative gradients in V1. Flat fills only.
- Grid lines, axes and rules use `#232A38`, never a text color.
- Manim strokes use the palette, never Manim's defaults (`WHITE`,
  `BLUE`, `YELLOW` etc. are not in this palette).

## Restricted

- Pure white `#FFFFFF` and pure black `#000000` are not used anywhere.
- No saturated red except `#F26B6B`, and only to mark failure or
  divergence.
