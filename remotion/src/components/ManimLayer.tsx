/**
 * Displays a rendered Manim asset as a transparent video layer.
 *
 * The assets are VP9 WebM with alpha stored in WebM block additions
 * (alpha_mode=1). OffthreadVideo's `transparent` prop is what makes
 * Remotion decode that alpha instead of compositing the video onto black.
 *
 * If a Manim render failed, the asset simply is not there. Rather than
 * breaking the composition, the layer falls back to a visible placeholder
 * naming the scene, so the rest of the timeline stays previewable
 * (guidelines: failure handling in CLAUDE.md).
 */

import React from 'react';
import {OffthreadVideo, staticFile} from 'remotion';

import {color, font, type} from '../styles/theme';

export type ManimRegion = 'full' | 'right' | 'left';

export const ManimLayer: React.FC<{
  sceneId: string;
  region?: ManimRegion;
  widthPercent?: number;
  available?: boolean;
  style?: React.CSSProperties;
}> = ({sceneId, region = 'full', widthPercent = 100, available = true, style}) => {
  const positioning: React.CSSProperties =
    region === 'full'
      ? {position: 'absolute', inset: 0}
      : {
          position: 'absolute',
          top: 0,
          bottom: 0,
          [region]: 0,
          width: `${widthPercent}%`,
        };

  if (!available) {
    return <ManimPlaceholder sceneId={sceneId} style={{...positioning, ...style}} />;
  }

  return (
    <div style={{...positioning, ...style}}>
      <OffthreadVideo
        src={staticFile(`manim/${sceneId}.webm`)}
        transparent
        // The asset is rendered a frame or two long on purpose so it can
        // never come up short inside its reserved range; holding the last
        // frame is the correct behaviour if Remotion asks past its end.
        pauseWhenBuffering
        style={{width: '100%', height: '100%', objectFit: 'contain'}}
      />
    </div>
  );
};

export const ManimPlaceholder: React.FC<{
  sceneId: string;
  style?: React.CSSProperties;
}> = ({sceneId, style}) => (
  <div
    style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      gap: 12,
      border: `2px dashed ${color.border}`,
      borderRadius: 18,
      background: '#151923AA',
      ...style,
    }}
  >
    <div style={{...type.kicker, fontFamily: font.sans, color: color.warning}}>
      manim asset missing
    </div>
    <div style={{...type.body, fontFamily: font.mono, color: color.textDim}}>{sceneId}</div>
    <div style={{...type.label, fontFamily: font.sans, color: color.textMuted}}>
      python scripts/render_manim.py --quality preview --scene {sceneId}
    </div>
  </div>
);
