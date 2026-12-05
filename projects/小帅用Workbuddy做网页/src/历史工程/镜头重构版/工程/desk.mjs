// Scene scale is 1280 × 720. All poses are evaluated from the narration clock.
const C={paper:'#F7F3E9', ink:'#232940', black:'#161C2E', green:'#287D79', jade:'#79B4A8', aqua:'#B9D8C8', pale:'#E2E8D9', red:'#EF684D', darkRed:'#B54D3D', yellow:'#F3BB4F', skin:'#EFB18B', light:'#FFCEA0', hair:'#2B3041', wood:'#C88F65', mauve:'#BA99A0', grid:'#435064', gray:'#9BA59E', white:'#FFFAE8'};
const PI=Math.PI, sin=Math.sin,cos=Math.cos, clamp=(a,l=0,h=1)=>Math.max(l,Math.min(h,a)), mix=(a,b,k)=>a+(b-a)*k;
function tween(t,a,b){let v=clamp((t-a)/(b-a));return v*v*(3-2*v)}
function vel(t,a,b){const x=clamp((t-a)/(b-a));return x*x*x*(x*(x*6-15)+10)}
function weight(t,a,b,c,d){return tween(t,a,b)*(1-tween(t,c,d))}
function tr(c,x,y,sx,sy,angle,fn){c.save();c.translate(x,y);c.rotate(angle||0);c.scale(sx,sy??sx);fn();c.restore()}
function alpha(c,v,fn){if(v<=0)return;c.save();c.globalAlpha*=clamp(v);fn();c.restore()}
function rect(c,x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function rr(c,x,y,w,h,r,col,edge=null,lw=2){if(w<=0||h<=0)return;c.beginPath();c.roundRect(x,y,w,h,r);paint(c,col,edge,lw)}
function dot(c,x,y,rx,ry,color,edge=null,lw=2,angle=0){c.beginPath();c.ellipse(x,y,Math.max(.01,rx),Math.max(.01,ry),angle,0,PI*2);paint(c,color,edge,lw)}
function paint(c,col,edge,lw){if(col){c.fillStyle=col;c.fill()}if(edge){c.lineWidth=lw;c.strokeStyle=edge;c.stroke()}}
function poly(c,pts,col,edge=null,lw=2){c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(const p of pts.slice(1))c.lineTo(p[0],p[1]);c.closePath();paint(c,col,edge,lw)}
const cp=new Map();
function path(c,d,col=null,edge=null,lw=2){
 let a=cp.get(d);if(!a){a=d.match(/[MLCQZ]|[-+]?(?:\d+\.?\d*|\.\d+)/g).map(v=>/[MLCQZ]/.test(v)?v:+v);if(cp.size<1800)cp.set(d,a)}
 c.beginPath();let i=0;while(i<a.length){switch(a[i++]){case'M':c.moveTo(a[i++],a[i++]);break;case'L':c.lineTo(a[i++],a[i++]);break;case'C':c.bezierCurveTo(...a.slice(i,i+6));i+=6;break;case'Q':c.quadraticCurveTo(...a.slice(i,i+4));i+=4;break;case'Z':c.closePath();break}}paint(c,col,edge,lw);
}
function line(c,p,col,lw=2){c.strokeStyle=col;c.lineWidth=lw;c.beginPath();c.moveTo(...p[0]);for(const q of p.slice(1))c.lineTo(...q);c.stroke()}
function tx(c,v,x,y,size,col=C.ink,weight=600,align='left',latin=false){c.fillStyle=col;c.textAlign=align;c.textBaseline='alphabetic';c.font=Math.round(weight/100)*100+' '+size+'px '+(latin?'"Avenir Next","Helvetica Neue",Arial,sans-serif':'"Film Sans","PingFang SC","Hiragino Sans GB",sans-serif');c.fillText(v,x,y)}
function camera(c,px,py,k){c.translate(640,350);c.scale(k,k);c.translate(-px,-py)}
function cursor(c,x,y,p=0,col=C.ink){tr(c,x,y,1-.08*p,1-.08*p,-.09,()=>{path(c,'M 0 0 L 2 35 L 11 25 L 18 38 L 24 35 L 17 23 L 30 22 Z',col,C.white,2.8)})}
function ring(c,x,y,t,a){let p=(t-a)/.55;if(p<=0||p>=1)return;alpha(c,1-p,()=>dot(c,x,y,6+33*p,6+33*p,null,C.red,3*(1-p)+.6))}
function motionMark(c,x,y,t,a){let k=weight(t,a,a+.1,a+.2,a+.5);alpha(c,k,()=>{for(let i=0;i<3;i++){const u=-1.6+i*.47;line(c,[[x+cos(u)*26,y+sin(u)*26],[x+cos(u)*42,y+sin(u)*42]],C.red,4)}})}
function skyline(c,t){
 rect(c,-400,-400,2200,1400,'#F1E3C5');
 // Broad bands of window light are projected behind the desk.
 poly(c,[[36,0],[291,0],[839,544],[531,544]],'#FAEFD4');
 poly(c,[[332,0],[416,0],[956,545],[860,545]],'#FAEFD4');
 rect(c,-45,26,497,338,C.ink);rect(c,-34,36,474,314,'#A9CFCA');rect(c,-34,187,474,164,'#CBE0C9');
 dot(c,85,109,38,38,'#F7C76D');
 const drift=(t%360)*.34;
 tr(c,drift,0,1,1,0,()=>{path(c,'M 183 109 Q 194 92 210 100 Q 223 77 243 91 Q 261 88 269 106 L 284 109 Z','#ECEDCE');path(c,'M 57 174 Q 65 164 78 166 Q 90 150 107 160 Q 122 155 131 173 Z','#EBEED0')});
 poly(c,[[-18,273],[15,273],[15,211],[67,211],[67,259],[104,259],[104,174],[148,174],[148,278],[185,278],[185,230],[260,230],[260,290],[313,290],[313,194],[367,194],[367,265],[400,265],[400,235],[440,235],[440,350],[-18,350]],'#88AEA7');
 for(let a=0;a<10;a++)rect(c,18+a*43,300,13,5,'#B7CBB5');
 for(const x of [151,339])rect(c,x,29,7,322,'#384952');rect(c,-32,222,473,6,'#384952');
 rect(c,-43,345,499,11,'#D7AD81');line(c,[[-43,357],[456,357]],C.ink,3);
 // Framed print and staggered shelves anchor the other plane.
 rect(c,1087,41,130,158,'#D7C2A0');rect(c,1081,35,130,158,C.ink);rect(c,1086,40,120,148,'#F9ECD0');
 dot(c,1145,92,30,30,C.red);poly(c,[[1096,171],[1142,99],[1194,171]],C.green);poly(c,[[1117,171],[1170,127],[1194,171]],'#65A399');
 rect(c,891,247,420,10,'#7E6958');rect(c,875,239,427,10,'#C98E62');
 for(let j=0;j<8;j++){let x=948+j*15,h=[50,43,59,61,51,64,40,47][j];rr(c,x,238-h,13,h,1,['#467C78','#CC8262','#D6B674','#7C8B83'][j%4],C.ink,1.5);rect(c,x+2,243-h,8,3,'#EAD7B2')}
}
function plant(c,x,y,s){tr(c,x,y,s,s,0,()=>{for(let i=0;i<7;i++){let a=-2.88+i*.43;let ex=cos(a)*(i%2?65:49),ey=sin(a)*60-67;path(c,'M 0 -28 Q '+(ex*.3)+' -75 '+ex+' '+ey,null,'#376D61',2);dot(c,ex,ey,9,22,i%2?'#438E75':'#306F63',null,0,a+PI/2)}poly(c,[[-27,-40],[27,-40],[20,0],[-19,0]],'#C97D58',C.ink,2.4);line(c,[[-27,-37],[26,-37]],'#F4BE86',4)})}
function deskSurface(c){
 poly(c,[[-300,510],[1390,510],[1550,636],[-320,636]],'#CE9E71',C.ink,3);
 poly(c,[[-310,633],[1530,633],[1530,664],[-310,664]],'#A27455',C.ink,3);
 for(let j=0;j<5;j++){let y=530+j*19;line(c,[[814+j*56,y],[875+j*52,y-1],[921+j*52,y]],'#B48B66',1.2)}
 rect(c,1143,665,27,90,'#836C56');rect(c,231,665,37,90,'#836C56');
}
function head(c,t,worry,tilt){
 const blink=Math.max(0,1-Math.abs((t+1.35)%4.8-.095)/.095);
 tr(c,0,0,1,1,tilt,()=>{
 // Cut-paper side profile with separate ear, fringe, jaw shadow and glasses.
 path(c,'M -45 -34 C -85 -50 -92 -96 -68 -132 C -53 -158 -13 -179 29 -164 C 70 -153 83 -123 82 -94 Q 81 -82 94 -64 Q 104 -52 95 -48 L 83 -45 Q 88 -14 63 2 Q 49 12 29 12 L 24 56 L -39 51 L -31 14 Z',C.light,C.ink,3.5);
 path(c,'M -34 0 Q -21 24 30 13 L 26 40 Q 2 53 -36 32 Z','#D48F72');
 path(c,'M -71 -33 Q -87 -48 -82 -79 L -98 -70 Q -98 -101 -85 -119 L -99 -122 Q -81 -144 -62 -150 L -75 -158 Q -52 -170 -31 -166 Q -23 -186 -4 -193 L -3 -179 Q 28 -197 49 -180 Q 89 -179 93 -158 Q 113 -145 101 -124 Q 89 -106 67 -98 Q 75 -111 70 -121 Q 55 -99 25 -93 L 33 -110 Q 11 -92 -15 -89 Q -23 -82 -25 -68 L -31 -67 Q -44 -90 -59 -78 Q -76 -62 -52 -41 L -30 -34 L -41 -9 L -58 -22 L -57 -8 Z',C.hair,C.ink,3.3);
 path(c,'M -78 -125 Q -49 -154 -11 -155 M -38 -158 Q 2 -178 31 -164 M 23 -145 Q 52 -160 72 -148',null,'#54636C',3.2);
 path(c,'M -51 -71 Q -62 -71 -61 -59 Q -58 -48 -48 -49 M -54 -65 Q -44 -67 -44 -55',null,'#AA705C',2);
 const by= -91-11*worry;path(c,'M 34 '+(by+3)+' Q 51 '+(by-5)+' 67 '+(by+1),null,C.ink,4.5);
 dot(c,56,-72,10,Math.max(1.3,6.1*(1-blink)+worry),C.white);dot(c,61,-72,3.8,Math.max(.6,5.3*(1-blink)),C.ink);
 path(c,'M -29 -77 Q 4 -87 26 -80 M 25 -81 Q 48 -91 77 -82 L 79 -67 Q 77 -52 56 -52 Q 32 -53 28 -66 Z',null,'#655240',3.2);
 path(c,'M 79 -80 L 86 -78',null,'#655240',3);path(c,'M 71 -36 Q 80 -32 84 -37',null,'#B4785E',1.8);
 path(c,worry>.6?'M 60 -20 Q 70 -27 81 -22':'M 55 -22 Q 68 -15 80 -24',null,'#714F48',2.8);
 for(let i=0;i<3;i++)dot(c,41+i*6,-45+(i%2)*3,1.4,1.4,'#BE876D');
 })}
// Raised arm follows the wrist on a bending two-link chain.
function arm(c,shoulder,elbow,hand,aw=28){
 const norm=(p,q)=>{let dx=q[0]-p[0],dy=q[1]-p[1],l=Math.hypot(dx,dy)||1;return[-dy/l,dx/l]};
 const [a,b,d]=[shoulder,elbow,hand],n=norm(a,b),m=norm(b,d),e=[b[0]+(d[0]-b[0])*.75,b[1]+(d[1]-b[1])*.75];
 const off=(p,v,k)=>[p[0]+v[0]*k,p[1]+v[1]*k];
 const v=(n,m)=>{let x=n[0]+m[0],y=n[1]+m[1],l=Math.hypot(x,y)||1;return[x/l,y/l]};
 poly(c,[off(a,n,aw),off(b,v(n,m),aw),off(e,m,16),off(e,m,-16),off(b,v(n,m),-aw),off(a,n,-aw)],'#2F817A',C.ink,3);
 line(c,[off(b,v(n,m),aw-2),off(e,m,14)],'#73AB94',3);
 poly(c,[off(e,m,17),off([e[0]+(d[0]-e[0])*.44,e[1]+(d[1]-e[1])*.44],m,14),off([e[0]+(d[0]-e[0])*.44,e[1]+(d[1]-e[1])*.44],m,-13),off(e,m,-16)],'#91B6A0',C.ink,2.4);
 let h=[mix(e[0],d[0],.42),mix(e[1],d[1],.42)],ang=Math.atan2(d[1]-h[1],d[0]-h[0]);tr(c,h[0],h[1],1,1,ang,()=>{let q=Math.hypot(d[0]-h[0],d[1]-h[1]);path(c,'M 0 -9 Q 11 -13 '+(q+2)+' -8 Q '+(q+15)+' -8 '+(q+19)+' -4 Q '+(q+24)+' 0 '+(q+17)+' 1 L '+(q+6)+' 2 Q '+(q+13)+' 8 '+(q+5)+' 9 L 13 8 L 0 9 Z',C.light,C.ink,2.3);line(c,[[q-2,0],[q+11,0]],'#B9896E',1.3)});
}
function phone(c,x,y,s,angle,on=true){tr(c,x,y,s,s,angle,()=>{rr(c,-32,-59,64,118,10,'#334B51',C.ink,3);rr(c,-27,-53,54,103,7,on?'#F9EBCF':'#596C68');rr(c,-9,-50,18,3,2,C.ink);if(on){dot(c,0,-16,13,13,C.red);path(c,'M -6 -16 L -1 -11 L 8 -21',null,C.white,2.5);rr(c,-17,10,34,3,1,'#708985');rr(c,-12,20,24,3,1,'#B9BEAB')}rr(c,-10,45,20,2,1,'#8BA197')})}
function laptopSide(c,lid,power=true){ // lid tip moves along a hinge; palm can stop against this exact point.
 tr(c,745,519,1,1,0,()=>{
  poly(c,[[-274,-8],[-10,-12],[77,-2],[63,9],[-220,13],[-275,3]],'#B6C5BB',C.ink,3.2);
  for(let i=0;i<4;i++)line(c,[[-218+i*16,-6],[-75+i*12,-9]],'#748880',1);
  const ux=Math.cos(lid),uy=-Math.sin(lid),foreshorten=1-.86*tween(lid,2.62,3.11);
  c.save();c.transform(ux,uy,-uy*foreshorten,ux*foreshorten,-11*(1-foreshorten),-3*(1-foreshorten));
  // Screen is a three-quarter sliver; the teal shell is visible from the side.
  poly(c,[[0,-5],[205,-16],[228,9],[7,45]],'#6A9793',C.ink,3.2);
  poly(c,[[7,0],[202,-9],[220,8],[12,33]],power?'#CEE2C8':'#718781',C.ink,1.6);
  if(power){for(let i=0;i<4;i++)line(c,[[36+i*31,4],[36+i*31,16-i*.7]],'#76A397',2);}
  c.restore();dot(c,0,1,6,5,C.ink);
 })}
function coffee(c){tr(c,1015,530,1,1,0,()=>{dot(c,5,8,40,8,'#B89069');path(c,'M 20 -42 Q 48 -48 45 -25 Q 43 -9 21 -12',null,C.ink,7);path(c,'M 20 -42 Q 48 -48 45 -25 Q 43 -9 21 -12',null,'#EDAA66',4);path(c,'M -26 -49 L 28 -49 L 24 -3 Q 3 8 -19 -2 Z','#E8AB6B',C.ink,2.7);dot(c,1,-48,26,6,'#E7BC85',C.ink,2);dot(c,1,-47,19,3,'#77614B');line(c,[[-17,-36],[-14,-13]],'#F8CE92',3)})}
function room(c,t,opts={}){
 const {zoom=1,focus=[640,350],reach=0,lid=1.21,worry=0,palm=0,liftHand=0,phoneUp=0,smile=0,power=true}=opts;
 c.save();camera(c,focus[0],focus[1],zoom);
 skyline(c,t);plant(c,1222,236,.56);deskSurface(c);
 // Chair, body and head breathe out of phase. Stationery stays still.
 tr(c,0,0,1,1,0,()=>{path(c,'M 184 416 Q 191 381 226 388 L 312 453 L 362 630 L 299 674 L 209 592 Z','#667F7D',C.ink,3.2);
  path(c,'M 195 439 Q 214 426 229 449 L 286 630',null,'#9DB4A0',3);
  line(c,[[259,590],[253,692]],C.ink,8);line(c,[[294,605],[322,690]],C.ink,7)});
 const br=sin(t*1.35)*1.45; const lean=23*reach;
 const hx=410+lean*2+5*smile,hy=290+br-4*worry;
 tr(c,lean,br,1,1,0,()=>{path(c,'M 371 313 Q 331 315 306 344 Q 258 413 254 535 Q 275 558 389 555 L 490 544 Q 491 460 454 378 Q 431 326 406 316 Z','#3C8E82',C.ink,3.5);path(c,'M 330 342 Q 311 397 305 487 Q 303 505 311 540 L 264 537 Q 262 421 301 355 Z','#317A74');path(c,'M 349 333 Q 367 349 399 352 Q 421 349 434 340 L 423 321 L 371 310 Z','#E9B35C',C.ink,2.7);path(c,'M 340 354 Q 360 363 387 365 M 294 487 Q 306 497 331 498',null,'#68A593',2.7);});
 tr(c,hx,hy,1,1,0,()=>head(c,t,worry,.025+.045*sin(t*.84)+.055*reach-.07*worry));
 // Left hand lifts phone from the desktop. Right hand reaches for hinge.
 let u=phoneUp;const phx=mix(574,594,u), phy=mix(524,365,u);
 if(u>.01){arm(c,[409,384],[455,492-u*33],[phx-21,phy+18],23);phone(c,phx,phy,.81,mix(-1.48,-.15,u),true)}
 else{phone(c,610,528,.65,-1.48,true)}
 laptopSide(c,lid,power);
 const tip=[745+205*cos(lid)-6*sin(lid),519-205*sin(lid)-6*cos(lid)];
 let hand=[mix(585,tip[0]-13,palm)-21*liftHand,mix(510,tip[1]-9,palm)-49*liftHand];
 arm(c,[374+lean,378+br],[429+143*palm-13*liftHand,502-82*palm-10*liftHand],hand,28);
 coffee(c);plant(c,1161,530,.66);
 // Pencils, notebook and foreground out-of-focus crop.
 poly(c,[[38,567],[165,556],[225,576],[83,590]],'#C38767',C.ink,2);poly(c,[[38,563],[165,552],[225,572],[83,586]],'#F2CD7F',C.ink,2);
 line(c,[[71,580],[153,569]],'#C0915D',2);line(c,[[182,582],[263,575]],C.ink,5);line(c,[[184,582],[255,575]],'#E4AB68',2.3);
 c.restore();
}

function documentIcon(c,x,y,s=1,tag='CSV'){
 tr(c,x,y,s,s,-.055,()=>{path(c,'M -25 -34 L 12 -34 L 28 -17 L 28 34 L -25 34 Z','#F8E4A1',C.ink,2.4);path(c,'M 12 -34 L 12 -17 L 28 -17',null,C.ink,1.6);line(c,[[-15,-9],[14,-9]],'#B69D6B',2);line(c,[[-15,-2],[14,-2]],'#B69D6B',2);rr(c,-32,5,45,19,3,C.green,C.ink,1.3);tx(c,tag,-10,19,12,C.white,750,'center',true)})
}
function chrome(c,x,y,w,label){
 rect(c,x,y,w,36,'#E2E4D6');line(c,[[x,y+36],[x+w,y+36]],'#A9B2A5',1.7);
 for(let i=0;i<3;i++)dot(c,x+19+i*13,y+18,3.6,3.6,[C.red,C.yellow,C.green][i]);
 tx(c,label,x+78,y+23,14,'#5D6866',650,'left',true)
}
function graph(c,x,y,w,h,active,progress,empty=false){
 const vals=[.62,.94,.78];const names=['一月','二月','三月'];const slot=w/3;
 for(let i=0;i<4;i++){let yy=y+h*i/3;line(c,[[x,yy],[x+w,yy]],'#D2D8C9',1.5)}
 for(let i=0;i<3;i++){
  const xx=x+slot*(i+.5),bh=empty?0:vals[i]*h*progress,k=active===i;
  if(bh>0){rr(c,xx-21,y+h-bh,42,bh,4,k?C.red:'#90B7A8');line(c,[[xx-14,y+h-bh+4],[xx+14,y+h-bh+4]],k?'#F88E71':'#A8C5AF',1.3)}
  if(empty)line(c,[[xx-14,y+h-1],[xx+14,y+h-1]],'#9BA79F',3);
  tx(c,names[i],xx,y+h+22,15,k?C.ink:'#62746F',k?750:500,'center');
 }
}
function monthTabs(c,x,y,active,scale=1){
 tr(c,x,y,scale,scale,0,()=>{['一月','二月','三月'].forEach((m,i)=>{rr(c,i*72,0,65,31,15,active===i?C.ink:'#EDF0E5',active===i?C.ink:'#C9D0C0',1.2);tx(c,m,i*72+32,21,16,active===i?C.white:C.ink,600,'center')})})
}
function screenFrame(c,w=880,h=476){
 rr(c,-w/2-7,-h/2-9,w+14,h+21,19,'#192638',C.ink,4);
 rr(c,-w/2,-h/2,w,h,10,'#B2CEC0');
 dot(c,0,-h/2-4,1.3,1.3,'#73908C');
 poly(c,[[-w/2-10,h/2+9],[w/2+10,h/2+9],[w/2+75,h/2+56],[-w/2-83,h/2+56]],'#9CAC9E',C.ink,3);
 line(c,[[-w/2-80,h/2+56],[w/2+74,h/2+56]],'#475B58',7);
}
function cornerPortrait(c){
 // Out-of-focus shoulder in the near plane; screen remains unobstructed.
 path(c,'M -96 174 Q -32 136 45 172 Q 117 181 154 239 Q 183 295 153 343 L 136 347 Q 143 376 120 392 L 113 417 Q 144 444 187 453 Q 265 484 305 600 L 352 743 L -93 743 Z','#244F50',C.ink,4);
 path(c,'M -30 169 Q 43 143 85 177 Q 145 186 169 247 Q 181 277 160 302 L 158 333 L 143 338 Q 131 345 133 331 Q 109 346 93 364 Q 92 387 78 400 L 61 404 Q 48 361 15 374 Q -2 383 -39 360 Z','#313D44',C.ink,2);
 path(c,'M 95 368 Q 103 342 118 345 Q 136 356 130 377 Q 123 397 103 394 L 111 418 L 81 407 Z','#C79677',C.ink,2);
 path(c,'M 111 418 Q 145 444 176 450 L 165 469 Q 120 454 89 436 Z','#CEA75F');
 path(c,'M 0 209 Q 35 185 77 192 M -25 219 Q 13 195 37 197',null,'#536267',2);
}
function openingUI(c,t){
 const drag=vel(t,4.94,6.22), attach=tween(t,6.15,6.44), phrase=tween(t,6.48,8.83), month=tween(t,9.31,9.79), send=tween(t,11.74,12.1);
 // Real drag crosses from a loose desktop CSV to the composer at lower left.
 rect(c,-440,-238,880,476,'#B1CAB9');
 poly(c,[[-440,160],[-54,-238],[63,-238],[-315,238],[-440,238]],'#B6D0BD');
 poly(c,[[240,-238],[440,-238],[440,-60],[119,238],[-120,238]],'#A6C3AE');
 rr(c,-310,-191,663,377,13,'#EAEADA',C.ink,2);chrome(c,-308,-189,659,'Workbuddy');
 tx(c,'把销售表做成网页',-270,-89,37,C.ink,750);
 monthTabs(c,-268,-63,month>.65?2:-1,.92);
 // A pencil thumbnail makes it clear that this is the desired output, not the completed app.
 rr(c,126,-111,180,121,6,'#F4EDD8','#B9BDAD',1.7);tx(c,'草图',141,-89,14,'#6D756B',550);
 path(c,'M 143 -14 L 143 -67 M 143 -14 L 282 -14',null,'#ACAF9F',1.5);
 for(let i=0;i<3;i++)rect(c,159+i*37,-24-i*8,15,10+i*8,i===2&&month>.65?C.red:'#93B5A1');
 rr(c,-271,21,586,129,13,'#FFFAEB','#91A89B',2);
 const source=[-380,-93],dest=[-220,62],x=mix(source[0],dest[0],drag),y=mix(source[1],dest[1],drag)-47*sin(PI*drag);
 if(drag>.02&&drag<.99){alpha(c,.28,()=>documentIcon(c,source[0],source[1],.87));line(c,[[source[0]+13,source[1]+32],[source[0]+42,source[1]+37]],'#6D8A78',2)}
 if(attach<.95)documentIcon(c,x,y,mix(.86,.53,drag));
 alpha(c,attach,()=>{rr(c,-246,37,150,33,6,'#E3EAD8');documentIcon(c,-228,53,.32);tx(c,'销售表.csv',-207,59,17,C.ink,620)});
 const st='做一张能切换月份的图';tx(c,st.slice(0,Math.floor(phrase*st.length)), -243,109,24,C.ink,600);
 dot(c,279,108,18,18,send>.5?C.red:C.green);path(c,'M 271 109 L 279 100 L 287 109 M 279 101 L 279 116',null,C.white,2.5);
 let mouse=t<6.45?[x+16,y+18]:t<9.2?[mix(-206,-161,tween(t,7,9)),97]:t<11.1?[mix(-155,-107,month),-46]:[mix(-106,281,tween(t,11.03,11.78)),mix(-46,108,tween(t,11.03,11.78))];
 cursor(c,...mouse,weight(t,4.75,4.93,5.03,5.3)+weight(t,11.79,11.85,11.87,11.99));ring(c,279,108,t,11.84);
}
function ots(c,t,mode='compose',mark=0){
 const k=t<12.6?mix(.94,1.18,vel(t,4.0,7.85)) :1;
 c.save();camera(c,680,350,k);skyline(c,t);deskSurface(c);
 tr(c,725,318,1,1,0,()=>{screenFrame(c);c.save();c.beginPath();c.roundRect(-440,-238,880,476,10);c.clip();
 if(mode==='compose')openingUI(c,t);else{rect(c,-440,-238,880,476,C.paper);chrome(c,-440,-238,880,'localhost   /   sales');tx(c,'销售月报',-383,-100,46,C.ink,760);monthTabs(c,-378,-56,mark?2:0);tx(c,mark?'15,000':'12,000',-378,88,80,C.ink,700,'left',true);tx(c,'销售额（元）',-377,126,23,C.green,600);graph(c,32,-104,316,201,mark?2:0,1)}
 c.restore()});cornerPortrait(c);c.restore();
}
// Camera peers through the opened laptop. A stepped aperture passes from glass into the engine.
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
function cartCall(c,t){
 railFloor(c);const pull=vel(t,20.3,23.28);
 c.save();const cam=vel(t,26.44,28.94),ret=vel(t,30.51,32.7);
 camera(c,mix(449,821,cam)-141*ret,333+14*cam,mix(1.13,1.26,cam)-.16*ret);
 pipe(c,[[316,348],[316,470],[797,470],[797,348]]);pipe(c,[[341,280],[341,164],[787,164],[787,281]]);
 const progress=tween(t,22.1,24.16);ticket(c,mix(45,293,progress),mix(338,303,progress),1.02,-.095*(1-progress),'03');
 modelUnit(c,318,290,1.08,t,true);terminalUnit(c,798,293,1.01,t>=27.25);
 tx(c,'模型',318,420,26,C.white,700,'center');tx(c,'执行工具',804,423,25,C.white,700,'center');
 const decide=tween(t,24.06,25.35),travel=vel(t,25.7,27.86);
 alpha(c,decide,()=>{const x=mix(345,798,travel),y=164+Math.pow(Math.abs(travel-.5)*2,5)*28;
  tr(c,x,y,1,1,-.035*sin(travel*PI*2),()=>{rr(c,-62,-23,124,46,7,C.yellow,C.black,2.8);tx(c,'读表',0,8,23,C.ink,720,'center')})});
 let book=tween(t,28.09,29.48);alpha(c,book,()=>{
  tr(c,765,116-book*23,1,1,0,()=>{rr(c,-85,-27,177,50,5,C.paper,C.ink,2.6);documentIcon(c,-60,-1,.45);tx(c,'销售表.csv',-39,7,19,C.ink,700)})});
 let row=vel(t,30.51,32.42),grow=tween(t,32.53,33.25);
 if(t>=30.45){const x=mix(774,525,row),y=471-15*sin(row*PI);tr(c,x,y,1+.16*grow,1+.16*grow,-.04*(1-row),()=>{rr(c,-104,-24,208,48,5,C.paper,C.ink,2);line(c,[[-16,-20],[-16,21]],'#ACB7A9',1.3);tx(c,'月份',-62,8,21,C.ink,620,'center');rr(c,-10,-17,101,34,4,grow>.5?'#FFD189':'#E2E7D8');tx(c,'销售额',41,8,22,C.ink,750,'center')})}
 c.restore();
 if(t<22.5){const f=1-pull;alpha(c,f,()=>{rr(c,23-135*pull,20-125*pull,1234+270*pull,683+270*pull,40,null,C.ink,42);})}
}

function analysisDesk(c,t){
 // The output and source are on opposing sides of a physical monitor seam.
 const k=tween(t,34.67,35.84), bad=tween(t,36.35,38.55), fix=t>=41.67?1:0, ok=tween(t,42.03,43.46), press=tween(t,44.1,44.49), collect=tween(t,44.49,45.15);
 c.save();const toWeb=vel(t,42.42,44.1);camera(c,mix(641,859,toWeb)-42*tween(t,45.62,47.28),346,mix(.985,1.45,toWeb)-.13*tween(t,45.62,47.28));
 rect(c,-400,-240,2180,1450,C.ink);
 for(let i=-2;i<18;i++)line(c,[[i*92,0],[i*92,740]],'#333F51',1.0);
 rr(c,69,109,1170,453,18,'#46625F',C.black,3.2);rr(c,58,100,1170,452,18,'#A8B9A9',C.black,3.2);
 rr(c,71,113,1141,424,9,C.paper);
 rect(c,73,115,510,419,'#283543');rect(c,582,115,1,420,C.ink);
 chrome(c,73,115,508,'index.html');chrome(c,584,115,626,'localhost   /   sales');
 tx(c,'const rows = readCSV(file)',100,198,20,C.aqua,600,'left',true);
 tx(c,'const values = rows.map(',100,230,21,C.paper,600,'left',true);
 tx(c,'row => row[',123,264,22,C.aqua,600,'left',true);
 const highlight=weight(t,35,35.85,41.65,42),key=fix?'"销售额"':'"金额"';
 rr(c,251,236,111,38,4,fix?'#477168':highlight>.1?'#734B49':'#405650');
 tx(c,key,307,263,22,fix?'#E1E8C7':'#FFD2AC',680,'center');tx(c,'])',368,264,22,C.aqua,600,'left',true);
 tx(c,'销售表.csv',101,319,19,C.aqua,600);
 rr(c,99,333,446,145,4,'#34454C','#637370',1.5);line(c,[[267,334],[267,477]],'#62736F',1.4);
 const rows=[['月份','销售额'],['一月','12000'],['二月','18000'],['三月','15000']];
 rows.forEach((r,i)=>{let y=359+i*34; if(i===0)rect(c,101,335,442,31,'#465D59');else line(c,[[101,y-23],[544,y-23]],'#566763',1);
  tx(c,r[0],123,y,18,i===0?C.aqua:C.paper,600);tx(c,r[1],287,y,18,i===0?C.aqua:C.paper,600)});
 const xx=625,ready=ok>.12,selected=ready?(press>.65?2:0):-1;
 tx(c,'销售月报',xx,207,31,C.ink,740);monthTabs(c,xx,226,selected,.91);
 if(!ready){
   tx(c,'—',xx,346,69,'#929889',650,'left',true);
   tx(c,bad>.16?'未读取到数值':'等待预览',xx,382,19,bad>.16?C.darkRed:'#77887A',650);
 }else{
   const val=Math.round(mix(12000,15000,collect));
   tx(c,val.toLocaleString('en-US'),xx,341,68,C.ink,690,'left',true);tx(c,'销售额（元）',xx+2,382,17,C.green,600);
 }
 graph(c,868,297,284,112,selected,ok,ok<.005);
 // The preview emits a concrete error; only after receipt does the model return a corrected column.
 const modelVis=weight(t,39.51,39.84,41.90,42.23);
 alpha(c,modelVis,()=>{
   const rx=427,ry=577;
   rr(c,rx-77,ry-22,154,46,12,'#769B8C',C.black,3);
   rr(c,rx-67,ry-16,134,34,8,'#314B51');
   for(let i=0;i<3;i++){line(c,[[rx-80,ry-14+i*13],[rx-88,ry-14+i*13]],C.aqua,3);line(c,[[rx+80,ry-14+i*13],[rx+88,ry-14+i*13]],C.aqua,3)}
   dot(c,rx-45,ry,4.5,4.5,t>=40.80?C.yellow:'#90A89D');
   tx(c,'模型',rx+5,ry+8,22,C.white,650,'center');
   const r=vel(t,39.94,40.80),f=vel(t,41.08,41.67);
   if(t<41.04){
     const x=mix(752,rx,r),y=mix(404,ry-41,r)+37*sin(PI*r);
     alpha(c,tween(t,39.61,39.96)*(1-tween(t,40.84,41.02)),()=>{
       rr(c,x-63,y-17,126,34,5,'#FFE0C7',C.red,2);
       tx(c,'预览结果：空',x,y+6,16,C.darkRed,700,'center');
     });
   }else{
     const x=mix(rx,307,f),y=mix(ry-40,253,f)-12*sin(PI*f);
     alpha(c,tween(t,41.04,41.19)*(1-tween(t,41.67,41.82)),()=>{
       rr(c,x-52,y-18,104,36,5,'#F7D991',C.black,1.8);
       tx(c,'销售额',x,y+7,20,C.ink,700,'center');
     });
   }
 });
 const dest=[806,248];
 if(t<39.58)cursor(c,mix(439,309,k),mix(304,268,k),0,C.red);
 if(t>=42.1){const mo=vel(t,42.28,44.42);cursor(c,mix(419,dest[0]-14,mo),mix(285,dest[1],mo),weight(t,44.35,44.49,44.52,44.66));ring(c,dest[0]-14,dest[1],t,44.49)}
 if(collect>.1){const p=tween(t,45.35,46.96);alpha(c,p,()=>{tr(c,810,474,1,1,0,()=>{rr(c,-183,-25,384,47,5,'#E3EBDD','#92B5A2',1.5);tx(c,'原表',-162,6,16,C.green,600);line(c,[[-111,-12],[-111,12]],'#A3BFAF',1.5);tx(c,'三月',-90,6,18,C.ink,600);tx(c,'15,000',23,8,24,C.green,740,'left',true);path(c,'M 153 -1 L 160 7 L 174 -8',null,C.green,3)})})}
 c.restore();
}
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
 if(t>65.79){const v=tween(t,65.79,66.55);alpha(c,v,()=>{tr(c,1043,89,1,1,0,()=>{path(c,'M -87 21 Q -95 -2 -71 -15 Q -72 -54 -36 -55 Q -9 -82 18 -60 Q 58 -67 69 -36 Q 106 -31 100 4 Q 97 22 74 22 Z','#B7CEBA',C.ink,3);tx(c,'云端模型',5,1,20,C.ink,700,'center')});const a=[436,263],elbow=[436,94],b=[943,94];line(c,[a,elbow,b],'#B5C5B1',2.4);if(travel<.99){const distance=travel*676;ticket(c,distance<=169?436:436+(distance-169),distance<=169?263-distance:94,.41,0,'03')}})}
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
 tr(c,232,341,1.3,1.3,-.095,()=>phone(c,0,0,1,0,true));
 const gy=424;dot(c,583,gy+7,146,10,'#CABA9B');
 rr(c,449,gy-4,251,14,5,'#8FA199',C.ink,3);rr(c,424,gy,274,8,3,'#C6CFC0',C.ink,2);
 if(down<.975){rr(c,455,topY,225,Math.max(5,gy-topY),8,'#557775',C.ink,3);if(down<.71){rr(c,466,topY+8,201,Math.max(5,gy-topY-20),5,'#E2EBDA');const sy=1-down;tr(c,566,topY+79*sy,.8,.8*sy,0,()=>{monthTabs(c,-105,-48,-1,.75);graph(c,-74,0,142,49,2,1)})}}
 else{line(c,[[445,418],[678,418]],C.ink,5);tx(c,'已关机',565,398,18,'#8D6559',620,'center')}
 alpha(c,remote||t<79?.92:.32,()=>port(c,945,315,remote,t));
 tx(c,'手机',235,562,24,C.ink,660,'center');tx(c,'小帅的电脑',563,562,24,C.ink,660,'center');tx(c,'服务端',945,562,24,C.ink,660,'center');
 const target=remote?'服务端执行':'本机执行';rr(c,74,86,181,46,22,C.ink);tx(c,target,165,116,22,C.white,650,'center');
 const vx=mix(246,dest,sent),vy=478-55*Math.pow(Math.abs(sent-.5)*2,4);
 if(t<click+.45)ticket(c,vx,vy,.69,-.06,'03');
 if((t<81.1||remote&&t<89.15)){rr(c,161,207,145,43,8,C.paper,'#819D8B',1.5);tx(c,'加季度筛选',233,236,21,C.ink,650,'center')}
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
export function desk(c,t){
 c.save();c.lineJoin='round';c.lineCap='round';rect(c,0,0,1280,720,C.paper);
 if(t<4.1){
  const wide=vel(t,.44,3.5);room(c,t,{zoom:mix(1.72,1.02,wide),focus:[mix(437,635,wide),mix(268,346,wide)],smile:1});
 }else if(t<12.49){ots(c,t)}
 else if(t<21.55){
  const pickup=vel(t,12.85,13.67),reach=vel(t,14.3,16.41),close=tween(t,16.45,17.24),back=vel(t,19.88,20.74);
  const tight=vel(t,14.56,16.62), release=vel(t,19.7,21.37);
  room(c,t,{zoom:1.03+.69*tight-.40*release,focus:[636+69*tight-29*release,350+12*tight],
   reach:reach*(1-back),lid:1.21+.49*close*(1-back),worry:weight(t,16.46,17.24,19.81,20.55),phoneUp:pickup*(1-.55*back),palm:reach*(1-back)});
 }else if(t<34.69){cartCall(c,t)}
 else if(t<49.05){analysisDesk(c,t)}
 else if(t<69.86){loopSchematic(c,t)}
 else if(t<76.50){
  const push=vel(t,69.9,73.53),hand=vel(t,71.14,74.66);room(c,t,{zoom:1.07+.41*push,focus:[646+45*push,345+22*push],phoneUp:1,palm:hand,reach:hand,lid:1.21+.26*tween(t,74.66,75.64),worry:.64});
 }else if(t<102.1){routed(c,t)}
 else if(t<279){const mark=t>=275.36;ots(c,t,'result',mark?1:0);if(t>=274.44){const m=vel(t,274.44,275.36),x=mix(594,483,m),y=mix(405,276,m);cursor(c,x,y,weight(t,275.23,275.36,275.39,275.55));ring(c,483,276,t,275.36)}}
 else if(t<292.11){circuitOutro(c,t)}
 else{
  const touch=vel(t,292.88,294.81),close=vel(t,294.83,295.84),hold=vel(t,296.6,298.65);
  room(c,t,{zoom:1.29-.30*hold,focus:[624,344],phoneUp:1,reach:touch,palm:touch,lid:1.21+1.905*close,liftHand:tween(t,296.00,296.90),worry:.20,smile:hold,power:close<.99});
 }
 if(t>=48.02&&t<49.57){const a=vel(t,48.03,49.57),rise=tween(t,48.02,48.32);alpha(c,rise,()=>ticket(c,mix(877,952,a),mix(500,313,a)-45*sin(PI*a),mix(.57,.75,a),-.16*sin(PI*a),'03'))}
 c.restore();
}
