import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Stage, Label, Icon, Cue, Music, mix, ease, ink, orange, teal, wide} from './stage';

const owners = {
  mine: {name:'我', color:teal},
  colleague: {name:'同事', color:orange},
};
const splitAt = 148;
const saves = [
  {start:16, end:43, owner:'mine', target:640},
  {start:63, end:90, owner:'colleague', target:640},
  {start:177, end:204, owner:'mine', target:386},
  {start:208, end:235, owner:'colleague', target:894},
  {start:260, end:287, owner:'mine', target:386, revision:2},
];
export const foldersLength = 327;
const poses = [
  {...wide, at: 0, hold: saves[1].start - 5},
  {x: 640, y: 479, zoom: 1.9, at: saves[1].end, hold: splitAt - 18},
  {...wide, at: splitAt + 22, hold: saves[4].start - 12},
  {x: 640, y: 382, zoom: 1.34, at: saves[4].end - 4, hold: foldersLength - 1},
];

function Mark({x,y,owner}) {
  return owner === 'mine'
    ? <circle cx={x} cy={y} r="9" fill={teal}/>
    : <path d={`M${x} ${y-10} l10 18 h-20 z`} fill={orange}/>;
}
function File({x,y,owner,revision=1,scale=1}) {
  return <g transform={`translate(${x},${y}) scale(${scale})`}>
    <rect x="-120" y="-37" width="240" height="74" rx="12" fill="#fff" stroke={owners[owner].color} strokeWidth="2"/>
    <Mark x={-94} y={0} owner={owner}/>
    <Label x={-73} y={9} size={25} weight={640}>销售看板</Label>
    {(owner === 'mine' ? [13, revision === 2 ? 23 : 18, 9] : [8,14,23]).map((height,i) =>
      <rect key={i} x={36+i*9} y={12-height} width="6" height={height} rx="2" fill={owners[owner].color}/>)}
    <Label x={102} y={8} align="end" size={20} fill="#546b65">v{revision}</Label>
  </g>;
}
function Folder({x,name,entry,opacity=1}) {
  return <g transform={`translate(${x},394)`} opacity={opacity}>
    <path d="M-180 19 V-5 Q-180 -18 -167 -18 H-69 L-51 -2 H166 Q180 -2 180 12 V150 Q180 164 166 164 H-166 Q-180 164 -180 150 Z" fill="#e0e8d9" stroke="#9daa96" strokeWidth="2"/>
    <Icon name="folder" x={-146} y={18} size={30}/>
    <Label x={-104} y={43} size={25} weight={650}>{name}</Label>
    {entry && <File x={0} y={105} owner={entry.owner} revision={entry.revision}/>}
  </g>;
}
function Write({frame,event}) {
  if (frame < event.start || frame >= event.end) return null;
  const p = ease(frame,event.start,event.end);
  const source = event.owner === 'mine' ? 386 : 894;
  return <File x={mix(source,event.target,p)} y={mix(261,499,p)-45*Math.sin(p*Math.PI)}
    owner={event.owner} revision={event.revision} scale={0.82+0.18*p}/>;
}

export function IsolatedSaves({pictureFrame, withAudio = true} = {}) {
  const localFrame = useCurrentFrame();
  const frame = pictureFrame ?? localFrame;
  const split = ease(frame,splitAt,splitAt+24);
  const completed = saves.filter(s => frame >= s.end);
  const shared = completed.filter(s=>s.start < splitAt).at(-1);
  const mine = completed.filter(s=>s.start >= splitAt && s.owner === 'mine').at(-1);
  const theirs = completed.filter(s=>s.start >= splitAt && s.owner === 'colleague').at(-1);
  const explain = frame < 43 ? '同一个文件名，将先后保存到哪里？' :
    frame < 90 ? '先保存我的看板。' : frame < splitAt ? '再次打开同一路径，内容已换成同事的看板。' :
    frame < 260 ? '原来的两次保存再演一遍，这次各自写入自己的目录。' :
    frame < 287 ? '在我的目录再保存一次。' : '我又保存了 v2，同事的目录里仍是 v1。';
  return <>
    <Stage title="两个文件都叫「销售看板」" note="目录写入 · 流程示意" frame={frame} poses={poses}
      caption={explain} captionColor={frame>=90 && frame<splitAt ? orange : ink}>
      {Object.entries(owners).map(([key,{name}],i) => {
        const x=i===0?386:894;
        return <g key={key}>
          <Label x={x} y={182} size={26} align="middle">{name}的任务</Label>
          <File x={x} y={256} owner={key} revision={key === 'mine' && frame>=260 ? 2:1}/>
          <path d={`M${x} 299 Q${x} 336 ${mix(640,x,split)} 377`} fill="none" stroke="#aab8ae" strokeWidth="2" strokeDasharray="5 7"/>
        </g>;
      })}
      <Folder x={mix(640,386,split)} name={frame < splitAt ? '共享目录' : '我的目录'}
        entry={frame < splitAt ? shared : mine}/>
      {split > 0.7 && <Folder x={mix(640,894,split)} name="同事的目录" entry={theirs}
        opacity={ease(frame,splitAt+16,splitAt+24)}/>}
      {saves.map(event=><Write key={event.start} event={event} frame={frame}/>)}
    </Stage>
    {withAudio && <>
    <Music duration={foldersLength} pulseAt={f=>ease(f,204,225)}/>
    {saves.map(s=><Cue key={s.end} frame={s.end} file="confirmation_001.ogg" gain={0.15}/>)}
    </>}
  </>;
}
