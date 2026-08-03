/**
 * Layout containers and the per-scene error boundary.
 *
 * Every scene renders inside one of these, so safe margins from
 * guidelines/layout_rules.md are applied in one place instead of being
 * re-derived by each generated scene.
 */

import React from 'react';
import {AbsoluteFill} from 'remotion';

import {color, font, layout, type} from '../styles/theme';
import type {SceneMeta} from '../types';

export const SceneBackground: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{backgroundColor: color.bg}}>{children}</AbsoluteFill>
);

/** Single focus, centred. Used by scenes 001, 003 and 009. */
export const CenteredStack: React.FC<{
  children: React.ReactNode;
  align?: 'center' | 'flex-start';
  gap?: number;
}> = ({children, align = 'center', gap = 36}) => (
  <AbsoluteFill
    style={{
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
  </AbsoluteFill>
);

/**
 * Split layout for mixed scenes. The right column is left empty on purpose:
 * the Manim layer is absolutely positioned over exactly that region, and its
 * asset was rendered at that region's pixel width so nothing is scaled or
 * cropped.
 */
export const SplitScene: React.FC<{
  leftWidthPercent: number;
  children: React.ReactNode;
}> = ({leftWidthPercent, children}) => (
  <AbsoluteFill
    style={{
      display: 'flex',
      flexDirection: 'row',
      alignItems: 'stretch',
    }}
  >
    <div
      style={{
        width: `${leftWidthPercent}%`,
        padding: layout.margin,
        paddingRight: layout.gap,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 28,
      }}
    >
      {children}
    </div>
    <div style={{flex: 1}} />
  </AbsoluteFill>
);

/** Readable storyboard frame shown until a Remotion component exists. */
export const PlanPreview: React.FC<{meta: SceneMeta}> = ({meta}) => {
  const preview = meta.card.preview;
  const content = (
    <div style={{display: 'flex', flexDirection: 'column', gap: 18}}>
      <div style={{...type.kicker, fontFamily: font.sans, color: color.accent}}>
        {preview.kicker || 'planned scene'}
      </div>
      <div style={{...type.heading, fontFamily: font.sans, color: color.text}}>
        {preview.heading || meta.card.title}
      </div>
      {preview.body ? (
        <div style={{...type.body, fontFamily: font.sans, color: color.textMuted}}>
          {preview.body}
        </div>
      ) : null}
      {preview.items.length ? (
        <div style={{display: 'grid', gap: 10}}>
          {preview.items.map((item) => (
            <div
              key={item}
              style={{
                ...type.label,
                fontFamily: font.sans,
                color: color.text,
                padding: '12px 16px',
                border: `1px solid ${color.border}`,
                borderRadius: 10,
              }}
            >
              {item}
            </div>
          ))}
        </div>
      ) : null}
      <div style={{...type.label, fontFamily: font.mono, color: color.textDim}}>
        planned preview · {meta.id}
      </div>
    </div>
  );

  return (
    <SceneBackground>
      {meta.engine === 'mixed' ? (
        <SplitScene leftWidthPercent={meta.layout.leftWidthPercent ?? 40}>{content}</SplitScene>
      ) : (
        <CenteredStack>{content}</CenteredStack>
      )}
    </SceneBackground>
  );
};

/**
 * A scene that throws must not take the timeline down with it. It is replaced
 * by a labelled card so the rest of the video stays previewable and the
 * failing scene is identifiable at a glance in Remotion Studio.
 */
export class SceneErrorBoundary extends React.Component<
  {sceneId: string; children: React.ReactNode},
  {error: Error | null}
> {
  state = {error: null as Error | null};

  static getDerivedStateFromError(error: Error) {
    return {error};
  }

  render() {
    if (!this.state.error) {
      return this.props.children;
    }

    return (
      <SceneBackground>
        <AbsoluteFill
          style={{
            padding: layout.margin,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            gap: 20,
            border: `3px solid ${color.danger}`,
          }}
        >
          <div style={{...type.kicker, fontFamily: font.sans, color: color.danger}}>
            scene failed to render
          </div>
          <div style={{...type.title, fontFamily: font.mono, color: color.text}}>
            {this.props.sceneId}
          </div>
          <div
            style={{
              ...type.label,
              fontFamily: font.mono,
              color: color.textDim,
              maxWidth: '80ch',
              textAlign: 'center',
            }}
          >
            {String(this.state.error?.message ?? this.state.error)}
          </div>
        </AbsoluteFill>
      </SceneBackground>
    );
  }
}
