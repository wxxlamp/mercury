import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Txt, font, paper} from './film-art';
import {Opening, Location, Finale} from './film-desk';
import {Boundary, Deployment} from './film-boundary';
import {Recovery, Credentials} from './film-workspace';
import {Startup} from './film-startup';
import {FilterRetry} from './filter';
import {IsolatedSaves} from './folders';
import timeline from './timing.json';
import edit from './film-edit.json';

export const filmLength = timeline.at(-1).end;
const scenes = {intro:Opening,S01:Opening,S03:Location,S001:Boundary,S05:Deployment,
  S06:Recovery,S07:Credentials,S08:Startup,S09:Finale};
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'};
function caption(frame, cue) {
  return frame>=cue.start && frame<cue.end ? cue.text : '';
}
export function FeatureFilm() {
  const frame=useCurrentFrame();
  const scene=timeline.findLast(s=>s.start<=frame);
  const index=Math.max(0,scene.cues.findLastIndex(c=>c.start<=frame));
  const cue=scene.cues[index];
  const next=scene.cues[index+1]?.start ?? scene.end;
  const u=index+Math.max(0,(frame-cue.start)/(next-cue.start));
  const Scene=scenes[scene.id];
  const mapping=edit[scene.id];
  const src=mapping?Math.round(interpolate(u,mapping.map(a=>a[0]),mapping.map(a=>a[1]),clamp)):0;
  return <AbsoluteFill style={{background:paper,fontFamily:font}}>
    {scene.id==='S02' && <FilterRetry pictureFrame={src} withAudio={false}/>}
    {scene.id==='S04' && <IsolatedSaves pictureFrame={src} withAudio={false}/>}
    {Scene && <svg viewBox="0 0 1280 720" width="1280" height="720">
      <Txt x={60} y={75} size={42} weight={700}>{scene.title}</Txt>
      <path d="M60 102 H1220" stroke="#c5cfc6" strokeWidth="2"/>
      <Scene id={scene.id} u={u}/>
    </svg>}
    <svg viewBox="0 0 1280 720" style={{position:'absolute',inset:0,width:'100%',height:'100%'}}>
      <rect y="611" width="1280" height="109" fill="#1e3837"/>
      <Txt x={640} y={677} size={32} align="middle" fill="white">{caption(frame,cue)}</Txt>
    </svg>
    <Audio src={staticFile('film/混音.m4a')}/>
  </AbsoluteFill>;
}
