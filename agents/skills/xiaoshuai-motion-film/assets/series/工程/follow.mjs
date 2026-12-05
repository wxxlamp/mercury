import {cue,lerp,withView} from './ink.mjs';
export {createCameraPath, holdCamera, createHandoff} from './motion-path.mjs';

// Stop at each key. Use createCameraPath for a continuous take through multiple keys.
// Coordinates describe the focus in world space; screen space stays 1280×720.
export function cameraAt(t,keys){
  if(!keys.length)throw Error('cameraAt needs a pose');
  const j=keys.findIndex(k=>t<k[0]);
  if(j===0)return keys[0].slice(1);
  if(j<0)return keys.at(-1).slice(1);
  const [a,x,y,z]=keys[j-1],[b,nx,ny,nz]=keys[j],u=cue(t,a,b);
  return [lerp(x,nx,u),lerp(y,ny,u),z*Math.pow(nz/z,u)];
}
export function world(ctx,[x,y,zoom],draw){
  withView(ctx,()=>{ctx.translate(640,350);ctx.scale(zoom,zoom);ctx.translate(-x,-y);draw();});
}
export function stillHero(ctx,portrait,footX,footY,height){
  const width=height*portrait.width/portrait.height;
  ctx.drawImage(portrait,footX-width/2,footY-height,width,height);
}
export function pointer(ctx,x,y,press=0){
  withView(ctx,()=>{ctx.translate(x,y);ctx.rotate(-.09);const s=1-.08*press;ctx.scale(s,s);
    ctx.beginPath();ctx.moveTo(0,0);
    for(const [px,py] of [[2,34],[10,25],[17,37],[23,34],[16,23],[28,21]])ctx.lineTo(px,py);
    ctx.closePath();ctx.strokeStyle='#F7F4EB';ctx.lineWidth=3;ctx.stroke();ctx.fillStyle='#253941';ctx.fill();
  });
}

