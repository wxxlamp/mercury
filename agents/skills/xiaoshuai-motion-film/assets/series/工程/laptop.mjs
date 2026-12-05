import {createCanvas} from '@napi-rs/canvas';

const degrees=Math.PI/180, openAngle=100*degrees;
const hingeY=127, focus=1850, clamp=n=>Math.max(0,Math.min(1,n));
const ease=n=>n*n*(3-2*n);
const bezel={x:-263,y:-153,w:526,h:280,r:28};
const active={x:-251,y:-140,w:502,h:263,r:22};
const corners=new Map();

// A rounded outline lives on its physical plane before it is projected.
function outline(x,y,w,h,r){
  const points=[];
  for(const [cx,cy,start] of [[x+w-r,y+r,-90],[x+w-r,y+h-r,0],[x+r,y+h-r,90],[x+r,y+r,180]]){
    for(let j=0;j<=6;j++){
      const a=(start+90*j/6)*degrees;
      points.push([cx+r*Math.cos(a),cy+r*Math.sin(a)]);
    }
  }
  return points;
}
function rounded(x,y,w,h,r){
  const key=[x,y,w,h,r].join('/');
  if(!corners.has(key))corners.set(key,outline(x,y,w,h,r));
  return corners.get(key);
}
function contour(g,points,project){
  g.beginPath();
  points.forEach((xy,i)=>{
    const p=project(xy[0],xy[1]);if(i===0)g.moveTo(...p);else g.lineTo(...p);
  });
  g.closePath();
}
function face(g,points,project,fill,stroke,width=1){
  contour(g,points,project);
  if(fill){g.fillStyle=fill;g.fill();}
  if(stroke){g.lineWidth=width;g.strokeStyle=stroke;g.stroke();}
}
function stroke(g,points,project,color,width){
  g.beginPath();points.forEach((xy,i)=>{const p=project(...xy);if(i===0)g.moveTo(...p);else g.lineTo(...p);});
  g.strokeStyle=color;g.lineWidth=width;g.stroke();
}
function gradient(g,p,q,a,b){
  const shade=g.createLinearGradient(...p,...q);shade.addColorStop(0,a);shade.addColorStop(1,b);return shade;
}
function optics(closed){
  const swing=ease(clamp(closed/.88));
  const yaw=-24*degrees*swing, pitch=(10+22*swing)*degrees;
  const sy=Math.sin(yaw),cy=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
  const angle=openAngle*(1-closed);
  const sa=Math.sin(angle),ca=Math.cos(angle);
  // As the viewing position orbits, track the center of the chassis in frame.
  // The hinge and the keyboard stay fixed relative to one another.
  const trackX=48*swing,trackY=112*swing+40*closed;
  function project(x,y,z){
    const depth=sy*cp*x+sp*y+cy*cp*z, magnification=focus/(focus-depth);
    return [(cy*x-sy*z)*magnification-trackX,hingeY+(-cp*y+sy*sp*x+cy*sp*z)*magnification-trackY];
  }
  function panel(x,v,n=0){
    const d=hingeY-v;
    return project(x,d*sa-n*ca,d*ca+n*sa);
  }
  // Positive while the illuminated side faces the observer, negative on the shell.
  const facing=cy*cp*sa-sp*ca;
  return {project,panel,facing,sa,ca};
}
const deck=rounded(-265,-3,530,284,15);
function base(g,optics){
  const {project}=optics;
  const lid=(x,z)=>project(x,-5,z),under=(x,z)=>project(x,-12,z);
  const shadow=project(0,-14,150);
  g.beginPath();g.ellipse(shadow[0],shadow[1]+4,268,Math.max(6,(under(0,283)[1]-under(0,0)[1])*.23),0,0,Math.PI*2);
  g.fillStyle='rgba(59,69,58,.10)';g.fill();
  face(g,deck,under,'#81968C','#596F68',1.7);
  face(g,deck,lid,gradient(g,lid(-200,0),lid(190,278),'#D7DED5','#BAC9BF'),'#667B70',1.55);
  face(g,rounded(-231,22,462,141,10),lid,'#AEBCB0','#91A396',.7);
  for(let row=0;row<5;row++){
    for(let col=0;col<15;col++){
      const x=-224+col*30;
      face(g,rounded(x,27+row*26,26,19,3.3),lid,'#D3DBCF','#889A8E',.6);
    }
  }
  face(g,rounded(-69,177,138,82,8),lid,'#C5D1C6','#97A99C',1);
  // Rubber change in material identifies the rear seam and the two hinge barrels.
  for(const x of [-192,152])face(g,rounded(x,-3,42,12,4),lid,'#516660');
  stroke(g,[[-32,278],[32,278]],lid,'#96A99A',1.5);
}
function panelShadow(g,view,closed){
  if(closed<.12)return;
  const floor=(x,z)=>view.project(x,-5,z);
  const cast=(x,v)=>{
    const length=hingeY-v,height=length*view.sa;
    return floor(x+height*.11,length*view.ca+height*.15);
  };
  const strength=ease(clamp((closed-.12)/.58));
  g.save();contour(g,deck,floor);g.clip();
  const tint=gradient(g,cast(0,125),cast(0,-140),'rgba(43,66,57,'+(.22*strength)+')','rgba(65,85,72,'+(.11*strength)+')');
  face(g,outer,cast,tint);g.restore();
}
const textureScale=2,texture=createCanvas(active.w*textureScale,active.h*textureScale);
const surface=texture.getContext('2d');
function refreshScreen(draw){
  surface.save();surface.setTransform(textureScale,0,0,textureScale,-active.x*textureScale,-active.y*textureScale);
  surface.fillStyle='#FAFAF1';surface.fillRect(active.x,active.y,active.w,active.h);
  surface.lineCap='round';surface.lineJoin='round';draw(surface);surface.restore();
}
function triangle(g,a,b,c,box){
  const [ax,ay,au,av]=a,[bx,by,bu,bv]=b,[cx,cy,cu,cv]=c;
  const du=bu-au,dv=bv-av,eu=cu-au,ev=cv-av,det=du*ev-dv*eu;
  const m00=((bx-ax)*ev-(cx-ax)*dv)/det,m01=(du*(cx-ax)-eu*(bx-ax))/det;
  const m10=((by-ay)*ev-(cy-ay)*dv)/det,m11=(du*(cy-ay)-eu*(by-ay))/det;
  // Adjacent opaque patches overlap by half a pixel to avoid antialiasing seams.
  const center=[(ax+bx+cx)/3,(ay+by+cy)/3];
  g.save();g.beginPath();[a,b,c].forEach((point,i)=>{
    const dx=point[0]-center[0],dy=point[1]-center[1],norm=Math.max(1,Math.hypot(dx,dy)),edge=.65;
    const x=point[0]+edge*dx/norm,y=point[1]+edge*dy/norm;
    if(i===0)g.moveTo(x,y);else g.lineTo(x,y);
  });g.closePath();g.clip();
  g.transform(m00,m10,m01,m11,ax-m00*au-m01*av,ay-m10*au-m11*av);
  const [sx,sy,sw,sh]=box;g.drawImage(texture,sx,sy,sw,sh,sx,sy,sw,sh);g.restore();
}
function projectedTexture(g,panel){
  const rows=3,cols=5,width=texture.width,height=texture.height;
  const points=[];
  for(let j=0;j<=rows;j++)for(let i=0;i<=cols;i++){
    const u=i*width/cols,v=j*height/rows;
    points.push([...panel(active.x+u/textureScale,active.y+v/textureScale,1.5),u,v]);
  }
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
    const a=j*(cols+1)+i,b=a+1,c=a+cols+1,d=c+1;
    const x=Math.max(0,Math.floor(i*width/cols)-1),y=Math.max(0,Math.floor(j*height/rows)-1);
    const xr=Math.min(width,Math.ceil((i+1)*width/cols)+1),yb=Math.min(height,Math.ceil((j+1)*height/rows)+1);
    const box=[x,y,xr-x,yb-y];triangle(g,points[a],points[b],points[d],box);triangle(g,points[a],points[d],points[c],box);
  }
}
const outer=rounded(bezel.x,bezel.y,bezel.w,bezel.h,bezel.r),glass=rounded(active.x,active.y,active.w,active.h,active.r);
function top(g,optics,closed,screen){
  const {panel,facing}=optics,front=(x,v)=>panel(x,v,1.5),back=(x,v)=>panel(x,v,-4);
  const near=facing>=0?front:back,far=facing>=0?back:front;
  const p=outer.map(xy=>far(...xy)),q=outer.map(xy=>near(...xy));
  face(g,outer,far,'#899D93','#5E766C',1.2);
  g.beginPath();
  for(let i=0;i<p.length;i++){const j=(i+1)%p.length;g.moveTo(...p[i]);g.lineTo(...p[j]);g.lineTo(...q[j]);g.lineTo(...q[i]);g.closePath();}
  g.fillStyle='#6B8176';g.fill();
  if(facing<=0){
    face(g,outer,back,gradient(g,back(-205,-137),back(145,110),'#E0E6DD','#ADC2B6'),'#61796D',1.7);
    face(g,rounded(-258,-149,516,274,25),back,null,'#EBEEE5',1.5);
    // A subtle inlay rotates with the outer shell, making its material and position readable.
    const emblem=[[-14,2],[-5,-5],[3,0],[12,-7]];
    stroke(g,emblem,back,'#839A8C',2.8);stroke(g,[[-12,7],[-5,2],[3,7],[11,1]],back,'#9AAD9D',2.1);
    return;
  }
  face(g,outer,front,gradient(g,front(-240,-130),front(180,129),'#263D45','#4A6062'),'#344C50',1.1);
  g.save();contour(g,glass,front);g.clip();g.fillStyle='#FAFAF1';g.fill();
  if(closed<.00005){
    // At the fully open angle the glass is parallel to the image plane: vector text stays sharp.
    const a=front(0,0),b=front(1,0),c=front(0,1);
    g.save();g.transform(b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1],a[0],a[1]);screen(g);g.restore();
  }else if(facing>.025){
    refreshScreen(screen);projectedTexture(g,panel);
    const gloss=clamp((.69-facing)/.65);
    if(gloss>0){contour(g,glass,front);g.fillStyle='rgba(105,130,120,'+(gloss*.27)+')';g.fill();}
  }
  g.restore();
  face(g,glass,front,null,'#AEC0B2',1.2);
  stroke(g,[[-33,122],[33,122]],front,'#748B80',1);
}

// The stationary computer is the most frequent pose. Cache only its metal base:
// the display and every closing angle still respond to the live screen callback.
let openBase;
export function nativeComputer(g,x,y,scale,closed,screen){
  const closure=clamp(closed),view=optics(closure);
  g.save();g.translate(x,y);g.scale(scale,scale);g.lineCap='round';g.lineJoin='round';
  if(closure<.00005){
    if(!openBase){
      openBase=createCanvas(1320,322);const p=openBase.getContext('2d');p.setTransform(2,0,0,2,660,-184);
      p.lineCap='round';p.lineJoin='round';base(p,view);
    }
    g.drawImage(openBase,-330,92,660,161);
  }else{base(g,view);panelShadow(g,view,closure);}
  top(g,view,closure,screen);g.restore();
}
