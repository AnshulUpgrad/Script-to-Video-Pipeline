/**
 * The master composition.
 *
 * The full narration audio is placed once here, and every scene is a
 * Sequence at the frame range that its word timestamps produced. Scenes do
 * not carry their own audio, so nothing can drift out of sync with the
 * narration -- there is only one audio clock for the whole video.
 *
 * This file is not regenerated. Adding a scene means adding a spec entry and
 * a component; scripts/build_timeline.py updates generated/scenes.ts and
 * generated/registry.ts, and this reads both.
 */

import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';

import {ManimLayer, ManimPlaceholder} from './components/ManimLayer';
import {PlanPreview, SceneBackground, SceneErrorBoundary} from './components/SceneFrame';
import {audioSrc, scenes} from './generated/scenes';
import {sceneRegistry} from './generated/registry';
import {color} from './styles/theme';
import type {SceneMeta, SceneProps} from './types';

/**
 * A scene with no authored Remotion component: the Manim asset is the whole
 * scene. Rendered against the project background so the transparent asset
 * has something to sit on.
 */
const ManimOnlyScene: React.FC<{meta: SceneMeta}> = ({meta}) => (
  <SceneBackground>
    <ManimLayer
      sceneId={meta.id}
      region="full"
      available={meta.manim.assetPresent}
    />
  </SceneBackground>
);

const SceneSlot: React.FC<{meta: SceneMeta}> = ({meta}) => {
  const Component = sceneRegistry[meta.id];

  const props: SceneProps = {
    sceneId: meta.id,
    startFrame: meta.startFrame,
    durationInFrames: meta.durationInFrames,
  };

  if (!Component) {
    if (meta.engine === 'manim') {
      return <ManimOnlyScene meta={meta} />;
    }
    return (
      <>
        <PlanPreview meta={meta} />
        {meta.engine === 'mixed' && meta.manim.enabled ? (
          <ManimLayer
            sceneId={meta.id}
            region={meta.manim.region}
            widthPercent={meta.manim.widthPercent}
            available={meta.manim.assetPresent}
          />
        ) : null}
      </>
    );
  }

  // Mixed: the Remotion component draws its column, and the Manim asset is
  // composited over exactly the region it was rendered for.
  return (
    <>
      <Component {...props} />
      {meta.engine === 'mixed' && meta.manim.enabled ? (
        meta.manim.assetPresent ? (
          <ManimLayer
            sceneId={meta.id}
            region={meta.manim.region}
            widthPercent={meta.manim.widthPercent}
          />
        ) : (
          <ManimPlaceholder
            sceneId={meta.id}
            style={{
              position: 'absolute',
              top: 80,
              bottom: 80,
              right: 40,
              width: `${meta.manim.widthPercent - 6}%`,
            }}
          />
        )
      ) : null}
    </>
  );
};

export const MainComposition: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: color.bg}}>
    <Audio src={staticFile(audioSrc)} />

    {scenes.map((meta) => (
      <Sequence
        key={meta.id}
        name={`${meta.id} (${meta.engine})`}
        from={meta.startFrame}
        durationInFrames={meta.durationInFrames}
      >
        <SceneErrorBoundary sceneId={meta.id}>
          <SceneSlot meta={meta} />
        </SceneErrorBoundary>
      </Sequence>
    ))}
  </AbsoluteFill>
);
