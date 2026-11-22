import React from 'react';
import {Bars, Camera, Chip, FileSlip, Icon, Plate, Trip, Txt, ease, face, mix, muted, orange, teal, wide} from './film-art';

export function Recovery({u}) {
  const record=u>=6;
  const renewed=u>=4;
  const presence=1-ease(u,.54,.96)+ease(u,4,4.45);
  const keys=[[0,...wide],[1.5,784,359,1.20],[3.3,...wide],[5,704,356,1.14],[6,...wide],
    [8.1,808,351,1.24],[10.6,808,370,1.24],[11.45,...wide],[13,...wide]];
  const progress=ease(u,11.35,12.08);
  const context=1-ease(u,7.4,8.1)+ease(u,10.65,11.45);
  return <Camera u={u} keys={keys}>
    <g opacity={presence*context}><Plate x={79} y={190} w={434} h={307} stroke={teal} fill="#e1edde">
      <Txt x={30} y={59} size={30}>{renewed?'新沙箱':'昨天的沙箱'}</Txt>
      <Icon name="panels-top-left" x={32} y={100} size={52}/>
      <Txt x={99} y={139} size={25}>{record?'继续检查销售网页':'销售网页'}</Txt>
      <Chip x={32} y={192} text="华东" on={u<12}/>
      {(u>=5 && !record || u>=12) && <Chip x={149} y={192} text="华南" on={u>=12}/>}
      {u>=12 && <Txt x={34} y={268} size={24} fill={teal}>从华南开始测试</Txt>}
    </Plate></g>
    {presence<.1 && <Txt x={288} y={363} align="middle" size={29} fill={muted}>旧沙箱已回收</Txt>}
    <Plate x={725} y={167} w={468} h={352} fill={face}>
      <Icon name="folder" x={29} y={26} size={53}/><Txt x={99} y={67} size={31}>独立工作目录</Txt>
      {record ? <>
        <Txt x={31} y={127} size={25} weight={650}>{u>=8?'检查点 · checkpoint':'保存任务进度'}</Txt>
        {['网页已保存','华东已测试','下一步测试华南'].map((text,i)=><g key={text} opacity={ease(u,7+i*.65,7.3+i*.65)}>
          <circle cx="51" cy={172+i*58} r="9" fill={i===2?orange:teal}/>
          <Txt x={80} y={181+i*58} size={26} fill={i===2?orange:muted}>{text}</Txt></g>)}
      </>:<><FileSlip x={35} y={110}/><Txt x={33} y={249} size={26}>网页和代码单独保存</Txt>
        <Txt x={34} y={297} size={23} fill={muted}>{u<1?'今天保存':'第二天仍然保留'}</Txt></>}
    </Plate>
    {renewed && <Trip x1={724} y1={351} x2={516} y2={351}
      p={record?progress:ease(u,4.12,4.7)} label={record?'进度':'接上目录'}/>}
  </Camera>;
}

export function Credentials({u}) {
  const gateway=u>=6;
  const keys=[[0,...wide],[3.8,...wide],[4.65,642,358,1.30],[5.55,642,358,1.30],[6,...wide],
    [7.35,...wide],[8.3,666,354,1.17],[9,...wide],[10,...wide]];
  const expired=u>=5.38;
  const context=1-ease(u,3.8,4.35)+ease(u,5.65,6);
  return <Camera u={u} keys={keys}>
    <g opacity={context}>
    <Plate x={56} y={226} w={292} h={244} fill="#e4eee2" stroke={teal}>
      <Icon name="panels-top-left" x={28} y={32} size={52}/><Txt x={96} y={71} size={30}>沙箱</Txt>
      <Txt x={26} y={145} size={26}>销售看板</Txt>
      <Txt x={26} y={196} size={23} fill={muted}>读取今天的销量</Txt>
    </Plate>
    <Plate x={932} y={226} w={291} h={244}><Icon name="database" x={26} y={32} size={48}/>
      <Txt x={86} y={70} size={28}>业务系统</Txt>
      <Txt x={27} y={145} size={27}>销售表</Txt>
      <Txt x={27} y={196} size={23} fill={teal}>{u>=9.42?'已接到读取请求':'今日地区销量'}</Txt>
    </Plate>
    </g>
    {u<4 ? <Trip x1={349} y1={352} x2={932} y2={352} p={.47*ease(u,2.1,2.7)} label="请求读表"/>:
    <><Trip x1={350} y1={349} x2={465} y2={349} p={gateway?ease(u,7,7.6):1}/>
      <Plate x={465} y={209} w={353} h={282} fill={expired&&!gateway?'#e9e6de':face} stroke={gateway?teal:'#ba9d6e'}>
        <Icon name={gateway?'shield-check':'clock-3'} x={25} y={29} size={49}/>
        <Txt x={88} y={65} size={29}>{gateway?'沙箱外的网关':'临时通行证'}</Txt>
        <Txt x={27} y={132} size={26}>{gateway?(u>=8.22?'身份与目标已核对':'核对身份与目标'):'权限：只读销售表'}</Txt>
        <Txt x={27} y={193} size={25} fill={expired&&!gateway?orange:teal}>
          {gateway?(u>=8.71?'凭证已附在请求上':'密钥保存在这里'):expired?'已到期 · 失效':'在有效期内'}
        </Txt>
        {gateway && <Icon name="key-round" x={29} y={215} size={38}/>}
      </Plate>
      <Trip x1={818} y1={348} x2={931} y2={348}
        p={gateway?ease(u,9,9.42):expired?0:ease(u,4.62,4.87)} color={gateway||!expired?teal:orange}/>
    </>}
  </Camera>;
}
