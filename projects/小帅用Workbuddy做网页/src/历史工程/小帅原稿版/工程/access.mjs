// Ownable scene geometry; all motion evaluates from the absolute narration clock.
import {txt,cue,lerp,rr,line,oval,continuousRect,strokeRoute} from './ink.mjs';
import {groundColor,fileMark,ticketMark,webMark,webPoint,workspaceMark,instanceMark,stageBridge} from './props.mjs';
const bridge=stageBridge();

const ink = '#232940', cream = '#F7F4EB', aqua = '#287D79', coral = '#EF684D', sun = '#F3BB4F';
const coal='#141B2E', slate='#40495C', steel='#7E9197', fog='#B6C9BF', milk='#FFFAEF', shadow='#D8D3C3', pale='#E8E3D4', brass='#B78638', led='#9BDFC4', skin='#E8AA82';
const mono='Film Mono';
const s=cue, mix=lerp;
const swing=(t,a,d)=>t<a?0:Math.exp(-5*(t-a)/d)*Math.sin(14*(t-a)/d);
const local=(c,x,y,scale,fn,angle=0)=>{c.save();c.translate(x,y);c.rotate(angle);c.scale(scale,scale);fn();c.restore();};
const alpha=(c,a,fn)=>{if(a<=0)return;c.save();c.globalAlpha*=Math.min(1,a);fn();c.restore();};
const label=(c,v,x,y,n,color=ink,opt={})=>txt(c,v,x,y,n,{fill:color,weight:opt.weight||600,align:opt.align||'left',base:'middle',font:opt.font||'Film Sans'});
function shape(c,points,fill,stroke=null,width=2){c.beginPath();points.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath();if(fill){c.fillStyle=fill;c.fill();}if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.stroke();}}
function path(c,draw,fill,stroke=null,width=2){c.beginPath();draw(c);if(fill){c.fillStyle=fill;c.fill();}if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.stroke();}}
const arc=(c,x,y,r,a,b,color,width)=>{c.beginPath();c.arc(x,y,r,a,b);c.strokeStyle=color;c.lineWidth=width;c.stroke();};
const dash=(c,x1,y1,x2,y2,color,w=2)=>{c.save();c.setLineDash([4,8]);line(c,x1,y1,x2,y2,color,w);c.restore();};
function camera(c,zoom,x,y,fn){c.save();c.translate(640,350);c.scale(zoom,zoom);c.translate(-x,-y);fn();c.restore();}
function ground(c){ /* Ground is shared across both layers of a match shot. */ }
function markedFile(c,kind,x,y,k,angle=0){bridge.place(c,kind,x,y,k,angle,(g,xx,yy,ss,a)=>fileMark(g,xx,yy,ss,kind,a));}
function launch(c,x,y,mode){
 local(c,x,y,1,()=>{
  foot(c,60,73,82);rr(c,-20,33,167,37,7,'#A9BCB1',ink,2.2);
  shape(c,[[-12,32],[-3,20],[122,20],[142,32]],'#D8E0D3',ink,1.5);
  rr(c,0,-39,31,68,4,slate,ink,2);rr(c,24,-30,19,49,2,steel,ink,2);
  for(let i=0;i<3;i++)line(c,4,-29+i*11,18,-29+i*11,cream,1.6);
  label(c,'小帅的任务',64,97,21,ink,{align:'center'});
 });
}
const interp=(t,stages)=>{
 if(t<=stages[0][0])return stages[0][1];
 // The velocity survives intermediate waypoints; plateaus and direction reversals still have zero velocity.
 const slope=(i)=>{
   if(i<=0||i>=stages.length-1)return 0;
   const [a,b,c]=[stages[i-1],stages[i],stages[i+1]];
   const left=(b[1]-a[1])/(b[0]-a[0]),right=(c[1]-b[1])/(c[0]-b[0]);
   return left*right>0 ? 2*left*right/(left+right):0;
 };
 for(let i=1;i<stages.length;i++){
   const [a,left]=stages[i-1],[b,right]=stages[i];
   if(t<b){
     const dt=b-a,u=(t-a)/dt,u2=u*u,u3=u2*u;
     return (2*u3-3*u2+1)*left+(u3-2*u2+u)*dt*slope(i-1)
       +(-2*u3+3*u2)*right+(u3-u2)*dt*slope(i);
   }
 }
 return stages.at(-1)[1];
};
function experiment(c,t){
 ground(c);
 const write=t>=229.37;const allow=s(t,234.40,234.92);const written=t>=236.67;
 const opening=s(t,226.86,227.18)-s(t,228.55,229.01)+s(t,235.0,235.39);
 const hit=t>=231.12?Math.exp(-10*(t-231.12))*Math.sin(29*(t-231.12)):0;
 // Both passes repeat the same rack-to-gate framing on approach. Only the
 // second stays at the point of impact, then looks back at the policy lever.
 const eff=write?t-229.37+225.1:t;
 const approach=s(eff,225.42,226.58);
 let zoom=1.02+.22*approach, lensX=mix(640,616,approach), lensY=mix(337,344,approach);
 if(!write){
   const follow=s(t,227.14,228.40);
   // Follow the 15,000 receipt back to the sender before the write trial starts.
   const back=s(t,228.37,229.35);
   lensX=mix(lensX+166*follow,640,back);
   lensY=mix(lensY,337,back);
   zoom=mix(zoom,1.02,back);
 }else{
   const decision=s(t,233.39,234.43),entry=s(t,235.21,236.86),wide=s(t,238.38,240.0);
   lensX=mix(lensX,612,decision);lensX=mix(lensX,796,entry);lensX=mix(lensX,650,wide);
   lensY=mix(lensY,300,decision);lensY=mix(lensY,334,entry);lensY=mix(lensY,328,wide);
   zoom-=.08*decision;zoom+=.23*entry;zoom=mix(zoom,1.025,wide);
 }
 camera(c,zoom,lensX,lensY,()=>{
  rail(c);
  // Steel drawer, numeric field and launcher stay at identical coordinates in all three passes.
  launch(c,151,398,write?'改':'读');
  selector(c,354,178,.98,allow,t,true);
  strokeRoute(c,[[881.8,148],[904,148],[904,252],[798,252],[780,233],[741,233]],1,'#99ABA1',2.1,27);
  safe(c,770,109,.69);
  strokeRoute(c,[[482,252.5],[482,278],[558,278],[558,230],[593,230]],1,'#99ABA1',2.1,24);
  filingSystem(c,889,217,1.08,written?'16,000':'15,000',written);
  receiverPort(c,889,laneY,1.08,written?s(t,236.64,236.93):s(t,228.2,228.34)*(1-s(t,228.6,229)));
  const blocked=t>=231.12&&t<234.70;
  gate(c,opening,blocked?coral:opening>.8?led:sun,Math.max(0,hit*7));
  // Feed pressure is stored in the nose/body compression, then released backwards.
  let x=interp(t,[[223.64,247],[225.35,247],[226.10,240],[226.83,480],[227.20,524],[228.34,854],[229.29,854]]);
  let squish=1;
  if(write){
   x=interp(t,[[229.37,247],[229.79,247],[230.12,229],[230.77,437],[231.12,559],[231.25,559],[231.59,524],[231.91,535],[233.73,535],[234.02,523],[234.45,524],[235.39,530],[235.89,645],[236.67,854]]);
   if(t>=231.12&&t<=231.38){
    const imp=s(t,231.12,231.22)-s(t,231.22,231.38);
    squish=1-.24*imp;
    x=620-61*squish-29*s(t,231.23,231.48);
   }
  }
  const fade=write?s(t,229.37,229.77)*(1-s(t,236.67,236.95)):1-s(t,228.34,228.61);
  alpha(c,fade,()=>{c.save();c.beginPath();c.rect(-1000,0,1891,720);c.clip();actionHead(c,x,398,write?'改':'读',1,squish,x>712);c.restore();});
  // Soft echo of the successful route: evidence for the following failed trial, not another moving object.
  if(t>=229.38&&t<235.08){
    alpha(c,.58*s(t,229.38,229.79)*(1-s(t,234.5,235.08)),()=>{
     strokeRoute(c,[[670,389],[697,389],[720,377],[835,377],[857,389],[888,389]],1,'#7AA398',2,20);oval(c,888,389,3.2,3.2,aqua);
    });
  }
  if(t>=228.34&&t<230.57){
    const u=s(t,228.34,229.26),opacity=1-s(t,229.74,230.57);
    alpha(c,opacity,()=>local(c,mix(976,278,u),mix(336,321,u)-87*Math.sin(Math.PI*u),1,()=>{
     rr(c,-54,-20,108,40,13,milk,aqua,2.1);label(c,'15,000',0,1,20,aqua,{font:mono,align:'center'});
    }));
  }
  if(blocked){
   alpha(c,s(t,231.12,231.37)*(1-s(t,234.09,234.53)),()=>{
    strokeRoute(c,[[567,352],[582,365],[610,378]],s(t,231.12,231.47),coral,2.1);label(c,'写入被拒',554,335,23,coral,{align:'center'});
   });
  }
  if(t>=233.53){alpha(c,s(t,233.53,234.04),()=>{
   const focus=1-s(t,235.25,235.77);
   alpha(c,focus,()=>label(c,'假设开放写权限',444,148,20,coral,{align:'center'}));
  });}
  if(t>=234.83&&t<236.39){const pulse=s(t,234.83,235.35),leave=1-s(t,235.35,236.39);
   alpha(c,leave,()=>{const tip=strokeRoute(c,[[482,252.5],[482,278],[558,278],[558,230],[593,230]],pulse,'#BD795E',2.8,24);oval(c,...tip,4,4,milk,coral,1.6);});}
  if(t>=236.67){
   const u=s(t,236.67,237.70);
   alpha(c,1-u,()=>rr(c,890+12*1.08-u*7,217+92*1.08-u*7,198*1.08+u*14,77*1.08+u*14,19+u*4,null,coral,3-u));
  }
  alpha(c,s(t,242.15,243.02),()=>bridge.place(c,'web',325,529,.42,0,(g,xx,yy,k)=>webMark(g,xx,yy,k,{month:2})));
  // Keep the key behind its glass after the experiment.
  if(t>=239.09){
    const a=s(t,239.09,240.00),b=s(t,240.48,241.35);
    alpha(c,a,()=>{arc(c,443,210,83,Math.PI*.97,Math.PI*(.97+.99*a),aqua,2.7);});
    alpha(c,b,()=>{arc(c,823,141,67,Math.PI*.97,Math.PI*(.97+.99*b),brass,2.7);});
  }
 });
}
function looseLayer(c,x,y,k,material){
 const [surface,edge,,icon]=material;
 local(c,x,y,k,()=>{
  path(c,g=>{g.moveTo(-108,0);g.lineTo(-89,-14);g.lineTo(124,-14);g.quadraticCurveTo(129,-14,128,-11);g.lineTo(111,2);g.closePath();},surface,'#697D71',1.35);
  path(c,g=>{g.moveTo(-109,0);g.lineTo(111,0);g.lineTo(111,11);g.lineTo(-105,11);g.quadraticCurveTo(-109,11,-109,7);g.closePath();},edge,'#687E71',1.3);
  path(c,g=>{g.moveTo(111,0);g.lineTo(128,-12);g.lineTo(128,-2);g.lineTo(111,11);g.closePath();},edge,'#697D71',1.1);
  const mark='rgba(250,252,238,.88)';
  if(icon===1){rr(c,-91,2,19,6,2,null,mark,1.1);line(c,-88,4,-75,4,mark,1.1);}
  else if(icon===2){for(let q=0;q<3;q++)rr(c,-92+q*7,2.5,4.5,4.5,1.2,mark);}
  else {for(let q=0;q<4;q++)line(c,-94+q*6,3,-91+q*6,7,mark,1.3);}
  for(let j=0;j<3;j++)line(c,72+j*7,4,76+j*7,4,'#596E64',1.2);
 });
}
function boxCore(c,x,y,k,opts={}){
 const spin=opts.spin||0,sleep=opts.sleep||0,empty=opts.empty||0,active=opts.active||0;
 local(c,x,y,k,()=>{
  foot(c,0,79,137);rr(c,-132,39,263,36,14,'#D2DBD0','#8BA297',1.6);rr(c,-119,46,237,17,8,'#A8B9AC');
  if(empty>=1)return;
  alpha(c,1-empty,()=>bridge.place(c,opts.shared===false?'secondary':'instance',0,-58*empty,1,0,(g,xx,yy,z)=>instanceMark(g,xx,yy,z,{phase:spin,on:sleep<.88,selected:active>.1,serial:opts.serial||'VM / 01'})));
 });
}
function imageStack(c,t){
 ground(c);
 const left=s(t,248.94,249.82),follow=s(t,249.08,250.10);
 camera(c,1+.26*follow,640-18*follow,350+18*follow,()=>{
   // At the cut the same March web page sits under the pointer.
   const sw=mix(1.31,.65,left);
   alpha(c,1-s(t,249.35,250.02),()=>{screen(c,mix(394,104,left),mix(150,214,left),sw,t,true);});
   const [refreshX,refreshY]=webPoint(mix(394,104,left)+180*sw,mix(150,214,left)+148*sw,sw,'refresh');
   const xp=mix(772,refreshX,s(t,245.25,245.98)),yp=mix(422,refreshY,s(t,245.25,245.98));
   alpha(c,1-s(t,248.57,249.18),()=>{cursor(c,xp,yp,1.06);});
   if(t>=245.98&&t<246.78){const u=s(t,245.98,246.78);alpha(c,1-u,()=>arc(c,refreshX,refreshY,6+u*32,0,Math.PI*2,aqua,3));}
   alpha(c,s(t,246.00,246.40)*(1-s(t,248.60,249.18)),()=>{rr(c,493,562,167,41,20,'#D5E7D9',aqua,1.5);label(c,'网页已就绪',575,583,19,aqua,{align:'center'});});
   alpha(c,s(t,248.76,249.35),()=>{
    const layers=[[fog,'#74988D','系统',0],[sun,'#B28543','浏览器',1],[coral,'#AE5948','依赖 · 程序要用的软件',2]];
    const times=[250.31,251.22,252.15];
    const pack=s(t,252.48,253.59);
    const bx=mix(611,560,pack),by=444,stackScale=1.21;
    boxCore(c,bx,by+22,stackScale,{spin:t*.80});
    // Each layer has its own fall and delay. All three seats share the same hard contact edge.
    for(let i=0;i<3;i++){
      const contact=times[i],drop=s(t,contact-.67,contact);
      const seated=by+22-(41+11*(i+1))*stackScale;
      const y=seated-(1-drop)*(38+i*40)-3.8*swing(t,contact,.58);
      looseLayer(c,bx,y,stackScale,layers[i]);
      const reveal=s(t,249.20+i*.20,249.58+i*.2);
      alpha(c,reveal*(1-s(t,contact+.11,contact+.66)),()=>{
       const yy=y-7*stackScale;strokeRoute(c,[[bx+127*stackScale,yy],[bx+168,yy],[bx+186,yy-8],[bx+203,yy-8]],1,'#91A29A',1.6,9);label(c,layers[i][2],bx+211,yy-8,18,ink);
      });
    }
    alpha(c,pack,()=>{label(c,'镜像',bx+202,by-48,27,ink);label(c,'预先装好的环境模板',bx+202,by-18,17,aqua);strokeRoute(c,[[bx+156,by-44],[bx+170,by-44],[bx+186,by-48]],1,aqua,1.8,9);});
   });
 });
}
function dial(c,x,y,k,value){
 local(c,x,y,k,()=>{
   rr(c,-102,-60,204,117,17,'#B9B5A1',ink,2.2);rr(c,-107,-65,204,117,17,'#D5CFB5',ink,2.2);
   rr(c,-90,-52,170,74,10,cream,ink,1.8);
   for(let i=0;i<15;i++){const a=Math.PI+(.18+(.65*i/14))*Math.PI;line(c,-6+Math.cos(a)*59,26+Math.sin(a)*64,-6+Math.cos(a)*59*.90,26+Math.sin(a)*64*.90,i>10?coral:slate,i%2===0?2.5:1.3);}
   const angle=Math.PI*(1.17+.65*value);
   line(c,-6,11,-6+Math.cos(angle)*57,11+Math.sin(angle)*44,coral,3.7);oval(c,-6,11,5,5,slate);
   label(c,'运行成本',-5,37,16,slate,{align:'center'});bolt(c,-94,39,3);bolt(c,85,39,3);
 });
}
function readyPool(c,t){
 ground(c);
 const frames=[{x:365,y:369},{x:650,y:414},{x:947,y:365}];
 const dock=s(t,253.62,254.53),claim=s(t,255.70,256.24),wake=s(t,259.56,260.08),sleep=s(t,266.92,267.86),recycle=s(t,269.68,270.31);
 const pre=s(t,262.00,262.9),showCost=s(t,265.65,266.63);
 const look=s(t,257.83,259.35),back=s(t,261.48,262.75);
 const camX=640+28*claim+183*look-194*back-100*showCost;
 const zoom=1.04+.17*claim+.21*look-.37*back+.14*showCost;
 camera(c,zoom,camX,357-13*back-15*showCost,()=>{
  if(t<266.2){
    const receipt=s(t,254.97,256.24),rrX=mix(650,650,receipt),rrY=mix(151,362,receipt);
    alpha(c,dock*(1-s(t,256.25,256.70)),()=>{local(c,rrX,rrY,1,()=>{
      ticketMark(c,0,0,.83,-.04);
    });});
  }
  frames.forEach(({x,y},i)=>{
    const spread=dock;
    x=mix(553,x,spread);y=mix(455,y,spread);
    const env=i===2?1-wake:i===0?sleep:0, active=i===1?claim:i===2?wake:0;
    const spin=i===0?(Math.min(t,266.9)*5.5+5.5*Math.min(Math.max(0,t-266.9),.96)*(1-.5*s(t,266.9,267.86))):i===2?Math.max(0,t-259.6)*5.2:wake+t*5.4;
    alpha(c,i===0?1:s(t,253.70+i*.08,254.35+i*.10),()=>{
      const k=i===1?1.02:.82;boxCore(c,x,y,k,{sleep:env,empty:i===0?recycle:0,active,spin,shared:i===0,serial:['VM / 01','VM / 02','VM / 03'][i]});
      if(i===1)alpha(c,s(t,256.24,257.04),()=>markedFile(c,'html',681,341,.49,-.05));
      const show=s(t,254.35,254.88);
      const name=i===0?(recycle>.66?'已回收':sleep>.78?'休眠':'空闲'):i===1?(active>.75?'已分配':'空闲'):(active>.8?'已恢复':'休眠');
      alpha(c,show,()=>{label(c,name,x,y+111*k,20,i===1&&claim>.7?coral:ink,{align:'center'});});
      if(i===2&&env>.1){alpha(c,env,()=>{for(let j=0;j<2;j++){const q=(t*.38+j*.56)%1;alpha(c,Math.sin(Math.PI*q)*.75,()=>label(c,'z',x+48+q*11,y-57-22*q,16+3*q,slate,{font:mono}));}});}
    });
  });
  if(t>=260.05&&t<261.24){
   const u=s(t,260.05,261.24);alpha(c,.65*(1-u),()=>arc(c,960,397,7+u*22,-2.25,1.1,aqua,2));
  }
  alpha(c,pre*(1-showCost),()=>{
   // A physical time mark shows the instance ready ahead of the user's click.
   strokeRoute(c,[[534,186],[571,186],[753,186],[808,186]],s(t,262,262.9),'#96AA9C',2.3);
   const x=534+274*s(t,262.87,264.02);
   oval(c,534,186,5,5,aqua);label(c,'实例就绪',534,149,19,aqua,{align:'center'});
   oval(c,x,186,6,6,coral);
   alpha(c,s(t,263.48,264.13),()=>{cursor(c,808,182,.70);label(c,'小帅点开',808,149,19,ink,{align:'center'});});
  });
  alpha(c,showCost,()=>dial(c,602,179,.80,.84-.29*sleep-.22*recycle));
 });
}
const scenes=[
 {from:197.94,draw:sourceShot},{from:206.12,draw:passShot,join:{key:'csv',duration:1.08,focus:.83}},
 {from:211.65,draw:setupShot,join:{key:'csv',duration:1.12,focus:.88}},
 {from:223.64,draw:experiment,join:{key:'store',duration:1.22}},
 {from:243.945,draw:imageStack,join:{key:'web',duration:1.26}},
 {from:253.62,draw:readyPool,join:{key:'instance',duration:1.06}}
];
export function transitionPose(t){
 if(t<230){
  const u=s(t,200.2,203.35),z=mix(1.44,1,u);
  return {x:640+z*(187-mix(391,640,u)),y:350+z*(454-mix(343,350,u)),s:.42*z,angle:-.045};
 }
 const claim=s(t,255.70,256.24),look=s(t,257.83,259.35),back=s(t,261.48,262.75),cost=s(t,265.65,266.63);
 const cx=640+28*claim+183*look-194*back-100*cost,cy=357-13*back-15*cost,z=1.04+.17*claim+.21*look-.37*back+.14*cost;
 return {x:640+z*(681-cx),y:350+z*(341-cy),s:.49*z,angle:-.05};
}
export function access(c,t,opts={}){
 c.save();c.lineJoin='round';c.lineCap='round';c.fillStyle=groundColor;c.fillRect(0,0,1280,720);
 bridge.render(c,t,scenes,(g,key,x,y,k,a,ts)=>{
  if(key==='web')webMark(g,x,y,k,{month:2});
  else if(key==='store')rawFilingSystem(g,x,y,k);
  else if(key==='instance')instanceMark(g,x,y,k,{phase:ts*.80,serial:'VM / 01'});
  else fileMark(g,x,y,k,key,a);
 },opts.skipAnchor?'html':null);c.restore();
}
function bolt(c,x,y,r=5,metal=steel,angle=-.67){oval(c,x,y,r,r,metal,ink,1.3);line(c,x-Math.cos(angle)*r*.63,y-Math.sin(angle)*r*.63,x+Math.cos(angle)*r*.63,y+Math.sin(angle)*r*.63,ink,1.1);}
function foot(c,x,y,w){oval(c,x,y,w,9,'rgba(32,40,49,.10)');oval(c,x,y-2,w*.77,6,'rgba(32,40,49,.08)');}
function cursor(c,x,y,k=1){
 local(c,x,y,k,()=>{shape(c,[[2,4],[5,34],[13,26],[22,40],[28,36],[20,23],[32,21]],'rgba(36,41,59,.20)');shape(c,[[0,0],[3,30],[11,22],[20,36],[26,32],[18,19],[30,17]],cream,ink,2.4);});
}
function chartIcon(c,x,y,side=40,col=coral){
 const u=side/40;
 local(c,x,y,u,()=>{rr(c,0,12,8,17,1,col);rr(c,11,2,8,27,1,col);rr(c,22,8,8,21,1,col);line(c,-1,31,33,31,col,1.7);});
}
function refresh(c,x,y,r,t,col){local(c,x,y,1,()=>{c.rotate(t);arc(c,0,0,r,-2.9,1.7,col,3);shape(c,[[r*Math.cos(1.7)-5,r*Math.sin(1.7)-4],[r*Math.cos(1.7)+4,r*Math.sin(1.7)-6],[r*Math.cos(1.7)-2,r*Math.sin(1.7)+3]],col);});}
function screen(c,x,y,scale,t,done=false){
 const clicked=done?245.98:199.39;
 bridge.place(c,'web',x+180*scale,y+148*scale,scale,0,(g,xx,yy,k)=>webMark(g,xx,yy,k,{month:2,refresh:s(t,clicked,clicked+.87)}));
}
function filingSystem(c,x,y,k,val='15,000',highlight=0){
 bridge.place(c,'store',x,y,k,0,(g,xx,yy,z)=>rawFilingSystem(g,xx,yy,z,val,highlight));
}
function rawFilingSystem(c,x,y,k,val='15,000',highlight=0){
 local(c,x,y,k,()=>{
  foot(c,118,204,122);
  shape(c,[[0,24],[27,5],[248,5],[222,24]],'#B3CABE',ink,2.4);
  shape(c,[[222,24],[248,5],[248,173],[222,201]],aqua,ink,2.4);
  rr(c,0,24,222,176,7,'#C7D8C8',ink,2.5);
  rr(c,12,38,198,44,14,'#B0C9B9','#85A89F',1.4);markedFile(c,'csv',36,60,.27,-.04);label(c,'销售系统',122,61,21,ink,{align:'center'});
  rr(c,12,92,198,77,19,cream,'#96ABA1',1.4);
  label(c,'三月',28,108,14,aqua);line(c,26,122,196,122,'#DBDFD1',1);
  label(c,val,191,147,32,highlight?coral:ink,{align:'right',font:mono});
  rr(c,70,180,82,6,3,steel);[15,201].forEach(a=>bolt(c,a,185,3.5));
 });
}
// First locate the number on Xiao Shuai's screen, then find its upstream owner.
function sourceShot(c,t){
 ground(c);
 const back=s(t,200.2,203.35),quest=s(t,203.40,204.35);
 camera(c,mix(1.44,1,back),mix(391,640,back),mix(343,350,back),()=>{
  const y=176;
  const route=[[547,338.8],[584,338.8],[622,436],[652,452],[696,452],[731,428],[775,345],[812,345]];
  strokeRoute(c,route,1,'#D6D3C1',8,31);strokeRoute(c,route,1,'#A9B8A9',2,31);
  const finding=s(t,199.48,203.31);
  const lead=strokeRoute(c,route,finding,'#527F76',3.1,31);
  if(finding>0&&finding<1)oval(c,...lead,5.2,5.2,led,aqua,1.3);
  foot(c,367,469,199);screen(c,151,y,1.10,t);
  markedFile(c,'html',187,454,.42,-.045);
  filingSystem(c,812,233,1.08);
  const click=s(t,198.82,199.39);
  const [refreshX,refreshY]=webPoint(151+180*1.10,y+148*1.10,1.10,'refresh');
  cursor(c,mix(475,refreshX,click),mix(305,refreshY,click),.9);
  if(t>=199.39&&t<200.30){const p=s(t,199.39,200.30);alpha(c,1-p,()=>arc(c,refreshX,refreshY,9+28*p,0,Math.PI*2,coral,3));}
  alpha(c,quest,()=>{local(c,672,452,1,()=>{
   rr(c,-23,-21,47,42,6,ink);arc(c,0,-21,13,-Math.PI,0,ink,6);
   oval(c,0,-2,4,4,sun);line(c,0,-1,0,7,sun,2.6);
  });});
 });
}
function key(c,x,y,k,angle=0,metal=sun){
 local(c,x,y,k,()=>{
  path(c,p=>{p.moveTo(-2,-8);p.lineTo(63,-8);p.lineTo(68,-3);p.lineTo(63,1);p.lineTo(54,1);p.lineTo(54,10);p.lineTo(45,10);p.lineTo(45,4);p.lineTo(37,4);p.lineTo(37,11);p.lineTo(30,11);p.lineTo(30,4);p.lineTo(-2,4);p.closePath();},metal,ink,2.8);
  oval(c,-13,-2,20,20,metal,ink,2.8);oval(c,-15,-2,8,8,cream,ink,2);
  line(c,3,-4,51,-4,brass,1.4);
 },angle);
}
function clockFace(c,x,y,r,phase){
 oval(c,x+1,y+4,r,r,'#A69F87');oval(c,x,y,r,r,cream,ink,3);
 for(let i=0;i<12;i++){const a=Math.PI*2*i/12;line(c,x+Math.sin(a)*r*.78,y-Math.cos(a)*r*.78,x+Math.sin(a)*r*.89,y-Math.cos(a)*r*.89,ink,i%3===0?2.5:1);}
 const a=(-.5+phase*1.28)*Math.PI;
 line(c,x,y,x+Math.cos(a)*r*.62,y+Math.sin(a)*r*.62,coral,3);oval(c,x,y,3.5,3.5,ink);
}
function passShot(c,t){
 ground(c);const p=s(t,206.12,207.15), press=s(t,207.55,207.83)-s(t,208.05,208.42);
 const zoom=s(t,209.1,210.55);
 camera(c,1+.15*zoom,640-46*zoom,352+4*zoom,()=>{
  local(c,637,353+86*(1-p),p*.12+.88,()=>{
   c.rotate(-.05+press*.009);
   foot(c,4,163,292);
   rr(c,-296,-144,589,291,40,'rgba(52,62,53,.12)');
   rr(c,-300,-154,589,291,40,milk,'#58636B',2.4);
   c.save();continuousRect(c,-299,-153,587,289,39);c.clip();
   c.fillStyle='#D5E0D2';c.fillRect(122,-155,170,291);
   for(let j=-9;j<13;j++)line(c,113+j*21,-155,205+j*21,139,'rgba(36,90,84,.15)',1.5);
   c.restore();
   dash(c,122,-142,122,126,aqua,2.4);
   [122].forEach(xx=>{oval(c,xx,-154,11,10,cream,ink,2);oval(c,xx,137,11,10,cream,ink,2);});
   markedFile(c,'csv',-245,-105,.32,-.015);label(c,'三月销售表',-213,-105,24);
   label(c,'临时凭证',-264,-21,48);label(c,'持有人　小帅的任务',-261,46,18,slate);
   for(let i=0,x=-259;i<31;i++){const w=[2,4,1.4,2,3][i%5];c.fillStyle=ink;c.fillRect(x,77,w,i%7===0?23:18);x+=w+3;}
   label(c,'限时',202,-111,17,aqua,{align:'center'});clockFace(c,202,-37,42,s(t,206.8,211.3));
   alpha(c,s(t,207.74,207.89),()=>{
    local(c,194,70,1+.18*Math.exp(-8*Math.max(0,t-207.78)),()=>{
     c.rotate(-.09);rr(c,-55,-23,109,46,4,null,aqua,3);
     rr(c,-51,-19,101,38,2,null,aqua,1);
     label(c,'只读',0,1,28,aqua,{align:'center'});
    });
   });
   // A real ink stamp touches its printing position and rebounds.
   const stamp=1-s(t,208.08,208.79);
   alpha(c,stamp,()=>local(c,194,-137+191*press-123*(1-s(t,206.88,207.47)),1,()=>{
    rr(c,-36,-34,72,53,18,coral,ink,2.5);rr(c,-56,11,112,21,4,slate,ink,2.5);rr(c,-53,29,106,8,2,ink);
   }));
  });
 });
}
const GATE=648, laneY=398;
function gate(c,lift,lightColor,shock=0){
  // Sides of arch, track, moving blade, and padded nose are independent.
  foot(c,GATE+13,480,99);
  rr(c,GATE+29,203,49,269,5,'#B9C5B8',ink,2);
  for(let y=224;y<466;y+=11)line(c,GATE+36,y,GATE+53,y,'#839693',1.3);
  rr(c,GATE-55,182,148,83,9,slate,ink,3);
  rr(c,GATE-55,185,142,66,9,'#F2C369',ink,2.5);
  for(const x of [GATE-43,GATE+72])for(const y of [198,236])bolt(c,x,y,4.1);
  rr(c,GATE-28,203,72,28,6,ink);oval(c,GATE+32,217,4,4,lightColor);
  label(c,'网关',GATE-17,218,15,cream);
  c.save();c.beginPath();c.rect(GATE-37,261,65,193);c.clip();
  const y=267-151*lift;
  rr(c,GATE-26+shock,y,44,148,5,milk,ink,2.4);
  c.save();c.beginPath();c.rect(GATE-24+shock,y+3,40,128);c.clip();
  for(let z=-1;z<6;z++)shape(c,[[GATE-29+shock,y+z*35+3],[GATE+22+shock,y+z*35-13],[GATE+22+shock,y+z*35],[GATE-29+shock,y+z*35+16]],coral);
  c.restore();
  rr(c,GATE-28+shock,y+132,48,17,2,ink);
  c.restore();
  rr(c,GATE-35,449,68,25,3,slate,ink,2.2);line(c,GATE-26,455,GATE+19,455,steel,2);
}
function receiverPort(c,x,y,k,pulse=0){
 local(c,x,y,k,()=>{rr(c,-10,-20,18,40,6,'#90AB9B','#667C73',1.5);rr(c,-6,-15,8,30,3,'#314A45');oval(c,8,-22,3.3,3.3,pulse>.2?sun:'#ABC6B4','#758C7E',.8);});
}
function actionHead(c,x,y,mode,k=1,squeeze=1,seal=false){
 local(c,x,y,k,()=>{
   c.scale(squeeze,1+(1-squeeze)*.38);
   const col=mode==='读'?aqua:coral;
   const rollY=(431-y)/k-4.2;
   if(rollY<44){rr(c,-45,18,76,Math.max(4,rollY-16),4,'#779488');[-34,19].forEach(dx=>{oval(c,dx,rollY,4.2,4.2,'#52665E');oval(c,dx,rollY,1.6,1.6,'#AEBEAF');});}
   shape(c,[[-62,-23],[36,-23],[62,0],[36,23],[-62,23],[-67,17],[-67,-17]],'#C4C4B8',ink,1.6);
   shape(c,[[-62,-26],[34,-26],[61,-2],[34,20],[-62,20],[-67,14],[-67,-20]],col,ink,2.3);
   line(c,-54,-17,23,-17,mode==='读'?'#78B8AC':'#FFB49A',1.5);
   label(c,mode,-18,-2,23,milk,{align:'center'});
   if(seal){oval(c,24,-2,9,9,sun,ink,1.3);shape(c,[[19,-2],[23,2],[28,-5]],null,ink,1.8);}
   oval(c,-53,-3,3,3,cream);
 });
}
function selector(c,x,y,k,permit,t,showBoth){
 local(c,x,y,k,()=>{
  rr(c,0,0,184,76,19,'#CCD8C7','#5D726F',1.8);rr(c,4,4,176,67,16,'#E8ECDF',null);
  [11,173].forEach(i=>bolt(c,i,10,2.8));
  label(c,'权限',15,24,14,aqua);
  if(!showBoth){label(c,'只读',94,43,27,ink,{align:'center'});return;}
  const a=mix(-.54,.55,permit),xx=100+Math.sin(a)*32,yy=39-Math.cos(a)*24;
  label(c,'只读',54,53,17,permit>.6?steel:ink,{align:'center'});label(c,'可写',146,53,17,permit>.6?ink:steel,{align:'center'});
  arc(c,100,42,21,Math.PI*1.15,Math.PI*1.85,steel,2);line(c,100,45,xx,yy,ink,6);oval(c,100,45,7,7,slate,ink,2);oval(c,xx,yy,6,6,permit>.6?coral:sun,ink,1.5);
 });
}
function safe(c,x,y,k,locked=true){
 local(c,x,y,k,()=>{
  foot(c,78,113,85);rr(c,8,-3,154,113,9,slate,ink,2);rr(c,0,0,150,110,8,'#647E80',ink,2.5);
  rr(c,12,11,124,85,5,'#A5B9AB',ink,2);[22,123].forEach(a=>[20,87].forEach(b=>bolt(c,a,b,3.2)));
  // Inset cutout lets the key remain visible while its location stays fixed.
  rr(c,28,35,92,39,8,coal,ink,1.5);key(c,61,55,.66,-.05);
  rr(c,-3,24,12,18,2,slate,ink,1);rr(c,-3,66,12,18,2,slate,ink,1);
  label(c,'外部密钥库',75,129,18,ink,{align:'center'});
 });
}
function rail(c){
  rr(c,100,431,1050,16,4,'#C8CABF',ink,1.4);line(c,109,434,1140,434,milk,3);
  for(let x=144;x<1110;x+=71){oval(c,x,446,7,5,steel,ink,1);oval(c,x,446,2,2,ink);}
}
// Gate setup. The lens lands on the credentials, then pulls back enough to
// see exactly when the request receives its signature.
function setupShot(c,t){
 ground(c);
 const z=s(t,213.75,216.55), turn=s(t,211.65,213.0);
 camera(c,mix(2.36,1,z),mix(838,640,z),mix(217,336,z),()=>{
   rail(c);filingSystem(c,932,242,.85);receiverPort(c,932,laneY,.85,s(t,222.66,222.87));gate(c,s(t,219.93,220.27),'#9BDFC4');
   const checks=[215.55,216.94,218.50], seat=[152,307,462];
   for(let i=0;i<3;i++){const on=s(t,checks[i],checks[i]+.28),x=seat[i];
     rr(c,x-27,293,119,11,5,shadow);rr(c,x-28,289,119,11,5,on>.5?aqua:steel,ink,1);
     oval(c,x-13,294,3.3,3.3,on>.5?led:cream);
     label(c,['小帅','销售系统','读'][i],x+31,267,22,on>.5?ink:steel,{align:'center'});}
   const keyX=854, keyY=218;
   workspaceMark(c,632,155,289,78,{title:'沙箱'});safe(c,keyX-59,keyY-69,.91); 
   const signRoute=[[942,199],[965,199],[965,277],[891,293],[800,293],[758,330],[758,396]];
   strokeRoute(c,signRoute,1,'#9AAEA1',2.7,30);
   let x=102+55*s(t,214.83,215.45)+155*s(t,216.27,216.94)+155*s(t,217.85,218.5)+88*s(t,219.05,219.76)+182*s(t,220.33,221.10)+163*s(t,221.83,222.86);
   alpha(c,s(t,214.39,214.89),()=>{c.save();c.beginPath();c.rect(-1000,0,1933,720);c.clip();actionHead(c,x,laneY,'读',.86,1,t>=221.32);c.restore();});
   // Gold seal drops after the gate has physically cleared the reader.
   if(t>=220.65&&t<221.56){const p=s(t,220.65,221.32);alpha(c,1-s(t,221.32,221.56),()=>{const pt=strokeRoute(c,signRoute,p,'#B38D52',2.8,30);oval(c,...pt,8.5,8.5,sun,ink,1.5);});}
   alpha(c,(1-z)*Math.sin(Math.PI*turn),()=>arc(c,855,201,31+8*turn,Math.PI*1.02,Math.PI*1.90,brass,1.7));
 });
}
