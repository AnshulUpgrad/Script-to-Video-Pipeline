/**
 * scene-006 | mixed | 34.67s -> 43.29s (258 frames)
 *
 * "Each weight is updated by subtracting its gradient, scaled by the
 * learning rate."
 *
 * This is the left 40% only. The right 60% is the Manim update rule,
 * composited over this by MainComposition.
 *
 * Mixed justification (scene.json): the glossary must stay readable for the
 * whole scene while the equation assembles beside it, so the viewer can map
 * each symbol to its meaning. It is reference text, not a caption.
 *
 * Frames relative to scene start:
 *   "subtracting" 1.31s -> f39
 *   "gradient"    2.17s -> f65   gradient line highlights
 *   "rate"        4.22s -> f127  learning rate line highlights
 *
 * No mathematical notation appears here -- equations are Manim's job
 * (guidelines/typography.md). The glossary names terms in words.
 */

import React from 'react';

import {BulletList, Heading, Kicker, Reveal} from '../components/primitives';
import {SceneBackground, SplitScene} from '../components/SceneFrame';
import {color} from '../styles/theme';
import type {SceneProps} from '../types';

const GRADIENT_LIT = 65;
const RATE_LIT = 127;

export const Scene006: React.FC<SceneProps> = () => (
  <SceneBackground>
    <SplitScene leftWidthPercent={40}>
      <Reveal at={0} duration={12}>
        <Kicker>gradient descent</Kicker>
      </Reveal>

      <Reveal at={6} shift={24} duration={16}>
        <Heading>The update rule</Heading>
      </Reveal>

      <div style={{marginTop: 14}}>
        <BulletList
          at={22}
          stagger={12}
          items={[
            {text: 'the weight being trained'},
            {text: 'its gradient, which way the loss moves'},
            {text: 'the learning rate, how far to step'},
          ]}
          highlightAt={[
            {index: 1, frame: GRADIENT_LIT},
            {index: 2, frame: RATE_LIT},
          ]}
        />
      </div>
    </SplitScene>
  </SceneBackground>
);

export default Scene006;
