const mix = (from, to, progress) => from + (to - from) * progress;

// The marker shares the exact path and reveal distance of its line, including the bends.
export function strokeRoute(ctx, points, progress, color, width = 3, radius = 32) {
  if (!points.length) return [0,0];
  const path = [points[0]];
  for (let i=1; i<points.length-1; i++) {
    const [a,b,c] = [points[i-1], points[i], points[i+1]];
    const left=Math.hypot(a[0]-b[0],a[1]-b[1]), right=Math.hypot(c[0]-b[0],c[1]-b[1]);
    if (!left || !right) continue;
    const trim=Math.min(radius,left*.46,right*.46);
    const start=b.map((v,j)=>mix(v,a[j],trim/left));
    const end=b.map((v,j)=>mix(v,c[j],trim/right));
    path.push(start);
    for(let j=1;j<=12;j++) {
      const u=j/12,v=1-u;
      path.push([v*v*start[0]+2*v*u*b[0]+u*u*end[0],v*v*start[1]+2*v*u*b[1]+u*u*end[1]]);
    }
  }
  path.push(points[points.length-1]);
  const lengths=path.slice(1).map((p,i)=>Math.hypot(p[0]-path[i][0],p[1]-path[i][1]));
  let remain=Math.max(0, Math.min(1, progress))*lengths.reduce((a,b)=>a+b,0);
  let tip=path[0];
  if(color){ctx.beginPath();ctx.moveTo(tip[0],tip[1]);}
  for(let i=0;i<lengths.length && remain>0;i++){
    const dist=lengths[i];
    if (!dist) continue;
    const u=Math.min(1,remain/dist);
    tip=[mix(path[i][0],path[i+1][0],u),mix(path[i][1],path[i+1][1],u)];
    if(color)ctx.lineTo(tip[0],tip[1]);
    remain-=dist;
  }
  if(color&&progress>0) {
    ctx.lineWidth=width;ctx.strokeStyle=color;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();
  }
  return tip;
}
