import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {createCanvas,loadImage} from '@napi-rs/canvas';
import {captionStrip} from './captions.mjs';
import {makeBrandCard,paintBrand} from './endcard.mjs';
import {drawScene} from './镜头.mjs';

const here=path.dirname(fileURLToPath(import.meta.url)), project=path.dirname(here);
const spec=JSON.parse(fs.readFileSync(path.join(here,'时间轴.json'),'utf8'));
const rate=Number(process.argv[2]??1.25),fps=50;
if(!Number.isFinite(rate)||rate<=0)throw Error('倍速必须为正数');
const mix=path.join(project,'audio','混音.wav');
const duration=Number(execFileSync('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',mix],{encoding:'utf8'}).trim());
const frames=Math.round(duration/rate*fps);
if(frames<1)throw Error('混音时长不足一帧');
if(spec.brandAt!=null&&(!Number.isFinite(spec.brandAt)||spec.brandAt<0||spec.brandAt>=duration))throw Error('片尾时间超出混音');
const board=createCanvas(1920,1080),g=board.getContext('2d',{alpha:false});
const asset=(name)=>path.join(project,'assets',name);
const media={portrait:await loadImage(asset('小帅全身.png')),asset};
const brand=makeBrandCard(await loadImage(asset('片尾头像透明原图.png')));
const captions=spec.cues.map((c,i)=>{
  if(!Number.isFinite(c.a)||!Number.isFinite(c.b)||c.a<0||c.b<=c.a||c.b>duration+.002||(i&&c.a<spec.cues[i-1].b-.001))throw Error('字幕时码 '+(i+1));
  const runs=Array.from(c.text.matchAll(/【([^【】]+)】|([^【】]+)/g),m=>({text:m[1]??m[2],key:m[1]!==undefined}));
  if(runs.map(r=>r.key?'【'+r.text+'】':r.text).join('')!==c.text)throw Error('字幕标记未闭合 '+c.text);
  const line=runs.map(r=>r.text).join('');
  if(!runs.some(r=>r.key)||/[\r\n]/.test(line)||/[，,。.!！？?；;：:、]$/.test(line))throw Error('检查字幕断句和重点词 '+line);
  return {...c,line,image:captionStrip({runs,line})};
});
if(!captions.length)throw Error('时间轴缺少字幕');
const outdir=path.join(project,'exports');fs.mkdirSync(outdir,{recursive:true});
const title='成片_'+rate+'倍速',tmp=fs.mkdtempSync(path.join(outdir,'.render-'));
function stamp(seconds){
  const ms=Math.round(seconds/rate*1000),p=(x,n=2)=>String(x).padStart(n,'0');
  return p(Math.floor(ms/3600000))+':'+p(Math.floor(ms/60000)%60)+':'+p(Math.floor(ms/1000)%60)+','+p(ms%1000,3);
}
const speedFilters=[];let remaining=rate;
while(remaining>2){speedFilters.push('atempo=2');remaining/=2;}
while(remaining<.5){speedFilters.push('atempo=0.5');remaining*=2;}
if(Math.abs(remaining-1)>1e-8)speedFilters.push('atempo='+remaining);
speedFilters.push('aresample=48000','apad','atrim=end_sample='+Math.round(frames/fps*48000),'asetpts=N/SR/TB');
const output=path.join(tmp,'film.mp4');
const ff=spawn('ffmpeg',['-nostdin','-v','error','-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate',String(fps),'-i','pipe:0','-i',mix,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709,format=yuv420p','-af',speedFilters.join(','),'-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-ar','48000','-ac','2','-b:a','192k','-movflags','+faststart',output],{stdio:['pipe','ignore','inherit']});
const done=once(ff,'close'); let i=0;
try{
  for(let n=0;n<frames;n++){
    const t=n/fps*rate;g.setTransform(1.5,0,0,1.5,0,0);g.fillStyle='#F7F4EB';g.fillRect(0,0,1280,720);
    g.lineJoin='round';g.lineCap='round';g.save();
    if(spec.brandAt==null||t<spec.brandAt+.52)await drawScene(g,t,media);
    g.restore();
    if(spec.brandAt!=null)paintBrand(g,brand,t,spec.brandAt);
    while(i<captions.length&&t>=captions[i].b)i++;
    if(i<captions.length&&t>=captions[i].a){g.setTransform(1,0,0,1,0,0);g.drawImage(captions[i].image,0,976);}
    if(!ff.stdin.write(board.data()))await once(ff.stdin,'drain');
  }
  ff.stdin.end();const [code]=await done;if(code!==0)throw Error('编码失败 '+code);
  const srt=captions.map((c,k)=>(k+1)+'\n'+stamp(c.a)+' --> '+stamp(c.b)+'\n'+c.line+'\n').join('\n');
  fs.writeFileSync(path.join(tmp,'captions.srt'),srt);
  fs.renameSync(output,path.join(outdir,title+'.mp4'));
  fs.renameSync(path.join(tmp,'captions.srt'),path.join(outdir,title+'.srt'));
  console.log(frames+' frames · '+(frames/fps).toFixed(2)+'s');
}finally{
  if(ff.exitCode==null)ff.kill();
  fs.rmSync(tmp,{recursive:true,force:true});
}

