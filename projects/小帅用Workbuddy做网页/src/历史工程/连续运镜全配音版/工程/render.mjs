import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {once} from 'node:events';
import {spawn} from 'node:child_process';
import {createCanvas, loadImage, GlobalFonts} from '@napi-rs/canvas';
import {rr} from './ink.mjs';
import {drawSalesFile} from './props.mjs';
import {desk, setPortrait, transitionPose as deskPose} from './desk.mjs';
import * as isolationModule from './isolation.mjs';
import * as accessModule from './access.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const filmDir = path.join(here, '..');
const output = path.join(here, '画面');
const args=process.argv.slice(2);
const mode=args.shift();
fs.mkdirSync(output, {recursive:true});
GlobalFonts.registerFromPath('/System/Library/Fonts/Hiragino Sans GB.ttc','Film Sans');
GlobalFonts.registerFromPath('/System/Library/Fonts/Menlo.ttc','Film Mono');
GlobalFonts.registerFromPath('/System/Library/Fonts/Avenir Next.ttc','Film Latin');

const seconds = str => {
  const [h,m,s] = str.replace(',','.').split(':').map(Number);
  return h*3600 + m*60 + s;
};
const caps = mode==='boards'?[]:fs.readFileSync(path.join(filmDir, '字幕.srt'), 'utf8').trim().split(/\r?\n\s*\r?\n/).map(block=>{
  const [,time,...lines]=block.split(/\r?\n/);
  const [a,b]=time.split(' --> ').map(seconds);
  return {a,b,line:lines.join('')};
});
const FPS = 50, scale = 1.5, width = 1920, height = 1080;
const canvas=createCanvas(width,height);
const g=canvas.getContext('2d',{alpha:false});
const subtitles = new Map();
const clock = mode==='boards'?[]:JSON.parse(fs.readFileSync(path.join(here,'运镜时钟.json'),'utf8')).pairs;
const portrait=await loadImage(path.join(filmDir,'素材','小帅全身.png'));
setPortrait(portrait);
const paper='#F7F4EB';
const stages={desk:{draw:desk,pose:deskPose},isolation:{draw:isolationModule.isolation,pose:isolationModule.transitionPose},access:{draw:accessModule.access,pose:accessModule.transitionPose}};
// Each window starts and ends while the actual prop is still on its native stage.
const joins=[
  {start:100.54,cut:102.10,end:103.32,from:'desk',to:'isolation',lift:22,dir:1},
  {start:196.45,cut:197.94,end:199.14,from:'isolation',to:'access',lift:33,dir:1},
  {start:271.41,cut:272.98,end:274.23,from:'access',to:'desk',lift:32,dir:-1},
];
const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*x*(10+x*(-15+6*x));};
const lerp=(a,b,u)=>a+(b-a)*u;
const plate=createCanvas(width,height),pg=plate.getContext('2d');
function clearScene(ctx){
  ctx.setTransform(scale,0,0,scale,0,0); ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';
  ctx.lineJoin='round';ctx.lineCap='round';ctx.fillStyle=paper;ctx.fillRect(0,0,1280,720);
}
function plateAt(stage,t,dx,edge,feather){
  if(Math.abs(dx)>=1279.95)return;
  clearScene(pg);pg.save();stages[stage].draw(pg,t,{skipAnchor:true});pg.restore();
  // Feather only the travelling edge. Objects away from that edge keep their solid
  // silhouettes while the camera moves past the old work surface into the new one.
  if(feather>.03){
    const distance=215*feather;
    const gradient=pg.createLinearGradient(edge==='left'?0:1280,0,edge==='left'?distance:1280-distance,0);
    gradient.addColorStop(0,'#fff');gradient.addColorStop(1,'rgba(255,255,255,0)');
    pg.save();pg.globalCompositeOperation='destination-out';pg.fillStyle=gradient;
    pg.fillRect(edge==='left'?0:1280-distance,0,distance,720);pg.restore();
  }
  g.drawImage(plate,dx,0,1280,720);
}
function poseForJoin(j,t) {
  const sourceT=Math.min(t,j.cut-.0001), destT=Math.max(t,j.cut);
  const p=stages[j.from].pose(sourceT),q=stages[j.to].pose(destT);
  const u=smooth((t-j.start)/(j.end-j.start));
  const arch=Math.sin(Math.PI*u);
  const x=lerp(p.x,q.x,u), y=lerp(p.y,q.y,u)-j.lift*arch;
  return {x,y,s:Math.exp(lerp(Math.log(p.s),Math.log(q.s),u))*(1+.63*arch),angle:lerp(p.angle??0,q.angle??0,u),u,sourceT,destT};
}
function handoff(j,t) {
  // The page is drawn once on top of the two settings; its outline and print
  // stay completely opaque while the location around it changes.
  const {x,y,s,angle,u,sourceT,destT}=poseForJoin(j,t);
  const feather=Math.sin(Math.PI*u)**.6;
  plateAt(j.from,sourceT,-j.dir*1280*u,j.dir===1?'right':'left',feather);
  plateAt(j.to,destT,j.dir*1280*(1-u),j.dir===1?'left':'right',feather);
  drawSalesFile(g,x,y,s,angle);
}
function originalTime(s) {
  let lo=0,hi=clock.length-1;
  while(hi-lo>1){const m=(lo+hi)>>1;if(clock[m][0]<=s)lo=m;else hi=m;}
  const [a,b]=clock[lo], [c,d]=clock[hi];
  return b+(d-b)*Math.min(1,Math.max(0,(s-a)/(c-a)));
}
async function drawAt(actual, virtual=false) {
  const t=virtual?actual:originalTime(actual);
  const name=t<102.10 || t>=272.98 ? 'desk' : t<197.94 ? 'isolation':'access';
  clearScene(g);
  g.save();
  const join=joins.find(j=>t>=j.start&&t<=j.end);
  if(join)handoff(join,t);else stages[name].draw(g,t);
  g.restore();
  const cap=!virtual&&caps.find(c=>actual>=c.a&&actual<c.b);
  if (cap) {
    if(!subtitles.has(cap.line)) {
      const sub=createCanvas(width,102), pen=sub.getContext('2d');
      pen.scale(scale,scale); pen.font='600 25px "Film Sans", sans-serif';
      let w=pen.measureText(cap.line).width;
      if(w>1160){const f=Math.floor(25*1160/w);pen.font='600 '+f+'px "Film Sans", sans-serif';w=pen.measureText(cap.line).width;}
      rr(pen,(1280-w)/2-16,8,w+32,42,18,'rgba(25,30,47,.91)');
      pen.fillStyle='#FFFEF9';pen.textAlign='center';pen.textBaseline='middle';
      pen.fillText(cap.line,640,30);subtitles.set(cap.line,sub);
    }
    g.setTransform(1,0,0,1,0,0);g.drawImage(subtitles.get(cap.line),0,976);
  }
}
if(mode==='page-check') {
  const dir=path.join(output,'交接核对');fs.mkdirSync(dir,{recursive:true});
  const target=createCanvas(width,height),pen=target.getContext('2d');
  const tests=[];
  for(const j of joins)for(const f of [0,.18,.37,.50,.67,.86,1]){
    const t=lerp(j.start,j.end,f);
    const k=clock.findIndex(pair=>pair[1]>t);
    const [a,b]=clock[k-1],[c,e]=clock[k];
    const n=Math.round(lerp(a,c,(t-b)/(e-b))*FPS);
    const sample=originalTime(n/FPS);
    const {x,y,s,angle}=poseForJoin(j,sample);
    pen.setTransform(1,0,0,1,0,0);pen.clearRect(0,0,width,height);pen.scale(scale,scale);
    pen.lineJoin='round';pen.lineCap='round';drawSalesFile(pen,x,y,s,angle);
    const filename=n+'.png';
    fs.writeFileSync(path.join(dir,filename),await target.encode('png'));
    tests.push({frame:n,virtual:sample,join:j.cut,filename,x,y,s});
  }
  fs.writeFileSync(path.join(dir,'实际位置.json'),JSON.stringify(tests));
} else if(mode==='subtitle-check') {
  const dir=path.join(output,'字幕核对');fs.mkdirSync(dir,{recursive:true});
  const strip=createCanvas(width,72),ink=strip.getContext('2d');
  for(const cap of caps) {
    const n=Math.round((cap.a+cap.b)*FPS/2);await drawAt(n/FPS);
    ink.drawImage(canvas,0,982,width,72,0,0,width,72);
    fs.writeFileSync(path.join(dir,n+'.png'),await strip.encode('png'));
  }
} else if(mode==='stills'||mode==='boards') {
  for (const str of args) {
    const t=Number(str);await drawAt(t,mode==='boards');
    fs.writeFileSync(path.join(output,(mode==='boards'?'v-':'')+t.toFixed(3)+'.jpg'),await canvas.encode('jpeg',92));
  }
} else if(mode==='clip') {
  const [start,end,file]=args;
  const first=Math.round(+start*FPS), last=Math.round(+end*FPS);
  const encoder=spawn('ffmpeg',['-nostdin','-hide_banner','-loglevel','error','-y',
    '-f','rawvideo','-pixel_format','rgba','-video_size',width+'x'+height,'-framerate',String(FPS),'-i','pipe:0',
    '-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-threads','3',
    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-g','100',
    '-video_track_timescale','50000','-movflags','+faststart',file],{stdio:['pipe','ignore','inherit']});
  const closed=once(encoder,'close');
  for(let n=first;n<last;n++){
    await drawAt(n/FPS);
    if(!encoder.stdin.write(canvas.data())) await once(encoder.stdin,'drain');
  }
  encoder.stdin.end();
  const [code]=await closed;if(code!==0) throw Error('encoder exit '+code);
} else throw Error('use stills <seconds...> or clip <start> <end> <output>');
