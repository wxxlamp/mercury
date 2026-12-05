import {modelMark,toolMark,loopMark,webMark,webPoint,fileMark,ticketMark,serverMark,workspaceMark} from './props.mjs';
// Scene scale is 1280 × 720. All poses are evaluated from the narration clock.
const C={paper:'#F7F4EB', ink:'#232940', black:'#161C2E', green:'#287D79', jade:'#79B4A8', aqua:'#B9D8C8', pale:'#E2E8D9', red:'#EF684D', darkRed:'#B54D3D', yellow:'#F3BB4F', skin:'#EFB18B', light:'#FFCEA0', hair:'#2B3041', wood:'#C88F65', mauve:'#BA99A0', grid:'#435064', gray:'#9BA59E', white:'#FFFAE8'};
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
 const center=[930,319],k=1.34,ok=vel(t,42.61,43.90);
 webMark(c,...center,k,{month:t<45.16?0:2,empty:ok<.025,pending:t<37.4,progress:ok,refresh:weight(t,42.61,42.81,43.7,43.97)});
 const [mx,my]=webPoint(...center,k,'march');
 const [ax,ay]=webPoint(...center,k,'amount');
 if(t>=43.9){const xy=bezier([[917,425],[913,378],[mx+39,my+22],[mx,my]],vel(t,43.9,45.11));aliasCursor(c,...xy,weight(t,45.05,45.16,45.24,45.38));ring(c,mx,my,t,45.16);}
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


 const readPath=[[-585,281],[-467,147],[-340,144],[-190,275]],ret=[[-160,317],[-46,360],[6,205],[127,205]];
 wire(c,readPath,'#CDDBD1',3.5);wire(c,ret,'#DAE3D6',3.5);
 modelMark(c,-620,310,1.13,Math.max(pulse(t,24.4),pulse(t,25.5)));toolMark(c,-152,316,1.23,pulse(t,27.03));
 tx(c,'模型',-620,423,23,C.ink,650,'center');tx(c,'执行工具',-152,423,23,C.ink,650,'center');
 const send=vel(t,24.53,27.02);if(t>=23.8&&t<27.58){const p=bezier(readPath,send);
   wire(c,readPath,'#73A58E',3.5,send);rr(c,p[0]-44,p[1]-20,88,40,18,'#F6CE87','#D0B574',1.2);tx(c,'读表',p[0],p[1]+7,21,C.ink,700,'center');}
 const tab=vel(t,27.48,29.94);wire(c,ret,'#83AC97',3,tab);
 if(t>=27.48&&t<29.97){const p=bezier(ret,tab);fileMark(c,p[0],p[1],.235,'csv',-.075*(1-tab));}
 const retreat=vel(t,47.78,49.65);
 tr(c,-647*retreat,0,1,1,0,()=>sourceTable(c,t));tr(c,649*retreat,0,1,1,0,()=>resultBrowser(c,t));
 if(retreat>.001){
   const tether=1-vel(t,47.78,48.38);
   if(tether>0){const p=webPoint(930,319,1.34,'amount');const stretched=[[p[0]+649*retreat,p[1]+22],[655,535],[579,510],[sourceX+292-647*retreat,sourceY+257]];wire(c,stretched,'#CD906D',2.5,tether);}
   c.restore();return;
 }
 // A physical trace first shows where the browser is drawing data from.
 const col=vel(t,33.9,35.83),hop=vel(t,35.77,36.82);
 const sourceRoute=[[433,278],[531,217],[554,355],[689,340]];
 wire(c,sourceRoute,'#D3DDD1',2.6);wire(c,sourceRoute,'#80AB96',3.3,col);
 if(col>.01&&col<1){const pt=bezier(sourceRoute,col);dot(c,...pt,5,5,'#628E79');}
 if(hop>.0&&t<38.04){const p=bezier(sourceRoute,1-hop*.41);
  alpha(c,1-vel(t,37.35,38.04),()=>{rr(c,p[0]-46,p[1]-17,94,34,16,'#DCEADA','#9EBBAB',1.2);tx(c,'销售额',p[0],p[1]+6,17,'#35745E',650,'center');});}
 // The browser stays in view while its failed lookup is traced back to code.
 const inspect=vel(t,36.83,38.05),keyShown=vel(t,37.70,38.50),fix=vel(t,41.72,42.54);
 const amount=webPoint(930,319,1.34,'amount');const wrongRoute=[[amount[0],amount[1]+15],[amount[0]-5,488],[665,490],[623,485]];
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
    modelMark(c,540,563,.40,pulse(t,41.22));tx(c,'模型',506,570,16,C.ink,650,'right');
    let trace=[[731,417],[821,512],[713,563],[573,566]];wire(c,trace,'#CA9580',2.4,toModel);
    if(toModel>.01&&toModel<1){const q=bezier(trace,toModel);dot(c,...q,6,6,C.red);}
    const repl=[[573,567],[610,566],[601,530],[596,496]];wire(c,repl,'#82A993',2.4,returning);
    if(returning>.01&&returning<1){const q=bezier(repl,returning);dot(c,...q,6,6,C.green);}
  });
 }
 if(t>=42.47&&t<44.52){const good=vel(t,42.48,43.66);
  const pathBack=[[632,476],[734,472],[amount[0]-94,381],[amount[0]-30,amount[1]+7]];wire(c,pathBack,'#79A88E',3.5,good);const pt=bezier(pathBack,good);alpha(c,1-vel(t,43.67,44.51),()=>dot(c,...pt,6,6,C.green));}
 if(t>=46.04){const trace=vel(t,46.04,47.36);
  const proof=[[amount[0]-1,amount[1]+22],[655,535],[579,510],[sourceX+292,sourceY+257]];
  wire(c,proof,'#CD906D',2.5,trace);const pt=bezier(proof,trace);dot(c,...pt,5,5,'#DE946F');}
 c.restore();
}


const SHEET=[988,490], MAN=[215,595], PC=[713,341];
const HERO_HEIGHT=492;
function pulse(t,contact,span=.52){
 const u=(t-contact)/span;
 return u<0||u>1?0:Math.sin(Math.PI*u)*Math.exp(-2*u);
}
function nativeComputer(c,x,y,scale,closed,screen){
 const view=1-closed; const hinge=127;
 tr(c,x,y,scale,scale,0,()=>{
  dot(c,0,188,290,8,'rgba(55,69,61,.09)');
  path(c,'M -251 130 Q -248 126 -235 126 L 238 126 Q 249 126 253 133 L 299 171 Q 308 180 294 184 L -293 184 Q -309 183 -299 173 Z','#C2CFC5','#61776E',2.3);
  for(let r=0;r<3;r++){for(let j=0;j<16;j++){const keyX=-206+j*26-r*2;rr(c,keyX,136+r*9,22+r*.75,4.8,2.5,'#9DADA0');}}
  rr(c,-57,160,116,13,5,'#BDCBC1','#9FADA2',.9);
  if(view>.018){
   c.save();c.translate(0,hinge);c.scale(1+.053*closed,view);c.translate(0,-hinge);
   screenSkin(c,-255,-144,510,271,'');
   c.save();c.beginPath();softPath(c,-251,-140,502,263,22);c.clip();rect(c,-253,-141,506,268,'#FAFAF1');screen(c);c.restore();c.restore();
  }
  if(closed>.88){
   alpha(c,vel(closed,.88,.999),()=>{
    path(c,'M -255 130 Q -248 126 -232 126 L 238 126 Q 248 126 253 132 L 299 170 Q 307 180 291 181 L -289 181 Q -305 181 -298 173 Z','#C7D3CA','#61786E',2);
    dot(c,0,151,12,3.3,'#AABCAF');
   });
  }
  dot(c,260,180.5,3,1.7,closed>.90?'#A9B3A8':'#589578');
 });
}
function composerScreen(c,t){
 const drag=vel(t,4.81,6.36),typed=vel(t,6.48,8.70),want=vel(t,8.8,9.81),posted=vel(t,11.79,12.15);
 fileChip(c,-222,-118,.47);tx(c,'WorkBuddy',-190,-99,19,C.ink,700,'left',true);
 line(c,[[-225,-81],[225,-81]],'#DCE6DD',1.2);
 const question=1-posted;
 alpha(c,question,()=>{
  rr(c,39,-65,178,68,18,'#ECF1E8');tx(c,'三月销售额',58,-37,17,'#536A60',650);
  line(c,[[59,-18],[96,-18]],'#CCD7CB',2);dot(c,182,-29,16,16,'#F4E3CE');tx(c,'?',182,-22,20,'#9A6349',650,'center',true);
  rr(c,-220,15,437,84,18,'#F0F4EC','#D0DDD0',1.1);
  alpha(c,drag,()=>{fileChip(c,-201,25,.43);tx(c,'销售表.csv',-176,42,16,C.green,600);});
  const lineText='做一个能切换月份的网页';tx(c,lineText.slice(0,Math.floor(typed*lineText.length)),-200,78,19,C.ink,650);
  dot(c,181,66,14,14,'#33836A');path(c,'M 176 67 L 181 62 L 186 67 M 181 62 L 181 71',null,C.white,2);
  alpha(c,want,()=>{line(c,[[59,-18],[117,-18]],C.red,3);});
 });
 alpha(c,posted,()=>{
  fileChip(c,-177,-49,.72);tx(c,'销售表.csv',-128,-25,24,C.ink,700);tx(c,'生成可切换月份的销售网页',-175,16,23,C.ink,600);
  dot(c,-166,60,5,5,'#4D9777');tx(c,'要求已发送',-149,66,17,'#497863',650);
 });
}
function heroCam(t){
 const identify=vel(t,0,.77),back=vel(t,1.78,4.06),drag=vel(t,4.46,6.74),lid=vel(t,12.13,15.46),open=vel(t,18.95,21.18);
 return [661-113*identify+337*back-153*drag-14*lid,344-12*identify+78*back-66*drag+21*lid-31*open,.965+.044*identify+.12*back+.19*drag-.145*lid+.18*open];
}
function sourcePrint(c,x,y,scale,t){
 tr(c,x,y,scale,scale,0,()=>{
  c.translate(-sourceX-sourceW/2,-sourceY-sourceH/2);
  sourceTable(c,t);
 });
}
function heroScene(c,t){
 const lens=heroCam(t),personW=HERO_HEIGHT*portrait.width/portrait.height;
 const shoulder=[MAN[0]+personW*.13,MAN[1]-HERO_HEIGHT*.72];
 const origin=[SHEET[0]+22,SHEET[1]+69];
 const toMan=[origin,[791,464],[385,197],shoulder],toSheet=[shoulder,[406,198],[739,393],origin];
 const capture=vel(t,4.88,5.79),drop=vel(t,5.20,6.38);const target=[PC[0]-162,PC[1]+35];
 const transferPath=[SHEET,[SHEET[0]+9,423],[696,321],target];
 const chip=bezier(transferPath,drop);
 c.save();camera(c,...lens);
 if(!portrait)throw Error('小帅全身立绘缺失');
 alpha(c,1-vel(t,2.58,3.50),()=>{dot(c,MAN[0],MAN[1]-3,62,5.2,'rgba(50,58,46,.11)');c.drawImage(portrait,MAN[0]-personW/2,MAN[1]-HERO_HEIGHT,personW,HERO_HEIGHT);});
 const lid=.57*(vel(t,12.78,15.82)-vel(t,19.13,20.65));
 nativeComputer(c,...PC,1,lid,pen=>{
   if(t<20.10)alpha(pen,1-vel(t,19.60,20.08),()=>composerScreen(pen,t));
   const launch=vel(t,19.76,20.66);
   alpha(pen,launch,()=>{modelMark(pen,-83,-8,.66,pulse(t,20.73));toolMark(pen,104,-8,.62,pulse(t,21.12));
      const trace=[[-48,-7],[-21,-42],[47,-45],[67,-14]];wire(pen,trace,'#689783',2.8,vel(t,20.23,21.02));tx(pen,'读表',16,44,18,C.ink,650,'center');});
  });
 if(capture<1){
  alpha(c,1-capture,()=>sourcePrint(c,mix(SHEET[0],chip[0],capture),mix(SHEET[1],chip[1],capture),.75*(1-.64*capture),47));
 }
 if(t>=4.91&&t<6.49){
  alpha(c,vel(t,4.91,5.52)*(1-vel(t,6.18,6.49)),()=>fileMark(c,...chip,.44-.20*drop,'csv',-.10*(1-drop)));
 }
 if(t<12.17){
  let loc;
  if(t<1.78)loc=cursorTrace(c,toMan,t,-.035,.74,'#B5C4B7');
  else if(t<4.69)loc=cursorTrace(c,toSheet,t,1.79,3.85,'#B5C4B7');
  else if(t<6.47)loc=[chip[0]+(origin[0]-SHEET[0])*(1-drop),chip[1]+(origin[1]-SHEET[1])*(1-drop)];
  else loc=bezier([target,[699,422],[847,407],[PC[0]+181,PC[1]+66]],vel(t,7.94,11.72));
  tr(c,...loc,1.02,1.02,0,()=>aliasCursor(c,0,0,weight(t,4.73,4.92,5.00,5.20)+weight(t,11.77,11.84,11.96,12.07)));
  ring(c,...shoulder,t,.74);ring(c,...origin,t,4.91);ring(c,PC[0]+181,PC[1]+66,t,11.84);
 }
 c.restore();
}



const loopPose=t=>{const p=vel(t,61.9,65.73);return [mix(639,584,p),mix(302,325,p),mix(1.05,.47,p)];};
function phaseAt(t){
 const first=vel(t,49.83,52.16),second=vel(t,52.25,54.63),third=vel(t,54.73,56.2);
 return .50 + .50*first + .50*second +.50*third + Math.max(0,t-56.2)*.18;
}
function runtimeScene(c,t){
 const [cx,cy,k]=loopPose(t),shell=vel(t,62.87,65.71),split=vel(t,65.32,67.27),send=vel(t,67.24,68.68);
 if(shell>.001){c.save();c.beginPath();softPath(c,584-(297*shell+9),329-(176*shell+3),594*shell+18,365*shell+8,22);c.clip();nativeComputer(c,584,329,1.05,0,()=>{});c.restore();}
 const [localX,localY]=[cx-357*k,cy+6*k],chip=[mix(localX,1020,split),mix(localY,153,split)];
 tr(c,cx,cy,k,k,0,()=>{
  const inPath=[[-301,7],[-250,7],[-247,-16],[-192,-16]],outPath=[[189,9],[242,9],[244,9],[294,9]];
  wire(c,inPath,'#D0DDD1',3);wire(c,outPath,'#CDD9CF',3);
  wire(c,inPath,'#659781',2.8,vel(t,50.04,51.6));wire(c,outPath,'#C78C73',2.8,vel(t,51.73,52.14));
  loopMark(c,0,0,1.52,phaseAt(t),{label:t>=55.74,ticket:t>=49.83});
  if(t>=49.88&&t<55.74){const labels=['看结果','决定下一步','调用工具','再看结果'];const j=Math.min(3,Math.max(0,Math.floor((t-49.65)/1.58)));tx(c,labels[j],0,8,22,C.ink,650,'center');}
  toolMark(c,350,7,1.02,pulse(t,52.16)+pulse(t,54.64));
  tx(c,'执行工具',350,87,21,C.ink,650,'center');
  if(split>.01){alpha(c,split,()=>{dot(c,-357,8,11,11,'#E3E9D8','#8CA895',2);dot(c,-357,8,4,4,C.green);});}
 });
 if(split>.001){
  const pathTo=[ [localX,localY], [localX-1,100], [930,100], [chip[0]-46,chip[1]-5] ];
  wire(c,pathTo,'#CED8CB',2.6,split);wire(c,pathTo,'#7BA68D',3,send);
  if(t>=67.20&&t<68.8){const pos=bezier(pathTo,send);ticketMark(c,...pos,.35,-.04*(1-send));}
 }
 modelMark(c,...chip,mix(1.05*k,.94,split),pulse(t,51.60)+pulse(t,68.68));
 tx(c,split>.5?'云端模型':'模型',chip[0],chip[1]+mix(83*k,75,split),Math.round(mix(20*k,22,split)),C.ink,650,'center');
 if(t>=58.05&&t<62.52)alpha(c,weight(t,58.04,58.48,62.05,62.52),()=>tx(c,'ReAct',cx,cy+196,25,C.green,650,'center',true));
 if(shell>.01)alpha(c,shell,()=>tx(c,'小帅的电脑',584,571,20,C.ink,600,'center'));
}
function localScreen(c,t){
 const [x,y,k]=[584,329,1.05],focus=vel(t,69.55,72.34),unfold=vel(t,74.87,76.95);
 c.save();camera(c,640-54*focus,350+6*focus,1+.26*focus-.11*unfold);
 const lid=.28*(vel(t,71.16,74.58)-vel(t,75.25,76.88));
 nativeComputer(c,x,y,k,lid,pen=>{
  const newUI=vel(t,75.44,76.94);
  const arrive=vel(t,69.15,70.70);
  if(newUI<1){
   pen.save();pen.translate(-510*newUI,0);
   loopMark(pen,mix(0,-5,arrive),mix(-3.81,-14,arrive),mix(.68038,1.05,arrive),phaseAt(t),{label:true});
   toolMark(pen,mix(156.67,166,arrive),mix(-.675,-15,arrive),mix(.4566,.54,arrive),pulse(t,73.7));
   alpha(pen,1-arrive,()=>{
     dot(pen,-159.8,-.23,4.9,4.9,'#E3E9D8','#8CA895',1.2);
     tx(pen,'执行工具',156.67,36,9.4,C.ink,650,'center');
     wire(pen,[[-137,-1],[-118,1],[-111,-9],[-86,-9]],'#659781',1.35);
     wire(pen,[[85,0],[102,1],[116,1],[131,1]],'#C78C73',1.35);
   });
   alpha(pen,arrive,()=>tx(pen,'本地运行中',-4,94,17,C.green,650,'center'));pen.restore();
  }
  if(newUI>.001){pen.save();pen.translate(510*(1-newUI),0);
   webMark(pen,0,-6,1.04,{month:2,progress:1});
   alpha(pen,vel(t,76.65,77.48),()=>{rr(pen,19,-109,131,34,16,'#E1ECD9','#AFC4AE',1);tx(pen,'＋ 季度筛选',86,-87,17,C.green,650,'center');});pen.restore();
  }
 });
 const leave=vel(t,69.15,70.46);
 if(leave<1){
  const cloud=[1020+438*leave,153-81*leave];
  wire(c,[[416,328],[415,100],[930+340*leave,100],[cloud[0]-46,cloud[1]-5]],'#7BA68D',3,1-leave);
  modelMark(c,...cloud,.94,pulse(t,68.68));tx(c,'云端模型',cloud[0],cloud[1]+75,22,C.ink,650,'center');
 }
 tx(c,'小帅的电脑',x,y+228,19,C.ink,620,'center');
 c.restore();
}
function routed(c,t){
 const remote=t>=85.67,apart=vel(t,78.96,80.25),outward=vel(t,94.8,98.65),aim=vel(t,86.09,88.71);
 const cx=mix(586,642,apart)+142*outward,cy=mix(356,346,apart)-16*outward,zoom=mix(1.15,1,apart)+.10*outward;
 c.save();camera(c,cx,cy,zoom);
 const x=584,y=329,k=mix(1.05,.57,apart);
 const closed=remote?1-vel(t,85.67,86.75)+vel(t,92.80,94.13):vel(t,82.64,83.64);
 const live=!closed||remote;
 const px=197,py=333,sx=966,sy=309;
 const dest=remote?[sx-57,sy+50]:[x-61,y+86];
 const route=[[px+33,py+50],[334,511],[dest[0]-94,467],[...dest]];
 const earn=remote?vel(t,87.14,89.65):vel(t,79.72,81.10);
 const pcRefX=x-62,pcRefY=y+86;
 const cloudRoute=[[px+33,py+50],[334,511],[pcRefX-94,467],[pcRefX,pcRefY]];
 alpha(c,apart,()=>{
   wire(c,route,'#CFDBCD',3,vel(t,79.27,80.39));wire(c,route,remote?'#7EAA94':'#90A79A',3,earn);
   if(remote)alpha(c,.38*(1-aim),()=>wire(c,cloudRoute,'#B1BFB2',2));
   tr(c,px,py,1.17,1.17,-.06,()=>phone(c,0,0,1,0,true));
   tx(c,'手机',px,475,20,C.ink,620,'center');
   serverMark(c,sx,sy,1,remote,pulse(t,89.65)+pulse(t,97.2));
   tx(c,'服务端',sx,475,20,C.ink,620,'center');
 });
 nativeComputer(c,x,y,k,closed,pen=>{webMark(pen,0,-6,1.04+.04*apart,{month:2,progress:1});if(t<80.4){alpha(pen,1-apart,()=>{rr(pen,19,-109,131,34,16,'#E1ECD9','#AFC4AE',1);tx(pen,'＋ 季度筛选',86,-87,17,C.green,650,'center');});}});
 tx(c,'小帅的电脑',x,y+mix(228,146,apart),20,C.ink,620,'center');
 if(closed>.95)tx(c,'已关机',x,y+52,16,'#8A5F50',650,'center');
 if(t>=79.72&&((!remote&&t<82.2)||(remote&&t<91.28))){const mark=bezier(route,earn);alpha(c,1-vel(t,remote?90.3:81.46,remote?91.28:82.20),()=>ticketMark(c,...mark,.59,-.13*(1-earn)));}
 if(t>=80.96){const txc=remote?sx:x, ty=remote?sy-142:y-137;
   const a=remote?vel(t,89.4,89.72):vel(t,80.96,81.22);
   alpha(c,a,()=>{rr(c,txc-83,ty,166,37,17,live?'#E2EBDD':'#F3E0D3');dot(c,txc-61,ty+18,4,4,live?C.green:C.red);tx(c,live?'工具运行中':'工具已停止',txc+8,ty+24,18,live?C.green:C.darkRed,650,'center');});
 }
 if(t>95.8){const q=vel(t,95.8,98.0);const transfer=[[sx-41,sy+27],[sx+29,sy+15],[sx+48,sy+15],[sx+69,sy+13]];wire(c,transfer,'#83A390',2,q);}
 c.restore();
}
export function transitionPose(t){
 if(t<200){
  const v=vel(t,97.65,100.18),drift=vel(t,100.18,102.1);
  return {x:mix(830,948,v)+14*drift,y:mix(322,289,v)+3*drift,s:mix(.09,.80,v)+.04*drift,angle:mix(-.13,-.028,v)+.015*drift};
 }
 const approach=vel(t,272.98,274.60),dock=vel(t,274.6,275.31);
 return {x:mix(930,758,approach)-58*dock,y:mix(357,322,approach)+9*dock,s:mix(.95,.50,approach)-.48*dock,angle:mix(-.028,.02,approach)-.02*dock};
}
function webReturn(c,t){
 const recede=vel(t,275.40,278.90);
 nativeComputer(c,640,324,1.47-.15*recede,0,pen=>{
   webMark(pen,0,-7,1.10,{month:t>=275.38?2:0,progress:1});
   const dest=webPoint(0,-7,1.1,'march');
   if(t>=274.02){const xy=bezier([[111,78],[103,45],[dest[0]+18,dest[1]+18],dest],vel(t,274.12,275.38));aliasCursor(pen,...xy,weight(t,275.31,275.38,275.44,275.63));ring(pen,...dest,t,275.38);}
 });
}
function recap(c,t){
 const close=vel(t,293.92,295.82),pull=vel(t,291.29,294.0),handover=vel(t,278.14,280.59);
 const zoom=mix(1,1.06,pull);
 c.save();camera(c,640,350,zoom);
 const size=mix(1.32,.91,handover)+.19*pull;
 nativeComputer(c,640,324,size,close,pen=>{
  const vx=-522*handover;
  if(handover<1)webMark(pen,vx,-7,1.10,{month:2,progress:1});
  if(handover>.001){pen.save();pen.translate(484*(1-handover),0);
   loopMark(pen,-30,0,1.05,phaseAt(t),{label:true});toolMark(pen,154,0,.66,pulse(t,282.8));
   wire(pen,[[104,-6],[118,-18],[123,-18],[128,-9]],'#8EAA99',2);pen.restore();}
 });
 const sandbox=weight(t,282.1,284.44,291.72,293.33);
 alpha(c,sandbox,()=>{
  workspaceMark(c,841,310,218,174,{title:'沙箱',tint:'#82B8A7'});
  toolMark(c,841,314,.81,pulse(t,284.25));
 });
 const keep=weight(t,286.74,288.1,291.76,293.21),auth=weight(t,287.88,289.11,291.77,293.19),idle=weight(t,289.46,290.86,291.83,293.24);
 alpha(c,keep,()=>{fileMark(c,247,334,.71,'html',-.045);tx(c,'文件保留',247,428,18,C.ink,630,'center');});
 alpha(c,auth,()=>{rr(c,320,309,42,37,11,'#ECCE83');path(c,'M 330 310 L 330 300 Q 341 280 353 300 L 353 310',null,'#A67E42',4);tx(c,'权限',341,397,17,C.ink,630,'center');});
 alpha(c,idle,()=>{serverMark(c,1085,312,.62, false,0);tx(c,'回收',1085,410,17,C.ink,630,'center');});
 c.restore();
}



function projected(cam,wx,wy,k=1){return [640+(wx-cam[0])*cam[2],350+(wy-cam[1])*cam[2],k*cam[2]];}
function screenDive(c,t){
 // The casing passes physically beyond frame. The two devices remain solid
 // while the viewing distance and the scale of the surrounding shell change.
 const q=vel(t,20.78,22.16),cam=heroCam(t),from=modelInLaptop(t),to=modelOnTable(t);
 const model=[mix(from[0],to[0],q),mix(from[1],to[1],q),mix(from[2],to[2],q)];
 const pc=projected(cam,...PC),push=Math.exp(Math.log(4.25)*vel(t,20.78,22.16));
 const body=[model[0]+(pc[0]-from[0])*push,model[1]+(pc[1]-from[1])*push];
 nativeComputer(c,...body,cam[2]*push,0,pen=>{
   const m=vel(t,20.95,21.88),rgb=[250,250,241].map((v,i)=>Math.round(mix(v,[247,244,235][i],m)));
   rect(pen,-256,-145,512,275,'rgb('+rgb.join(',')+')');
 });
 const oldTool=projected(cam,PC[0]+104,PC[1]-8,.62);
 const camNew=[-618+58*vel(t,21.55,24.45),326,1.10+.16*vel(t,21.55,24.45)];
 const newTool=projected(camNew,-152,316,1.23);
 const tool=oldTool.map((v,i)=>mix(v,newTool[i],q));
 const ends0=[[-48,-7],[-21,-42],[47,-45],[67,-14]].map(p=>projected(cam,PC[0]+p[0],PC[1]+p[1]));
 const ends1=[[-585,281],[-467,147],[-340,144],[-190,275]].map(p=>projected(camNew,...p));
 const curve=ends0.map((p,i)=>[mix(p[0],ends1[i][0],q),mix(p[1],ends1[i][1],q)]);
 const shade=[104,151,131].map((v,i)=>Math.round(mix(v,[205,219,209][i],q)));
 wire(c,curve,'rgb('+shade.join(',')+')',mix(2.8*cam[2],3.5*camNew[2],q),vel(t,20.23,21.02));
 const exit0=[[-160,317],[-46,360],[6,205],[127,205]].map(p=>projected(camNew,...p));
 wire(c,exit0,'#DAE3D6',3.5*camNew[2],vel(t,21.78,22.16));
 modelMark(c,...model,pulse(t,20.73));toolMark(c,...tool,pulse(t,21.12));
 const note=projected(cam,PC[0]+16,PC[1]+44);
 alpha(c,1-vel(t,20.85,21.39),()=>tx(c,'读表',note[0],note[1],18*cam[2],C.ink,650,'center'));
 alpha(c,vel(t,21.37,22.14),()=>{
  tx(c,'模型',model[0],model[1]+113*camNew[2],23*camNew[2],C.ink,650,'center');
  tx(c,'执行工具',tool[0],tool[1]+107*camNew[2],23*camNew[2],C.ink,650,'center');
 });
}
const modelInLaptop=t=>projected(heroCam(t),PC[0]-83,PC[1]-8,.66);
function modelOnTable(t){
 const z=1.10+.16*vel(t,21.55,24.45);
 return projected([-618+58*vel(t,21.55,24.45),326,z],-620,310,1.13);
}
function badgeFromRow(t){
 const a=vel(t,47.82,49.83),path=[[380,431],[540,396],[733,323],[826,302]];
 const p=bezier(path,a),k=.37+.77*vel(t,47.82,48.52)-.58*vel(t,48.99,49.83);return [p[0],p[1],k];
}
export function desk(c,t,{skipAnchor=false}={}){
 c.save();c.lineCap='round';c.lineJoin='round';rect(c,0,0,1280,720,C.paper);
 if(t<20.78)heroScene(c,t);
 else if(t<22.16)screenDive(c,t);
 else if(t<47.91)readingWorld(c,t);
 else if(t<50.20){
  if(t<49.65)readingWorld(c,t);
  if(t>=48.03){c.save();const open=vel(t,48.03,49.21);c.beginPath();c.ellipse(639,302,Math.max(.06,635*open),Math.max(.06,162*open),0,0,PI*2);c.clip();runtimeScene(c,t);c.restore();}
  const p=badgeFromRow(t);if(t<49.83)ticketMark(c,p[0],p[1],p[2],-.04);
 }else if(t<69.15)runtimeScene(c,t);
 else if(t<78.93)localScreen(c,t);
 else if(t<=102.101)routed(c,t);
 else if(t<278.14)webReturn(c,t);
 else recap(c,t);
 if(!skipAnchor&&((t>=97.65&&t<=102.101)||(t>=272.979&&t<275.31))){
  const p=transitionPose(t),a=t<200?vel(t,97.65,98.13):1-vel(t,274.85,275.31);
  alpha(c,a,()=>fileMark(c,p.x,p.y,p.s,'html',p.angle)); 
 }
 c.restore();
}

