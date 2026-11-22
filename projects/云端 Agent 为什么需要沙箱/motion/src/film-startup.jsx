import React from 'react';
import {Camera, Icon, Plate, Trip, Txt, ease, face, muted, soft, teal, wide} from './film-art';

const slots = ['空闲实例','等待任务','暂停的环境'];
export function Startup({u}) {
  const cold=u<5, image=u>=5 && u<6;
  const ready=ease(u,2,3.98);
  const keys=[[0,...wide],[2,...wide],[3.1,652,355,1.09],[4.3,652,355,1.09],[5,...wide],
    [5.5,690,353,1.13],[6.2,...wide],[7.1,...wide],[7.6,845,353,1.13],[8,...wide],
    [9,536,350,1.09],[10.6,...wide]];
  return <Camera u={u} keys={keys}>
    {cold ? <>
      <Plate x={101} y={205} w={350} h={266} fill="#e5eee2">
        <Icon name="file-spreadsheet" x={28} y={35} size={56}/>
        <Txt x={103} y={77} size={29}>新任务到达</Txt>
        <Txt x={29} y={153} size={28}>加一个华南区域</Txt>
        <Txt x={30} y={212} size={25} fill={muted}>{u>=4?'开始检查':'等待可用环境'}</Txt>
      </Plate>
      <Trip x1={452} y1={345} x2={627} y2={345} p={ease(u,1.75,2)}/>
      <Plate x={628} y={178} w={543} h={321}>
        <Txt x={31} y={58} size={31}>从头准备环境</Txt>
        {['Python 解释器','浏览器'].map((v,i)=><g key={v}>
          <Txt x={34} y={120+91*i} size={25}>{v}</Txt>
          <rect x="34" y={137+i*91} width="455" height="12" rx="5" fill={soft}/>
          <rect x="34" y={137+i*91} width={455*Math.min(1,Math.max(0,ready*2-i))} height="12" rx="5" fill={teal}/>
        </g>)}<Txt x={33} y={290} size={24} fill={teal}>{u>=4?'就绪，打开网页':'正在准备工具'}</Txt>
      </Plate></> : image ?
      <Plate x={258} y={193} w={770} h={301} stroke={teal} fill="#e2ecdf">
        <Txt x={34} y={68} size={34}>先做好环境镜像</Txt>
        {['浏览器','Python 与常用依赖'].map((v,i)=><g key={v}
          transform={`translate(0 ${(1-ease(u,5+i*.24,5.35+i*.24))*63})`}
          opacity={ease(u,5+i*.24,5.35+i*.24)}>
          <Icon name={i?'terminal':'panels-top-left'} x={46} y={105+81*i} size={45}/>
          <Txt x={114} y={140+81*i} size={29}>{v}</Txt></g>)}
      </Plate> :
      <g>{slots.map((name,i)=>{
        const allocated=i===0 && u>=6.57;
        const resumed=i===2 && u>=7.48;
        const asleep=i===1 && u>=9.55;
        const recycled=i===2 && u>=10.48;
        const status=recycled?'已回收':asleep?'休眠':resumed?'恢复使用':allocated?'已分配任务':i===2?'已暂停':'空闲待命';
        return <g key={i} opacity={recycled?.48:1}>
          <Plate x={88+i*379} y={232} w={346} h={246} fill={allocated||resumed?'#e2edde':face}>
            <Icon name={asleep?'clock-3':'server'} x={29} y={32} size={51}/>
            <Txt x={95} y={69} size={27}>{i===2?'旧环境':'干净实例 '+(i+1)}</Txt>
            <Txt x={30} y={144} size={31} fill={asleep||recycled?muted:teal}>{status}</Txt>
            <Txt x={31} y={202} size={23} fill={muted}>{recycled?'环境释放':asleep?'等下次唤醒':i===1&&u>=8?'空闲仍占资源':allocated?'检查华南选项':resumed?'接着原任务':'环境已准备'}</Txt>
          </Plate>
        </g>;
      })}</g>}
  </Camera>;
}
