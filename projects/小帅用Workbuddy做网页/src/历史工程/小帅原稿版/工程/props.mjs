import {rr,oval,txt,line,continuousRect} from './ink.mjs';
import {createCanvas} from '@napi-rs/canvas';

export const groundColor='#F7F4EB';
const ink='#263641',teal='#418274',mint='#96B9A5',pale='#E3EBDF',red='#D86B4F',sand='#EBC36D',milk='#FFFCF3';
const tau=2*Math.PI;
const limit=v=>Math.min(1,Math.max(0,v));
function at(c,x,y,k,ang,fn){c.save();c.translate(x,y);c.rotate(ang);c.scale(k,k);fn();c.restore();}
function words(c,str,x,y,n,col=ink,align='center',mono=false){
  txt(c,str,x,y,n,{fill:col,weight:600,align,base:'middle',font:mono?'Film Mono':'Film Sans'});
}
function path(c,fn,fill,stroke,width=2){c.beginPath();fn(c);if(fill){c.fillStyle=fill;c.fill();}if(stroke){c.lineWidth=width;c.strokeStyle=stroke;c.stroke();}}
function lamp(c,x,y,amount,col){
  const p=limit(amount);
  if(p>0){c.save();c.globalAlpha*=p*.25;oval(c,x,y,6+7*p,6+7*p,col);c.restore();}
  oval(c,x,y,3.5,3.5,col);
}

export function ticketMark(c,x,y,k=1,angle=0){
  at(c,x,y,k,angle,()=>{
    path(c,g=>{g.moveTo(-34,-27);g.lineTo(24,-27);g.quadraticCurveTo(28,-27,31,-23);
      g.lineTo(39,-14);g.quadraticCurveTo(41,-12,41,-8);g.lineTo(41,20);g.quadraticCurveTo(41,27,34,27);
      g.lineTo(-34,27);g.quadraticCurveTo(-41,27,-41,20);g.lineTo(-41,7);
      g.bezierCurveTo(-33,6,-33,-6,-41,-7);g.lineTo(-41,-20);g.quadraticCurveTo(-41,-27,-34,-27);g.closePath();},sand,'#9A7753',1.8);
    rr(c,-30,-20,4,40,2,red);words(c,'03',-4,1,24,ink,'center',true);
    for(let j=0;j<5;j++)rr(c,17+j*3,-2,1.5+(j%2),14,1,'#756447');
  });
}
export function loopMark(c,x,y,k=1,phase=0,opts={}){
  const rx=117,ry=56;
  at(c,x,y,k,0,()=>{
    for(const [a,b,col] of [[Math.PI,2*Math.PI,'#D78A68'],[0,Math.PI,teal]]){
      path(c,g=>g.ellipse(0,0,rx,ry,0,a,b),null,col,6);
    }
    for(const x of [-rx,rx])oval(c,x,0,5,5,milk,teal,1.9);
    const angle=phase*tau-Math.PI;
    if(opts.ticket!==false)ticketMark(c,rx*Math.cos(angle),ry*Math.sin(angle),.35,.06*Math.sin(angle));
    if(opts.label!==false)words(c,'Agent Loop',0,1,23,ink);
  });
}
export function modelMark(c,x,y,k=1,pulse=0) {
  at(c,x,y,k,0,()=>{
    for(let i=0;i<4;i++){const h=-24+i*16;line(c,-56,h,-45,h,'#839789',2.8);line(c,45,h,56,h,'#839789',2.8);}
    rr(c,-45,-46,90,92,18,'#C4DBCC','#63837B',2);
    rr(c,-36,-37,72,74,14,'#2E4D4E');
    for(let j=0;j<3;j++)path(c,g=>g.ellipse(0,0,24,8.4,j*Math.PI/3,0,tau),null,j===1?sand:'#9FD0B7',1.8);
    lamp(c,0,0,pulse,red);
  });
}
export function toolMark(c,x,y,k=1,pulse=0){
  at(c,x,y,k,0,()=>{
    rr(c,-59,-42,118,85,16,'#C1D3C5','#607F76',2.1);
    rr(c,-52,-34,104,55,10,'#2F4C4D');
    path(c,g=>{g.moveTo(-34,-20);g.lineTo(-23,-11);g.lineTo(-34,-2);},null,'#B2DCBF',3.4);
    line(c,-17,-1,3,-1,sand,3);
    for(let i=0;i<3;i++)rr(c,-43+i*12,29,7,2.5,1.3,'#779288');
    lamp(c,40,30,pulse,red);
  });
}
export function workspaceMark(c,x,y,w,h,opts={}){
  const color=opts.tint||'#82B8A7',r=Math.min(29,h*.16,w*.13);
  rr(c,x-w/2,y-h/2,w,h,r,opts.face||'rgba(118,174,148,.10)',color,2.4);
  rr(c,x-w/2+5,y-h/2+5,w-10,h-10,Math.max(2,r-4),null,'rgba(255,255,255,.82)',1.1);
  if(opts.title!==false){
    const name=opts.title||'沙箱',size=Math.min(18,h*.14),tagW=Math.max(53,name.length*size+20);
    rr(c,x-w/2+11,y-h/2+10,tagW,size+14,(size+14)/2,'#DFEADF');
    words(c,name,x-w/2+11+tagW/2,y-h/2+17+size/2,size,teal);
  }
}
function bars(c,x,y,w,h,month,progress,empty){
  for(let j=0;j<3;j++)line(c,x,y+j*h/2,x+w,y+j*h/2,'#D5DFD4',1.1);
  if(empty)return;
  const data=[2/3,1,5/6];
  data.forEach((v,j)=>{const b=h*v*limit(progress);if(!b)return;const ww=w*.13,cx=x+w*(j+.5)/3;
    rr(c,cx-ww/2,y+h-b,ww,b,Math.min(5,b*.3),j===month?red:mint);});
}
const webTargets={march:[-52,-10],refresh:[154,-83],amount:[-107,45],input:[-180,0],output:[180,0],chart:[79,35]};
export function webPoint(x,y,k,target){const p=webTargets[target];if(!p)throw Error('Unknown web target '+target);return [x+k*p[0],y+k*p[1]];}
export function webMark(c,x,y,k=1,opts={}){
  const {month=2,empty=false,progress=1,refresh=0,pending=false}=opts;
  at(c,x,y,k,0,()=>{
    rr(c,-179,-105,360,220,25,'rgba(65,84,77,.11)');
    rr(c,-180,-110,360,220,25,milk,'#ADBCB1',1.7);
    c.save();continuousRect(c,-180,-110,360,220,25);c.clip();c.fillStyle='#E9EFE4';c.fillRect(-180,-110,360,48);c.restore();
    ['#E09E87','#E3BF76','#96B9A5'].forEach((v,j)=>oval(c,-159+j*11,-87,3.5,3.5,v));
    words(c,'index.html',-113,-86,12,'#62786E','left',true);
    rr(c,139,-98,30,30,10,'#DCE8D9');
    at(c,154,-83,1,refresh*Math.PI*1.7,()=>{path(c,g=>g.arc(0,0,7,-2.8,1.8),null,teal,1.8);path(c,g=>{g.moveTo(2.5,5.5);g.lineTo(-2.2,7.5);g.lineTo(-.4,2.6);},null,teal,1.5);});
    if(opts.kind==='gallery'){
      words(c,'风景图集',-158,-39,22,ink,'left');
      [-82,75].forEach((cx,j)=>{rr(c,cx-70,-16,140,102,14,j?'#F1E6CF':'#E2EDE3');
        at(c,cx,18,.94,0,()=>{landscape(c);});});
      return;
    }
    words(c,'销售月报',-158,-41,22,ink,'left');
    ['一月','二月','三月'].forEach((m,j)=>{let x=-136+j*42;
      rr(c,x-19,-21,38,22,10,month===j?'#37685F':'#E8EDE2');
      words(c,m,x,-10,11,month===j?milk:'#627569');
    });
    words(c,empty?'—':['12,000','18,000','15,000'][month]||'—',-158,39,32,empty?'#8A998B':ink,'left',true);
    words(c,empty?(pending?'等待数据':'未读到数值'):'销售额（元）',-157,73,13,empty&&!pending?red:teal,'left');
    bars(c,17,-21,137,79,month,progress,empty);
    ['一月','二月','三月'].forEach((m,j)=>words(c,m,17+137*(j+.5)/3,75,11,j===month?ink:'#768877'));
  });
}
function landscape(c){
  path(c,g=>{g.moveTo(-38,31);g.quadraticCurveTo(-22,-3,-11,10);g.quadraticCurveTo(1,23,8,13);g.quadraticCurveTo(17,-5,37,30);},null,teal,3);
  oval(c,24,0,4,4,sand);
}
export function fileMark(c,x,y,k=1,kind='html',angle=0){
  const csv=kind==='csv',other=kind==='gallery',html=kind==='html',source=kind==='code',doc=kind==='doc';
  const accent=other?teal:csv||doc?'#548D68':red;
  at(c,x,y,k,angle,()=>{
    function sheet(g){g.moveTo(-49,-76);g.lineTo(32,-76);g.lineTo(64,-45);g.lineTo(64,62);g.quadraticCurveTo(64,75,51,75);g.lineTo(-49,75);g.quadraticCurveTo(-64,75,-64,60);g.lineTo(-64,-60);g.quadraticCurveTo(-64,-76,-49,-76);g.closePath();}
    c.save();c.translate(2,4);path(c,sheet,'rgba(51,70,62,.15)');c.restore();
    path(c,sheet,milk,'#7B8C84',1.7);
    path(c,g=>{g.moveTo(32,-75);g.lineTo(32,-51);g.quadraticCurveTo(32,-45,40,-45);g.lineTo(64,-45);},html?'#F3D7C4':'#D3E5D9','#A8B6AA',1.2);
    rr(c,-51,-59,29,7,3,accent);
    words(c,csv?'销售表.csv':source?'app.js':doc?'说明.md':'index.html',-51,-30,15,ink,'left',!csv);
    rr(c,-51,-12,102,54,12,csv?'#E9EFE1':other?'#E4ECE3':'#F7E9DD');
    if(csv){for(let j=0;j<3;j++){line(c,-40,0+j*14,38,0+j*14,'#ADC1AD',1.6);}line(c,-7,-5,-7,33,'#ADC1AD',1.5);}
    else if(other){landscape(c);}
    else if(source){words(c,'< / >',0,16,20,red,'center',true);}
    else if(doc){for(let j=0;j<3;j++)line(c,-36,j*12+3,29-j*5,j*12+3,'#7F9E88',2.2);}
    else bars(c,-36,-1,72,32,2,1,false);
    words(c,csv?'月份  /  销售额':other?'图 集':doc?'文 档':source?'代 码':'03  /  15,000',0,57,12,csv?teal:ink,'center',html);
  });
}
export function drawSalesFile(c,x,y,s=1,angle=0){fileMark(c,x,y,s,'html',angle);}
export function serverMark(c,x,y,k=1,live=true,pulse=0){
  at(c,x,y,k,0,()=>{
    for(let j=0;j<3;j++){const y=-78+j*54;
      rr(c,-74,y+3,148,48,11,'#8EAA9B');rr(c,-76,y,148,48,11,live?'#A9C5AE':'#C4C8BD','#607A6E',2);
      rr(c,-65,y+9,93,28,6,'#3D5B58');for(let i=0;i<5;i++)line(c,-55+i*13,y+17,-58+i*13,y+28,'#A9C0AB',2);
      lamp(c,52,y+24,j===1?pulse:0,live?(j===1?red:sand):'#929F92');
    }
  });
}

// One chassis identifies a running instance in the workspace, storage, and warm-pool shots.
export function instanceMark(c,x,y,k=1,opts={}){
  const {on=true,phase=0,pulse=0,serial='',selected=false}=opts;
  at(c,x,y,k,0,()=>{
    const face=on?'#C1D8C7':'#CBD1C7',side=on?'#8BB3A1':'#ADB7AD';
    path(c,g=>{g.moveTo(-114,-40);g.lineTo(-94,-54);g.lineTo(121,-54);g.quadraticCurveTo(133,-54,133,-42);
      g.lineTo(133,37);g.lineTo(115,56);g.lineTo(-111,56);g.closePath();},side,'#678178',2.3);
    path(c,g=>{g.moveTo(-114,-40);g.lineTo(-94,-54);g.lineTo(124,-54);g.lineTo(105,-40);g.closePath();},'#E3ECE0');
    rr(c,-116,-41,232,97,12,face,'#617B72',2.1);
    oval(c,-69,4,25,25,'#314C4B','#6C857B',1.2);
    at(c,-69,4,1,phase,()=>{for(let j=0;j<5;j++)at(c,0,0,1,j*tau/5,()=>{
      path(c,g=>{g.moveTo(1,-2);g.bezierCurveTo(7,-13,10,-20,17,-15);g.quadraticCurveTo(21,-5,7,-2);g.closePath();},on?'#9ABCA7':'#8A9991');});});
    oval(c,-69,4,4,4,'#90A894');
    rr(c,-25,-22,110,40,8,'#324B4D');
    path(c,g=>{g.moveTo(-16,2);g.lineTo(-5,2);if(on){g.bezierCurveTo(1,2,1,-8,4,-8);g.bezierCurveTo(7,-8,6,8,10,8);g.quadraticCurveTo(13,0,18,0);}g.lineTo(72,2);},null,on?'#C4DCC6':'#81938B',1.8);
    if(serial)words(c,serial,18,36,11,'#506B62','center',true);
    lamp(c,89,34,pulse,selected?red:on?'#559A78':'#91A295');
    for(const loc of [-75,72])rr(c,loc,56,11,8,2,sand,'#977E51',1);
  });
}

// Shared-object edit. The outgoing and incoming drawings register the real object
// under their own camera transforms. The compositor then moves one copy between them.
export function stageBridge(){
  let root, capture, hidden, found, receiver;
  function place(c,key,x,y,k,angle,draw){
    if(key===capture){
      const m=c.getTransform(),rx=root.a,ry=root.d;
      const px=(m.a*x+m.c*y+m.e-root.e)/rx,py=(m.b*x+m.d*y+m.f-root.f)/ry;
      found={x:px,y:py,s:k*Math.hypot(m.a/rx,m.b/ry),angle:angle+Math.atan2(m.b/ry,m.a/rx)};
    }
    if(key!==hidden)draw(c,x,y,k,angle);
  }
  function render(c,t,entries,paintAnchor,external){
    root=c.getTransform();
    const near=entries.find(e=>e.join&&Math.abs(t-e.from)<e.join.duration*.5);
    if(!near){
      const shot=entries.filter(e=>t>=e.from).at(-1)||entries[0];
      hidden=external;capture=null;
      c.save();shot.draw(c,t);c.restore();hidden=null;
      return;
    }
    const {from,join}=near,old=entries[entries.indexOf(near)-1];
    const v=limit((t-from)/join.duration+.5),u=v*v*v*(10+v*(-15+6*v));
    hidden=join.key;capture=join.key;
    found=null;c.save();old.draw(c,Math.min(t,from-.001));c.restore();
    const left=found;
    const w=Math.round(1280*root.a),h=Math.round(720*root.d);
    if(!receiver||receiver.width!==w||receiver.height!==h)receiver=createCanvas(w,h);
    const pen=receiver.getContext('2d');
    pen.setTransform(w/1280,0,0,h/720,0,0);pen.globalAlpha=1;pen.globalCompositeOperation='source-over';
    pen.lineCap='round';pen.lineJoin='round';pen.fillStyle=groundColor;pen.fillRect(0,0,1280,720);
    found=null;pen.save();near.draw(pen,Math.max(t,from+.001));pen.restore();
    const right=found;
    hidden=null;capture=null;
    const a=left||right||{x:640,y:345,s:1,angle:0},b=right||a;
    const x=a.x+(b.x-a.x)*u,y=a.y+(b.y-a.y)*u;
    // Reveal the receiving environment outward from the object. Outside this
    // soft, moving boundary the previous setting remains fully visible.
    const edge=330, radius=(Math.hypot(Math.max(x,1280-x),Math.max(y,720-y))+edge)*u;
    if(radius>.05){
      const matte=pen.createRadialGradient(x,y,Math.max(0,radius-edge),x,y,radius);
      matte.addColorStop(0,'white');matte.addColorStop(1,'rgba(255,255,255,0)');
      pen.save();pen.globalCompositeOperation='destination-in';pen.fillStyle=matte;pen.fillRect(0,0,1280,720);pen.restore();
      c.drawImage(receiver,0,0,1280,720);
    }
    if(left||right){
      const base=Math.exp(Math.log(a.s)*(1-u)+Math.log(b.s)*u);
      const minSize=['gallery','html','csv'].includes(join.key)?.95:0;
      const focus=Math.max(base,join.focus||0,minSize);
      const scale=base+(focus-base)*Math.pow(Math.sin(Math.PI*u),2);
      c.save();
      if(!left||!right)c.globalAlpha*=left?1-u:u;
      paintAnchor(c,join.key,x,y,scale,a.angle+(b.angle-a.angle)*u,t);
      c.restore();
    }
  }
  return {place,render};
}
