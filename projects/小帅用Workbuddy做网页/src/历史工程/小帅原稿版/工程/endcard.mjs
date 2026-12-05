import {createCanvas} from '@napi-rs/canvas';
import {filmFont} from './type.mjs';

const W=1280,H=720,BG='#F7F4EB';
const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
export function makeBrandCard(portrait){
  const board=createCanvas(1920,1080),p=board.getContext('2d');
  p.scale(1.5,1.5);p.fillStyle=BG;p.fillRect(0,0,W,H);
  // Register the source portrait and floor to the same vanishing point.
  const s=.60,dx=640-1161*s,dy=-39;
  p.save();p.translate(dx,dy);p.scale(s,s);p.lineWidth=2.4;p.strokeStyle='rgba(69,81,69,.080)';
  for(const y of [591,604,620,644,675,718,776,857,968,1126,1341]){
    p.beginPath();p.moveTo(-1000,y);p.lineTo(3100,y);p.stroke();
  }
  p.lineWidth=1.9;
  for(let i=-14;i<=14;i++){
    const x=y=>1155+(.017+i*.168)*(y-572);
    p.beginPath();p.moveTo(x(590),590);p.lineTo(x(1500),1500);p.stroke();
  }
  // Align the transparent original to the same portrait landmarks in the supplied reference.
  p.drawImage(portrait,863.70,215.48,583.13,583.13);
  p.restore();
  const rows=[['欢迎关注王星星的魔灯',51,525,'#2D5050'],['AI、软件开发与未来思考',32,582,'#589785']];
  p.textAlign='center';p.textBaseline='alphabetic';
  for(const [line,size,y,color] of rows){p.font=filmFont(size);p.fillStyle=color;p.strokeStyle=color;p.lineWidth=size*.032;p.lineJoin='round';p.strokeText(line,640,y);p.fillText(line,640,y);}
  p.strokeStyle='#E9B94B';p.lineWidth=3;p.lineCap='round';p.beginPath();p.moveTo(515,619);p.lineTo(765,619);p.stroke();
  return board;
}

export function paintBrand(ctx,card,t,start) {
  const a=smooth((t-start)/.52);
  if(a<=0)return;
  ctx.save();ctx.globalAlpha=a;ctx.drawImage(card,0,0,W,H);ctx.restore();
}
