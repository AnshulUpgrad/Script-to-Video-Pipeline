/**
 * scene-009 | remotion | 61.30s -> 68.32s (212 frames)
 *
 * "Repeat this process over many batches, and the weights slowly converge
 * toward values that make good predictions."
 *
 * Closes on the weight chips from scene-001, so the video ends on the same
 * visual vocabulary it opened with.
 *
 * Frames relative to scene start:
 *   "many batches"     1.50s -> f45   counter climbing fastest
 *   "converge"         3.67s -> f110  chips stop jittering
 *   "good predictions" 5.36s -> f161  final summary line readable
 */

import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';

import {BulletList, Counter, Kicker, Reveal} from '../components/primitives';
import {CenteredStack, SceneBackground} from '../components/SceneFrame';
import {color, font, type} from '../styles/theme';
import type {SceneProps} from '../types';

const COUNTER_AT = 6;
const SETTLE_AT = 110;

// The same starting weights as scene-001, converged.
const START = [0.42, -0.18, 0.91, -0.63, 0.27, 0.75];
const FINAL = [0.31, -0.05, 0.68, -0.44, 0.19, 0.57];

const SettlingChips: React.FC = () => {
  const frame = useCurrentFrame();

  // Jitter decays to zero by SETTLE_AT, which is where "converge" lands.
  const jitter = interpolate(frame, [20, SETTLE_AT], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const settle = 1 - jitter;

  return (
    <div style={{display: 'flex', gap: 14, justifyContent: 'center'}}>
      {START.map((from, i) => {
        // Deterministic pseudo-jitter: a fixed sine per chip, so the motion
        // is identical on every render pass and never resamples.
        const wobble = Math.sin((frame + i * 11) * 0.9) * 0.22 * jitter;
        const value = from + (FINAL[i] - from) * settle + wobble;
        const settled = jitter === 0;

        return (
          <Reveal key={i} at={16 + i * 3} shift={16} duration={12}>
            <div
              style={{
                ...type.label,
                fontFamily: font.mono,
                fontVariantNumeric: 'tabular-nums',
                color: settled ? color.text : color.textDim,
                background: color.panel,
                border: `1px solid ${settled ? color.accent2 : color.border}`,
                borderRadius: 10,
                padding: '10px 16px',
                transform: `translateY(${wobble * 14}px)`,
              }}
            >
              {value >= 0 ? `+${value.toFixed(2)}` : value.toFixed(2)}
            </div>
          </Reveal>
        );
      })}
    </div>
  );
};

export const Scene009: React.FC<SceneProps> = () => (
  <SceneBackground>
    <CenteredStack gap={38}>
      <Reveal at={0} duration={12}>
        <Kicker tone={color.accent2}>batches processed</Kicker>
      </Reveal>

      <div
        style={{
          fontSize: 120,
          fontWeight: 700,
          lineHeight: 1,
          fontFamily: font.mono,
          color: color.text,
        }}
      >
        <Counter from={0} to={12480} at={COUNTER_AT} duration={110} decimals={0} />
      </div>

      <SettlingChips />

      <div style={{marginTop: 10}}>
        <BulletList
          at={120}
          stagger={20}
          items={[
            {text: 'compare the prediction with the answer'},
            {text: 'measure how wrong it was'},
            {text: 'adjust every weight a little'},
          ]}
          highlightAt={[{index: 2, frame: 161}]}
        />
      </div>
    </CenteredStack>
  </SceneBackground>
);

export default Scene009;
