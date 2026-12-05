// The story stays on one desk. The same printed sales sheet becomes the graph,
// slides into the prompt, and supplies the first real model/tool call.
import {nativeComputer} from './laptop.mjs';
import {webMark,modelMark,toolMark,serverMark,fileMark} from './props.mjs';
import {rr,txt,oval,line,lerp,cue,withView} from './ink.mjs';

const cx=713, cy=341, paper='#F7F4EB', ink='#293D40',teal='#377F70',gold='#E9BA54';
const prog=(t,a,b)=>cue(t,a,b);
const alpha=(c,a,fn)=>{if(a<=0)return;withView(c,()=>{c.globalAlpha*=Math.min(1,a);fn();});};
function words(c,text,x,y,size=18,color=ink,align='left'){txt(c,text,x,y,size,{align,fill:color});}
function point(curve,u){const v=1-u;return [0,1].map(i=>v*v*v*curve[0][i]+3*v*v*u*curve[1][i]+3*v*u*u*curve[2][i]+u*u*u*curve[3][i]);}
function cursor(c,x,y,p=0){
  withView(c,()=>{c.translate(x,y);c.rotate(-.09);c.scale(1-p*.09,1-p*.09);c.beginPath();c.moveTo(0,0);
  for(const [xx,yy] of [[1,30],[9,22],[15,33],[20,30],[14,20],[25,18]])c.lineTo(xx,yy);
  c.closePath();c.strokeStyle=paper;c.lineWidth=3.1;c.stroke();c.fillStyle='#29384B';c.fill();});
}
function orbit(c,x,y,t,a){const u=(t-a)/1.15;if(u>=0&&u<1)alpha(c,1-u,()=>oval(c,x,y,6+u*26,6+u*26,null,'#E7AB55',2));}
function label(c,t,x,y,size=14){words(c,t,x,y,size,'#57726B','center');}
function salesSheet(c,x,y,k){
  withView(c,()=>{c.translate(x,y);c.scale(k,k);rr(c,-91,-112,185,232,12,'#CDD7C6');rr(c,-95,-118,186,232,12,'#FFFDF3','#A7B8AD',1.6);
    words(c,'销售表.csv',-73,-80,21);line(c,-73,-65,68,-65,'#D5DFD2');
    const rows=[['一月','12,000'],['二月','18,000'],['三月','15,000']];
    rows.forEach(([m,val],i)=>{const yy=-40+i*42;rr(c,-77,yy,147,30,7,i===2?'#F5DBAE':'#EAF0E4');words(c,m,-66,yy+20,14);words(c,val,57,yy+20,18,ink,'right');});
  });
}
function report(c,t){
 const b=prog(t,-31,-28.3),slides=prog(t,-28.8,-27.3),browser=prog(t,-27.2,-25.1);
 withView(c,()=>{c.translate(0,8);rr(c,-190,-85,380,157,16,'#FAFBF3','#D5E1D4',1.4);
   words(c,'小帅的销售月报',-164,-52,20);line(c,-164,-41,155,-41,'#DCE4D7',1.2);
   alpha(c,1-b,()=>{for(let j=0;j<3;j++){words(c,['一月','二月','三月'][j],-154,-15+j*24,13,'#668176');rr(c,-104,-27+j*24,[99,141,120][j],16,5,j===2?'#EBC78D':'#D5E3D5');words(c,['12,000','18,000','15,000'][j],114,-14+j*24,15,ink,'right');}});
   alpha(c,b,()=>{const shift=22*browser;for(let j=0;j<3;j++){const h=[26,58,43][j]*b;rr(c,-120+j*67+shift,44-h,37,h,5,j===2?'#D68E66':'#8CB7A3');}
     alpha(c,slides*(1-browser),()=>{words(c,'PPT',153,54,18,teal,'right');});
     alpha(c,browser,()=>{['一月','二月','三月'].forEach((m,j)=>{words(c,m,-100+j*67+shift,61,11,'#6A776A','center');});});});
 });
}
function shelf(c,t){
 const active=prog(t,-41.5,-39);
 ['千问办公','WorkBuddy','Codex'].forEach((name,j)=>{const x=-208+j*137;rr(c,x,-109,126,27,12,j===1?'#D9E8D9':'#F0F2E9');words(c,name,x+63,-91,15,j===1?teal:'#76827D','center');});
 report(c,t);
 const steps=['拆步骤','调工具','查结果'];
 steps.forEach((w,j)=>{const a=prog(t,-23.7+j*1.8,-22.8+j*1.8);if(!a)return;
   alpha(c,a,()=>{const x=-133+j*129;oval(c,x,96,8,8,'#73A58D');line(c,x-3,96,x-1,99,'#FFFDF5',1.6);line(c,x-1,99,x+4,93,'#FFFDF5',1.6);words(c,w,x+13,102,15);});});
}
function deviceScreen(c,t){
 const submit=prog(t,1.0,5.0),demo=prog(t,8.1,10.25),model=prog(t,16,20.05);
 if(t<-5){shelf(c,t);return;}
 alpha(c,1-prog(t,-5,-3),()=>shelf(c,t));
 alpha(c,prog(t,-5,-3)*(1-demo),()=>{
   words(c,'WorkBuddy',-206,-84,23);line(c,-208,-67,206,-67,'#D6E2D3',1.3);
   rr(c,-210,-30,419,114,17,'#EEF3E8','#C8D6C9',1.4);
   alpha(c,submit,()=>{rr(c,-190,-16,145,29,10,'#DDEBDD');words(c,'销售表.csv',-176,5,15,teal);});
   const message='分析销售表，做一个可交互的网页';const typed=prog(t,1.3,7.0);words(c,message.slice(0,Math.ceil(typed*message.length)),-190,49,19);
   oval(c,179,49,12,12,teal);words(c,'↑',179,55,16,paper,'center');
 });
 alpha(c,demo*(1-model),()=>webMark(c,0,-4,1.04,{month:t>=11.4?2:0,progress:1}));
 alpha(c,model,()=>{
   modelMark(c,-83,-8,.66);toolMark(c,104,-8,.62);
   c.beginPath();c.moveTo(-48,-7);c.bezierCurveTo(-21,-42,47,-45,67,-14);c.strokeStyle='#7FA78F';c.lineWidth=2.6;c.stroke();
   words(c,'读表',16,44,18,ink,'center');
 });
}
function viewPose(t,match){
 const lead=prog(t,-42.2,-38.1),show=prog(t,-18.7,-14.4),back=prog(t,-5,-.6),near=prog(t,4,8.1),end=prog(t,16.9,20.78);
 const pos=[494+218*lead+95*show-22*back-70*near,333+15*lead-27*show+14*back,1.08+.35*lead-.41*show+.28*near];
 return pos.map((v,i)=>lerp(v,match[i],end));
}
export function opening(c,t,portrait,match){
 const cam=viewPose(t,match);
 withView(c,()=>{c.translate(640,350);c.scale(cam[2],cam[2]);c.translate(-cam[0],-cam[1]);
   const k=1-prog(t,-39.8,-35.5);alpha(c,k,()=>{const h=500,w=h*portrait.width/portrait.height;oval(c,300,576,53,5,'#DEDCCE');c.drawImage(portrait,300-w/2,576-h,w,h);});
   const hint=prog(t,-18.7,-14)*(1-prog(t,-5.3,-2.4));
   alpha(c,hint,()=>{const x=1071,y=255;
     c.beginPath();c.moveTo(927,294);c.bezierCurveTo(974,294,955,245,x-51,y);c.strokeStyle='#A9BBAB';c.lineWidth=2.6;c.setLineDash([5,7]);c.stroke();c.setLineDash([]);
     serverMark(c,x,y,.69,true,0);label(c,'云端',x,y+80,19);label(c,'小帅的电脑',cx,576,19);
     const u=prog(t,-16,-11);const loc=point([[927,294],[974,294],[955,245],[x-51,y]],u);
     oval(c,...loc,9,9,gold);alpha(c,prog(t,-10,-8),()=>{rr(c,973,148,188,203,25,null,'#82A891',2);label(c,'沙箱？',1067,171,17);});
   });
   nativeComputer(c,cx,cy,1,0,pen=>deviceScreen(pen,t));
   const showFile=prog(t,-5.0,-2.1)*(1-prog(t,2.8,4.2));
   const transfer=prog(t,.3,3.75);
   const sheet=point([[975,454],[960,413],[731,303],[594,339]],transfer);
   alpha(c,showFile,()=>salesSheet(c,...sheet,lerp(.75,.22,transfer)));
   if(t<-34.2){const u=prog(t,-43,-41.9),toScreen=prog(t,-40.7,-36.8);
     const pos=t<-40.7?point([[460,356],[451,278],[359,203],[320,210]],u):point([[320,210],[397,189],[562,212],[cx-79,cy-91]],toScreen);
     alpha(c,1-prog(t,-35.7,-34.2),()=>{cursor(c,...pos);orbit(c,320,210,t,-41.9);});}
   if(t>=-5.2&&t<15.5){
     const post=prog(t,3.8,7.3),select=prog(t,8.5,11.4);
     const pos=t<3.8?[sheet[0]+18,sheet[1]+23]:t<8.5?point([[612,362],[681,392],[826,416],[892,390]],post):point([[892,390],[861,346],[721,302],[cx-54,cy-14]],select);
     alpha(c,prog(t,-5.2,-3.1)*(1-prog(t,13.4,15.5)),()=>{cursor(c,...pos);orbit(c,cx-54,cy-14,t,11.4);});
   }
 });
}

