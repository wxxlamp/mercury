import {createCanvas} from '@napi-rs/canvas';
import {filmFont} from './type.mjs';
import {rr} from './ink.mjs';

export function captionStrip(cap) {
  const strip=createCanvas(1920,102),p=strip.getContext('2d');
  p.scale(1.5,1.5);
  const gap=5,inner=5;
  function arrange(size){
    p.font=filmFont(size);
    const runs=cap.runs.map(r=>({...r,width:p.measureText(r.text).width}));
    const width=runs.reduce((n,r)=>n+r.width+(r.key?2*inner:0),0)+gap*(runs.length-1);
    return {runs,width};
  }
  let size=32,layout=arrange(size);
  if(layout.width>1150){size=Math.floor(size*1150/layout.width);layout=arrange(size);}
  if(size<27)throw Error('字幕过长 '+cap.line);
  const top=7,height=45,start=(1280-layout.width)/2;

  p.textAlign='left';p.textBaseline='alphabetic';
  let x=start;
  for(const run of layout.runs){
    if(run.key){
      rr(p,x,top+5,run.width+2*inner,height-10,5,'#FFD162');
      x+=inner;
    }
    p.fillStyle='#263C3B';
    if(!run.key){p.strokeStyle='#F7F4EB';p.lineWidth=2.6;p.lineJoin='round';p.strokeText(run.text,x,top+32.1);}
    p.fillText(run.text,x,top+32.1);
    x+=run.width+(run.key?inner:0)+gap;
  }
  return strip;
}
