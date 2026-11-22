import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Stage, Label, Icon, Cue, Music, ease, mix, ink, teal, orange, wide} from './stage';

const firstClick = 36;
const observation = 86;
const repaired = 154;
const secondClick = 194;
const chartClose = {x: 428, y: 406, zoom: 1.70};
const poses = [
  {...wide, at: 0, hold: 6},
  {...chartClose, at: firstClick - 2, hold: observation - 10},
  {...wide, at: observation + 25, hold: repaired + 2},
  {...chartClose, at: secondClick - 2, hold: 260},
];
export const filterLength = 261;
const sales = [{region: '华东', units: 12}, {region: '华北', units: 8}];

function SalesChart({frame}) {
  const selected = frame >= firstClick;
  const filtered = frame >= secondClick;
  const exit = ease(frame, secondClick, secondClick + 16);
  return <g>
    <rect x="64" y="158" width="733" height="468" rx="18" fill="white" stroke="#bdc9bf"/>
    <Icon name="panels-top-left" x={96} y={186} size={32}/>
    <Label x={143} y={214} size={27} weight={650}>销售看板</Label>
    <path d="M96 244 H766" stroke="#d5ddd6"/>
    <Label x={100} y={299} size={23}>地区</Label>
    <rect x="171" y="261" width="104" height="53" rx="26" fill={selected ? '#eff1eb' : teal}/>
    <Label x={223} y={296} align="middle" size={24} fill={selected ? ink : 'white'}>全部</Label>
    <rect x="289" y="261" width="110" height="53" rx="26" fill={selected ? teal : '#eff1eb'}/>
    <Label x={344} y={296} align="middle" size={24} fill={selected ? 'white' : ink}>华东</Label>
    <Label x={100} y={384} size={35} weight={650}>{filtered ? '华东销量' : '全国销量'}</Label>
    {sales.map(({region, units}, index) => {
      const y = 420 + index * 80;
      const visibility = index === 1 ? 1 - exit : 1;
      const width = units * 33 * visibility;
      return <g key={region} opacity={visibility}>
        <Label x={101} y={y+31} size={23}>{region}</Label>
        <rect x={184} y={y} width={width} height="42" rx="6" fill={index ? '#91a9ab' : '#178676'}/>
        <Label x={199+width} y={y+32} size={29} weight={650}>{units}</Label>
      </g>;
    })}
    <Label x={763} y={214} align="end" size={20} fill="#60756e">同月 · 示例数据</Label>
  </g>;
}

export function FilterRetry() {
  const frame = useCurrentFrame();
  const aim = ease(frame, 5, firstClick);
  const away = ease(frame, observation, observation+22);
  const again = ease(frame, repaired+9, secondClick);
  const cursorX = mix(495, 354, aim) + 83 * away * (1-again);
  const cursorY = mix(351, 289, aim) + 57 * away * (1-again);
  const transfer = ease(frame, observation, observation + 29);
  const screenshotOpacity = ease(frame, observation-5, observation+4) * (1-ease(frame, observation+27, observation+36));
  const reviewed = frame >= observation+28;
  const result = frame >= secondClick+14;
  const activities = [
    {at: observation+28, label: '收到页面结果'},
    {at: repaired, label: '修改筛选条件'},
    {at: secondClick+14, label: '复测通过'},
  ];
  return <>
    <Stage title="点一下华东，图变了吗？" note="网页筛选 · 流程示意" frame={frame} poses={poses}
      captionColor={reviewed && !result ? orange : teal}
      caption={result ? '华东已选，图中只剩华东。' : reviewed ? '将实际结果交回模型，修正后重试。' :
        frame >= firstClick+13 ? '华东已选，图中为什么还有华北？' : '检查目标：只看华东。'}>
      <SalesChart frame={frame}/>
      <path d="M796 395 H867" stroke="#78928a" strokeDasharray="5 6" strokeWidth="2"
        opacity={ease(frame, observation-8, observation+8) * (1-ease(frame, repaired+2, repaired+20))}/>
      <rect x="865" y="158" width="351" height="468" rx="18" fill="#e4ebe0"/>
      <Icon name="terminal" x={897} y={189} size={32}/>
      <Label x={943} y={216} size={26} weight={650}>模型与程序</Label>
      <Label x={897} y={291} size={20} fill="#516a61">当前任务</Label>
      <Label x={897} y={336} size={28} weight={650}>检查地区筛选</Label>
      {activities.map(({at,label},i) => <g key={label} opacity={ease(frame,at,at+7)}>
        <circle cx="909" cy={389+i*65} r="7" fill={i === 0 ? orange : teal}/>
        <Label x={931} y={398+i*65} size={24}>{label}</Label>
      </g>)}
      <g transform={`translate(${mix(558,895,transfer)},${mix(404,386,transfer)-16*Math.sin(Math.PI*transfer)})`} opacity={screenshotOpacity}>
        <rect width="130" height="74" rx="9" fill="#fff" stroke={teal} strokeWidth="2"/>
        <rect x="12" y="16" width="78" height="13" rx="2" fill={teal}/>
        <rect x="12" y="40" width="52" height="13" rx="2" fill="#91a9ab"/>
      </g>
      <Icon name="mouse-pointer-2" x={cursorX} y={cursorY} size={42}/>
      {[firstClick,secondClick].map(at => {
        const ripple = ease(frame, at, at+14);
        return <circle key={at} cx="360" cy="296" r={8+19*ripple} fill="none" stroke={orange} strokeWidth="3"
          opacity={frame >= at ? 1-ripple : 0}/>;
      })}
    </Stage>
    <Music duration={filterLength} pulseAt={f=>1-ease(f,firstClick-6,firstClick)+ease(f,repaired,repaired+18)}/>
    <Cue frame={firstClick}/><Cue frame={secondClick}/>
  </>;
}
