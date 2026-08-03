/**
 * Composition registry for Remotion Studio.
 *
 * MainComposition is the whole video. Each scene is also registered on its
 * own so a single scene can be scrubbed, inspected and re-rendered without
 * waiting on the rest of the timeline -- the scene-level iteration loop the
 * pipeline is built around.
 *
 * Per-scene compositions play the narration offset to that scene's start, so
 * a scene previewed alone still has the audio it was timed against.
 */

import React from 'react';
import {AbsoluteFill, Audio, Composition, staticFile} from 'remotion';

import {MainComposition} from './MainComposition';
import {ManimLayer} from './components/ManimLayer';
import {PlanPreview, SceneBackground, SceneErrorBoundary} from './components/SceneFrame';
import {audioSrc, fps, height, scenes, totalFrames, width} from './generated/scenes';
import {sceneRegistry} from './generated/registry';
import {color} from './styles/theme';
import type {SceneMeta} from './types';

const SoloScene: React.FC<{meta: SceneMeta}> = ({meta}) => {
  const Component = sceneRegistry[meta.id];

  return (
    <AbsoluteFill style={{backgroundColor: color.bg}}>
      <Audio src={staticFile(audioSrc)} startFrom={meta.startFrame} />
      <SceneErrorBoundary sceneId={meta.id}>
        {Component ? (
          <>
            <Component
              sceneId={meta.id}
              startFrame={meta.startFrame}
              durationInFrames={meta.durationInFrames}
            />
            {meta.engine === 'mixed' && meta.manim.enabled ? (
              <ManimLayer
                sceneId={meta.id}
                region={meta.manim.region}
                widthPercent={meta.manim.widthPercent}
                available={meta.manim.assetPresent}
              />
            ) : null}
          </>
        ) : meta.engine === 'manim' ? (
          <SceneBackground>
            <ManimLayer
              sceneId={meta.id}
              region="full"
              available={meta.manim.assetPresent}
            />
          </SceneBackground>
        ) : (
          <>
            <PlanPreview meta={meta} />
            {meta.engine === 'mixed' ? (
              <ManimLayer
                sceneId={meta.id}
                region={meta.manim.region}
                widthPercent={meta.manim.widthPercent}
                available={meta.manim.assetPresent}
              />
            ) : null}
          </>
        )}
      </SceneErrorBoundary>
    </AbsoluteFill>
  );
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="MainComposition"
      component={MainComposition}
      durationInFrames={totalFrames}
      fps={fps}
      width={width}
      height={height}
    />

    {scenes.map((meta) => (
      <Composition
        key={meta.id}
        id={meta.id}
        component={SoloScene}
        durationInFrames={meta.durationInFrames}
        fps={fps}
        width={width}
        height={height}
        defaultProps={{meta}}
      />
    ))}
  </>
);
