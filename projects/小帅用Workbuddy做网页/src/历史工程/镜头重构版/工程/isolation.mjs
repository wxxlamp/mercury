// The red March plot is the witness that survives changes of environment.
import {txt as text} from './ink.mjs';
const ink='#232940', paper='#F7F3E9', ivory='#FFFDF6', red='#EF684D', gold='#F3BB4F', teal='#287D79';
const aqua='#A4D7C7', lemon='#F8DA89', steel='#838FA1', deep='#151C30', slate='#35405A', grey='#BFBFB5', rose='#FCC7AA';
const pi=Math.PI, tau=pi*2,clamp=v=>Math.max(0,Math.min(1,v)),mix=(a,b,u)=>a+(b-a)*u;
function ease(t,a,b){const u=clamp((t-a)/(b-a));return u*u*u*(10+u*(-15+u*6));}
function hit(t,at,size,d=7,r=26){const dt=t-at;return dt>=0?size*Math.exp(-dt*d)*Math.sin(dt*r):0;}
function win(t,a,b,c,d){return ease(t,a,b)*(1-ease(t,c,d));}
function pose(c,x,y,k,angle,fn){c.save();c.translate(x,y);c.scale(k,k);if(angle)c.rotate(angle);fn();c.restore();}
function opacity(c,a,fn){if(a<=.001)return;c.save();c.globalAlpha*=Math.min(1,a);fn();c.restore();}
function paint(c,fill,stroke,lw){if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw;c.stroke()}}
function rect(c,x,y,w,h,r,fill,stroke=null,lw=2){if(w<=0||h<=0)return;c.beginPath();c.roundRect(x,y,w,h,Math.min(r,w/2,h/2));paint(c,fill,stroke,lw);}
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
function bg(c,col){c.fillStyle=col;c.fillRect(0,0,1280,720)}
function trace(c,pts,p,col,lw=3){
 const ds=pts.slice(1).map(([x,y],i)=>Math.hypot(x-pts[i][0],y-pts[i][1]));
 let rem=ds.reduce((a,b)=>a+b,0)*clamp(p);const out=[pts[0]];
 for(let i=0;i<ds.length&&rem>0;i++){let f=Math.min(1,rem/ds[i]);out.push([mix(pts[i][0],pts[i+1][0],f),mix(pts[i][1],pts[i+1][1],f)]);rem-=ds[i];if(f<1)break;}
 if(out.length>1&&col)ln(c,out,col,lw);return out[out.length-1];
}
function marks(c,x,y,w,h,col){for(let i=0;i<4;i++){const sx=i%2?1:-1,sy=i>1?1:-1;ln(c,[[x+sx*(w-15),y+sy*h],[x+sx*w,y+sy*h],[x+sx*w,y+sy*(h-15)]],col,2.5)}}
// The centre is the single shared file slot: the second sheet obscures the first in-register.
function file(c,x,y,k,who=0,angle=0){
 pose(c,x,y,k,angle,()=>{
 const accent=who?teal:red, shade=who?aqua:rose;const pts=[[-82,-94],[50,-94],[82,-62],[82,95],[-82,95]];
 poly(c,pts.map(([u,v])=>[u+5,v+6]),ink);poly(c,pts,ivory,ink,3);poly(c,[[50,-94],[50,-62],[82,-62]],shade,ink,2.5);
 rect(c,-67,-75,48,9,2,accent);mono(c,'index.html',0,-43,20);ln(c,[[-67,-22],[65,-22]],ink,1.6);
 if(!who){ln(c,[[-61,50],[61,50]],grey,1.7);[30,53,41].forEach((h,i)=>rect(c,-53+40*i,49-h,25,h,2,i===2?red:rose));mono(c,'03 / 15,000',0,73,15);}
 else{poly(c,[[-56,41],[-28,1],[1,27],[23,7],[60,42]],aqua,teal,2);oval(c,36,-1,7,7,gold);lab(c,'图 集',0,73,17,teal);}
 });
}
function smallFile(c,x,y,k,color,type){pose(c,x,y,k,0,()=>{poly(c,[[-22,-29],[9,-29],[23,-15],[23,29],[-22,29]],ivory,ink,2);poly(c,[[9,-29],[9,-15],[23,-15]],color,ink,1.5);if(type===0){ln(c,[[-11,12],[-11,2],[-4,2],[-4,12],[2,12],[2,-5],[9,-5],[9,12],[15,12]],color,3.3);}else if(type===1)mono(c,'<>',0,3,18,color);else for(let j=0;j<3;j++)ln(c,[[-13,-4+j*8],[10-j*3,-4+j*8]],color,2.3);});}
function avatar(c,x,y,k,other){pose(c,x,y,k,0,()=>{
 oval(c,0,0,44,44,other?aqua:lemon,ink,2.5);c.save();c.beginPath();c.arc(0,0,42,0,tau);c.clip();
 oval(c,0,45,35,26,other?teal:red,ink,2.3);rect(c,-7,12,17,15,5,'#E7A67F',ink,2);
 oval(c,2,-4,19,26,'#F9CC9F',ink,2.4);
 if(other){oval(c,-12,-17,12,14,ink);oval(c,4,-24,19,9,ink);oval(c,17,-17,8,10,ink);oval(c,-17,-5,7,10,ink);}
 else poly(c,[[-20,-4],[-23,-17],[-14,-32],[-7,-27],[2,-34],[22,-22],[19,-13],[5,-17],[-2,-8],[-8,-17],[-13,0]],ink);
 oval(c,0,-4,1.7,2.5,ink);oval(c,12,-5,1.7,2.5,ink);ln(c,[[9,-1],[11,3],[7,4]],ink,1.5);curve(c,1,10,4,12,9,13,13,8,ink,1.5);c.restore();});}
function platen(c,x,y,k,caption){pose(c,x,y,k,0,()=>{shadow(c,10,61,170,18);poly(c,[[-141,-21],[-110,-55],[136,-55],[155,-23],[155,44],[-141,44]],'#C1C7C9',ink,3.5);poly(c,[[-141,-21],[-110,-55],[136,-55],[155,-23]],'#E2E3D9',ink,3);rect(c,-123,-16,256,44,8,ivory,ink,2);ln(c,[[-86,-34],[93,-34]],ink,9);lab(c,caption,5,7,19);screw(c,-113,6,3.8);screw(c,123,6,3.8);});}
function collision(c,t){
 bg(c,paper);const a=ease(t,104.4,106),b=ease(t,108.35,109.78),h=ease(t,110.1,111.5);
 const first=win(t,104.1,104.79,105.18,106.22),second=win(t,107.75,108.63,109.08,109.80);
 view(c,640-107*first+125*second,338+22*b,1.11+.19*first+.28*ease(t,107,109.8)-.11*ease(t,111.5,112.83),()=>{
 opacity(c,1-.52*b,()=>{avatar(c,227,183,.88,false);lab(c,'小帅',227,253,22);avatar(c,1047,183,.88,true);lab(c,'另一位用户',1047,253,22);});
 trace(c,[[254,220],[310,256],[338,307],[423,307],[487,373]],ease(t,102.12,103.18),'#CBA696',2.5);trace(c,[[1020,220],[966,254],[925,307],[845,307],[777,373]],ease(t,102.6,103.75),'#9EBFB2',2.5);
 platen(c,640,474,1,'共享目录');file(c,mix(398,640,a),mix(293,345,a)-62*Math.sin(pi*a),.88,0,-.13*(1-a)+.045*Math.sin(pi*a));
 file(c,mix(880,640,b),mix(291,345,b)-72*Math.sin(pi*b)+hit(t,109.78,6),.88,1,.14*(1-b)-.05*Math.sin(pi*b));
 opacity(c,ease(t,109.55,110.25),()=>{ln(c,[[730,328],[772,306],[801,306]],teal,2.5);lab(c,'后一次写入',811,305,21,teal,'left');});
 opacity(c,h,()=>{ln(c,[[552,379],[525,410],[484,410]],red,2);lab(c,'已被覆盖',478,410,20,red,'right');});
 });
}
function cart(c,x,y,w,h,top,front,side){const dx=29,dy=-19;poly(c,[[x-w/2,y],[x-w/2+dx,y+dy],[x+w/2+dx,y+dy],[x+w/2,y]],top,ink,2.8);poly(c,[[x+w/2,y],[x+w/2+dx,y+dy],[x+w/2+dx,y+dy+h],[x+w/2,y+h]],side,ink,2.8);rect(c,x-w/2,y,w,h,3,front,ink,2.8);}
function screen(c,x,y,k,accent,fail=false){pose(c,x,y,k,0,()=>{poly(c,[[-18,24],[9,24],[12,42],[-22,42]],steel,ink,2);rect(c,-31,40,59,6,2,ink);rect(c,-51,-43,101,70,7,ivory,ink,3);rect(c,-42,-33,83,48,2,fail?rose:deep);if(fail)mono(c,'×',0,-7,43,red);else{mono(c,'>_',-19,-7,23,accent);ln(c,[[2,-13],[28,-13],[28,-8]],aqua,2);}oval(c,31,21,2.5,2.5,accent);});}
function aerial(c,x,y,k){pose(c,x,y,k,0,()=>{ln(c,[[0,18],[0,-18]],ink,3);oval(c,0,-20,4,4,teal,ink,1.5);for(let i=0;i<2;i++)arc(c,0,-20,10+i*8,-2.6,-.5,teal,2);rect(c,-10,16,20,4,1,ink);});}
function gauge(c,x,y,v,tint){oval(c,x,y,24,24,ivory,ink,2);for(let i=0;i<6;i++){let a=-pi*.85+i*pi*.7/3;ln(c,[[x+Math.cos(a)*16,y+Math.sin(a)*16],[x+Math.cos(a)*19,y+Math.sin(a)*19]],ink,1.6);}const ang=mix(-pi*.84,-pi*.18,v);ln(c,[[x,y],[x+16*Math.cos(ang),y+16*Math.sin(ang)]],tint,3);oval(c,x,y,3,3,ink);}
function vm(c,x,y,k,who,p){if(p<.002)return;pose(c,x,y+(1-p)*40,k,0,()=>{cart(c,0,0,286,51,'#DEE3D8','#C8CFCC','#92AAA9');rect(c,-129,7,137,36,4,ink);mono(c,who?'VM · B':'VM · A',-60,26,17,ivory);for(let i=0;i<5;i++)rect(c,25+i*13,16,6,17,2,steel);oval(c,122,25,5,5,who?teal:red,ink,1.6);screw(c,-135,43,2.5);});}
function cell(c,x,y,k,who,t,p){
 const col=who?teal:red,pastel=who?aqua:rose;
 pose(c,x,y,k,0,()=>{shadow(c,10,103,162,16);vm(c,0,83,1,who,p.vm);cart(c,0,27,314,61,'#E7E9DE',pastel,who?'#82AAA0':'#D59C88');
 oval(c,-136,59,7,7,col,ink,1.8);lab(c,who?'另一位用户的目录':'小帅的工作区',-9,57,20);for(let i=0;i<4;i++)ln(c,[[105+i*7,48],[101+i*7,66]],ink,1.5);
 if(p.wall>.001){const top=9-182*p.wall,lx=-145,rx=149;opacity(c,p.wall,()=>{poly(c,[[lx,14],[lx+24,-2],[lx+24,top-16],[lx,top]],who?'#CFE7D9':'#F4DBC8',col,2);poly(c,[[lx+24,-2],[rx+24,-2],[rx+24,top-16],[lx+24,top-16]],who?'#E2EFE3':'#F5E5D9',col,2);ln(c,[[lx,top],[lx+24,top-16],[rx+24,top-16],[rx,top],[lx,top]],col,2.3);ln(c,[[rx,top],[rx,10]],col,2.3);});}
 if(!who&&p.controls>.01)opacity(c,p.controls,()=>{aerial(c,105,-95,.9);gauge(c,62,-124,p.limit,gold);lab(c,'内存',60,-87,13);});
 file(c,mix(0,-38,p.tools)+(who?0:hit(t,130.32,5.5,5,30)),-56,mix(.7,.58,p.tools),who,who?.03:-.035);
 opacity(c,p.tools,()=>{
  const bx=-100,by=-21*p.tools;
  rect(c,bx-26,by-20,49,38,3,ivory,ink,1.8);rect(c,bx-24,by-18,45,7,2,pastel);
  ln(c,[[bx-18,by+8],[bx-8,by+2],[bx,by+4],[bx+13,by-3]],col,2);
  for(let i=0;i<3;i++)oval(c,bx-18+i*5,by-14,1.2,1.2,ink);
  screen(c,76,12-40*p.tools,.65,who?aqua:gold,p.fail&&!who);smallFile(c,-108,30-22*p.tools,.36,col,2);
 });
 if(!who&&p.wave>.001&&p.wave<1){c.save();c.beginPath();c.rect(-146,-170,292,195);c.clip();opacity(c,1-p.wave,()=>{for(let i=0;i<2;i++){const r=p.wave*230-i*20;if(r>0)arc(c,75,-31,r,0,tau,red,3-i);}});c.restore();}
 if(p.wall>.001){const yy=9-182*p.wall;ln(c,[[-145,yy],[-145,14]],col,2);opacity(c,p.wall*.8,()=>{ln(c,[[-138,yy+12],[-132,yy+6]],ivory,3);ln(c,[[-136,yy+22],[-124,yy+10]],ivory,1.8);});}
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
  poly(c,[[wallX,131],[wallX+19,118],[wallX+19,482],[wallX,501]],'#85B7AC',ink,2.6);
  ln(c,[[wallX+5,146],[wallX+12,141],[wallX+12,437]],ivory,2.2);
  for(let i=0;i<3;i++){ln(c,[[wallX+4,219+i*7],[wallX+13,212+i*7]],ivory,1.4);}
  const flare=clamp((t-130.32)/.76);if(t>=130.32&&flare<1){opacity(c,1-flare,()=>{for(let i=0;i<8;i++){const a=pi*.52+i*pi*.14,ri=8+flare*17,ro=16+flare*32;ln(c,[[wallX+ri*Math.cos(a),351+ri*Math.sin(a)],[wallX+ro*Math.cos(a),351+ro*Math.sin(a)]],red,4);}});}
  opacity(c,ease(t,130.62,131.17),()=>{lab(c,'止于边界',774,430,22,red,'right');});
 });
}
function windowFocus(t){return win(t,128.87,129.81,131.26,132.58);}

function workspaces(c,t){
 if(t>=124.97&&t<133.63){fault(c,t);return;}
 bg(c,paper);const split=ease(t,112.83,114.7),tools=ease(t,115.8,117.55),neighbor=ease(t,118.85,120.55),wall=ease(t,121.75,123.05),ctrl=ease(t,124.95,126.48),vmP=ease(t,133.55,135.18);
 const toolClose=win(t,115.63,116.82,118.76,120.22),vmClose=win(t,133.66,134.74,140.3,141.19);
 const zoom=1.49-.23*ease(t,113,115.12)+.50*toolClose+.19*vmClose;
 view(c,640-203*toolClose-76*vmClose,353+41*vmClose,zoom,()=>{
 const ax=mix(613,408,split),bx=mix(667,861,split),cy=403;opacity(c,split*.68,()=>{ln(c,[[640,159],[640,466]],'#C3C5B9',1.3);});
 const p={wall,tools,vm:vmP,controls:ctrl,limit:ease(t,126.7,127.8),fail:t>=130.25,wave:clamp((t-130.32)/1.2)};
 cell(c,bx,cy,.93,1,t,{...p,tools:neighbor,wall:wall*.96,controls:0,fail:false});cell(c,ax,cy,.93,0,t,p);
 opacity(c,wall*(1-ease(t,133.7,134.65)),()=>lab(c,'沙箱',ax+9,191,30,teal));
 if(vmP>.01){[['身份',-75],['存储',18],['网络',105]].forEach(([s,dx],j)=>opacity(c,ease(t,136.84+j*.68,137.4+j*.68),()=>{ln(c,[[ax+dx,526],[ax+dx,537]],ink,1.6);lab(c,s,ax+dx,554,17,teal);}));opacity(c,vmP*(1-ease(t,140.4,141.05)),()=>lab(c,'轻量虚拟机',ax+5,190,29));}
 opacity(c,ease(t,140.65,141.9),()=>{oval(c,ax+8,170,27,27,ivory,ink,2.5);arc(c,ax+8,170,15,-1,4.55,teal,3.2);poly(c,[[ax+12,151],[ax+4,154],[ax+11,160]],teal);lab(c,'循环放哪里？',ax+55,170,24,ink,'left');});
 });
}


// Front-on cutaway through the protective shell. The flywheel moves across a fixed boundary.
function wheel(c,x,y,r,phase,col=gold,outer=ink) {
 pose(c,x,y,r/68,0,()=>{
  const pts=[];
  for(let i=0;i<18;i++){for(const [j,rr] of [[0,64],[.19,64],[.28,71],[.63,71],[.74,64]]){const a=tau*(i+j)/18+phase;pts.push([rr*Math.cos(a),rr*Math.sin(a)]);}}
  poly(c,pts,col,outer,2.6);oval(c,0,0,47,47,slate,outer,2.5);
  for(let i=0;i<3;i++)pose(c,0,0,1,phase+i*tau/3,()=>{poly(c,[[-6,-12],[-12,-44],[8,-45],[7,-10]],col,outer,2.2);});
  oval(c,0,0,15,15,ivory,outer,2.3);oval(c,0,0,5,5,slate);
 });
}
function cloud(c,x,y,k){
 pose(c,x,y,k,0,()=>{c.beginPath();c.moveTo(-50,17);c.bezierCurveTo(-83,16,-75,-26,-48,-28);c.bezierCurveTo(-44,-58,-2,-64,11,-39);c.bezierCurveTo(38,-51,54,-33,52,-18);c.bezierCurveTo(79,-15,75,19,50,20);c.closePath();paint(c,ivory,ink,2.6);lab(c,'远端模型',0,-7,19);});
}
function engine(c,t){
 bg(c,paper);
 const inside=ease(t,154.55,156.88),move=inside+hit(t,156.9,.016);
 const reach=ease(t,144.37,145.5), follow=win(t,148.2,149.39,150.8,152.7), jump=win(t,154.35,155.62,157.75,159.47);
 const zoom=1.29+.25*follow+.18*jump-.14*ease(t,162.2,163.42);
 view(c,640+113*follow+72*jump,354,zoom,()=>{
  const x=mix(355,680,move), y=339-44*Math.sin(pi*inside);
  // The glass enclosure, two vertical posts and sliding door remain fixed across both designs.
  shadow(c,803,528,260,18);cart(c,799,461,453,52,'#DFE4D9','#CFD4C8','#9CAEA9');
  poly(c,[[579,461],[599,446],[599,237],[579,251]],'#BED4C8',teal,2.5);
  poly(c,[[599,446],[1038,446],[1038,237],[599,237]],'#E0EADF',teal,2.5);
  ln(c,[[579,251],[599,237],[1038,237],[1018,251],[579,251]],teal,3.5);ln(c,[[1018,251],[1018,457]],teal,3.2);
  lab(c,'沙箱',805,489,23,teal);screw(c,594,487,4);screw(c,1009,487,4);
  // Rails through the sealed execution port carry only a command and its returned result.
  const up=[[x+32,y+5],[x+71,301],[805,301],[857,344]],down=[[856,369],[807,405],[x+76,405],[x+37,y+28]];
  const op=ease(t,147.25,149.18),ret=ease(t,150.53,152.47);
  ln(c,up,'#A9B3AA',3);ln(c,down,'#A9B3AA',3);
  if(t<154.55){
   if(op>0){const q=trace(c,up,op,red,4.5);if(op<1)oval(c,...q,8,8,red,ink,2);}
   if(ret>0){const q=trace(c,down,ret,teal,4.5);if(ret<1)oval(c,...q,8,8,aqua,ink,2);}
   opacity(c,ease(t,146.9,147.7),()=>lab(c,'执行指令',654,281,18,red));
   opacity(c,ease(t,150.48,151.21),()=>lab(c,'执行结果',642,431,18,teal));
  }else{
   const run=ease(t,157.04,158.85);const q=trace(c,up,run,red,4);opacity(c,run,()=>oval(c,...q,7,7,red));
   trace(c,down,ease(t,158.21,159.42),teal,4);
  }
  const shell=ease(t,144.57,145.4);
  // Servo unit gripping the actual generated page.
  pose(c,870,369,1,0,()=>{
   rect(c,-28,16,107,45,4,steel,ink,2.6);rect(c,-20,22,92,8,2,'#BCCBCC',ink,1.5);
   file(c,43,-24,.48,0,.025);const strike=5*win(t,148.8,149.14,149.2,149.52)+4*win(t,157.9,158.2,158.26,158.55);
   wheel(c,-13,-7,33,-(op+ret+inside)*1.6,teal);ln(c,[[6,-5],[25,2+strike],[47,-4+strike]],ink,6);oval(c,6,-5,3,3,ivory);
  });
  lab(c,'执行工具',902,444,20);
  const phase=(.2+.9*ease(t,145.7,147.55)+.8*ret+1.45*ease(t,157.05,159.7));
  opacity(c,reach,()=>{wheel(c,x,y,66,phase,gold);lab(c,'决定下一步',x,y+95,21);});
  if(inside<.99)opacity(c,1-inside,()=>{rect(c,256,467,197,36,10,ivory,ink,2);lab(c,'服务端',354,485,21);});
  opacity(c,ease(t,159.48,160.23),()=>{
   // Control actions belong to the outside operator, not to the in-sandbox loop.
   rect(c,289,307,149,71,10,ivory,ink,2.8);for(let j=0;j<3;j++){const on=ease(t,159.55+j*.53,159.95+j*.53);oval(c,316+j*48,328,6,6,on>.5?[aqua,gold,red][j]:grey,ink,1.4);ln(c,[[314+j*48,345],[319+j*48,355]],ink,3);}
   lab(c,'启动 · 授权 · 回收',361,406,20);const path=[[438,342],[492,342],[526,369],[579,369]];
   trace(c,path,ease(t,160.0,161.5),steel,3);
  });
  const remote=ease(t,162.43,163.4);
  opacity(c,remote,()=>{cloud(c,821,162,.88);const pts=[[x+30,y-57],[x+45,221],[789,183]];trace(c,pts,ease(t,163.13,164.38),teal,2.8);});
  // Light reflections stay above all internal moving objects.
  ln(c,[[579,251],[579,277]],teal,3.3);ln(c,[[586,259],[598,250]],ivory,2.5);ln(c,[[592,265],[613,250]],ivory,1.8);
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
function host(c,x,y,k,t,isNew,on,mem=false){
 pose(c,x,y,k,0,()=>{const face=isNew?'#C3E2D6':'#D5D9D2',side=isNew?'#87B6A6':'#A1AAB4';
  poly(c,[[-149,-38],[-121,-61],[145,-61],[166,-39],[166,74],[143,90],[-149,90]],side,ink,3.2);
  poly(c,[[-149,-38],[-121,-61],[145,-61],[120,-38]],'#EBEEE1',ink,3);rect(c,-149,-38,270,127,9,face,ink,3);
  fan(c,-91,12,30,t,isNew?aqua:steel,on);for(let i=0;i<6;i++)ln(c,[[-120+i*12,57],[-116+i*12,45]],ink,2.7);
  preview(c,39,10,.85,t,on,mem);mono(c,isNew?'VM / 02':'VM / 01',-4,65,15);
  for(let i=0;i<3;i++)rect(c,131+i*7,-12,3,36,1,ink);
  screw(c,-137,-22,4);screw(c,106,75,4);oval(c,98,56,4,4,on?red:steel,ink,1.6);
  // Contacts mate with the disk beneath the machine.
  for(const xx of [-86,80]){rect(c,xx,90,14,15,2,gold,ink,2);}
 });
}
function drive(c,x,y,k,open){
 pose(c,x,y,k,0,()=>{
  shadow(c,0,86,165,14);poly(c,[[-152,-7],[-116,-33],[143,-33],[165,-10],[165,51],[140,70],[-152,70]],'#789D97',ink,3);
  poly(c,[[-152,-7],[-116,-33],[143,-33],[120,-7]],'#B3D7CB',ink,2.6);
  rect(c,-152,-7,273,77,8,aqua,ink,3);rect(c,-135,5,159,49,6,deep,ink,2);
  lab(c,'持久化目录',-56,30,22,ivory);for(let j=0;j<4;j++)ln(c,[[46+j*12,13],[40+j*12,43]],teal,3);
  oval(c,104,47,4,4,ivory,ink,1.6);screw(c,-139,58,3.3);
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
 beam(c,235+45*u,0,-65+45*u,612,128,'#F9EAD0');beam(c,419+45*u,0,119+45*u,612,42,'#F9EAD0');
 ln(c,[[0,508],[1280,508]],'#B6BAB3',1.3);
 poly(c,[[0,509],[1280,509],[1280,723],[0,723]],'#E8E4D8');
 ln(c,[[0,551],[1280,551]],'#CECCBE',1.4);ln(c,[[510,510],[122,720]],'#D1CEBF',1.2);
}
function foreCalendar(c,x,y,k,u) {
 pose(c,x,y,k,-.055,()=>{
  poly(c,[[-166,-190],[138,-190],[178,170],[132,201],[-169,173]],ink,ink,3);
  rect(c,-172,-189,312,359,12,ivory,ink,4);rect(c,-172,-189,312,84,12,red,ink,4);
  for(const xx of [-115,-24,68]){rect(c,xx,-207,15,40,7,steel,ink,3);oval(c,xx+7,-178,3,4,ink);}
  lab(c,'工作日历',-7,-145,28,ivory);mono(c,'02',-13,-2,124,ink);lab(c,'第二天',-13,114,29,teal);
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
  const baseX=603,baseY=433,archX=620,archY=287;const hostScale=1.17;
  poly(c,[[199,455],[790,455],[858,486],[244,497]],'rgba(35,41,64,.12)');
  ln(c,[[643,473],[748,473],[854,525],[1068,525]],'#AEBAB0',7);
  drive(c,baseX,baseY,1.55,0);
  // Explicit male/female pins occupy the same projected position when the second unit seats.
  for(const xx of [-89,91]){oval(c,archX+xx,396,14,4,deep,ink,1.5);oval(c,archX+xx,396,6,2,steel);}
  if(drop<1){const lift=drop*252;
   pose(c,archX+drop*98,archY-lift,hostScale,-.07*drop,()=>host(c,0,0,1,t,false,true));}
  if(t>=180.12){host(c,archX-68*(1-incoming),archY-229*(1-incoming)+land,hostScale,t,true,false);}
  if(drop>.01&&incoming<.97){const a=Math.sin(pi*clamp((t-178.6)/2.94));opacity(c,.8*a,()=>{for(const xx of [-89,91]){c.setLineDash([5,7]);ln(c,[[archX+xx,310],[archX+xx,390]],teal,2);c.setLineDash([]);}});}
  // File drawer opens toward the viewer; its front proof bears the original sales amount.
  const fx=mix(945,382,fileU),fy=mix(264,381,fileU)-67*Math.sin(pi*fileU),sk=mix(.78,.68,fileU);
  for(let i=0;i<2;i++){const u=ease(t,175.02+i*.44,176.18+i*.44);opacity(c,u,()=>smallFile(c,354-i*34,408+(1-u)*31-i*13,.88,i?teal:red,i?2:1));}
  file(c,fx,fy,sk,0,mix(.07,-.09,fileU));
  if(fileU>.1)opacity(c,fileU,()=>{ln(c,[[414,411],[435,429],[459,429]],teal,2);});
  opacity(c,badge,()=>{
   const spring=hit(t,181.74,2.6);const cx=305,cy=521-20*badge+spring;
   poly(c,[[cx-78,cy-23],[cx-59,cy-41],[cx+83,cy-41],[cx+83,cy+12],[cx-78,cy+12]],red,ink,2.6);
   mono(c,'15,000',cx+4,cy-14,32,ivory);});
  opacity(c,win(t,172.33,173.27,174.63,175.57),()=>{trace(c,[[764,472],[839,483],[868,483]],1,teal,2.2);lab(c,'文件写在底座',878,483,17,teal,'left');});
 });
}
function crt(c,t){
 bg(c,deep);
 const zoomOut=ease(t,185.91,187.87),recover=ease(t,190.44,191.61);
 // The bevel is large enough to leave the frame: we are looking into the real preview scope.
 const x=115-23*(1-zoomOut),y=95,w=mix(1086,709,zoomOut),h=mix(453,422,zoomOut);
 const bevel='#414C64',grid='#314057',mint='#96D9C2';
 rect(c,x+10,y+15,w,h,28,'#0A1122');rect(c,x,y,w,h,30,bevel,'#69768A',3.5);
 rect(c,x+23,y+22,w-46,h-48,20,'#182438','#111B2C',3);
 const left=x+66,right=x+w-67,top=y+98,bot=y+h-85,cy=(top+bot)/2;
 for(let i=0;i<11;i++){const xx=mix(left,right,i/10);ln(c,[[xx,top],[xx,bot]],grid,1.5);}
 for(let i=0;i<6;i++){const yy=mix(top,bot,i/5);ln(c,[[left,yy],[right,yy]],grid,1.4);}
 for(let i=0;i<4;i++)screw(c,x+(i%2?w-13:13),y+(i>1?h-17:17),5,steel);
 lab(c,'网页预览',left,y+58,28,paper,'left');mono(c,'localhost',right,y+58,21,steel,'right');
 const off=ease(t,183.37,184.19),edge=1-off,pts=wavePoints(left,cy,right-left,180,72,t*.36,1);
 // Sweep the last previous pulse off the phosphor before the stop indicator settles.
 if(!recover){c.save();c.beginPath();c.rect(left,top,(right-left)*edge,bot-top);c.clip();ln(c,pts,'#637A7E',3);c.restore();ln(c,[[left,cy],[right,cy]],'#A7AEC0',3);}
 else{ln(c,wavePoints(left,cy,right-left,175,71,t*.38,recover),mint,4.3);}
 const active=recover>.55,offAlpha=ease(t,183.54,184.18);oval(c,left+7,bot+40,7,7,active?mint:mixColor(steel,red,offAlpha),ink,1.5);
 lab(c,active?'预览已恢复':'已停止',left+28,bot+40,24,active?mint:rose,'left');
 if(zoomOut>.01){opacity(c,zoomOut,()=>{
  const sx=1009,sy=305;snapshot(c,sx,sy,1.17,1);lab(c,'保留的环境状态',sx,sy-122,26,paper);
  const labels=['进程','内存','临时依赖'];labels.forEach((str,i)=>{const u=ease(t,186.48+.62*i,186.95+.62*i);opacity(c,u,()=>lab(c,str,sx-87+i*81,420,19,aqua));});
  const pts=[[sx-100,sy+11],[862,sy+11],[842,cy],[789,cy]];
  const r=ease(t,190.20,191.47);if(r>0){const point=trace(c,pts,r,gold,3);if(r<1)oval(c,...point,8,8,gold,ink,1.8);}
 });}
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
  rect(c,-170,-44,38,45,2,red,ink,2);mono(c,'03',-151,-22,20,ivory);ln(c,[[-115,-28],[-45,-22]],steel,2.4);
  lab(c,'三月销售网页',-171,38,18,teal,'left');
  for(let j=0;j<5;j++)ln(c,[[25,-74+j*37],[176,-94+j*37]],'#CDCFBE',1.4);
  if(write>0){const pos=trace(c,[[32,-42],[45,-28],[68,-66]],write,teal,5);if(write<.99){poly(c,[[pos[0]-3,pos[1]-2],[pos[0]+7,pos[1]-24],[pos[0]+63,pos[1]-93],[pos[0]+77,pos[1]-81],[pos[0]+20,pos[1]-9]],gold,ink,2.4);}}
  opacity(c,ease(t,195.55,196.35),()=>lab(c,'已保存',83,11,23,teal));
 });
}
function nextDay(c,t){if(t<171.23)morning(c,t);else if(t<183.35)dock(c,t);else if(t<193.31)crt(c,t);else ledger(c,t);}

export function isolation(ctx,t){
 ctx.save();ctx.lineJoin='round';ctx.lineCap='round';
 if(t<112.83)collision(ctx,t);else if(t<144.52)workspaces(ctx,t);else if(t<165.99)engine(ctx,t);else nextDay(ctx,t);
 ctx.restore();
}

