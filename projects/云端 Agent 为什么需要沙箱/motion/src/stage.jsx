import React from 'react';
import {AbsoluteFill, Audio, Easing, interpolate, Sequence, staticFile} from 'remotion';

export const ink = '#182e32';
export const teal = '#09675c';
export const orange = '#bc5234';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
export const ease = (frame, a, b) => interpolate(frame, [a, b], [0, 1], {
  ...clamp, easing: Easing.bezier(0.42, 0, 0.22, 1),
});
export const mix = (a, b, value) => a + (b - a) * value;

export function Label({x, y, size = 26, fill = ink, weight = 500, align = 'start', children}) {
  return <text x={x} y={y} fontSize={size} fontWeight={weight} fill={fill} textAnchor={align}>{children}</text>;
}
export function Icon({name, x, y, size = 36}) {
  return <image href={staticFile('icons/' + name + '.svg')} x={x} y={y} width={size} height={size}/>;
}
export function Stage({title, note, children}) {
  return <AbsoluteFill style={{background: '#f3f1ea'}}>
    <svg viewBox="0 0 1280 720" style={{fontFamily: '"PingFang SC","Heiti SC","Noto Sans CJK SC",sans-serif'}}>
      <rect width="1280" height="720" fill="#f3f1ea"/>
      <Label x={64} y={83} size={42} weight={650}>{title}</Label>
      <Label x={1216} y={80} align="end" size={23} fill="#536966">{note}</Label>
      <path d="M64 116 H1216" stroke="#bcc5bc" strokeWidth="2"/>
      {children}
    </svg>
  </AbsoluteFill>;
}
export function Cue({frame, file = 'click_001.ogg', gain = 0.22}) {
  return <Sequence from={frame} durationInFrames={24}>
    <Audio src={staticFile('sound/' + file)} volume={gain}/>
  </Sequence>;
}
export function Music({duration, pulseAt}) {
  const tail = f => 1 - ease(f, duration - 24, duration - 1);
  return <>
    <Audio src={staticFile('sound/持续音.wav')} volume={f => 0.29 * tail(f)}/>
    <Audio src={staticFile('sound/拨奏.wav')} volume={f => 0.26 * pulseAt(f) * tail(f)}/>
  </>;
}
