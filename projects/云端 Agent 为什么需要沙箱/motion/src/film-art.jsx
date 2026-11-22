import React from 'react';
import {Icon, Label, ease, ink, mix, orange, teal} from './stage';

export {Icon, Label, ease, ink, mix, orange, teal};
export const paper = '#f3f1ea';
export const soft = '#e1ebe2';
export const muted = '#4d6963';
export const face = '#fffef9';
export const font = '"PingFang SC","Heiti SC",sans-serif';
export function Plate({x,y,w,h,fill=face,stroke='#acbeb3',rx=18,children}) {
  return <g transform={`translate(${x},${y})`}>
    <rect width={w} height={h} rx={rx} fill={fill} stroke={stroke} strokeWidth={2}/>{children}
  </g>;
}
export function Txt({x=0,y=0,size=28,fill=ink,weight=550,align='start',children}) {
  return <Label {...{x,y,size,fill,weight,align}}>{children}</Label>;
}
export function Chip({x,y,text,on=false,w=104}) {
  return <g><rect x={x} y={y} width={w} height={38} rx={18} fill={on ? teal : '#e4eae2'}/>
    <Txt x={x+w/2} y={y+27} size={22} align="middle" fill={on?'white':ink}>{text}</Txt></g>;
}
export function FileSlip({x,y,name='销售看板',color=teal,scale=1}) {
  return <g transform={`translate(${x} ${y}) scale(${scale})`}>
    <path d="M0 0 H129 L155 26 V80 H0 Z" fill={face} stroke={color} strokeWidth="3"/>
    <path d="M128 1 V27 H154" fill="none" stroke={color} strokeWidth="2"/>
    <Txt x={13} y={58} size={25} fill={color} weight={650}>{name}</Txt></g>;
}
// Paint the trail from the sender and carry a single packet along it.
export function Trip({x1,y1,x2,y2,p,label,color=teal}) {
  const x=mix(x1,x2,p), y=mix(y1,y2,p);
  return <g>
    <path d={`M${x1} ${y1} L${x2} ${y2}`} fill="none" stroke="#a7bbb0" strokeDasharray="7 8" strokeWidth="3"/>
    <path d={`M${x1} ${y1} L${x} ${y}`} fill="none" stroke={color} strokeWidth="4"/>
    {p>.05 && <path transform={`translate(${x} ${y}) rotate(${Math.atan2(y2-y1,x2-x1)*180/Math.PI})`}
      d="M-13 -7 L0 0 L-13 7" fill="none" stroke={color} strokeWidth="4" strokeLinejoin="round"/>}
    {p>0 && p<1 && <g><circle cx={x} cy={y} r={9} fill={color}/>
      {label && <Txt x={x} y={y-19} align="middle" size={23} fill={color}>{label}</Txt>}</g>}
  </g>;
}
export function Bars({x=0,y=0,filtered=false,south=false,scale=1,appear=1}) {
  const entries=[['华东',12,teal],['华北',8,'#829796'],['华南',9,'#bd7954']];
  return <g transform={`translate(${x} ${y}) scale(${scale})`}>
    {entries.slice(0,south?3:filtered?1:2).map(([label,n,c],i)=><g key={label}>
      <Txt x={0} y={26+i*44} size={22}>{label}</Txt>
      <rect x={60} y={6+i*44} width={n*12*appear} height={23} rx={4} fill={c}/>
      <Txt x={69+n*12*appear} y={26+i*44} size={22}>{n}</Txt>
    </g>)}</g>;
}
export function Camera({u,keys,children}) {
  // Each key is [cue time, centre X, centre Y, scale]. Equal poses create holds.
  const next=keys.findIndex(k=>k[0]>u);
  const a=keys[next<0?keys.length-1:Math.max(next-1,0)];
  const b=next<0?a:keys[next];
  const p=a===b?0:ease(u,a[0],b[0]);
  const z=a[3]*(b[3]/a[3])**p;
  const w=1280/z, h=508/z;
  const view=[mix(a[1],b[1],p)-w/2,mix(a[2],b[2],p)-h/2,w,h].join(' ');
  return <svg y="103" width="1280" height="508" viewBox={view} overflow="hidden">{children}</svg>;
}
export const wide = [640,357,1];
