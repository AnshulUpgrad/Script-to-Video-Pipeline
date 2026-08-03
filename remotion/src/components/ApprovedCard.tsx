import React from 'react';
import {useCurrentFrame} from 'remotion';
import {SceneBackground, CenteredStack, SplitScene} from './SceneFrame';
import {color, font, type} from '../styles/theme';
import type {SceneProps} from '../types';

export const ApprovedCard: React.FC<SceneProps & {kicker:string; title:string; body:string; items:string[]; mixed?:boolean}> = ({kicker,title,body,items,mixed}) => {
  const frame = useCurrentFrame();
  const opacity = Math.min(1, frame / 18);
  const content = <div style={{opacity, display:'flex', flexDirection:'column', gap:24}}>
    <div style={{...type.kicker, fontFamily:font.sans, color:color.accent}}>{kicker}</div>
    <div style={{...type.title, fontFamily:font.sans, color:color.text}}>{title}</div>
    <div style={{...type.body, fontFamily:font.sans, color:color.textMuted, maxWidth:700}}>{body}</div>
    <div style={{display:'grid', gap:12}}>{items.map((item,i)=><div key={i} style={{...type.label,fontFamily:font.sans,color:color.text,border:`1px solid ${color.border}`,borderRadius:10,padding:'14px 18px'}}>{item}</div>)}</div>
  </div>;
  return <SceneBackground>{mixed ? <SplitScene leftWidthPercent={40}>{content}</SplitScene> : <CenteredStack>{content}</CenteredStack>}</SceneBackground>;
};
