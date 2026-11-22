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
// Framing is expressed in the scene's original 1280 × 720 coordinates.
// Each pose has an arrival frame and a hold; the next move starts after that hold.
export const wide = {x: 640, y: 357, zoom: 1};

export function poseAt(frame, poses) {
  let previous = poses[0];
  for (const next of poses.slice(1)) {
    if (frame <= previous.hold) return previous;
    if (frame < next.at) {
      const p = ease(frame, previous.hold, next.at);
      return {
        x: mix(previous.x, next.x, p),
        y: mix(previous.y, next.y, p),
        zoom: previous.zoom * (next.zoom / previous.zoom) ** p,
      };
    }
    previous = next;
  }
  return previous;
}

export function Stage({title, note, frame, poses, caption, captionColor = ink, children}) {
  const camera = poseAt(frame, poses);
  // Keep picture motion independent from the subtitle baseline.
  const viewHeight = 623;
  const view = [
    camera.x - 640 / camera.zoom, camera.y - viewHeight / (2 * camera.zoom),
    1280 / camera.zoom, viewHeight / camera.zoom,
  ].join(' ');
  return <AbsoluteFill style={{background: '#f3f1ea'}}>
    <svg viewBox="0 0 1280 720" style={{fontFamily: '"PingFang SC","Heiti SC","Noto Sans CJK SC",sans-serif'}}>
      <rect width="1280" height="720" fill="#f3f1ea"/>
      <svg x="0" y="0" width="1280" height={viewHeight} viewBox={view} overflow="hidden">
        <g opacity={1 - ease(frame, poses[0].hold, poses[1].at)}>
          <Label x={64} y={124} size={38} weight={650}>{title}</Label>
          <Label x={1216} y={121} align="end" size={22} fill="#536966">{note}</Label>
        </g>
        {children}
      </svg>
      <Label x={640} y={674} size={26} align="middle" fill={captionColor}>{caption}</Label>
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
