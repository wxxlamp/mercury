import fs from 'node:fs';
import {captionStrip} from './captions.mjs';
const caps=JSON.parse(fs.readFileSync(new URL('./字幕重点.json',import.meta.url)));
const stats=[];
for(const cap of caps){
  const strip=captionStrip(cap),img=strip.getContext('2d').getImageData(0,0,1920,102);
  let lo=1920,hi=0,marker=0;
  for(let y=0;y<102;y++)for(let x=0;x<1920;x++){
    const i=(y*1920+x)*4;const a=img.data[i+3];
    if(a>180){lo=Math.min(lo,x);hi=Math.max(hi,x);}
    if(a>230&&img.data[i]>244&&img.data[i+1]>192&&img.data[i+1]<226&&img.data[i+2]<125)marker++;
  }
  let clear=0,count=0;
  for(const y of [12,76])for(let x=lo;x<=hi;x++){count++;if(img.data[(y*1920+x)*4+3]<25)clear++;}
  if(clear/count<.86||marker<450||lo<50||hi>1870||/[，。！？；：、,.;!?]$/.test(cap.line))throw Error(JSON.stringify({line:cap.line,lo,hi,marker,clear:clear/count}));
  stats.push([clear/count,marker,lo,1919-hi]);
}
const report={字幕行数:caps.length,最小上下透明比例:Math.min(...stats.map(r=>r[0])),最少黄底像素:Math.min(...stats.map(r=>r[1])),最小左右边距:Math.min(...stats.map(r=>Math.min(r[2],r[3])))};
fs.writeFileSync(new URL('./画面/透明字幕核对.json',import.meta.url),JSON.stringify(report,null,2));
console.log(report);

