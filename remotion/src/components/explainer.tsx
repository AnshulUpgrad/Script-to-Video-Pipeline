/**
 * Scene furniture specific to this explainer.
 *
 * primitives.tsx holds the engine-agnostic pieces (Reveal, Panel, Counter).
 * This file holds the objects this particular video keeps returning to: the
 * car table, the feature chips, the coefficient table, the mixed-scene left
 * column. They live here rather than inside individual scenes because the
 * video reuses each of them across several scenes and they have to be
 * identical at every cut.
 *
 * Two rules from guidelines/ are enforced here rather than re-decided per
 * scene:
 *
 *   - Nothing reflows. Every layout is placed in its final arrangement and
 *     revealed in place. Where the narration explicitly describes something
 *     moving, it moves by transform, so its neighbours stay put.
 *   - Entrances go through Reveal, so easing and duration are the same in
 *     scene 3 as in scene 51.
 */

import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';

import {Reveal} from './primitives';
import {color, font, layout, timing, type} from '../styles/theme';

const eased = (frame: number, at: number, duration: number): number => {
  const t = interpolate(frame - at, [0, duration], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return 1 - Math.pow(1 - t, 3);
};

/* ------------------------------------------------------------------ atoms */

export const Kick: React.FC<{children: React.ReactNode; tone?: string}> = ({
  children,
  tone = color.accent,
}) => <div style={{...type.kicker, fontFamily: font.sans, color: tone}}>{children}</div>;

/** A hairline that draws itself left to right. */
export const Rule: React.FC<{at: number; width?: number | string; tone?: string}> = ({
  at,
  width = '100%',
  tone = color.border,
}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{width, height: 1, position: 'relative'}}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: tone,
          transform: `scaleX(${eased(frame, at, timing.slow)})`,
          transformOrigin: 'left',
        }}
      />
    </div>
  );
};

/** Text with a rule that sweeps through it. Used wherever an idea is discarded. */
export const StruckText: React.FC<{
  children: React.ReactNode;
  at: number;
  style?: React.CSSProperties;
  tone?: string;
}> = ({children, at, style, tone = color.danger}) => {
  const frame = useCurrentFrame();
  const t = eased(frame, at, timing.normal);

  return (
    <span style={{position: 'relative', display: 'inline-block', ...style}}>
      <span style={{opacity: 1 - t * 0.45}}>{children}</span>
      <span
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: '52%',
          height: 3,
          background: tone,
          transform: `scaleX(${t})`,
          transformOrigin: 'left',
        }}
      />
    </span>
  );
};

/** Text with a rule that grows beneath it. Used wherever a clause matters. */
export const Underlined: React.FC<{
  children: React.ReactNode;
  at: number;
  tone?: string;
  style?: React.CSSProperties;
}> = ({children, at, tone = color.accent, style}) => {
  const frame = useCurrentFrame();

  return (
    <span style={{position: 'relative', display: 'inline-block', ...style}}>
      {children}
      <span
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: -10,
          height: 3,
          borderRadius: 2,
          background: tone,
          transform: `scaleX(${eased(frame, at, timing.slow)})`,
          transformOrigin: 'left',
        }}
      />
    </span>
  );
};

/** A bordered label. The video's unit of "one feature". */
export const Chip: React.FC<{
  label: string;
  at: number;
  tone?: string;
  lit?: boolean;
  ghost?: boolean;
}> = ({label, at, tone = color.accent, lit = true, ghost = false}) => (
  <Reveal at={at} shift={14}>
    <div
      style={{
        ...type.body,
        fontFamily: font.sans,
        color: ghost ? color.textMuted : lit ? color.text : color.textDim,
        padding: '16px 26px',
        borderRadius: 12,
        border: ghost
          ? `2px dashed ${color.border}`
          : `1px solid ${lit ? tone : color.border}`,
        background: ghost ? 'transparent' : lit ? `${tone}1A` : color.panel,
        whiteSpace: 'nowrap',
      }}
    >
      {label}
    </div>
  </Reveal>
);

export const ChipRow: React.FC<{
  labels: string[];
  at: number;
  stagger?: number;
  /** Per-chip entrance frames, when chips are named one at a time. */
  ats?: number[];
  tone?: string;
  litUpTo?: number;
  ghostFrom?: number;
}> = ({labels, at, stagger = 11, ats, tone = color.accent, litUpTo, ghostFrom}) => (
  <div style={{display: 'flex', gap: 18, flexWrap: 'wrap', justifyContent: 'center'}}>
    {labels.map((label, i) => (
      <Chip
        key={label}
        label={label}
        at={ats?.[i] ?? at + i * stagger}
        tone={tone}
        lit={litUpTo === undefined ? true : i <= litUpTo}
        ghost={ghostFrom !== undefined && i >= ghostFrom}
      />
    ))}
  </div>
);

/* ------------------------------------------------------------- the dataset */

export type CarRow = [string, string, string, string, string];

/**
 * Five rows standing in for a few hundred. Deliberately varied: two brands
 * repeat, service history is not always complete, and the prices do not line
 * up neatly with the kilometres -- the scatter in the Manim scenes has to
 * look like it came from this table.
 */
export const CAR_ROWS: CarRow[] = [
  ['21,500', '2', 'Hyundai', 'Complete', '6,80,000'],
  ['57,200', '4', 'Honda', 'Complete', '5,10,000'],
  ['84,000', '5', 'Maruti', 'Complete', '3,90,000'],
  ['112,400', '7', 'Maruti', 'Partial', '3,15,000'],
  ['133,000', '9', 'Tata', 'Partial', '2,45,000'],
];

export const CAR_COLUMNS = [
  'kilometres',
  'age (years)',
  'brand',
  'service history',
  'sold for',
] as const;

const GRID = '1.1fr 0.9fr 1fr 1.3fr 1.2fr';

export const CarTable: React.FC<{
  at: number;
  /** 0-3 for a feature column, 4 for the target. Accepts several at once. */
  highlight?: number | number[] | null;
  /** Shifts the target column clear of the features, by transform only. */
  separateTarget?: boolean;
  separateAt?: number;
  /** Brackets the four features and the target as two named groups. */
  groupLabelsAt?: number | null;
  rowStagger?: number;
  footer?: string;
  footerAt?: number;
}> = ({
  at,
  highlight = null,
  separateTarget = false,
  separateAt = 0,
  groupLabelsAt = null,
  rowStagger = 9,
  footer,
  footerAt,
}) => {
  const frame = useCurrentFrame();
  const split = separateTarget ? eased(frame, separateAt, timing.slow) * 44 : 0;

  const isLit = (i: number): boolean =>
    Array.isArray(highlight) ? highlight.includes(i) : highlight === i;

  const columnStyle = (i: number): React.CSSProperties => ({
    transform: i === 4 ? `translateX(${split}px)` : undefined,
    background: isLit(i) ? `${color.accent}12` : 'transparent',
    borderRadius: 10,
    padding: '0 18px',
    textAlign: i === 0 || i === 1 || i === 4 ? 'right' : 'left',
  });

  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 14, minWidth: 1180}}>
      {groupLabelsAt !== null ? (
        <div style={{display: 'grid', gridTemplateColumns: GRID, columnGap: 10}}>
          <div style={{gridColumn: '1 / 5', display: 'grid', gap: 8}}>
            <Reveal at={groupLabelsAt} shift={10}>
              <Kick tone={color.textMuted}>four features · what we know</Kick>
            </Reveal>
            <Rule at={groupLabelsAt + 4} />
          </div>
          <div
            style={{
              gridColumn: '5 / 6',
              display: 'grid',
              gap: 8,
              transform: `translateX(${split}px)`,
            }}
          >
            <Reveal at={groupLabelsAt + 8} shift={10}>
              <Kick>the target · what we want</Kick>
            </Reveal>
            <Rule at={groupLabelsAt + 12} tone={color.accent} />
          </div>
        </div>
      ) : null}

      <div style={{display: 'grid', gridTemplateColumns: GRID, columnGap: 10}}>
        {CAR_COLUMNS.map((label, i) => (
          <div key={label} style={{...columnStyle(i), paddingBottom: 14}}>
            <Reveal at={at + i * 5} shift={12}>
              <div
                style={{
                  ...type.kicker,
                  fontFamily: font.sans,
                  color: isLit(i)
                    ? color.accent
                    : i === 4
                      ? color.textDim
                      : color.textMuted,
                }}
              >
                {label}
              </div>
            </Reveal>
          </div>
        ))}
      </div>

      <Rule at={at + 6} />

      {CAR_ROWS.map((row, r) => (
        <div key={row[0]} style={{display: 'grid', gridTemplateColumns: GRID, columnGap: 10}}>
          {row.map((cell, i) => {
            const lit = isLit(i);
            return (
              <div key={i} style={{...columnStyle(i), padding: '9px 18px'}}>
                <Reveal at={at + timing.fast + r * rowStagger + i * 3} shift={10}>
                  <div
                    style={{
                      ...type.cell,
                      fontFamily: i === 2 || i === 3 ? font.sans : font.mono,
                      fontVariantNumeric: 'tabular-nums',
                      color: lit ? color.text : i === 4 ? color.textDim : color.textMuted,
                      fontWeight: lit ? 600 : 400,
                    }}
                  >
                    {i === 4 ? `₹${cell}` : cell}
                  </div>
                </Reveal>
              </div>
            );
          })}
        </div>
      ))}

      {footer ? (
        <Reveal at={footerAt ?? at + 60} shift={10}>
          <div
            style={{
              ...type.label,
              fontFamily: font.mono,
              color: color.textMuted,
              padding: '10px 18px',
            }}
          >
            {footer}
          </div>
        </Reveal>
      ) : null}
    </div>
  );
};

/* -------------------------------------------------------------- statements */

/** One very large word, alone in the frame. */
export const BigWord: React.FC<{
  children: React.ReactNode;
  at: number;
  tone?: string;
}> = ({children, at, tone = color.text}) => (
  <Reveal at={at} shift={18}>
    <div
      style={{
        fontFamily: font.sans,
        fontSize: 156,
        fontWeight: 700,
        lineHeight: 1.05,
        letterSpacing: '-0.02em',
        color: tone,
      }}
    >
      {children}
    </div>
  </Reveal>
);

/** Kicker, heading, optional body. The video's default full-frame card. */
export const ActCard: React.FC<{
  kicker?: string;
  heading: React.ReactNode;
  body?: React.ReactNode;
  at: number;
  /** Overrides, for when a line lands on a later word than the kicker. */
  headingAt?: number;
  bodyAt?: number;
  tone?: string;
  align?: 'center' | 'flex-start';
}> = ({kicker, heading, body, at, headingAt, bodyAt, tone = color.accent, align = 'center'}) => (
  <div
    style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: align,
      textAlign: align === 'center' ? 'center' : 'left',
      gap: 22,
    }}
  >
    {kicker ? (
      <Reveal at={at} shift={12}>
        <Kick tone={tone}>{kicker}</Kick>
      </Reveal>
    ) : null}
    <Reveal at={headingAt ?? at + timing.fast} shift={20}>
      <div
        style={{
          ...type.title,
          fontFamily: font.sans,
          color: color.text,
          maxWidth: '20ch',
        }}
      >
        {heading}
      </div>
    </Reveal>
    {body ? (
      <Reveal at={bodyAt ?? at + timing.fast * 2} shift={16}>
        <div
          style={{
            ...type.body,
            fontFamily: font.sans,
            color: color.textDim,
            maxWidth: '46ch',
          }}
        >
          {body}
        </div>
      </Reveal>
    ) : null}
  </div>
);

/* ------------------------------------------------------------------ tables */

export type KeyRow = {label: string; value: string; tone?: string};

/** Label-and-value rows. Coefficients, figures, retraining runs. */
export const KeyValueTable: React.FC<{
  rows: KeyRow[];
  at: number;
  stagger?: number;
  /** Per-row entrance frames, when rows arrive on their own words. */
  ats?: number[];
  highlight?: number | null;
  highlightAt?: number;
  valueFont?: 'mono' | 'sans';
  width?: number | string;
}> = ({
  rows,
  at,
  stagger = 11,
  ats,
  highlight = null,
  highlightAt = 0,
  valueFont = 'mono',
  width = '100%',
}) => {
  const frame = useCurrentFrame();

  return (
    <div style={{display: 'flex', flexDirection: 'column', width}}>
      {rows.map((row, i) => {
        const lit = highlight === i && frame >= highlightAt;
        const tone = row.tone ?? color.accent;

        return (
          <Reveal key={row.label} at={ats?.[i] ?? at + i * stagger} shift={12} direction="left">
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'baseline',
                gap: 28,
                padding: '16px 20px',
                borderTop: `1px solid ${color.border}`,
                background: lit ? `${tone}14` : 'transparent',
                borderRadius: lit ? 8 : 0,
              }}
            >
              <span
                style={{
                  ...type.body,
                  fontFamily: font.sans,
                  color: lit ? color.text : color.textDim,
                }}
              >
                {row.label}
              </span>
              <span
                style={{
                  ...type.body,
                  fontFamily: valueFont === 'mono' ? font.mono : font.sans,
                  fontVariantNumeric: 'tabular-nums',
                  fontWeight: lit ? 600 : 400,
                  color: lit ? tone : color.text,
                  whiteSpace: 'nowrap',
                }}
              >
                {row.value}
              </span>
            </div>
          </Reveal>
        );
      })}
    </div>
  );
};

/** Two columns of items, each with its own tone. Verdicts and comparisons. */
export const CompareColumns: React.FC<{
  left: {heading: string; items: string[]; tone?: string};
  right: {heading: string; items: string[]; tone?: string};
  at: number;
  stagger?: number;
  rightDelay?: number;
}> = ({left, right, at, stagger = 10, rightDelay = 0}) => {
  const column = (
    side: {heading: string; items: string[]; tone?: string},
    start: number,
    tone: string,
  ) => (
    <div style={{display: 'flex', flexDirection: 'column', gap: 18, flex: 1}}>
      <Reveal at={start} shift={14}>
        <Kick tone={tone}>{side.heading}</Kick>
      </Reveal>
      <Rule at={start + 4} tone={tone} />
      {side.items.map((item, i) => (
        <Reveal key={item} at={start + timing.fast + i * stagger} shift={14} direction="left">
          <div
            style={{
              ...type.body,
              fontFamily: font.sans,
              color: color.text,
              padding: '14px 20px',
              borderRadius: 12,
              background: color.panel,
              border: `1px solid ${color.border}`,
            }}
          >
            {item}
          </div>
        </Reveal>
      ))}
    </div>
  );

  return (
    <div style={{display: 'flex', gap: 56, width: '100%', alignItems: 'flex-start'}}>
      {column(left, at, left.tone ?? color.success)}
      {column(right, at + rightDelay, right.tone ?? color.warning)}
    </div>
  );
};

/* ------------------------------------------------------- mixed-scene column */

/**
 * The left column of every mixed scene.
 *
 * Kept in one place because layout_rules.md requires the two halves of a
 * mixed scene not to repeat each other: this column owns the kicker, the
 * heading and the labels, and the Manim region owns the figure. Scenes that
 * hand-rolled this would drift apart.
 */
export const SplitColumn: React.FC<{
  kicker: string;
  heading: React.ReactNode;
  at: number;
  /** Overrides, for when the heading lands on a later word than the kicker. */
  headingAt?: number;
  bodyAt?: number;
  body?: React.ReactNode;
  items?: {text: string; tone?: string; at?: number}[];
  tone?: string;
  itemStagger?: number;
  children?: React.ReactNode;
}> = ({
  kicker,
  heading,
  at,
  headingAt,
  bodyAt,
  body,
  items = [],
  tone = color.accent,
  itemStagger = 12,
  children,
}) => {
  const frame = useCurrentFrame();

  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 26}}>
      <Reveal at={at} shift={12}>
        <Kick tone={tone}>{kicker}</Kick>
      </Reveal>

      <Reveal at={headingAt ?? at + timing.fast} shift={18}>
        <div
          style={{
            ...type.heading,
            fontFamily: font.sans,
            color: color.text,
            maxWidth: '17ch',
          }}
        >
          {heading}
        </div>
      </Reveal>

      {body ? (
        <Reveal at={bodyAt ?? at + timing.fast * 2} shift={14}>
          <div
            style={{
              ...type.body,
              fontFamily: font.sans,
              color: color.textDim,
              maxWidth: '30ch',
            }}
          >
            {body}
          </div>
        </Reveal>
      ) : null}

      {items.length ? (
        <div style={{display: 'flex', flexDirection: 'column', gap: 12, marginTop: 4}}>
          {items.map((item, i) => {
            const start = item.at ?? at + timing.slow + i * itemStagger;
            const lit = frame >= start + timing.normal;
            const itemTone = item.tone ?? tone;

            return (
              <Reveal key={item.text} at={start} shift={14} direction="left">
                <div
                  style={{
                    ...type.body,
                    fontFamily: font.sans,
                    color: lit ? color.text : color.textDim,
                    padding: '14px 20px',
                    borderRadius: 12,
                    background: color.panel,
                    borderLeft: `3px solid ${itemTone}`,
                    border: `1px solid ${color.border}`,
                    borderLeftWidth: 3,
                    borderLeftColor: itemTone,
                  }}
                >
                  {item.text}
                </div>
              </Reveal>
            );
          })}
        </div>
      ) : null}

      {children}
    </div>
  );
};

/** Numbered slots that open empty and fill later. Used by the two-reasons beat. */
export const NumberedSlots: React.FC<{
  slots: {n: string; text?: string}[];
  at: number;
  stagger?: number;
}> = ({slots, at, stagger = 12}) => (
  <div style={{display: 'flex', gap: 20, justifyContent: 'center', flexWrap: 'wrap'}}>
    {slots.map((slot, i) => (
      <Reveal key={slot.n} at={at + i * stagger} shift={16}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 18,
            padding: '20px 28px',
            minWidth: 300,
            borderRadius: 14,
            background: color.panel,
            border: `1px solid ${color.border}`,
          }}
        >
          <span
            style={{
              ...type.heading,
              fontFamily: font.mono,
              color: color.accent,
              fontVariantNumeric: 'tabular-nums',
            }}
          >
            {slot.n}
          </span>
          <span style={{...type.body, fontFamily: font.sans, color: color.textDim}}>
            {slot.text ?? ''}
          </span>
        </div>
      </Reveal>
    ))}
  </div>
);

/** Full-frame wrapper that applies the safe margin and centres one focus. */
export const Stage: React.FC<{
  children: React.ReactNode;
  align?: 'center' | 'flex-start';
  gap?: number;
}> = ({children, align = 'center', gap = 40}) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      padding: layout.margin,
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'center',
      alignItems: align,
      textAlign: align === 'center' ? 'center' : 'left',
      gap,
    }}
  >
    {children}
  </div>
);
