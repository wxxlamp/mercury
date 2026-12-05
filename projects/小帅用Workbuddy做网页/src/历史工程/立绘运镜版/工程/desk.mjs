// Scene scale is 1280 × 720. All poses are evaluated from the narration clock.
const C={paper:'#F7F3E9', ink:'#232940', black:'#161C2E', green:'#287D79', jade:'#79B4A8', aqua:'#B9D8C8', pale:'#E2E8D9', red:'#EF684D', darkRed:'#B54D3D', yellow:'#F3BB4F', skin:'#EFB18B', light:'#FFCEA0', hair:'#2B3041', wood:'#C88F65', mauve:'#BA99A0', grid:'#435064', gray:'#9BA59E', white:'#FFFAE8'};
const PI=Math.PI, sin=Math.sin,cos=Math.cos, clamp=(a,l=0,h=1)=>Math.max(l,Math.min(h,a)), mix=(a,b,k)=>a+(b-a)*k;
function tween(t,a,b){let v=clamp((t-a)/(b-a));return v*v*(3-2*v)}
function vel(t,a,b){const x=clamp((t-a)/(b-a));return x*x*x*(x*(x*6-15)+10)}
function weight(t,a,b,c,d){return tween(t,a,b)*(1-tween(t,c,d))}
function tr(c,x,y,sx,sy,angle,fn){c.save();c.translate(x,y);c.rotate(angle||0);c.scale(sx,sy??sx);fn();c.restore()}
function alpha(c,v,fn){if(v<=0)return;c.save();c.globalAlpha*=clamp(v);fn();c.restore()}
function rect(c,x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function rr(c,x,y,w,h,r,col,edge=null,lw=2){if(w<=0||h<=0)return;c.beginPath();softPath(c,x,y,w,h,r);paint(c,col,edge,lw)}
function dot(c,x,y,rx,ry,color,edge=null,lw=2,angle=0){c.beginPath();c.ellipse(x,y,Math.max(.01,rx),Math.max(.01,ry),angle,0,PI*2);paint(c,color,edge,lw)}
function paint(c,col,edge,lw){if(col){c.fillStyle=col;c.fill()}if(edge){c.lineWidth=lw;c.strokeStyle=edge;c.stroke()}}
function poly(c,pts,col,edge=null,lw=2){c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(const p of pts.slice(1))c.lineTo(p[0],p[1]);c.closePath();paint(c,col,edge,lw)}
const cp=new Map();
function path(c,d,col=null,edge=null,lw=2){
 let a=cp.get(d);if(!a){a=d.match(/[MLCQZ]|[-+]?(?:\d+\.?\d*|\.\d+)/g).map(v=>/[MLCQZ]/.test(v)?v:+v);if(cp.size<1800)cp.set(d,a)}
 c.beginPath();let i=0;while(i<a.length){switch(a[i++]){case'M':c.moveTo(a[i++],a[i++]);break;case'L':c.lineTo(a[i++],a[i++]);break;case'C':c.bezierCurveTo(...a.slice(i,i+6));i+=6;break;case'Q':c.quadraticCurveTo(...a.slice(i,i+4));i+=4;break;case'Z':c.closePath();break}}paint(c,col,edge,lw);
}
function softPath(c,x,y,w,h,r){const k=.87;r=Math.min(Math.max(0,r),w/2,h/2);c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.bezierCurveTo(x+w-r+r*k,y,x+w,y+r-r*k,x+w,y+r);c.lineTo(x+w,y+h-r);c.bezierCurveTo(x+w,y+h-r+r*k,x+w-r+r*k,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.bezierCurveTo(x+r-r*k,y+h,x,y+h-r+r*k,x,y+h-r);c.lineTo(x,y+r);c.bezierCurveTo(x,y+r-r*k,x+r-r*k,y,x+r,y);c.closePath()}
function line(c,pts,col,lw=2){c.strokeStyle=col;c.lineWidth=lw;c.beginPath();c.moveTo(...pts[0]);for(let i=1;i<pts.length-1;i++){const a=pts[i-1],b=pts[i],d=pts[i+1],u=Math.hypot(b[0]-a[0],b[1]-a[1]),v=Math.hypot(d[0]-b[0],d[1]-b[1]);if(!u||!v)continue;const r=Math.min(37,u*.45,v*.45);c.lineTo(b[0]+(a[0]-b[0])*r/u,b[1]+(a[1]-b[1])*r/u);c.quadraticCurveTo(b[0],b[1],b[0]+(d[0]-b[0])*r/v,b[1]+(d[1]-b[1])*r/v);}c.lineTo(...pts.at(-1));c.stroke()}
function tx(c,v,x,y,size,col=C.ink,weight=600,align='left',latin=false){c.fillStyle=col;c.textAlign=align;c.textBaseline='alphabetic';c.font=Math.round(weight/100)*100+' '+size+'px '+(latin?'"Avenir Next","Helvetica Neue",Arial,sans-serif':'"Film Sans","PingFang SC","Hiragino Sans GB",sans-serif');c.fillText(v,x,y)}
function camera(c,px,py,k){c.translate(640,350);c.scale(k,k);c.translate(-px,-py)}
function cursor(c,x,y,p=0,col=C.ink){tr(c,x,y,1-.08*p,1-.08*p,-.09,()=>{path(c,'M 0 0 L 2 35 L 11 25 L 18 38 L 24 35 L 17 23 L 30 22 Z',col,C.white,2.8)})}
function ring(c,x,y,t,a){let p=(t-a)/.55;if(p<=0||p>=1)return;alpha(c,1-p,()=>dot(c,x,y,6+33*p,6+33*p,null,C.red,3*(1-p)+.6))}
function motionMark(c,x,y,t,a){let k=weight(t,a,a+.1,a+.2,a+.5);alpha(c,k,()=>{for(let i=0;i<3;i++){const u=-1.6+i*.47;line(c,[[x+cos(u)*26,y+sin(u)*26],[x+cos(u)*42,y+sin(u)*42]],C.red,4)}})}

function phone(c,x,y,s,angle,on=true){tr(c,x,y,s,s,angle,()=>{rr(c,-32,-59,64,118,10,'#334B51',C.ink,3);rr(c,-27,-53,54,103,7,on?'#F9EBCF':'#596C68');rr(c,-9,-50,18,3,2,C.ink);if(on){dot(c,0,-16,13,13,C.red);path(c,'M -6 -16 L -1 -11 L 8 -21',null,C.white,2.5);rr(c,-17,10,34,3,1,'#708985');rr(c,-12,20,24,3,1,'#B9BEAB')}rr(c,-10,45,20,2,1,'#8BA197')})}

function documentIcon(c,x,y,s=1,tag='CSV'){
 tr(c,x,y,s,s,-.055,()=>{path(c,'M -25 -34 L 12 -34 L 28 -17 L 28 34 L -25 34 Z','#F8E4A1',C.ink,2.4);path(c,'M 12 -34 L 12 -17 L 28 -17',null,C.ink,1.6);line(c,[[-15,-9],[14,-9]],'#B69D6B',2);line(c,[[-15,-2],[14,-2]],'#B69D6B',2);rr(c,-32,5,45,19,3,C.green,C.ink,1.3);tx(c,tag,-10,19,12,C.white,750,'center',true)})
}

function railFloor(c){
 rect(c,-900,-700,3300,2200,C.black);
 for(let i=-9;i<=20;i++){line(c,[[i*88,-480],[i*88,1050]],'#242E41',.85)}
 for(let j=-7;j<17;j++){line(c,[[-850,28+j*84],[2110,28+j*84]],'#242E41',.85)}
}
function ticket(c,x,y,s=1,a=0,label='03',tint=C.yellow){
 tr(c,x,y,s,s,a,()=>{path(c,'M -40 -28 L 26 -28 L 42 -12 L 42 28 L -40 28 L -40 7 Q -32 0 -40 -7 Z',tint,C.ink,2.7);
 rect(c,-29,-28,5,56,C.red);for(let j=0;j<6;j++)rect(c,16+j*2.5,11,1+j%2,9,C.ink);
 tx(c,label,-17,7,20,C.ink,740,'left',true)})
}
function terminalUnit(c,x,y,s=1,lit=1){
 tr(c,x,y,s,s,0,()=>{poly(c,[[-98,-77],[73,-77],[105,-55],[105,82],[89,95],[-98,95]],'#445A62',C.black,3);
 rr(c,-101,-79,190,163,11,'#A6BAB0',C.black,3);
 rr(c,-86,-64,158,106,7,'#1B3940',C.ink,2.1);
 path(c,'M -62 -42 L -44 -27 L -62 -12',null,lit?C.aqua:'#65807A',6);line(c,[[-33,-11],[-1,-11]],lit?C.yellow:'#65807A',5);
 for(let j=0;j<4;j++)rr(c,-75+j*29,59,18,4,2,'#647D78');dot(c,64,61,5,5,lit?C.red:'#697978')})
}
function modelUnit(c,x,y,s=1,t=0,lit=true){
 tr(c,x,y,s,s,0,()=>{for(let i=0;i<6;i++){line(c,[[-91,-51+i*21],[-65,-51+i*21]],'#899D9E',5);line(c,[[65,-51+i*21],[90,-51+i*21]],'#899D9E',5)}
 rr(c,-70,-71,140,141,15,'#728C88',C.black,3.5);rr(c,-61,-61,122,121,12,'#354B53',C.black,2.6);
 const a=t*.54,p=lit?1:.4;alpha(c,p,()=>{for(let k=0;k<4;k++){const b=a+k*PI/2;c.beginPath();c.ellipse(0,0,38,13,b,0,2*PI);paint(c,null,k%2?C.aqua:C.yellow,2.75)}dot(c,0,0,6,6,C.red)});
 for(const z of [[-51,-50],[50,-50],[-51,50],[50,50]])dot(c,...z,2.4,2.4,'#A5B2A2');
 })
}
function pipe(c,pts,layer=true){line(c,pts,'#121A29',15);line(c,pts,'#51616A',9);if(layer)line(c,pts,'#7B8A86',2)}

function loopSchematic(c,t){
 // Two decisions and two observations follow a clockwise routed circuit.
 railFloor(c);const squeeze=vel(t,61.83,65.67),travel=vel(t,67.08,68.93);
 const scale=mix(1.04,.67,squeeze);
 c.save();camera(c,640+5*squeeze,332+39*squeeze,scale);
 if(squeeze>.005){
  rr(c,-91,-91,1450,832,58,'#344A4C','#8AA393',8);rr(c,-65,-64,1398,765,37,C.black,'#778984',2);
  for(const [x,y] of [[-36,-36],[1300,-36],[-36,666],[1300,666]]){dot(c,x,y,7,7,'#667875');line(c,[[x-4,y+2],[x+4,y-2]],C.black,1.2)}
 }
 const center=[640,296],rx=300,ry=139,ang=(p)=>p*PI*2 -PI;const pt=p=>[center[0]+rx*cos(ang(p)),center[1]+ry*sin(ang(p))];
 c.beginPath();c.ellipse(...center,rx,ry,0,0,PI*2);paint(c,null,'#34454E',16);c.beginPath();c.ellipse(...center,rx,ry,0,0,PI*2);paint(c,null,'#829690',2);
 const a=(t<55.9)?mix(-.50,1,vel(t,49.57,55.9)):(1+(t-55.9)*.13);
 // Motion trail follows the token and leaves quiet diagram lines.
 c.beginPath();c.ellipse(...center,rx,ry,0,ang(a)-1.15,ang(a));paint(c,null,'#CDAE6A',7);
 if(t<62.55)modelUnit(c,...pt(0),.79,t,true);
 else{const [xx,yy]=pt(0);tr(c,xx,yy,1,1,0,()=>{rr(c,-59,-49,118,98,12,'#74928B',C.black,3);rr(c,-48,-39,96,77,8,'#344D52',C.ink,2);for(let i=0;i<3;i++){line(c,[[-31,-20+19*i],[26-9*(i%2),-20+19*i]],i===1?C.yellow:C.jade,4);dot(c,-37,-20+19*i,2,2,C.white)}})}
 terminalUnit(c,...pt(.5),.72,true);
 tx(c,t<62.55?'模型':'Agent 调度',pt(0)[0],pt(0)[1]+100,23,C.paper,650,'center');tx(c,'执行工具',pt(.5)[0],pt(.5)[1]+103,23,C.paper,650,'center');
 tx(c,'下一步',640,122,21,C.aqua,600,'center');tx(c,'执行结果',640,478,21,C.aqua,600,'center');
 let u=pt(a);if(t>=49.57)ticket(c,u[0],u[1],.72,.08*sin(ang(a)),'03');
 if(t<55.7){const idx=Math.floor(clamp((t-51.48)/1.14,0,3));const g=['看结果','决定下一步','调用工具','再看结果'][idx];tx(c,g,640,318,33,C.white,650,'center')}
 else{const w=tween(t,55.68,56.38);alpha(c,w,()=>{tx(c,'Agent Loop',640,313,48,C.white,700,'center',true);if(t>=58.12)tx(c,'ReAct',640,355,25,C.yellow,620,'center',true)})}
 if(squeeze>.0){alpha(c,squeeze,()=>{rr(c,543,556,196,43,20,'#45645E');tx(c,'本地  ·  Codex',641,584,23,C.white,650,'center')})}
 c.restore();
 if(t>65.79){const v=tween(t,65.79,66.55);alpha(c,v,()=>{tr(c,1043,89,1,1,0,()=>{path(c,'M -87 21 Q -95 -2 -71 -15 Q -72 -54 -36 -55 Q -9 -82 18 -60 Q 58 -67 69 -36 Q 106 -31 100 4 Q 97 22 74 22 Z','#B7CEBA',C.ink,3);tx(c,'云端模型',5,1,20,C.ink,700,'center')});const link=[[436,263],[436,85],[659,94],[943,94]];wire(c,link,'#B5C5B1',2.4);if(travel<.99){const pos=bezier(link,travel);ticket(c,pos[0],pos[1],.41,0,'03')}})}
}
function port(c,x,y,live,t){
 tr(c,x,y,1,1,0,()=>{for(let i=0;i<3;i++){let yy=-107+75*i;
  poly(c,[[-91,yy],[79,yy],[99,yy+13],[99,yy+70],[80,yy+80],[-91,yy+77]],'#61716E',C.ink,3);
  rr(c,-93,yy,174,61,6,live?'#749E8C':'#99A59A',C.ink,2.4);rr(c,-77,yy+13,90,34,4,'#3B5252');
  for(let j=0;j<5;j++)line(c,[[-65+j*13,yy+19],[-69+j*13,yy+40]],'#9CB19B',2.6);
  dot(c,56,yy+30,6,6,live?i===1?C.red:C.yellow:'#75817A');if(live&&i===2){const f=(t*.7)%1;line(c,[[29,yy+44],[29+33*f,yy+44]],C.aqua,2.2)}}
 })
}
function routed(c,t){
 const remote=t>=85.65, click=remote?89.65:79.82, sent=vel(t,click-.78,click), down=remote?tween(t,92.84,94.13):tween(t,82.68,83.64);
 const targetX=remote?945:593;
 // Keep the phone and notebook in the same world positions in both takes.
 rect(c,0,0,1280,720,'#F1E7D3');rect(c,0,427,1280,293,'#E6D8B9');line(c,[[0,428],[1280,428]],'#C7B89C',2);
 for(let i=0;i<13;i++)line(c,[[i*115-25,720],[i*104+20,429]],'#D7C9AD',1);
 c.save();let far=vel(t,94.9,98.25);const mid=remote?vel(t,86.04,89.45):0;
 camera(c,634+51*mid+243*far,346-23*far,1.02+.13*far);
 const baseX=563,topY=422-184*(1-down);const live=remote||down<.97;
 // Request route is an actual physical cable. Its last bend reveals the destination.
 const cableY=478;
 const dest=targetX;pipe(c,[[237,402],[237,cableY],[dest,cableY],[dest,427]],false);
 path(c,'M 266 405 Q 288 407 306 418',null,'#C9B894',2);
 alpha(c,vel(t,79.35,79.80),()=>tr(c,232,341,1.3,1.3,-.095,()=>phone(c,0,0,1,0,true)));
 const gy=424;dot(c,583,gy+7,146,10,'#CABA9B');
 rr(c,449,gy-4,251,14,5,'#8FA199',C.ink,3);rr(c,424,gy,274,8,3,'#C6CFC0',C.ink,2);
 if(down<.975){rr(c,455,topY,225,Math.max(5,gy-topY),8,'#557775',C.ink,3);if(down<.71){rr(c,466,topY+8,201,Math.max(5,gy-topY-20),5,'#E2EBDA');const sy=1-down;tr(c,566,topY+79*sy,.8,.8*sy,0,()=>{monthTabs(c,-105,-48,-1,.75);graph(c,-74,0,142,49,2,1)})}}
 else{line(c,[[445,418],[678,418]],C.ink,5);tx(c,'已关机',565,398,18,'#8D6559',620,'center')}
 alpha(c,remote||t<79?.92:.32,()=>port(c,945,315,remote,t));
 alpha(c,vel(t,79.35,79.80),()=>tx(c,'手机',235,562,24,C.ink,660,'center'));tx(c,'小帅的电脑',563,562,24,C.ink,660,'center');tx(c,'服务端',945,562,24,C.ink,660,'center');
 const target=remote?'服务端执行':'本机执行';rr(c,74,86,181,46,22,C.ink);tx(c,target,165,116,22,C.white,650,'center');
 const vx=mix(246,dest,sent),vy=478-55*Math.pow(Math.abs(sent-.5)*2,4);
 if(t>=79.35&&t<click+.45)ticket(c,vx,vy,.69,-.06,'03');
 if((t>=79.35&&t<81.1||remote&&t<89.15)){rr(c,161,207,145,43,8,C.paper,'#819D8B',1.5);tx(c,'加季度筛选',233,236,21,C.ink,650,'center')}
 if(t>click+.25&&!(remote&&far>.4)){
  const xx=dest+4,yy=remote?149:192;
  tr(c,xx,yy,1,1,0,()=>{rr(c,-91,-21,182,42,19,live?'#D5E4CB':'#ECC3A4',live?C.green:C.darkRed,1.7);
   dot(c,-66,0,4,4,live?C.green:C.red);tx(c,live?'工具运行中':'工具已停止',4,7,18,live?C.green:C.darkRed,650,'center')});
 }
 if(remote&&far>.03){const arrival=vel(t,95.72,98.79);ticket(c,mix(975,958,arrival),mix(492,309,arrival),mix(.6,1.03,arrival),-.06+arrival*.06,'03');
  const rising=tween(t,99.12,101.2);if(rising>0){alpha(c,rising,()=>{rr(c,855,153,181,44,19,C.paper,C.green,1.8);tx(c,'小帅的任务',945,182,21,C.green,650,'center')})}}
 c.restore();
}
function circuitOutro(c,t){
 // Reveal the web result and trace the work back from its data, not an unrelated summary slide.
 const q=tween(t,281.2,283.09),bound=tween(t,283.7,286.48),store=tween(t,287.12,288.38),permit=tween(t,288.6,289.84),idle=tween(t,290.02,291.44);
 railFloor(c);c.save();camera(c,mix(526,647,q),344,1.03-.09*q);
 const light='#B7C8B6';pipe(c,[[164,342],[362,342],[425,271],[621,271],[690,342],[1081,342]]);
 modelUnit(c,221,336,.83,t);terminalUnit(c,493,277,.75);
 tx(c,'下一步',221,459,24,C.paper,670,'center');tx(c,'执行工具',493,391,21,C.paper,650,'center');
 alpha(c,bound,()=>{c.save();c.setLineDash([9,7]);rr(c,391,169,213,248,17,null,C.jade,3);c.restore();tx(c,'沙箱',492,453,24,C.aqua,680,'center')});
 const labels=['文件','权限','回收'],progress=[store,permit,idle];for(let i=0;i<3;i++){
  let x=737+i*148;alpha(c,.43+.57*progress[i],()=>{dot(c,x,341,40,40,progress[i]>.6?C.green:'#344A52',light,2.1);
   if(i===0){path(c,'M -20 -10 L -5 -10 L 0 -5 L 20 -5 L 18 16 L -19 16 Z',null,null);tr(c,x,341,1,1,0,()=>path(c,'M -21 -13 L -4 -13 L 1 -6 L 21 -6 L 18 15 L -20 15 Z',C.yellow,C.ink,2.1))}
   if(i===1){rr(c,x-14,337,28,21,4,C.yellow);path(c,'M '+(x-9)+' 338 L '+(x-9)+' 331 Q '+x+' 313 '+(x+9)+' 331 L '+(x+9)+' 338',null,C.yellow,3.4)}
   if(i===2){path(c,'M '+(x-13)+' 334 Q '+x+' 319 '+(x+14)+' 334 M '+(x+14)+' 334 L '+(x+14)+' 325 M '+(x+14)+' 334 L '+(x+5)+' 334 M '+(x+13)+' 349 Q '+x+' 364 '+(x-14)+' 349',null,C.yellow,3.3)}
   tx(c,labels[i],x,420,22,C.white,650,'center')})}
 const p=clamp((t-278.96)/12.54);ticket(c,190+852*p,342-71*sin(clamp((p-.21)/.31)*PI),.54,0,'03');
 c.restore();
}


// The portrait is a single approved drawing. Camera movement changes the view,
// while the pixels within the character remain fixed throughout the film.
let portrait;
export function setPortrait(image) { portrait=image; }
function bezier(p,u){
 const v=1-u;return [0,1].map(i=>v*v*v*p[0][i]+3*v*v*u*p[1][i]+3*v*u*u*p[2][i]+u*u*u*p[3][i]);
}
function wire(c,p,color,w=2,u=1){
 if(u<=0)return;
 // Split the Bezier with de Casteljau so its drawn end and travelling data coincide.
 const a=[mix(p[0][0],p[1][0],u),mix(p[0][1],p[1][1],u)];
 const b=[mix(p[1][0],p[2][0],u),mix(p[1][1],p[2][1],u)];
 const d=[mix(a[0],b[0],u),mix(a[1],b[1],u)],end=bezier(p,u);
 c.beginPath();c.moveTo(...p[0]);c.bezierCurveTo(...a,...d,...end);paint(c,null,color,w);
}
function wash(c,x,y,w,h,top,bottom){
 const fill=c.createLinearGradient(x,y,x,y+h);fill.addColorStop(0,top);fill.addColorStop(1,bottom);rect(c,x,y,w,h,fill);
}
function glow(c,x,y,r,color){const g=c.createRadialGradient(x,y,1,x,y,r);g.addColorStop(0,color);g.addColorStop(1,'rgba(255,255,255,0)');rect(c,x-r,y-r,2*r,2*r,g);}
function surface(c,x,y,w,h,r,face){
 for(const [d,spread,a] of [[10,4,.025],[6,2,.04],[3,0,.065]])rr(c,x-spread,y+d-spread,w+2*spread,h+2*spread,r+spread,'rgba(37,58,64,'+a+')');
 rr(c,x,y,w,h,r,face,'#C9D2CB',1.4);
}
function graph(c,x,y,w,h,active,progress,empty=false){
 const data=[12000,18000,15000], slots=w/3;
 for(let i=0;i<4;i++){const row=y+i*h/3;line(c,[[x,row],[x+w,row]],'#D6DFD7',1.2);}
 for(let i=0;i<3;i++){
  const bx=x+(i+.5)*slots,bh=empty?0:data[i]/20000*h*progress;
  if(bh>1)rr(c,bx-slots*.17,y+h-bh,slots*.34,bh,Math.min(8,bh/2),i===active?'#E97758':'#90BBA9');
  tx(c,['一月','二月','三月'][i],bx,y+h+24,16,i===active?C.ink:'#73877B',600,'center');
 }
}
function monthTabs(c,x,y,active,scale=1){
 tr(c,x,y,scale,scale,0,()=>{rr(c,-4,-4,220,40,20,'#E9EDE6');['一月','二月','三月'].forEach((m,i)=>{
  if(i===active)rr(c,i*72,0,66,32,16,C.ink);
  tx(c,m,i*72+33,22,16,i===active?'#FFFDF5':'#526661',600,'center');
 });});
}
function fileChip(c,x,y,s=1){
 tr(c,x,y,s,s,0,()=>{rr(c,0,0,39,45,11,'#37866E');line(c,[[10,15],[29,15]],'#E9F0DA',2.2);line(c,[[10,22],[29,22]],'#C5E5D1',1.7);line(c,[[10,29],[25,29]],'#C5E5D1',1.7);});
}
function cursorTrace(c,pathPts,t,a,b,tint){
 const p=vel(t,a,b);if(p>.001&&p<.995){const q=Math.max(0,p-.22);
   c.beginPath();for(let i=0;i<=12;i++){const pos=bezier(pathPts,mix(q,p,i/12));if(i===0)c.moveTo(...pos);else c.lineTo(...pos);}paint(c,null,tint,2);}
 return bezier(pathPts,p);
}
function aliasCursor(c,x,y,press=0){cursor(c,x,y,press,'#29364B');}
function screenSkin(c,x,y,w,h,name){
 const g=c.createLinearGradient(x,y,x,y+h);g.addColorStop(0,'#2D4351');g.addColorStop(.48,'#1C2C39');g.addColorStop(1,'#627981');
 rr(c,x-9,y-9,w+18,h+18,35,g);rr(c,x-3,y-3,w+6,h+6,29,'#B9CAC0');rr(c,x,y,w,h,26,'#FFFCF2');
 if(name){rr(c,x+22,y+17,10,10,5,'#EC987B');rr(c,x+40,y+17,10,10,5,'#ECD293');rr(c,x+58,y+17,10,10,5,'#8DB5A0');tx(c,name,x+87,y+28,15,'#60716B',600,'left',true);}
}
function compose(c,t,x,y){
 const drag=vel(t,4.91,6.25),attach=vel(t,6.15,6.52),phrase=vel(t,6.5,8.86),m=vel(t,9.24,9.79),sent=vel(t,11.82,12.12);
 tr(c,x,y,1,1,0,()=>{
   surface(c,-287,-126,573,263,33,'#FCFCF3');
   fileChip(c,-257,-100,.62);tx(c,'Workbuddy',-216,-80,20,C.ink,700,'left',true);
   rr(c,-258,-33,515,125,24,'#F1F4EA','#CFDCCD',1.3);
   const doc=bezier([[-335,-94],[-323,-30],[-273,2],[-229,4]],drag);
   if(attach<1){tr(c,doc[0],doc[1],1,1,-.05*(1-drag),()=>{fileChip(c,-16,-23,mix(1,.53,drag));});}
   alpha(c,attach,()=>{rr(c,-234,-13,157,36,16,'#E0EDDA');fileChip(c,-225,-8,.55);tx(c,'销售表.csv',-193,11,17,C.ink,600);});
   const prompt='把销售表做成能切换月份的网页';
   tx(c,prompt.slice(0,Math.floor(prompt.length*phrase)), -231,64,23,C.ink,600);
   dot(c,220,60,17,17,sent>.6?'#576581':'#327E6F');path(c,'M 213 62 L 220 55 L 227 62 M 220 55 L 220 66',null,C.white,2.4);
   alpha(c,m,()=>{rr(c,79,-101,176,36,18,'#F6E8CC');tx(c,'想看三月销售额',167,-77,16,'#725337',600,'center');});
   const loc=t<6.36?[doc[0]+5,doc[1]+7]:t<9.3?[mix(-220,-102,phrase),72]:bezier([[-98,73],[15,-15],[143,29],[218,60]],vel(t,9.4,11.76));
   aliasCursor(c,...loc,weight(t,4.83,4.94,5.06,5.28)+weight(t,11.74,11.84,11.95,12.1));ring(c,219,60,t,11.84);
 });
}
function webpage(c,t,mark,x,y){
 tr(c,x,y,1,1,0,()=>{
  tx(c,'销售月报',-290,-115,37,C.ink,700);monthTabs(c,-289,-86,mark?2:0,.92);
  tx(c,mark?'15,000':'12,000',-294,43,74,C.ink,700,'left',true);tx(c,'销售额（元）',-286,80,19,C.green,600);
  graph(c,13,-108,274,192,mark?2:0,1);
  if(t>=274.0){const pp=vel(t,274.18,275.36);const xy=bezier([[-5,112],[-28,3],[-92,-63],[-127,-74]],pp);aliasCursor(c,...xy,weight(t,275.2,275.36,275.41,275.58));ring(c,-127,-74,t,275.36);}
 });
}
function studio(c,t,{focusX,focusY=348,zoom=1,view='compose',portraitOn=true,mouseOn=false}){
 const manX=426,manBase=621,personH=525,laptopX=1458;
 c.save();camera(c,focusX,focusY,zoom);
 wash(c,-1300,-700,4300,1700,'#FCF8EF','#F3ECD9');
 glow(c,manX-55,202,377,'rgba(255,249,223,.87)');
 // One continuous ground plane runs from the standing portrait to the desk.
 const sky='#ECE6D7'; wire(c,[[-550,638],[245,605],[896,660],[1944,633]],sky,2);
 if(portraitOn){
  if(!portrait)throw Error('小帅全身立绘缺失');
  const pw=personH*portrait.width/portrait.height;dot(c,manX,manBase-2,81,8,'rgba(66,74,77,.10)');c.drawImage(portrait,manX-pw/2,manBase-personH,pw,personH);
  if(mouseOn){
   const shoulder=[manX+pw*.13,manBase-personH*.72];
   const r=[ [shoulder[0]+210,shoulder[1]+101],[shoulder[0]+152,shoulder[1]+124],[shoulder[0]+32,shoulder[1]-18],shoulder ];
   const loc=cursorTrace(c,r,t,-.18,.49,'#A8B9B2');tr(c,...loc,1.16,1.16,0,()=>aliasCursor(c,0,0));ring(c,...shoulder,t,.51);
  }
 }
 if(mouseOn&&t<1.79){c.restore();return;}
 const deskY=525;
 rr(c,1075,deskY+48,985,25,13,'#D8C4A5');rr(c,1070,deskY+38,995,25,13,'#EBD9B9'); 
 line(c,[[1084,deskY+58],[2006,deskY+58]],'#AB967A',1.4);
 rr(c,1106,deskY+65,20,244,9,'#C6B491');rr(c,1974,deskY+65,19,242,8,'#C6B491');
 c.save();c.translate(laptopX,323);
 screenSkin(c,-356,-197,712,394,'');
 c.save();c.beginPath();softPath(c,-351,-192,702,384,25);c.clip();
 wash(c,-352,-193,705,386,'#D7E7D7','#C3DBD2');
 if(view==='compose')compose(c,t,0,-2);
 else {rect(c,-353,-194,706,388,'#FAF7ED');webpage(c,t,t>=275.36,0,-2);}
 c.restore();
 path(c,'M -369 205 C -325 203 320 203 365 205 L 407 231 Q 407 238 384 238 L -386 238 Q -411 238 -407 231 Z','#B9C8BF','#526961',2);
 path(c,'M -73 206 Q -68 215 -53 215 L 51 215 Q 66 215 73 206',null,'#7B9188',2);
 c.restore();c.restore();
}
function intro(c,t){
 const move=vel(t,1.79,4.23),push=vel(t,4.28,7.51); const x=mix(426,1458,move);
 studio(c,t,{focusX:x,focusY:mix(352,320,move),zoom:mix(1.07,1.23,move)+.22*push,mouseOn:t<2.24});
}



function laptopOnly(c,t,mode){
 const opening=mode==='first',ending=mode==='last';
 let lid=opening?.53*(vel(t,13.0,15.9)-vel(t,19.72,20.78)):ending?vel(t,294.57,295.86):.16*vel(t,72,73.92);
 let push=opening?vel(t,13.2,16.65):ending?1-vel(t,295.35,298.6):vel(t,69.9,73.4);
 c.save();camera(c,640+40*push,344+31*push,1.02+.26*push);
 wash(c,-400,-500,2000,1500,'#FBF7EB','#F2E9D6');
 glow(c,544,184,457,'rgba(255,255,243,.8)');rr(c,-350,530,1990,295,35,'#E9DABE');
 wire(c,[[-85,542],[336,548],[865,523],[1416,544]],'#DACBB0',1.1);
 const hinge=452,screenH=307*(1-lid),screenW=583+52*lid;
 dot(c,640,526,341,12,'rgba(70,79,72,.12)');
 path(c,'M 353 451 Q 358 443 372 443 L 919 443 Q 930 443 939 451 L 984 506 Q 991 518 970 520 L 317 520 Q 295 518 304 506 Z','#C0CDC0','#637C74',2.3);
 path(c,'M 315 514 Q 315 517 331 517 L 957 517 Q 975 517 980 513',null,'#92A69B',2);
 for(let row=0;row<3;row++){for(let col=0;col<15;col++)rr(c,393+col*33-row*4,457+row*11,26+row*1.5,5,2,'#9EAEA0');}
 rr(c,573,492,134,17,7,'#B8C6B8','#95AA9E',1.15);
 if(screenH>3){
  c.save();c.translate(640,hinge);c.scale(screenW/583,Math.max(.012,1-lid));
  screenSkin(c,-292,-308,584,308,'');
  c.save();c.beginPath();softPath(c,-288,-304,576,299,23);c.clip();
  wash(c,-288,-304,576,300,'#DDEBDA','#C4D9CF');
  if(opening){
    tr(c,0,-157,1,1,0,()=>{rr(c,-206,-90,412,181,28,'#F5F7EB');fileChip(c,-176,-64,.61);tx(c,'销售表.csv',-138,-43,21,C.ink,650);tx(c,'做一张能切换月份的图',-176,7,26,C.ink,600);dot(c,-166,52,5,5,'#478369');tx(c,'要求已发送',-151,58,17,'#477664',600);});
  }else if(ending){tr(c,0,-152,.81,.81,0,()=>webpage(c,277.5, true,0,0));}
  else if(mode==='quarter'){tr(c,0,-146,.90,.90,0,()=>{rr(c,-247,-107,494,221,26,'#F6F7EC');tx(c,'销售月报',-215,-49,32,C.ink,700);monthTabs(c,-213,-18,2,.88);const k=vel(t,76.65,77.55);alpha(c,k,()=>{rr(c,-213,35,196,43,20,'#DBEADD');tx(c,'＋ 季度筛选',-115,63,20,C.green,650,'center');});graph(c,53,-43,148,91,2,1);});}
  else{
   tr(c,0,-141,.68,.68,0,()=>{rr(c,-265,-140,530,253,28,'#F6F8ED');terminalUnit(c,-117,-18,.49,true);tx(c,'本机工具运行中',-42,-34,25,C.ink,650);const p=(t-69.86)*.28-Math.floor((t-69.86)*.28);rr(c,-41,-1,182,8,4,'#D9E1D7');rr(c,-41,-1,18+p*157,8,4,C.green);dot(c,-32,42,4,4,'#75A48C');tx(c,'小帅的电脑',-17,48,18,'#667D70',600);});
  }
  c.restore();c.restore();
 }
 const cover=vel(lid,.88,.99);alpha(c,cover,()=>{path(c,'M 339 447 Q 345 440 364 439 L 925 439 Q 940 439 946 448 L 983 503 Q 990 512 969 514 L 313 514 Q 302 512 309 503 Z','#C5D0C6','#657E75',2.5);dot(c,645,474,15,4,'#A2B4A9');});
 dot(c,903,517,3.4,1.5,lid>.98?'#89988B':'#4F9477');
 c.restore();
}
const sourceX=110,sourceY=167,sourceW=393,sourceH=303;
const webX=686,webY=158,webW=489,webH=310;
const links={
 header:[[430,268],[514,267],[535,467],[618,482]],
 field:[[636,482],[770,501],[710,346],[776,321]],
 error:[[768,359],[756,507],[664,557],[573,557]],
 correction:[[575,557],[599,563],[618,530],[618,489]]
};
function tabBar(c,x,y,w,name){
 for(let i=0;i<3;i++)dot(c,x+26+12*i,y+24,3.5,3.5,['#EAAA91','#E8C981','#A4BFAB'][i]);
 tx(c,name,x+76,y+29,16,'#526762',600,'left');
 line(c,[[x+18,y+47],[x+w-18,y+47]],'#DCE5D9',1.1);
}
function sourceTable(c,t){
 const x=sourceX,y=sourceY,w=sourceW;surface(c,x,y,w,sourceH,34,'#FCFCF4');tabBar(c,x,y,w,'销售表.csv');
 const rowTime=vel(t,30.39,31.62),headerTime=vel(t,32.72,33.77);
 tx(c,'月度销售记录',x+27,y+83,27,C.ink,700);
 rr(c,x+19,y+101,w-38,37,17,'#EEF2E8');
 tx(c,'月份',x+36,y+127,19,'#647B6E',600);tx(c,'销售额',x+192,y+127,20,'#32574D',700);
 alpha(c,headerTime,()=>{rr(c,x+179,y+101,126,36,17,'#DCEBDD');tx(c,'销售额',x+192,y+127,20,'#275B50',700);});
 const numbers=['12,000','18,000','15,000'],months=['一月','二月','三月'];
 for(let j=0;j<3;j++){
  const ry=y+153+j*45;
  if(j===2)alpha(c,rowTime,()=>{rr(c,x+17,ry-5,w-34,39,19,'#F9E6D7');rr(c,x+20,ry+5,4,17,2,C.red);});
  tx(c,months[j],x+36,ry+20,21,j===2?'#8E493A':'#4D6159',600);
  tx(c,numbers[j],x+192,ry+20,23,j===2?'#923E31':'#364D46',j===2?700:600,'left',true);
  if(j!==2)line(c,[[x+35,ry+32],[x+w-31,ry+32]],'#E4E8DF',1);
 }
}
function resultBrowser(c,t){
 const x=webX,y=webY,w=webW;const empty=vel(t,37.30,38.55),ok=vel(t,42.71,43.9),mark=t>=45.16;
 surface(c,x,y,w,webH,35,'#FFFCF3');tabBar(c,x,y,w,'localhost  /  销售月报');
 tx(c,'销售月报',x+28,y+92,31,C.ink,700);monthTabs(c,x+29,y+111,ok>.1?(mark?2:0):-1,.83);
 if(ok<.05){
  tx(c,'—',x+28,y+223,53,'#A2ACA1',600,'left',true);
  tx(c,empty>.25?'没有读到销售额':'等待数据',x+30,y+257,18,empty>.25?'#A45843':'#7A8A7B',600);
 }else{
  tx(c,(mark?'15,000':'12,000'),x+27,y+224,51,C.ink,700,'left',true);tx(c,'销售额（元）',x+30,y+257,16,C.green,600);
 }
 graph(c,x+228,y+135,225,104,ok>.1?(mark?2:0):-1,ok,ok<.05);
 const p=vel(t,43.9,45.09);if(t>=43.9){const pos=bezier([[907,424],[900,377],[884,308],[webX+169,webY+124]],p);aliasCursor(c,...pos,weight(t,45.02,45.16,45.21,45.38));ring(c,webX+169,webY+124,t,45.16);}
}
function lens(c,t){
 // Shared world positions. Each movement is motivated by the previous object.
 const model=vel(t,21.55,24.45),read=vel(t,25.27,28.38),table=vel(t,28.35,30.47);
 const wide=vel(t,33.41,35.46),target=vel(t,35.44,36.74),near=vel(t,38.25,39.82),reveal=vel(t,42.1,44.12),result=vel(t,44.53,46.12),proof=vel(t,46.1,47.41);
 let x=-618+58*model+393*read+474*table+327*wide+86*target-71*near+112*reveal+124*result-225*proof;
 let y=326+8*read-17*table+5*wide+54*near-39*reveal-14*result+11*proof;
 let z=1.10+.16*model-.08*read+.20*table-.43*wide+.05*target+.045*near+.09*reveal+.17*result-.35*proof;
 camera(c,x,y,z);
}
function readingWorld(c,t){
 // One continuous shot from the read call, to the real March row, to the browser.
 c.save();lens(c,t);
 wash(c,-2300,-650,5390,2200,'#F8F4E9','#EEF2E7');glow(c,140,194,774,'rgba(255,255,246,.86)');
 wire(c,[[-1717,505],[-918,484],[-507,510],[-109,498]],'#D7DED1',1.2);
 const readPath=[[-585,281],[-467,147],[-340,144],[-190,275]],ret=[[-160,317],[-46,360],[6,205],[127,205]];
 wire(c,readPath,'#CDDBD1',3.5);wire(c,ret,'#DAE3D6',3.5);
 modelUnit(c,-620,310,.80,t,true);terminalUnit(c,-152,316,.81,t>=27.15);
 tx(c,'模型',-620,423,23,C.ink,650,'center');tx(c,'执行工具',-152,423,23,C.ink,650,'center');
 const send=vel(t,24.53,27.02);if(t>=23.8&&t<27.58){const p=bezier(readPath,send);
   wire(c,readPath,'#73A58E',3.5,send);rr(c,p[0]-44,p[1]-20,88,40,18,'#F6CE87','#D0B574',1.2);tx(c,'读表',p[0],p[1]+7,21,C.ink,700,'center');}
 const tab=vel(t,27.48,29.94);wire(c,ret,'#83AC97',3,tab);
 if(t>=27.48&&t<29.97){const p=bezier(ret,tab);tr(c,...p,.67,.67,0,()=>fileChip(c,-18,-20));}
 sourceTable(c,t);
 resultBrowser(c,t);
 // A physical trace first shows where the browser is drawing data from.
 const col=vel(t,33.9,35.83),hop=vel(t,35.77,36.82);
 const sourceRoute=[[433,278],[531,217],[554,355],[689,340]];
 wire(c,sourceRoute,'#D3DDD1',2.6);wire(c,sourceRoute,'#80AB96',3.3,col);
 if(col>.01&&col<1){const pt=bezier(sourceRoute,col);dot(c,...pt,5,5,'#628E79');}
 if(hop>.0&&t<38.04){const p=bezier(sourceRoute,1-hop*.41);
  alpha(c,1-vel(t,37.35,38.04),()=>{rr(c,p[0]-46,p[1]-17,94,34,16,'#DCEADA','#9EBBAB',1.2);tx(c,'销售额',p[0],p[1]+6,17,'#35745E',650,'center');});}
 // The browser stays in view while its failed lookup is traced back to code.
 const inspect=vel(t,36.83,38.05),keyShown=vel(t,37.70,38.50),fix=vel(t,41.72,42.54);
 const wrongRoute=[[webX+61,webY+227],[webX+68,491],[687,493],[623,485]];
 if(inspect>0)wire(c,wrongRoute,fix>.63?'#76A591':'#CE9176',2.7,inspect);
 if(keyShown>0){alpha(c,keyShown*(1-vel(t,45.02,46.27)),()=>{
  rr(c,461,458,262,56,21,'#344B51');
  tx(c,'row[',481,495,24,'#CCDBD4',600,'left',true);
  rr(c,531,467,fix>.65?132:105,36,12,fix>.65?'#427767':'#855849');
  tx(c,fix>.65?'"销售额"':'"金额"',fix>.65?597:584,492,22,'#FFF6E5',650,'center');
  tx(c,']',fix>.65?672:648,495,23,'#CCDBD4',600,'left',true);
 });}
 if(t>=39.04&&t<43.37){
  const toModel=vel(t,40.20,41.22),returning=vel(t,41.34,42.52),show=weight(t,39.04,39.54,42.60,43.37);
  alpha(c,show,()=>{
    rr(c,456,546,117,42,19,'#E7EEDF','#A8BFAE',1.3);dot(c,479,567,5,5,toModel>.95?C.green:'#B4C5B6');tx(c,'模型',518,575,19,C.ink,650,'center');
    let trace=[[731,417],[821,512],[713,563],[573,566]];wire(c,trace,'#CA9580',2.4,toModel);
    if(toModel>.01&&toModel<1){const q=bezier(trace,toModel);dot(c,...q,6,6,C.red);}
    const repl=[[573,567],[610,566],[601,530],[596,496]];wire(c,repl,'#82A993',2.4,returning);
    if(returning>.01&&returning<1){const q=bezier(repl,returning);dot(c,...q,6,6,C.green);}
  });
 }
 if(t>=42.47&&t<44.52){const good=vel(t,42.48,43.66);
  const pathBack=[[632,476],[734,472],[683,381],[webX+52,webY+225]];wire(c,pathBack,'#79A88E',3.5,good);const pt=bezier(pathBack,good);alpha(c,1-vel(t,43.67,44.51),()=>dot(c,...pt,6,6,C.green));}
 if(t>=46.04){const trace=vel(t,46.04,47.36);
  const proof=[[webX+61,webY+232],[655,535],[579,510],[sourceX+292,sourceY+257]];
  wire(c,proof,'#CD906D',2.5,trace);const pt=bezier(proof,trace);dot(c,...pt,5,5,'#DE946F');}
 c.restore();
}
export function desk(c,t){
 c.save();c.lineCap='round';c.lineJoin='round';rect(c,0,0,1280,720,C.paper);
 if(t<12.52)intro(c,t);
 else if(t<21.55)laptopOnly(c,t,'first');
 else if(t<49.05)readingWorld(c,t);
 else if(t<69.86)loopSchematic(c,t);
 else if(t<76.50)laptopOnly(c,t,'local');
 else if(t<79.35)laptopOnly(c,t,'quarter');
 else if(t<102.1)routed(c,t);
 else if(t<279){studio(c,t,{focusX:1458,focusY:323,zoom:1.42+.12*vel(t,274.03,276.14),view:'result',portraitOn:false});}
 else if(t<292.11)circuitOutro(c,t);
 else laptopOnly(c,t,'last');
 if(t>=48.02&&t<49.57){const a=vel(t,48.03,49.57),rise=vel(t,48.02,48.32);alpha(c,rise,()=>ticket(c,mix(392,952,a),mix(438,313,a)-45*sin(PI*a),mix(.57,.75,a),-.16*sin(PI*a),'03'));}
 c.restore();
}

