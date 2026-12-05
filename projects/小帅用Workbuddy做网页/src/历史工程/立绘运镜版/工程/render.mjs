import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {once} from 'node:events';
import {spawn} from 'node:child_process';
import {createCanvas, loadImage, GlobalFonts} from '@napi-rs/canvas';
import {rr} from './ink.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const filmDir = path.join(here, '..');
const output = path.join(here, '画面');
fs.mkdirSync(output, {recursive:true});
GlobalFonts.registerFromPath('/System/Library/Fonts/Hiragino Sans GB.ttc','Film Sans');
GlobalFonts.registerFromPath('/System/Library/Fonts/Menlo.ttc','Film Mono');
GlobalFonts.registerFromPath('/System/Library/Fonts/Avenir Next.ttc','Film Latin');

const seconds = str => {
  const [h,m,s] = str.replace(',','.').split(':').map(Number);
  return h*3600 + m*60 + s;
};
const caps = fs.readFileSync(path.join(filmDir, '字幕.srt'), 'utf8').trim().split(/\r?\n\s*\r?\n/).map(block=>{
  const [,time,...lines]=block.split(/\r?\n/);
  const [a,b]=time.split(' --> ').map(seconds);
  return {a,b,line:lines.join('')};
});
const FPS = 50, scale = 1.5, width = 1920, height = 1080;
const canvas=createCanvas(width,height);
const g=canvas.getContext('2d',{alpha:false});
const subtitles = new Map();
const renderModule = {};
const clock = JSON.parse(fs.readFileSync(path.join(here,'时钟.json'),'utf8')).pairs;
const portrait=await loadImage(path.join(filmDir,'素材','小帅全身.png'));
function originalTime(s) {
  let lo=0,hi=clock.length-1;
  while(hi-lo>1){const m=(lo+hi)>>1;if(clock[m][0]<=s)lo=m;else hi=m;}
  const [a,b]=clock[lo], [c,d]=clock[hi];
  return b+(d-b)*Math.min(1,Math.max(0,(s-a)/(c-a)));
}
async function drawAt(actual) {
  const t=originalTime(actual);
  const name=t<102.10 || t>=272.98 ? 'desk' : t<197.94 ? 'isolation':'access';
  if(!renderModule[name]){
    const mod=await import('./'+name+'.mjs');
    if(name==='desk') mod.setPortrait(portrait);
    renderModule[name]=mod[name];
  }
  g.setTransform(scale,0,0,scale,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over';
  g.lineJoin='round';g.lineCap='round';g.fillStyle='#F7F3E9';g.fillRect(0,0,1280,720);
  g.save();
  renderModule[name](g,t);
  g.restore();
  const cap=caps.find(c=>actual>=c.a&&actual<c.b);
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
const args=process.argv.slice(2);
const mode=args.shift();
if(mode==='subtitle-check') {
  const dir=path.join(output,'字幕核对');fs.mkdirSync(dir,{recursive:true});
  const strip=createCanvas(width,72),ink=strip.getContext('2d');
  for(const cap of caps) {
    const n=Math.round((cap.a+cap.b)*FPS/2);await drawAt(n/FPS);
    ink.drawImage(canvas,0,982,width,72,0,0,width,72);
    fs.writeFileSync(path.join(dir,n+'.png'),await strip.encode('png'));
  }
} else if(mode==='stills') {
  for (const str of args) {
    const t=Number(str);await drawAt(t);
    fs.writeFileSync(path.join(output,t.toFixed(3)+'.jpg'),await canvas.encode('jpeg',92));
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
