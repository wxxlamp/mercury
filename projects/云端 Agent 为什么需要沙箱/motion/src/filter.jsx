import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {Cue, Icon, Label, Music, ease, ink, mix, poseAt, teal} from './stage';

const fps = 30;
const at = seconds => Math.round(seconds * fps);
export const filterLength = at(50);
const firstClick = at(20);
const secondClick = at(33);
const muted = '#465b58';
const rounds = [
  {start: 0, send: 4, sent: 6, back: 9, received: 11, title: '读销售表',
    request: '读一下销售表的表头', result: '列名是：地区、月份、销量'},
  {start: 14, send: 16, sent: 18, back: 23, received: 25, title: '试用网页',
    request: '打开写好的网页，点「华东」', result: '选了华东，还看得到华北'},
  {start: 27.5, send: 29, sent: 31, back: 36, received: 38, title: '改好再试',
    request: '换上改好的网页，再点「华东」', result: '只剩华东，销量是 12'},
];
// The moving viewport lies between the fixed title and caption. Each return
// to the model begins only after the camera has settled on the whole circuit.
const wide = {x: 640, y: 357, zoom: 1};
const tableShot = {x: 900, y: 350, zoom: 1.62};
const chartShot = {x: 910, y: 350, zoom: 1.80};
const poses = [
  {...wide, at: 0, hold: at(6)},
  {...tableShot, at: at(7), hold: at(8)},
  {...wide, at: at(rounds[0].back), hold: at(rounds[1].sent)},
  {...chartShot, at: firstClick-8, hold: at(21.8)},
  {...wide, at: at(rounds[1].back), hold: at(rounds[2].sent)},
  {...chartShot, at: secondClick-8, hold: at(34.8)},
  {...wide, at: at(rounds[2].back), hold: filterLength},
];
const narration = [
  [0, '拿到一张销售表，要把它做成能按地区筛选的网页。'],
  [4, '模型先请程序帮忙：看看表里有哪几列。'],
  [7, '程序打开销售表，读出第一行。'],
  [9, '程序把读到的三个列名送回模型。'],
  [11, '知道列名，模型就能按这些列写网页了。'],
  [16, '模型写好网页，请程序实际点一下「华东」。'],
  [20, '留意第二根柱子：选了华东，华北怎么还在？'],
  [23, '程序把它看到的问题带回去。'],
  [25, '模型看到华北还在，才知道要改地区筛选。'],
  [29, '模型改好筛选条件，请程序再试一次。'],
  [33, '这次华北消失了，留下的华东仍然是 12。'],
  [36, '程序把这次看到的结果也送回模型。'],
  [38, '模型核对结果：筛选能用了，任务完成。'],
  [41, '模型想下一步，程序动手，再把结果带回来。这一来一回就是一轮。'],
  [46, 'ReAct 讲的就是怎样在这样的循环里，交替推理和行动。'],
];
const decisions = [
  [0, '要做地区筛选，', '先看看表里有什么。'],
  [11, '表里有地区和销量。', '可以动手写网页了。'],
  [14, '网页写好了。', '点一下华东，试试看。'],
  [25, '华北怎么还在？', '得改地区筛选。'],
  [27.5, '筛选条件改好了。', '再试一次华东。'],
  [38, '只剩华东了。', '筛选正确，可以交付。'],
];
const current = (events, seconds) => events.filter(([time]) => seconds >= time).at(-1);

const lanes = {
  send: {d: 'M272 222 V207 Q272 179 300 179 H981 Q1009 179 1009 207 V222',
    tip: 'M1000 211 L1009 222 L1018 211', chevron: 'M633 168 L646 179 L633 190', y: 152},
  back: {d: 'M1009 474 V500 Q1009 528 981 528 H300 Q272 528 272 500 V474',
    tip: 'M263 486 L272 475 L281 486', chevron: 'M647 517 L634 528 L647 539', y: 578},
};

function Lane({direction, seconds, start, end, text, color, recap}) {
  const {d, tip, chevron, y} = lanes[direction];
  const progress = ease(seconds, start, end);
  const visible = seconds >= start || recap;
  const routeColor = visible ? color : '#98a9a2';
  return <g>
    <path d={d} fill="none" stroke="#bbc9c2" strokeWidth="5"/>
    {visible && <path d={d} fill="none" stroke={color} strokeWidth="6" pathLength="1"
      strokeDasharray="1 1" strokeDashoffset={recap ? 0 : 1-progress} strokeLinecap="round"/>}
    {progress > 0 && progress < 1 && !recap &&
      <path d={d} fill="none" stroke={ink} strokeWidth="14" pathLength="1"
        strokeDasharray="0.001 2" strokeDashoffset={-progress} strokeLinecap="round"/>}
    {[tip, chevron].map(shape => <path key={shape} d={shape} fill="none" stroke={routeColor}
      strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>)}
    <Label x={640} y={y} size={30} weight={620} align="middle" fill={visible ? color : muted}>
      {visible ? text : direction === 'send' ? '把要做的事交给程序' : '把看到的结果带回模型'}
    </Label>
  </g>;
}

function Role({x, title, subtitle, active, children}) {
  return <g>
    <rect x={x} y="226" width="424" height="244" rx="17" fill="#fffef9"
      stroke={active ? teal : '#bdcbc3'} strokeWidth={active ? 4 : 2}/>
    <Label x={x+26} y={276} size={32} weight={700}>{title}</Label>
    <Label x={x+398} y={274} size={23} align="end" fill={muted}>{subtitle}</Label>
    <path d={`M${x+24} 296 h376`} stroke="#d5ded5" strokeWidth="2"/>
    {children}
  </g>;
}

const sales = [['华东', '6 月', 12], ['华北', '6 月', 8]];
function SalesTable({opened}) {
  if (!opened) return <g>
    <Icon name="file-spreadsheet" x={843} y={338} size={61}/>
    <Label x={930} y={382} size={33} weight={620}>销售表</Label>
  </g>;
  return <g>
    <rect x="817" y="307" width="380" height="42" rx="5" fill="#daebe0"/>
    {[['地区','月份','销量'], ...sales].map((row,i) => row.map((value,j) =>
      <Label key={i+'-'+j} x={877+126*j} y={338+i*46} align="middle" size={25}
        weight={i === 0 ? 680 : 500}>{value}</Label>))}
  </g>;
}

function SalesChart({frame}) {
  const click = frame < at(31) ? firstClick : secondClick;
  const selected = frame >= click;
  const filtered = frame >= secondClick;
  const exit = ease(frame, secondClick, secondClick + 16);
  const aim = ease(frame, click-36, click);
  const lift = ease(frame, click+8, click+22);
  const ripple = ease(frame, click, click+14);
  return <g>
    <Label x={825} y={338} size={22} fill={muted}>地区</Label>
    <rect x="893" y="306" width="94" height="43" rx="19" fill={selected ? teal : '#e8ede6'}/>
    <Label x={940} y={337} align="middle" size={24} fill={selected ? 'white' : ink}>华东</Label>
    <Label x={1190} y={338} align="end" size={23} weight={600}>{filtered ? '华东销量' : '全国销量'}</Label>
    {sales.map(([region,,units],i) => {
      const visible = i === 0 ? 1 : 1-exit;
      const width = units * 15 * visible;
      return <g key={region} opacity={visible}>
        <Label x={825} y={386+i*47} size={23}>{region}</Label>
        <rect x="894" y={365+i*47} width={width} height="23" rx="4" fill={i ? '#819295' : teal}/>
        <Label x={906+width} y={386+i*47} size={23} weight={600}>{units}</Label>
      </g>;
    })}
    <g opacity={ease(frame,click-45,click-35) * (1-ease(frame,click+25,click+38))}>
      <Icon name="mouse-pointer-2" x={mix(1008,955,aim)+18*lift} y={mix(359,329,aim)+20*lift} size={31}/>
    </g>
    {selected && ripple < 1 && <circle cx="955" cy="329" r={4+20*ripple} fill="none" stroke={teal}
      strokeWidth="3" opacity={1-ripple}/>}
  </g>;
}

export function FilterRetry({pictureFrame, withAudio = true} = {}) {
  const localFrame = useCurrentFrame();
  const frame = pictureFrame ?? localFrame;
  const seconds = frame / fps;
  const camera = poseAt(frame, poses);
  const width = 1280 / camera.zoom;
  const height = 508 / camera.zoom;
  const view = [camera.x-width/2, camera.y-height/2, width, height].join(' ');
  const contextOpacity = 1 - ease(camera.zoom, 1, 1.23);
  const round = rounds.findLast(item => seconds >= item.start);
  const done = seconds >= 38;
  const recap = seconds >= 41;
  const [,first,second] = current(decisions, seconds);
  const [,caption] = current(narration, seconds);
  const working = seconds >= round.sent && seconds < round.back;
  const problem = round === rounds[1];
  return <>
    <AbsoluteFill style={{background:'#f3f1ea'}}>
      <svg viewBox="0 0 1280 720" style={{fontFamily:'"PingFang SC","Heiti SC",sans-serif'}}>
        <Label x={60} y={77} size={42} weight={700}>把销售表做成能按地区筛选的网页</Label>
        <path d="M60 102 H1220" stroke="#c5cfc6" strokeWidth="2"/>
        <svg y="103" width="1280" height="508" viewBox={view} overflow="hidden">
          <g opacity={contextOpacity}>
            <Lane direction="send" seconds={seconds} start={round.send} end={round.sent} color={teal}
              text={recap ? '模型决定下一步，交给程序去做' : round.request} recap={recap}/>
            <Lane direction="back" seconds={seconds} start={round.back} end={round.received} color={problem ? '#9c402c' : teal}
              text={recap ? '程序把结果带回来，模型据此决定' : round.result} recap={recap}/>
            <Role x={60} title="模型" subtitle="想下一步" active={seconds < round.send || seconds >= round.received}>
              <Label x={91} y={360} size={31} weight={620}>{first}</Label>
              <Label x={91} y={415} size={31}>{second}</Label>
            </Role>
          </g>
          <Role x={796} title="Agent 程序" subtitle="动手做" active={working}>
            {seconds < 18 ? <SalesTable opened={seconds >= 7}/> : <SalesChart frame={frame}/>}
          </Role>
          <Label x={640} y={345} size={24} align="middle" fill={muted}>
            {recap ? '这样的一来一回' : ['第一轮','第二轮','第三轮'][rounds.indexOf(round)]}
          </Label>
          <Label x={640} y={403} size={recap ? 41 : 35} align="middle" weight={700} fill={teal}>
            {recap ? 'Agent Loop' : done ? '任务完成' : round.title}
          </Label>
        </svg>
        <rect y="611" width="1280" height="109" fill="#1e3837"/>
        <Label x={640} y={678} size={29} weight={550} align="middle" fill="white">{caption}</Label>
      </svg>
    </AbsoluteFill>
    {withAudio && <>
    {[0,600,1200].map(start => <Sequence key={start} from={start} durationInFrames={Math.min(600,filterLength-start)}>
      <Music duration={filterLength-start} pulseAt={f => {
        const t = f + start;
        return ease(t,at(6),at(7)) * (1-ease(t,firstClick-8,firstClick)+ease(t,at(28),at(29)));
      }}/>
    </Sequence>)}
    <Cue frame={firstClick}/><Cue frame={secondClick}/>
    </>}
  </>;
}
