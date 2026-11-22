import React from 'react';
import {Bars, Camera, Chip, FileSlip, Icon, Plate, Trip, Txt, ease, face, mix, muted, orange, soft, teal, wide} from './film-art';

export function Boundary({u}) {
  const rules=['可写文件　项目目录','可访问服务　销售系统','内存上限　已设置'];
  const keys=[[0,375,385,1.32],[1.2,...wide],[7,...wide],[9,...wide],[10.5,643,365,1.13],
    [11.6,681,365,1.10],[12.55,681,365,1.10],[13.25,...wide],[15,...wide]];
  return <Camera u={u} keys={keys}>
    {u<7 ? <>
      <Plate x={149} y={169} w={982} h={355} fill="#e4eee1" stroke={teal}>
        <Txt x={32} y={59} size={33} weight={680}>{u>=5?'轻量虚拟机中的沙箱':'任务的沙箱'}</Txt>
        <Plate x={42} y={95} w={350} h={199}>
          <Icon name="panels-top-left" x={26} y={25} size={46}/><Txt x={89} y={59}>浏览器</Txt>
          <Icon name="terminal" x={26} y={103} size={46}/><Txt x={89} y={135}>运行代码</Txt>
        </Plate>
        {rules.map((name,i)=><g key={name} opacity={ease(u,i===2?4:3+i*.33,i===2?4.4:3.25+i*.33)}>
          <rect x="431" y={98+i*64} width="487" height="51" rx="8" fill={face}/>
          <Txt x={458} y={133+i*64} size={26}>{name}</Txt></g>)}
      </Plate>
    </>:<>
      <Plate x={83} y={168} w={669} h={358} fill="#e4eee1" stroke={teal}>
        <Txt x={29} y={53} size={30}>{u<8?'云端任务':u<14?'本机任务':'我的任务'}的可写范围</Txt>
        <Icon name="terminal" x={33} y={123} size={63}/>
        <Txt x={28} y={231} size={23}>写入网页</Txt>
        <Icon name="folder" x={405} y={107} size={77}/>
        <Txt x={443} y={232} size={26} align="middle">项目目录</Txt>
        {u>=10.46 && <FileSlip x={363} y={251} scale={.76}/>}
      </Plate>
      <Trip x1={218} y1={322} x2={487} y2={322} p={ease(u,9.75,10.46)}/>
      <Plate x={859} y={245} w={322} h={206} fill="#eee9df"><Icon name="folder" x={30} y={30} size={60}/>
        <Txt x={29} y={123} size={27}>另一客户的目录</Txt>
        <Txt x={29} y={169} size={24} fill={muted}>未授权写入</Txt></Plate>
      {u>=11 && <><Trip x1={554} y1={416} x2={748} y2={416} p={ease(u,11.2,12.05)} color={orange}/>
        {u>=12.05 && <g><circle cx="750" cy="416" r="16" fill={orange}/>
          <path d="M741 416 h18" stroke="white" strokeWidth="4"/>
          <Txt x={741} y={484} size={26} align="end" fill={orange}>写入被拦下</Txt></g>}</>}
    </>}
  </Camera>;
}

export function Deployment({u}) {
  const inside=ease(u,9.12,9.9);
  const runner=mix(263,703,inside);
  const back=ease(u,4.53,5.12);
  const going=ease(u,4,4.50);
  const selected=u>=4.46 && (u<9.2 || u>=10.52);
  const keys=[[0,...wide],[3,...wide],[5.3,...wide],[6.6,620,352,1.06],
    [8.1,864,345,1.30],[8.8,...wide],[10.6,...wide],[13,...wide]];
  return <Camera u={u} keys={keys}>
    <Plate x={71} y={170} w={402} h={363} fill="#eee9df"><Icon name="server" x={25} y={23} size={45}/>
      <Txt x={82} y={59} size={30}>外部服务端</Txt>
      {inside>.85 && <><Txt x={32} y={171} size={28}>启动环境 · 授权</Txt>
        <Txt x={32} y={240} size={27} fill={u>=12?teal:muted}>{u>=12?'使用结束，回收环境':'负责环境的生命周期'}</Txt></>}
    </Plate>
    <Plate x={528} y={170} w={680} h={363} fill="#e0ebdf" stroke={teal}>
      <Txt x={31} y={58} size={30}>任务沙箱</Txt>
      <Plate x={361} y={77} w={285} h={221}>
        <Icon name="panels-top-left" x={18} y={17} size={34}/><Txt x={64} y={45} size={24}>销售网页</Txt>
        <Chip x={22} y={61} text="华东" on={selected}/><Bars x={22} y={119} scale={.85} filtered={selected}/>
      </Plate>
      {u>=6 && <Txt x={504} y={334} size={23} align="middle" fill={muted}>工具负责实际操作</Txt>}
    </Plate>
    <g transform={`translate(${runner} 348)`}>
      <rect x="-151" y="-88" width="302" height="160" rx="12" fill={face} stroke={teal} strokeWidth="3"/>
      <Txt y={-32} align="middle" size={30} weight={670}>Agent 程序</Txt>
      <Txt y={18} align="middle" size={24}>{u>=10?'读表 → 检查 → 修改':'组织下一轮'}</Txt>
      <Txt y={54} align="middle" size={19} fill={muted}>{inside>.85?'在沙箱里调用模型':'调用模型，决定下一步'}</Txt>
    </g>
    {u>=3 && u<9.15 && <>
      <Trip x1={416} y1={307} x2={888} y2={307} p={going} label="点华东"/>
      <Trip x1={888} y1={393} x2={416} y2={393} p={back} label="只剩华东"/>
      {u>=5.14 && <Txt x={648} y={439} size={23} align="middle" fill={teal}>实际结果已返回</Txt>}
    </>}
    {inside>.98 && <Trip x1={854} y1={350} x2={889} y2={350} p={ease(u,10,10.4)}/>}
  </Camera>;
}
