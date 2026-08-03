/**
 * Reusable scene furniture.
 *
 * Generated scenes are expected to compose these rather than hand-roll
 * animation, so that entrances share easing and every scene obeys
 * guidelines/animation_rules.md ("use consistent easing across scenes").
 */

import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

import {color, font, layout, timing, type} from '../styles/theme';

/** Frame-local fade + slide. Every entrance in the project goes through this. */
export const Reveal: React.FC<{
  at: number;
  duration?: number;
  shift?: number;
  direction?: 'up' | 'down' | 'left' | 'right';
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({at, duration = timing.normal, shift = 24, direction = 'up', children, style}) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame - at, [0, duration], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Ease-out cubic: quick to arrive, slow to settle. No overshoot, no bounce.
  const eased = 1 - Math.pow(1 - t, 3);
  const offset = (1 - eased) * shift;

  const translate = {
    up: `translateY(${offset}px)`,
    down: `translateY(${-offset}px)`,
    left: `translateX(${offset}px)`,
    right: `translateX(${-offset}px)`,
  }[direction];

  return (
    <div style={{...style, opacity: eased, transform: translate}}>{children}</div>
  );
};

export const Kicker: React.FC<{children: React.ReactNode; tone?: string}> = ({
  children,
  tone = color.accent,
}) => (
  <div style={{...type.kicker, fontFamily: font.sans, color: tone}}>{children}</div>
);

export const Title: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({
  children,
  style,
}) => (
  <h1
    style={{
      ...type.title,
      fontFamily: font.sans,
      color: color.text,
      margin: 0,
      maxWidth: '19ch',
      ...style,
    }}
  >
    {children}
  </h1>
);

export const Heading: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({
  children,
  style,
}) => (
  <h2
    style={{
      ...type.heading,
      fontFamily: font.sans,
      color: color.text,
      margin: 0,
      ...style,
    }}
  >
    {children}
  </h2>
);

export const Caption: React.FC<{children: React.ReactNode; tone?: string}> = ({
  children,
  tone = color.textDim,
}) => (
  <p style={{...type.body, fontFamily: font.sans, color: tone, margin: 0, maxWidth: '46ch'}}>
    {children}
  </p>
);

export const Panel: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({children, style}) => (
  <div
    style={{
      background: color.panel,
      border: `1px solid ${color.border}`,
      borderRadius: layout.panelRadius,
      padding: 32,
      ...style,
    }}
  >
    {children}
  </div>
);

/** Staggered bullet list. Capped at layout.maxBullets by layout_rules.md. */
export const BulletList: React.FC<{
  items: {text: string; tone?: string}[];
  at: number;
  stagger?: number;
  highlightAt?: {index: number; frame: number}[];
}> = ({items, at, stagger = 10, highlightAt = []}) => {
  const frame = useCurrentFrame();

  return (
    <ul style={{listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 20}}>
      {items.slice(0, layout.maxBullets).map((item, i) => {
        const hit = highlightAt.find((h) => h.index === i);
        const lit = hit ? frame >= hit.frame : false;
        const tone = item.tone ?? color.textDim;

        return (
          <Reveal key={i} at={at + i * stagger} shift={16} direction="left">
            <li
              style={{
                ...type.body,
                fontFamily: font.sans,
                color: lit ? color.text : tone,
                display: 'flex',
                gap: 18,
                alignItems: 'baseline',
                transition: 'none',
              }}
            >
              <span
                style={{
                  width: 10,
                  height: 10,
                  borderRadius: 999,
                  marginTop: 14,
                  flexShrink: 0,
                  background: lit ? color.accent : color.border,
                }}
              />
              <span>{item.text}</span>
            </li>
          </Reveal>
        );
      })}
    </ul>
  );
};

/** Animated numeric readout with tabular figures so columns do not shift. */
export const Counter: React.FC<{
  from: number;
  to: number;
  at: number;
  duration: number;
  decimals?: number;
  style?: React.CSSProperties;
}> = ({from, to, at, duration, decimals = 2, style}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const progress = spring({
    frame: frame - at,
    fps,
    config: {damping: 200, stiffness: 42, mass: 1.4},
    durationInFrames: duration,
  });

  const value = from + (to - from) * progress;

  return (
    <span
      style={{
        fontFamily: font.mono,
        fontVariantNumeric: 'tabular-nums',
        color: color.text,
        ...style,
      }}
    >
      {value.toFixed(decimals)}
    </span>
  );
};

/** Two-column comparison table used by mixed scenes. */
export const ComparisonTable: React.FC<{
  columns: [string, string];
  columnTones?: [string, string];
  rows: {label: string; left: string; right: string}[];
  at: number;
  rowStagger?: number;
  highlightRows?: {row: number; side: 'left' | 'right'; frame: number}[];
}> = ({columns, columnTones = [color.warning, color.danger], rows, at, rowStagger = 12, highlightRows = []}) => {
  const frame = useCurrentFrame();

  const cell: React.CSSProperties = {
    ...type.cell,
    fontFamily: font.sans,
    color: color.textDim,
    padding: '16px 14px',
    borderTop: `1px solid ${color.border}`,
    verticalAlign: 'top',
  };

  return (
    <table
      style={{
        width: '100%',
        borderCollapse: 'collapse',
        fontVariantNumeric: 'tabular-nums',
      }}
    >
      <thead>
        <tr>
          <th style={{...cell, borderTop: 'none', color: color.textMuted, ...type.label}} />
          {columns.map((c, i) => (
            <th
              key={c}
              style={{
                ...cell,
                borderTop: 'none',
                textAlign: 'left',
                color: columnTones[i],
                fontWeight: 600,
              }}
            >
              <Reveal at={at + i * 6} shift={12}>
                {c}
              </Reveal>
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, r) => (
          <tr key={row.label}>
            <td style={{...cell, ...type.label, color: color.textMuted, whiteSpace: 'nowrap'}}>
              <Reveal at={at + 8 + r * rowStagger} shift={10} direction="left">
                {row.label}
              </Reveal>
            </td>
            {(['left', 'right'] as const).map((side, i) => {
              const hit = highlightRows.find((h) => h.row === r && h.side === side);
              const lit = hit ? frame >= hit.frame : false;

              return (
                <td
                  key={side}
                  style={{
                    ...cell,
                    color: lit ? columnTones[i] : color.textDim,
                    fontWeight: lit ? 600 : 400,
                    background: lit ? `${columnTones[i]}14` : 'transparent',
                  }}
                >
                  <Reveal at={at + 8 + r * rowStagger + i * 5} shift={10}>
                    {side === 'left' ? row.left : row.right}
                  </Reveal>
                </td>
              );
            })}
          </tr>
        ))}
      </tbody>
    </table>
  );
};
