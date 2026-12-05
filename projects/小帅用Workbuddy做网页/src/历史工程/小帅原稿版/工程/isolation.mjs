// The red March plot is the witness that survives changes of environment.
import {txt as text, rr as rect, strokeRoute as trace} from './ink.mjs';
import {groundColor,loopMark,toolMark,modelMark,webMark,fileMark,workspaceMark,instanceMark,stageBridge} from './props.mjs';
const bridge=stageBridge();
const ink='#232940', paper='#F7F4EB', ivory='#FFFDF6', red='#EF684D', gold='#F3BB4F', teal='#287D79';
const aqua='#A4D7C7', lemon='#F8DA89', steel='#838FA1', deep='#151C30', slate='#35405A', grey='#BFBFB5', rose='#FCC7AA';
const pi=Math.PI, tau=pi*2,clamp=v=>Math.max(0,Math.min(1,v)),mix=(a,b,u)=>a+(b-a)*u;
function ease(t,a,b){const u=clamp((t-a)/(b-a));return u*u*u*(10+u*(-15+u*6));}
function hit(t,at,size,d=7,r=26){const dt=t-at;return dt>=0?size*Math.exp(-dt*d)*Math.sin(dt*r):0;}
function win(t,a,b,c,d){return ease(t,a,b)*(1-ease(t,c,d));}
function pose(c,x,y,k,angle,fn){c.save();c.translate(x,y);c.scale(k,k);if(angle)c.rotate(angle);fn();c.restore();}
function opacity(c,a,fn){if(a<=.001)return;c.save();c.globalAlpha*=Math.min(1,a);fn();c.restore();}
function paint(c,fill,stroke,lw){if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw;c.stroke()}}
function poly(c,pts,fill=null,stroke=null,lw=2,close=true){c.beginPath();c.moveTo(...pts[0]);for(let i=1;i<pts.length;i++)c.lineTo(...pts[i]);if(close)c.closePath();paint(c,fill,stroke,lw);}
function ln(c,pts,col,lw=3){poly(c,pts,null,col,lw,false)}
function oval(c,x,y,rx,ry,fill,stroke=null,lw=2){if(rx<=0||ry<=0)return;c.beginPath();c.ellipse(x,y,rx,ry,0,0,tau);paint(c,fill,stroke,lw)}
function arc(c,x,y,r,a,b,col,lw=2){c.beginPath();c.arc(x,y,r,a,b);paint(c,null,col,lw)}
function curve(c,x,y,c1x,c1y,c2x,c2y,ex,ey,col,lw=3){c.beginPath();c.moveTo(x,y);c.bezierCurveTo(c1x,c1y,c2x,c2y,ex,ey);paint(c,null,col,lw);}
function lab(c,s,x,y,sz=21,col=ink,align='center',weight=700){text(c,s,x,y,sz,{fill:col,weight,align,base:'middle'});}
function mono(c,s,x,y,sz=17,col=ink,align='center'){text(c,s,x,y,sz,{fill:col,weight:600,align,base:'middle',font:'Film Mono'});}
function screw(c,x,y,r=4,col=steel){oval(c,x,y,r,r,col,ink,1.3);ln(c,[[x-r*.5,y+r*.5],[x+r*.5,y-r*.5]],ink,1.15)}
function view(c,tx,ty,k,fn){pose(c,640,345,k,0,()=>pose(c,-tx,-ty,1,0,fn));}
function shadow(c,x,y,w,h){oval(c,x,y,w,h,'rgba(28,34,42,0.09)');}
function bg(c,col){if(col===slate){c.fillStyle='#DCE4D8';c.fillRect(0,0,1280,720);}}
function marks(c,x,y,w,h,col){for(let i=0;i<4;i++){const sx=i%2?1:-1,sy=i>1?1:-1;ln(c,[[x+sx*(w-15),y+sy*h],[x+sx*w,y+sy*h],[x+sx*w,y+sy*(h-15)]],col,2.5)}}
// The centre is the single shared file slot: the second sheet obscures the first in-register.
function file(c,x,y,k,who=0,angle=0){const kind=who?'gallery':'html';bridge.place(c,kind,x,y,k*1.25,angle,(g,xx,yy,s,a)=>fileMark(g,xx,yy,s,kind,a));}
function smallFile(c,x,y,k,kind){fileMark(c,x,y,k*.37,kind,-.035);}
function ownerBadge(c,x,y,k,other){pose(c,x,y,k,0,()=>{
 const accent=other?teal:red, tint=other?'#DFEDE3':'#F8DFCD';
 rect(c,-41,-41,82,82,26,tint,other?'#9BBCAF':'#D3A493',1.4);
 if(other){
   trace(c,[[-24,18],[-7,-11],[5,5],[13,-5],[24,17]],1,accent,4,5);
   oval(c,15,-17,5,5,gold);
 }else [23,39,32].forEach((h,j)=>rect(c,-22+16*j,17-h,11,h,4,j===2?accent:'#D8AB91'));
 });}
function platen(c,x,y,k,caption){pose(c,x,y,k,0,()=>{shadow(c,10,61,170,18);poly(c,[[-141,-21],[-110,-55],[136,-55],[155,-23],[155,44],[-141,44]],'#C1C7C9',ink,3.5);poly(c,[[-141,-21],[-110,-55],[136,-55],[155,-23]],'#E2E3D9',ink,3);rect(c,-123,-16,256,44,8,ivory,ink,2);ln(c,[[-86,-34],[93,-34]],ink,9);lab(c,caption,5,7,19);screw(c,-113,6,3.8);screw(c,123,6,3.8);});}
function collision(c,t){
 bg(c,paper);const a=ease(t,104.4,106),b=ease(t,108.35,109.78),h=ease(t,110.1,111.5);
 const first=win(t,104.1,104.79,105.18,106.22),second=win(t,107.75,108.63,109.08,109.80);
 view(c,640-107*first+125*second,338+22*b,1.11+.19*first+.28*ease(t,107,109.8)-.11*ease(t,111.5,112.83),()=>{
 opacity(c,1-.52*b,()=>{ownerBadge(c,227,183,.88,false);lab(c,'小帅',227,245,22);ownerBadge(c,1047,183,.88,true);lab(c,'另一位用户',1047,245,22);});
 trace(c,[[254,220],[310,256],[338,307],[423,307],[487,373]],ease(t,102.12,103.18),'#CBA696',2.5);trace(c,[[1020,220],[966,254],[925,307],[845,307],[777,373]],ease(t,102.6,103.75),'#9EBFB2',2.5);
 platen(c,640,474,1,'共享目录');file(c,mix(398,640,a),mix(293,355,a)-62*Math.sin(pi*a),.88,0,-.13*(1-a)+.045*Math.sin(pi*a));
 file(c,mix(880,640,b),mix(291,355,b)-72*Math.sin(pi*b)+hit(t,109.78,6),.88,1,.14*(1-b)-.05*Math.sin(pi*b));
 opacity(c,ease(t,109.55,110.25),()=>{ln(c,[[730,328],[772,306],[801,306]],teal,2.5);lab(c,'后一次写入',811,305,21,teal,'left');});
 opacity(c,h,()=>{ln(c,[[552,379],[525,410],[484,410]],red,2);lab(c,'已被覆盖',478,410,20,red,'right');});
 });
}
function cart(c,x,y,w,h,top,front,side){const dx=29,dy=-19;poly(c,[[x-w/2,y],[x-w/2+dx,y+dy],[x+w/2+dx,y+dy],[x+w/2,y]],top,ink,2.8);poly(c,[[x+w/2,y],[x+w/2+dx,y+dy],[x+w/2+dx,y+dy+h],[x+w/2,y+h]],side,ink,2.8);rect(c,x-w/2,y,w,h,3,front,ink,2.8);}
function screen(c,x,y,k,accent,fail=false){bridge.place(c,'tool',x,y,k*.91,0,(g,xx,yy,s)=>{toolMark(g,xx,yy,s,fail?1:0);if(fail)pose(g,xx+29*s,yy-12*s,s,0,()=>{oval(g,0,0,13,13,red);mono(g,'×',0,0,19,ivory);});});}
function aerial(c,x,y,k){pose(c,x,y,k,0,()=>{ln(c,[[0,18],[0,-18]],ink,3);oval(c,0,-20,4,4,teal,ink,1.5);for(let i=0;i<2;i++)arc(c,0,-20,10+i*8,-2.6,-.5,teal,2);rect(c,-10,16,20,4,1,ink);});}
function gauge(c,x,y,v,tint){oval(c,x,y,24,24,ivory,ink,2);for(let i=0;i<6;i++){let a=-pi*.85+i*pi*.7/3;ln(c,[[x+Math.cos(a)*16,y+Math.sin(a)*16],[x+Math.cos(a)*19,y+Math.sin(a)*19]],ink,1.6);}const ang=mix(-pi*.84,-pi*.18,v);ln(c,[[x,y],[x+16*Math.cos(ang),y+16*Math.sin(ang)]],tint,3);oval(c,x,y,3,3,ink);}
function vm(c,x,y,k,who,p){if(p>.002)instanceMark(c,x,y+22+(1-p)*40,k*.78,{serial:who?'VM / B':'VM / A',phase:.7});}
function cell(c,x,y,k,who,t,p){
 const col=who?teal:red,pastel=who?aqua:rose;
 pose(c,x,y,k,0,()=>{shadow(c,10,103+50*p.vm,162,14);vm(c,0,83,1,who,p.vm);cart(c,0,27,314,61,'#E7E9DE',pastel,who?'#82AAA0':'#D59C88');
 oval(c,-136,59,7,7,col,ink,1.8);lab(c,who?'另一位用户的目录':'小帅的工作区',-9,57,20);for(let i=0;i<4;i++)ln(c,[[105+i*7,48],[101+i*7,66]],ink,1.5);
if(p.wall>.001){const h=24+188*p.wall;opacity(c,p.wall,()=>workspaceMark(c,2,24-h/2,318,h,{title:false}));}
 if(!who&&p.controls>.01)opacity(c,p.controls,()=>{aerial(c,105,-95,.9);gauge(c,62,-124,p.limit,gold);lab(c,'内存',60,-87,13);});
 file(c,mix(0,-10,p.tools)+(who?0:hit(t,130.32,5.5,5,30)),-56,mix(.7,.58,p.tools),who,who?.03:-.035);
 opacity(c,p.tools,()=>{
  const bx=-102,by=6*p.tools;
  webMark(c,bx,by,.225,{month:2,kind:who?'gallery':'sales'});
  screen(c,76,12-40*p.tools,.65,who?aqua:gold,p.fail&&!who);if(!who)smallFile(c,-130,27-18*p.tools,.29,'csv');
 });
 if(!who&&p.wave>.001&&p.wave<1){c.save();c.beginPath();c.rect(-146,-170,292,195);c.clip();opacity(c,1-p.wave,()=>{for(let i=0;i<2;i++){const r=p.wave*230-i*20;if(r>0)arc(c,75,-31,r,0,tau,red,3-i);}});c.restore();}
// The mint double edge remains visible at both scales.
 });}

// Extreme close-up through the right wall of A. The neighbouring compartment stays visible through the glass.
function fault(c,t) {
 bg(c,'#E9ECE1');
 const enter=ease(t,124.97,125.93),network=ease(t,125.45,126.31),memory=ease(t,126.47,127.58),launch=ease(t,129.39,130.32),retract=ease(t,130.37,130.95),settle=ease(t,131.18,132.54);
 const wallX=810,camX=667+82*windowFocus(t),zoom=1.05+.12*enter+.17*windowFocus(t)-.16*settle;
 view(c,camX,350,zoom,()=>{
  poly(c,[[-1000,150],[wallX,150],[wallX,498],[-1000,498]],'#F5E3D3');
  poly(c,[[wallX+14,150],[1850,150],[1850,498],[wallX+14,498]],'#DBE9DB');
  poly(c,[[-1000,498],[wallX,498],[wallX+65,458],[1850,458],[1850,560],[-1000,560]],'#CED6C8',ink,2.4);
  // Behind the divider is the neighbouring user's own website.
  file(c,1023,350,.94,1,.045);lab(c,'另一位用户',1031,202,24,teal);
  // A port with a small shutter and a dial bound to the two limits.
  rect(c,303,222,191,207,14,ivory,ink,3.3);screw(c,317,237,4);screw(c,478,413,4);
  gauge(c,399,298,memory,gold);lab(c,'内存上限',399,348,23);
  rect(c,338,377,119,19,4,slate,ink,2);for(let i=0;i<7;i++)rect(c,346+i*15,381,10,11,1,i<memory*5?gold:steel);
  aerial(c,642,247,1.3);lab(c,'获准的网络',637,180,23,teal);
  trace(c,[[641,269],[641,292],[719,292],[746,268],[810,268]],network,teal,3.2);
  screen(c,609,392,1.37,gold,t>=129.45);lab(c,'小帅的工作区',516,468,25);
  // The short circuit branches from the terminal. The tip has a single exact point of contact.
  const path=[[668,371],[699,366],[710,339],[727,385],[747,348],[761,368],[779,351],[810,351]];
  if(launch>.01&&retract<.99)opacity(c,1-.82*retract,()=>trace(c,path,launch,red,5));
  // Refraction and the front-channel posts re-occlude everything in A.
workspaceMark(c,240,325,1140,357,{title:false,face:'rgba(167,200,174,.035)'});workspaceMark(c,1187,325,713,357,{title:false,face:'rgba(167,200,174,.035)'});
  const flare=clamp((t-130.32)/.76);if(t>=130.32&&flare<1){opacity(c,1-flare,()=>{for(let i=0;i<8;i++){const a=pi*.52+i*pi*.14,ri=8+flare*17,ro=16+flare*32;ln(c,[[wallX+ri*Math.cos(a),351+ri*Math.sin(a)],[wallX+ro*Math.cos(a),351+ro*Math.sin(a)]],red,4);}});}
  opacity(c,ease(t,130.62,131.17),()=>{lab(c,'止于边界',774,430,22,red,'right');});
 });
}
function windowFocus(t){return win(t,128.87,129.81,131.26,132.58);}

function workspaces(c,t){
 // Fault close-up is assembled with the neighbouring file as its match object.
 bg(c,paper);const split=ease(t,112.83,114.7),tools=ease(t,115.8,117.55),neighbor=ease(t,118.85,120.55),wall=ease(t,121.75,123.05),ctrl=ease(t,124.95,126.48),vmP=ease(t,133.55,135.18);
 const toolClose=win(t,115.63,116.82,118.76,120.22),vmClose=win(t,133.66,134.74,140.3,141.19);
 const zoom=1.49-.23*ease(t,113,115.12)+.50*toolClose+.19*vmClose;
 view(c,640-203*toolClose-76*vmClose,353+41*vmClose,zoom,()=>{
 const ax=mix(613,408,split),bx=mix(667,861,split),cy=403;opacity(c,split*.68,()=>{ln(c,[[640,159],[640,466]],'#C3C5B9',1.3);});
 const p={wall,tools,vm:vmP,controls:ctrl,limit:ease(t,126.7,127.8),fail:t>=130.25,wave:t>=139.56?clamp((t-139.56)/.42):clamp((t-130.32)/1.2)};
 cell(c,bx,cy,.93,1,t,{...p,tools:neighbor,wall:wall*.96,controls:0,fail:false});cell(c,ax,cy,.93,0,t,p);
 opacity(c,wall*(1-ease(t,133.7,134.65)),()=>lab(c,'沙箱',ax+9,191,30,teal));
 if(vmP>.01){[['身份',-70],['存储',0],['网络',70]].forEach(([s,dx],j)=>opacity(c,ease(t,136.84+j*.68,137.4+j*.68),()=>{trace(c,[[ax+dx,549],[ax+dx,560]],1,'#97ADA1',1.6);lab(c,s,ax+dx,578,17,teal);}));opacity(c,vmP*(1-ease(t,140.4,141.05)),()=>lab(c,'轻量虚拟机',ax+5,190,29));}
opacity(c,ease(t,140.65,141.9),()=>{bridge.place(c,'loop',ax+5,165,.62,0,(g,xx,yy,k)=>loopMark(g,xx,yy,k,t*.13));lab(c,'循环放哪里？',ax+98,169,22,ink,'left');});
 });
}


function engine(c,t){
 const inside=ease(t,154.53,156.88),move=inside+hit(t,156.89,.009);
 const pull=ease(t,144.52,145.74),remote=ease(t,161.9,163.17);
 const hands=win(t,151.52,151.97,153.93,154.4),follow=ease(t,152.27,153.60);
 const z=1.02+.07*pull-.08*remote+.06*hands,vx=637+17*inside+hands*(-42+82*follow),vy=345;
 view(c,vx,vy,z,()=>{
  workspaceMark(c,844,365,551,275,{title:'沙箱'});
  const lx=mix(344,747,move),ly=350-34*Math.sin(pi*inside),lk=.94-.19*inside;
  const tx=981,ty=353,tk=1.04,fromX=lx+117*lk,toolLeft=tx-59*tk;
  const gap=toolLeft-fromX,rise=Math.min(31,gap*.17);
  const upper=[[fromX,ly],[fromX+gap*.13,ly],[fromX+gap*.34,ly-rise],[fromX+gap*.66,ly-rise],[fromX+gap*.87,ty],[toolLeft,ty]];
  const returnY=ty+64;
  const lower=[[tx,ty+43*tk],[tx,returnY],[tx-(tx-lx)*.36,returnY],[lx,returnY],[lx,ly+56*lk]];
  trace(c,upper,1,'#D0DCD1',2.5,32);trace(c,lower,1,'#D0DCD1',2.5,32);
  const out=t<154.53?ease(t,146.38,149.14):ease(t,157.08,158.19);
  const back=t<154.53?ease(t,150.05,152.47):ease(t,158.24,159.39);
  for(const [pts,p,col] of [[upper,out,red],[lower,back,teal]]){
   const tip=trace(c,pts,p,col,3.3,32);
   if(p>.002&&p<.998)oval(c,...tip,5.5,5.5,ivory,col,2);
  }
  const toolPulse=win(t,148.95,149.18,149.34,149.68)+win(t,158.02,158.2,158.42,158.77);
  bridge.place(c,'loop',lx,ly,lk,0,(g,xx,yy,k)=>loopMark(g,xx,yy,k,t*.13));
  bridge.place(c,'tool',tx,ty,tk,0,(g,xx,yy,k)=>toolMark(g,xx,yy,k*(1+.028*toolPulse),toolPulse));
  opacity(c,1-hands,()=>lab(c,'执行工具',tx,ty-68,20));
  opacity(c,hands,()=>{lab(c,'脑 · 决定下一步',lx,ly-78,23,teal);lab(c,'手 · 执行这一步',tx,ty-68,23,ink);});
  const boxY=mix(481,354,inside),boxH=mix(40,71,inside),boxW=mix(187,196,inside),boxX=mix(345,350,inside);
  rect(c,boxX-boxW/2,boxY-boxH/2,boxW,boxH,18,inside>.97?'#E7EBDC':ivory,'#ACB9AA',1.4);
  const names=ease(t,159.48,160.2);
  opacity(c,1-names,()=>lab(c,'服务端',boxX,boxY,19));opacity(c,names,()=>lab(c,'启动 · 授权 · 回收',boxX,boxY,18));
  opacity(c,(1-inside)*ease(t,146.2,147.1),()=>lab(c,'执行指令',680,293,19,red));
  opacity(c,(1-inside)*ease(t,149.91,150.62),()=>lab(c,'执行结果',690,455,19,teal));
  opacity(c,inside,()=>{trace(c,[[448,354],[492,354],[508,382],[535,382],[568.5,382]],ease(t,159.84,161.42),'#88A296',2.7,23);});
  opacity(c,remote,()=>{modelMark(c,874,126,.73,ease(t,163.25,164.15));lab(c,'远端模型',960,132,19,ink,'left');trace(c,[[lx,ly-56*lk],[lx,215],[797,207],[797,126],[833,126]],ease(t,162.9,164.25),teal,2.7,32);});
  bridge.place(c,'html',1082,400+9*inside,.47,0,(g,xx,yy,k,a)=>fileMark(g,xx,yy,k,'html',a));
 });
}
function fan(c,x,y,r,t,col,active=true){pose(c,x,y,r/30,0,()=>{oval(c,0,0,30,30,deep,ink,2.4);for(let j=0;j<5;j++)pose(c,0,0,1,(active?t*.95:0)+j*tau/5,()=>{c.beginPath();c.moveTo(2,-4);c.bezierCurveTo(3,-17,16,-25,21,-16);c.bezierCurveTo(24,-9,14,-2,4,2);c.closePath();paint(c,col,null,0);});oval(c,0,0,5,5,steel,ink,1.3);});}
function preview(c,x,y,k,t,on,restored){
 pose(c,x,y,k,0,()=>{rect(c,-64,-32,126,63,5,deep,steel,2);const col=on?aqua:steel;
  ln(c,[[-49,3],[45,3]],'#45506B',1.4);
  const pt=[];for(let i=0;i<45;i++){const xx=-49+i*2.25;let yy=3;if(on){const phase=((xx+t*37)%39+39)%39;const u=(phase-19)/3;yy-=20*Math.exp(-u*u)+5*Math.sin((phase-9)*.59)*Math.exp(-Math.pow((phase-21)/8,2));}pt.push([xx,yy]);}
  ln(c,pt,col,2.7);oval(c,-49,-21,3,3,on?gold:steel);mono(c,on?'LIVE':'STOP',-37,-21,10,col,'left');
 });
}
function host(c,x,y,k,t,isNew,on){instanceMark(c,x,y+10*k,k*1.2,{phase:on?t*.85:0,on,serial:isNew?'VM / 02':'VM / 01',selected:isNew});}
function drive(c,x,y,k,amount=0){
 pose(c,x,y,k,0,()=>{
  shadow(c,0,86,165,14);poly(c,[[-152,-7],[-116,-33],[143,-33],[165,-10],[165,51],[140,70],[-152,70]],'#789D97',ink,3);
  poly(c,[[-152,-7],[-116,-33],[143,-33],[120,-7]],'#B3D7CB',ink,2.6);
  rect(c,-152,-7,273,77,8,aqua,ink,3);rect(c,-135,5,159,49,6,deep,ink,2);
  lab(c,'持久化目录',-56,30,22,ivory);
  opacity(c,1-amount,()=>{for(let j=0;j<4;j++)ln(c,[[46+j*12,13],[40+j*12,43]],teal,3);});
  opacity(c,amount,()=>{rect(c,32,8,79,38,9,'#E5ECDB','#6D9082',1.6);mono(c,'15,000',72,28,17,'#33584E');});
  oval(c,106,57,3.2,3.2,'#D4E7C8','#577F73',1.2);screw(c,-139,58,3.3);
 });
}
function snapshot(c,x,y,k,active){
 pose(c,x,y,k,0,()=>{for(let j=2;j>=0;j--)rect(c,-86+j*7,-56-j*6,171,116,8,j===0?ivory:steel,ink,2.5);
  rect(c,-72,-41,141,71,3,slate,ink,2);for(let j=0;j<4;j++){rect(c,-60+j*16,-13-(j%3)*6,10,28+(j%3)*6,1,j%2?gold:aqua);}
  ln(c,[[10,-6],[21,-6],[27,-21],[33,8],[39,-5],[54,-5]],rose,2.4);lab(c,'环境快照',0,45,17);
 });
}
// A service monitor fills the frame at the instant the preview loses its heartbeat.
function wavePoints(x,y,w,n,amp,phase,alive=1){
 const pts=[];for(let i=0;i<=n;i++){const u=i/n,raw=((u*3.65+phase)%1+1)%1;
  const v=Math.exp(-(((raw-.50)/.055)**2))-.35*Math.exp(-(((raw-.59)/.045)**2))-.2*Math.exp(-(((raw-.40)/.045)**2));
  pts.push([x+u*w,y-amp*v*alive]);}return pts;
}
function beam(c,x1,y1,x2,y2,w,col){poly(c,[[x1,y1],[x1+w,y1],[x2+w,y2],[x2,y2]],col);}
function bench(c,t){
 bg(c,paper);const u=ease(t,166,168.3);
 beam(c,235+45*u,0,-65+45*u,612,128,'#F8F0DF');beam(c,419+45*u,0,119+45*u,612,42,'#F8F0DF');
 ln(c,[[0,508],[1280,508]],'#B6BAB3',1.3);
 poly(c,[[0,509],[1280,509],[1280,723],[0,723]],'#F3EFE5');
 ln(c,[[0,551],[1280,551]],'#CECCBE',1.4);ln(c,[[510,510],[122,720]],'#D1CEBF',1.2);
}
function foreCalendar(c,x,y,k,u) {
 pose(c,x,y,k,-.055,()=>{
  poly(c,[[-166,-190],[138,-190],[178,170],[132,201],[-169,173]],ink,ink,3);
  rect(c,-172,-189,312,359,12,ivory,ink,4);rect(c,-172,-189,312,84,12,red,ink,4);
  for(const xx of [-115,-24,68]){rect(c,xx,-207,15,40,7,steel,ink,3);oval(c,xx+7,-178,3,4,ink);}
  lab(c,'小帅的工作日历',-7,-145,28,ivory);mono(c,'02',-13,-2,124,ink);lab(c,'第二天',-13,114,29,teal);
  const flip=clamp(u);
  if(flip<.999){c.save();c.translate(-172,-106);c.transform(1,-.19*Math.sin(pi*flip),0,1-flip,0,0);
   rect(c,0,0,312,270,7,ivory,ink,3);mono(c,'01',155,86,137);lab(c,'前一天',155,218,29,steel);
   const fold=flip*100;poly(c,[[312-fold,270],[312,270-fold],[312,270]],'#C5C8BD',ink,2);c.restore();}
 });
}
function morning(c,t){
 bench(c,t);
 const flip=ease(t,166.15,166.99)+hit(t,167,.022),pull=ease(t,167.22,169.02),grab=ease(t,168.98,171.4);
 const dayX=mix(432,92,pull),dayK=mix(1.74,.65,pull);
 // The calendar is close to lens; the machine appears behind it as the camera trucks right.
 const off=225*(1-pull);host(c,712+off,350,1.13,t,false,true);drive(c,712+off,505,1.09,0);file(c,1007+off,329,.92,0,.045);
 opacity(c,pull*(1-grab),()=>{ln(c,[[1014,435],[1040,466],[1092,466]],teal,2.5);[red,teal,gold].forEach((v,j)=>oval(c,1108+j*30,466,11,11,v,ink,1.8));});
 foreCalendar(c,dayX-300*grab,310,dayK,flip);
 if(t>169.15){opacity(c,ease(t,169.15,169.99),()=>{marks(c,1007,329,87,104,red);lab(c,'网页还在吗？',1005,173,24,ink);});}
}
function dock(c,t){
 bench(c,t);
 const drop=ease(t,178.60,179.75),incoming=ease(t,180.12,181.53),land=hit(t,181.55,5.5);
 const settle=ease(t,171.24,172.72),fileU=ease(t,174.95,176.48),macro=ease(t,177.34,179.50),badge=ease(t,180.34,181.76);
 // Camera sits beside the contacts. The base is a foreground surface, independent of the shell.
 view(c,629-61*macro,382-12*macro,1.14+.23*settle+.13*macro,()=>{
  const baseX=603,baseY=433,archX=620,hostScale=1.17;
  const socketY=396,hostBodyScale=1.2*hostScale,archY=socketY-10*hostScale-64*hostBodyScale;
  const contacts=[-69.5,77.5].map(pin=>archX+pin*hostBodyScale);
  poly(c,[[199,455],[790,455],[858,486],[244,497]],'rgba(35,41,64,.12)');
  ln(c,[[643,473],[748,473],[854,525],[1068,525]],'#AEBAB0',7);
  drive(c,baseX,baseY,1.55,badge);
  // Explicit male/female pins occupy the same projected position when the second unit seats.
  for(const cx of contacts){oval(c,cx,socketY,12.4,3.4,'#688579','#46675F',1);oval(c,cx,socketY,7.4,2,deep);}
  if(drop<1){const lift=drop*252;
   pose(c,archX+drop*98,archY-lift,hostScale,-.07*drop,()=>host(c,0,0,1,t,false,true));}
  if(t>=180.12){host(c,archX-68*(1-incoming),archY-229*(1-incoming)+land,hostScale,t,true,false);}
  if(drop>.01&&incoming<.97){const a=Math.sin(pi*clamp((t-178.6)/2.94));opacity(c,.8*a,()=>{for(const cx of contacts){c.setLineDash([3,7]);ln(c,[[cx,322],[cx,socketY-4]],'#719C89',1.7);c.setLineDash([]);}});}
  // File drawer opens toward the viewer; its front proof bears the original sales amount.
  const fx=mix(945,420,fileU),fy=mix(264,366,fileU)-67*Math.sin(pi*fileU),sk=mix(.78,.68,fileU);
  for(let i=0;i<2;i++){const u=ease(t,175.02+i*.44,176.18+i*.44);opacity(c,u,()=>smallFile(c,381-i*23,401+(1-u)*22-i*2,.88,i?'doc':'code'));}
  file(c,fx,fy,sk,0,mix(.07,-.09,fileU));
  opacity(c,ease(t,175.62,176.48),()=>{rect(c,344,419,122,10,5,'#8AAEA0','#608478',1.6);ln(c,[[350,422],[460,422]],'#BCD3C2',1.2);});

  opacity(c,win(t,172.33,173.27,174.63,175.57),()=>{trace(c,[[764,472],[839,483],[868,483]],1,teal,2.2);lab(c,'文件写在底座',878,483,17,teal,'left');});
 });
}
function crt(c,t){
 bg(c,deep);
 const zoomOut=ease(t,185.91,187.87),recover=ease(t,190.44,191.61);
 // The bevel is large enough to leave the frame: we are looking into the real preview scope.
 const x=115-23*(1-zoomOut),y=95,w=mix(1086,709,zoomOut),h=mix(453,422,zoomOut);
 const bevel='#414C64',grid='#314057',mint='#96D9C2';
 rect(c,x+6,y+10,w,h,28,'#C1CBBF');rect(c,x,y,w,h,30,'#788F89','#536D69',2.2);
 rect(c,x+23,y+22,w-46,h-48,20,'#182438','#111B2C',3);
 const bezelLeft=x+58,left=x+260,right=x+w-67,top=y+98,bot=y+h-85,cy=(top+bot)/2;
 for(let i=0;i<11;i++){const xx=mix(left,right,i/10);ln(c,[[xx,top],[xx,bot]],grid,1.5);}
 for(let i=0;i<6;i++){const yy=mix(top,bot,i/5);ln(c,[[left,yy],[right,yy]],grid,1.4);}
 for(let i=0;i<4;i++)screw(c,x+(i%2?w-13:13),y+(i>1?h-17:17),5,steel);
 lab(c,'预览服务',bezelLeft,y+58,28,paper,'left');mono(c,'localhost',right,y+58,21,steel,'right');
 const off=ease(t,183.37,184.19),edge=1-off,pts=wavePoints(left,cy,right-left,180,72,t*.36,1);
 // Sweep the last previous pulse off the phosphor before the stop indicator settles.
 if(!recover){c.save();c.beginPath();c.rect(left,top,(right-left)*edge,bot-top);c.clip();ln(c,pts,'#637A7E',3);c.restore();ln(c,[[left,cy],[right,cy]],'#A7AEC0',3);}
 else{ln(c,wavePoints(left,cy,right-left,175,71,t*.38,recover),mint,4.3);}
 const active=recover>.55,starting=!active&&recover>.025;
 const ww=.49;webMark(c,bezelLeft+85,cy,ww,{month:2});
 if(!active){opacity(c,off*.86,()=>{rect(c,bezelLeft-3,cy-110*ww,360*ww,220*ww,25*ww,'#26364A');lab(c,starting?'正在恢复':'预览已停止',bezelLeft+85,cy,17,'#F3E2C7');});}
 const offAlpha=ease(t,183.54,184.18);oval(c,left+7,bot+40,7,7,active?mint:mixColor(steel,red,offAlpha),ink,1.5);
 lab(c,active?'预览已恢复':starting?'正在恢复':'已停止',left+28,bot+40,24,active?mint:rose,'left');
 if(zoomOut>.01){opacity(c,zoomOut,()=>{
  const sx=1009,sy=305;snapshot(c,sx,sy,1.17,1);lab(c,'保留的环境状态',sx,sy-122,26,ink);
  const labels=['进程','内存','临时依赖'];labels.forEach((str,i)=>{const u=ease(t,186.48+.62*i,186.95+.62*i);opacity(c,u,()=>lab(c,str,sx-87+i*81,420,19,teal));});
  const pts=[[sx-100,sy+11],[862,sy+11],[842,cy],[789,cy]];
  const r=ease(t,190.20,191.47);if(r>0){const point=trace(c,pts,r,gold,3);if(r<1)oval(c,...point,8,8,gold,ink,1.8);}
 });}
 file(c,280-34*zoomOut,569,.49,0,-.035);
}
function mixColor(a,b,u){const ca=[1,3,5].map(v=>parseInt(a.slice(v,v+2),16)),cb=[1,3,5].map(v=>parseInt(b.slice(v,v+2),16));return 'rgb('+ca.map((v,i)=>Math.round(mix(v,cb[i],u))).join(',')+')';}
function ledger(c,t){
 bg(c,paper);const open=ease(t,193.32,194.72),write=ease(t,194.73,196.4);
 // A departing rack edge masks the cut out of the environment; the external log is a bound book.
 const railX=mix(690,386,open);
 c.save();c.beginPath();c.rect(0,0,railX,720);c.clip();bg(c,slate);
 for(let j=0;j<4;j++){const yy=91+j*148;rect(c,-57,yy,railX+24,121,7,'#788991',ink,3);for(let i=0;i<8;i++)rect(c,24+i*29,yy+23,11,45,4,slate);oval(c,railX-60,yy+38,5,5,j===2?red:aqua);}
 host(c,railX-133,314,.76,t,true,true);c.restore();
 ln(c,[[railX,0],[railX,720]],ink,9);
 const cx=mix(954,828,open),cy=358,angle=-.065;pose(c,cx,cy,1.13,angle,()=>{
  poly(c,[[-207,-133],[-161,-151],[0,-133],[171,-150],[213,-124],[213,156],[33,169],[0,164],[-205,156]],teal,ink,3);
  poly(c,[[-200,-144],[-148,-157],[0,-131],[0,151],[-201,131]],'#EBE6D4',ink,2.5);
  poly(c,[[0,-131],[170,-161],[201,-146],[201,129],[0,151]],ivory,ink,2.5);
  lab(c,'任务记录',-174,-99,30,ink,'left');
file(c,-113,-12,.58,0,.025);lab(c,'三月销售网页',-113,68,17,teal);
  for(let j=0;j<5;j++)ln(c,[[25,-74+j*37],[176,-94+j*37]],'#CDCFBE',1.4);
  if(write>0){const pos=trace(c,[[32,-42],[45,-28],[68,-66]],write,teal,5);if(write<.99){poly(c,[[pos[0]-3,pos[1]-2],[pos[0]+7,pos[1]-24],[pos[0]+63,pos[1]-93],[pos[0]+77,pos[1]-81],[pos[0]+20,pos[1]-9]],gold,ink,2.4);}}
  opacity(c,ease(t,195.55,196.35),()=>lab(c,'已保存',83,11,23,teal));
 });
}
const sections=[
 {from:102.1,draw:collision},
 {from:112.83,draw:workspaces,join:{key:'gallery',duration:1.04}},
 {from:124.97,draw:fault,join:{key:'gallery',duration:.94}},
 {from:133.63,draw:workspaces,join:{key:'gallery',duration:.96}},
 {from:144.52,draw:engine,join:{key:'loop',duration:1.26}},
 {from:165.99,draw:morning,join:{key:'html',duration:1.02}},
 {from:171.23,draw:dock,join:{key:'html',duration:1.23}},
 {from:183.35,draw:crt,join:{key:'html',duration:1.03}},
 {from:193.31,draw:ledger,join:{key:'html',duration:1.21}}
];
export function transitionPose(t){
 if(t<120){
  const first=win(t,104.1,104.79,105.18,106.22),second=win(t,107.75,108.63,109.08,109.80);
  const a=ease(t,104.4,106),b=ease(t,108.35,109.78),z=1.11+.19*first+.28*ease(t,107,109.8)-.11*ease(t,111.5,112.83);
  return {x:640+z*(mix(398,640,a)-(640-107*first+125*second)),y:345+z*(mix(293,355,a)-62*Math.sin(pi*a)-(338+22*b)),s:z*.88*1.25,angle:-.13*(1-a)+.045*Math.sin(pi*a)};
 }
 const a=-.065,cx=mix(954,828,ease(t,193.32,194.72));
 return {x:cx+1.13*(-113*Math.cos(a)+12*Math.sin(a)),y:358+1.13*(-113*Math.sin(a)-12*Math.cos(a)),s:.58*1.25*1.13,angle:a+.025};
}
export function isolation(c,t,opts={}){
 c.save();c.lineJoin='round';c.lineCap='round';c.fillStyle=groundColor;c.fillRect(0,0,1280,720);
 bridge.render(c,t,sections,(g,key,x,y,k,a,ts)=>key==='loop'?loopMark(g,x,y,k,ts*.13):fileMark(g,x,y,k,key,a),opts.skipAnchor?'html':null);
 c.restore();
}

