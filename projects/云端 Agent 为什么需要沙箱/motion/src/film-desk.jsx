import React from 'react';
import {Bars, Camera, Chip, FileSlip, Icon, Plate, Trip, Txt, ease, face, ink, muted, orange, soft, teal, wide} from './film-art';

function Display({page,t}) {
  if (page==='off') return <rect width="500" height="251" rx="6" fill="#273738"/>;
  const pages = ['文件夹','销售表','演示文稿','销售看板'];
  return <g>
    <rect width="500" height="251" rx="6" fill={face}/>
    <rect width="500" height="47" rx="6" fill="#dce7dd"/>
    <Txt x={22} y={32} size={24} weight={650}>{pages.includes(page)?page:'WorkBuddy'}</Txt>
    {page==='文件夹' ? <g>{['六月销售表','地区汇总'].map((v,i)=><g key={v}>
      <Icon name="folder" x={42} y={81+i*62} size={40}/><Txt x={104} y={112+i*62}>{v}</Txt></g>)}</g>
    :page==='销售表'?<g>{['地区　　 月份　　 销量','华东　　 6 月　　 12','华北　　 6 月　　  8'].map((v,i)=><Txt key={v} x={50} y={99+52*i} size={26}>{v}</Txt>)}</g>
    :page==='演示文稿'?<g><Txt x={43} y={97} size={32}>本月销售</Txt><Bars x={50} y={117}/></g>
    :page==='销售看板'?<g><Chip x={30} y={60} text="地区"/><Chip x={145} y={60} text="华东" on={t>0.6}/><Bars x={43} y={126} filtered={t>0.6}/></g>
    :<g><Icon name="panels-top-left" x={40} y={89} size={50}/><Txt x={108} y={120} size={27}>{page}</Txt>
      <rect x="42" y="167" width="406" height="12" rx="6" fill={soft}/>
      <rect x="42" y="167" width={406*t} height="12" rx="6" fill={teal}/></g>}
  </g>;
}
function Desk({close,page,phone,progress=0,phoneOpacity=1,computerOpacity=1}) {
  const open=1-.965*close;
  return <g>
    <g opacity={computerOpacity}>
    <ellipse cx="837" cy="533" rx="327" ry="20" fill="#dae0d5"/>
    <path d="M560 479 H1111 L1180 520 Q1186 530 1168 533 H506 Q493 533 500 522 Z" fill="#a5b5b2" stroke="#728882" strokeWidth="3"/>
    <path d="M592 487 H1090 L1115 505 H567 Z" fill="#77908a"/>
    <g transform={`translate(0 478) scale(1 ${open}) translate(0 -478)`}>
      <rect x="559" y="180" width="554" height="305" rx="16" fill="#2c3f40"/>
      <g transform="translate(585 203)"><Display page={page} t={progress}/></g>
    </g>
    </g>
    <g opacity={phoneOpacity}>
    <ellipse cx="352" cy="535" rx="115" ry="17" fill="#dae0d5"/>
    <rect x="255" y="240" width="198" height="290" rx="24" fill="#314346"/>
    <rect x="263" y="250" width="182" height="269" rx="17" fill={face}/>
    <rect x="325" y="255" width="56" height="8" rx="4" fill="#465d5c"/>
    <Txt x={354} y={302} align="middle" size={23} weight={700}>WorkBuddy</Txt>
    {phone==='交付' ? <g><Chip x={286} y={333} w={125} text="华东" on/><Bars x={277} y={403} filtered scale={0.66}/></g>
      :<g><Icon name="file-spreadsheet" x={323} y={326} size={56}/>
        <Txt x={354} y={414} size={24} align="middle">销售表</Txt>
        <rect x="284" y="446" width="140" height="43" rx="12" fill={teal}/>
        <Txt x={354} y={476} size={22} fill="white" align="middle">{phone}</Txt></g>}
    </g>
  </g>;
}
const fold=(u,from)=>ease(u,from,from+.42);
const screen=[830,348,1.42], phone=[383,380,1.55];
export function Opening({id,u}) {
  const intro=id==='intro';
  const keys=intro?[[0,...wide],[2,...wide],[3.2,...screen],[5,...screen],[6,720,350,1.18],[8,...wide]]:
    [[0,...wide],[1.2,...phone],[2.6,...phone],[3.17,815,353,1.4],[3.7,...wide],[8,...wide]];
  const page=intro?(u<3.28?'文件夹':u<3.65?'销售表':u<4?'演示文稿':u<5.6?'销售看板':u<6.85?'正在检查网页':'销售看板'):(u<3.18?'任务已发送':'off');
  const close=intro?0:fold(u,3.27);
  const send=ease(u,1.55,1.87);
  const phoneFade=intro?1-ease(u,2,2.48)+ease(u,5.3,6.9):
    1-ease(u,2.85,3.12)+ease(u,3.32,3.7);
  const computerFade=intro?1:1-ease(u,0,0.72)+ease(u,2.65,2.95);
  return <Camera u={u} keys={keys}>
    <Desk phoneOpacity={phoneFade} computerOpacity={computerFade} close={close} page={page} phone={intro?'发起任务':u<1.55?'发送':'已发送'} progress={intro?ease(u,4,4.8):.28}/>
    {intro && u<3.2 && <Txt x={640} y={160} align="middle" size={26} fill={muted}>千问办公　／　WorkBuddy　／　Codex</Txt>}
    {!intro && u>=3.7 && <Txt x={838} y={402} align="middle" size={32} fill={muted}>电脑已关机</Txt>}
    {!intro && send>0 && send<1 && <circle cx="354" cy="467" r={9+32*send} fill="none" stroke="#fff" strokeWidth="3" opacity={1-send}/>}
  </Camera>;
}
function CloudRoute({u}) {
  const uploaded=u>=7.38, accepted=u>=7.8, dark=u>=8.25, returned=u>=9.65;
  return <g>
    <Plate x={90} y={218} w={310} h={245}><Icon name="smartphone" x={26} y={33} size={58}/>
      <Txt x={103} y={75} size={32}>派单入口</Txt>
      <Icon name="smartphone" x={26} y={94} size={39}/>
      <Icon name="laptop" x={114} y={93} size={46}/>
      {dark && <path d="M122 102 h31 v15 h-31 z" fill="#2e4241"/>}
      <rect x="217" y="96" width="30" height="38" rx="3" fill="none" stroke={ink} strokeWidth="3"/>
      {['手机','电脑','iPad'].map((name,i)=><Txt key={name} x={46+93*i} y={158} size={18} align="middle">{name}</Txt>)}
      <Txt x={27} y={195} size={25} fill={dark?orange:teal}>{returned?'手机收到销售看板':dark?'电脑已关机':uploaded?'销售表已上传':'发送销售表'}</Txt></Plate>
    <Trip x1={400} y1={290} x2={806} y2={290} p={ease(u,7,7.52)} label="销售表"/>
    <Trip x1={806} y1={412} x2={400} y2={412} p={ease(u,9.24,9.68)} label="看板"/>
    <Plate x={806} y={203} w={368} h={280} fill="#e5eee2"><Icon name="server" x={27} y={32} size={53}/>
      <Txt x={99} y={71} size={32}>服务端</Txt>
      <Txt x={28} y={133} size={27}>{accepted?'已接下任务':'等待接单'}</Txt>
      <Txt x={28} y={188} size={24} fill={muted}>{returned?'销售网页已完成':dark?'继续测试网页':accepted?'正在做销售网页':'等待销售表上传'}</Txt>
      <rect x="30" y="224" width="303" height="13" rx="6" fill="#cbd7ca"/>
      <rect x="30" y="224" width={303*ease(u,7.78,9.57)} height="13" rx="6" fill={teal}/></Plate>
  </g>;
}
export function Location({u}) {
  const cloud=u>=5;
  const keys=[[0,...wide],[1.3,...screen],[2.05,...screen],[2.65,...wide],[5,...wide],[7,...wide],[8.6,740,350,1.10],[9.9,...wide]];
  return <Camera u={u} keys={keys}>{cloud?<CloudRoute u={u}/>:<>
    <Desk phoneOpacity={1-ease(u,.15,1.0)+ease(u,2.27,2.65)} close={fold(u,2.35)} page={u<2.32?'本机正在做销售网页':'off'} phone={u<2.32?'已发送':'等待结果'} progress={.43}/>
    {u>2.7 && <Txt x={831} y={402} align="middle" size={32} fill={orange}>本机任务已停止</Txt>}
  </>}</Camera>;
}
export function Finale({u}) {
  const keys=[[0,...wide],[1.7,...wide],[2.8,...phone],[3.7,...phone],[4.5,...wide],[7,...wide]];
  return <Camera u={u} keys={keys}>{u<4.4
    ?<><Desk close={1} page="off" phone={u>=2.3?'交付':'等待结果'}/>
      {u<2.4 && <Txt x={827} y={395} size={34} align="middle">电脑已关机</Txt>}</>
    :<g>{['我的目录','同事的目录'].map((v,i)=><Plate key={v} x={140+530*i} y={224} w={463} h={263} fill={i?'#f0e8de':'#dfebde'}>
      <Icon name="folder" x={32} y={29} size={55}/><Txt x={103} y={68} size={32}>{v}</Txt>
      <FileSlip x={50} y={116} scale={1.22} color={i?orange:teal}/>
      <Txt x={335} y={181} size={32} fill={i?orange:teal}>{i?'v1':'v2'}</Txt></Plate>)}</g>}
  </Camera>;
}
