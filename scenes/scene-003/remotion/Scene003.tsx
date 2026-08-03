/**
 * scene-003 | remotion | 11.88s -> 16.05s (125 frames)
 *
 * "The loss is a single number that measures how wrong the model currently is."
 *
 * Frames relative to scene start:
 *   "single"    0.61s -> f18   heading is already settled
 *   "number"    1.01s -> f30   readout is on screen and moving
 *   "currently" 2.68s -> f80   value settles
 *
 * A counter, not an equation. The scalar value is the point, and Remotion
 * owns numeric motion graphics (guidelines/engine_selection.md).
 */

import React from 'react';

import {Caption, Counter, Kicker, Reveal} from '../components/primitives';
import {CenteredStack, SceneBackground} from '../components/SceneFrame';
import {color, font} from '../styles/theme';
import type {SceneProps} from '../types';

const COUNTER_AT = 20;
const COUNTER_FRAMES = 60;

export const Scene003: React.FC<SceneProps> = () => (
  <SceneBackground>
    <CenteredStack gap={30}>
      <Reveal at={0} duration={12}>
        <Kicker>one number</Kicker>
      </Reveal>

      <Reveal at={10} shift={26} duration={16}>
        <div
          style={{
            fontSize: 200,
            fontWeight: 700,
            lineHeight: 1,
            fontFamily: font.mono,
            color: color.text,
          }}
        >
          <Counter
            from={12.84}
            to={2.71}
            at={COUNTER_AT}
            duration={COUNTER_FRAMES}
            decimals={2}
          />
        </div>
      </Reveal>

      <Reveal at={COUNTER_AT + 35} shift={18} duration={16}>
        <Caption>how wrong the model is, right now</Caption>
      </Reveal>
    </CenteredStack>
  </SceneBackground>
);

export default Scene003;
