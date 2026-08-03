/**
 * Remotion side of guidelines/color_palette.md, typography.md and
 * layout_rules.md.
 *
 * manim_lib/theme.py holds the same values for the Manim side. If a colour
 * changes it must change in both, or a mixed scene will show a Manim graph
 * on one palette next to a Remotion panel on another.
 */

export const color = {
  bg: '#0B0D12',
  panel: '#151923',
  border: '#232A38',

  text: '#F5F7FA',
  textDim: '#AAB2C0',
  textMuted: '#6B7484',

  accent: '#6C8CFF',
  accent2: '#52D3A5',

  success: '#52D3A5',
  warning: '#F5B851',
  danger: '#F26B6B',
} as const;

export const series = [
  '#6C8CFF',
  '#52D3A5',
  '#F5B851',
  '#F26B6B',
  '#B98CFF',
] as const;

export const font = {
  sans: 'Inter, -apple-system, "Segoe UI", system-ui, sans-serif',
  mono: '"JetBrains Mono", "Cascadia Code", monospace',
} as const;

/** guidelines/typography.md scale, in px against a 1080-tall frame. */
export const type = {
  title: { fontSize: 64, fontWeight: 700, lineHeight: 1.1 },
  heading: { fontSize: 44, fontWeight: 600, lineHeight: 1.2 },
  body: { fontSize: 34, fontWeight: 400, lineHeight: 1.45 },
  cell: { fontSize: 30, fontWeight: 400, lineHeight: 1.3 },
  label: { fontSize: 24, fontWeight: 500, lineHeight: 1.3 },
  kicker: {
    fontSize: 22,
    fontWeight: 600,
    lineHeight: 1.2,
    letterSpacing: '0.08em',
    textTransform: 'uppercase' as const,
  },
} as const;

/** guidelines/layout_rules.md */
export const layout = {
  margin: 80,
  gap: 32,
  panelRadius: 18,
  maxBullets: 5,
} as const;

/** guidelines/animation_rules.md -- durations in frames at 30fps. */
export const timing = {
  fast: 8,
  normal: 14,
  slow: 22,
  hold: 12,
} as const;
