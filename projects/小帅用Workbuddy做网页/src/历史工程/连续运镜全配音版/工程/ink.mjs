export const P = {
  paper: '#F7F4EB', ink: '#232940', teal: '#287D79', red: '#EF684D',
  gold: '#F3BB4F', white: '#FFFCF5', muted: '#707575', mint: '#B9DACA',
};

export const lerp = (a, b, u) => a + (b - a) * u;
export function cue(t, from, to) {
  const u = Math.max(0, Math.min(1, (t - from) / (to - from)));
  return u * u * u * (10 + u * (-15 + 6 * u));
}
export function withView(ctx, fn) {
  ctx.save();
  try { fn(ctx); } finally { ctx.restore(); }
}
function paint(ctx, fill, stroke, lw) {
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
}
export function rr(ctx, x, y, w, h, r, fill, stroke = null, lw = 2) {
  if (w <= 0 || h <= 0) return;
  continuousRect(ctx, x, y, w, h, r);
  paint(ctx, fill, stroke, lw);
}

// Two symmetric cubic segments per corner. Curvature vanishes where the corner meets the flat side.
export function continuousRect(ctx, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w/2, h/2));
  const right=x+w, bottom=y+h, q=.1591*r, c=.3182*r, a=.58*r;
  ctx.beginPath();
  ctx.moveTo(x+r,y); ctx.lineTo(right-r,y);
  ctx.bezierCurveTo(right-a,y,right-c,y,right-q,y+q);
  ctx.bezierCurveTo(right,y+c,right,y+a,right,y+r);
  ctx.lineTo(right,bottom-r);
  ctx.bezierCurveTo(right,bottom-a,right,bottom-c,right-q,bottom-q);
  ctx.bezierCurveTo(right-c,bottom,right-a,bottom,right-r,bottom);
  ctx.lineTo(x+r,bottom);
  ctx.bezierCurveTo(x+a,bottom,x+c,bottom,x+q,bottom-q);
  ctx.bezierCurveTo(x,bottom-c,x,bottom-a,x,bottom-r);
  ctx.lineTo(x,y+r);
  ctx.bezierCurveTo(x,y+a,x,y+c,x+q,y+q);
  ctx.bezierCurveTo(x+c,y,x+a,y,x+r,y);
  ctx.closePath();
}

// The marker shares the exact path and reveal distance of its line, including the bends.
export function strokeRoute(ctx, points, progress, color, width = 3, radius = 32) {
  if (!points.length) return [0,0];
  const path = [points[0]];
  for (let i=1; i<points.length-1; i++) {
    const [a,b,c] = [points[i-1], points[i], points[i+1]];
    const left=Math.hypot(a[0]-b[0],a[1]-b[1]), right=Math.hypot(c[0]-b[0],c[1]-b[1]);
    if (!left || !right) continue;
    const trim=Math.min(radius,left*.46,right*.46);
    const start=b.map((v,j)=>lerp(v,a[j],trim/left));
    const end=b.map((v,j)=>lerp(v,c[j],trim/right));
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
    tip=[lerp(path[i][0],path[i+1][0],u),lerp(path[i][1],path[i+1][1],u)];
    if(color)ctx.lineTo(tip[0],tip[1]);
    remain-=dist;
  }
  if(color&&progress>0) {
    ctx.lineWidth=width;ctx.strokeStyle=color;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();
  }
  return tip;
}
export function line(ctx, x1, y1, x2, y2, color, width = 2) {
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
  ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
}
export function oval(ctx, x, y, rx, ry, fill, stroke = null, lw = 2) {
  ctx.beginPath(); ctx.ellipse(x, y, Math.abs(rx), Math.abs(ry), 0, 0, Math.PI * 2);
  paint(ctx, fill, stroke, lw);
}
export function txt(ctx, content, x, y, size = 24, opts = {}) {
  const {fill = P.ink, weight = 500, align = 'left', font = 'Film Sans', base = 'alphabetic'} = opts;
  const supportedWeight = typeof weight === 'number' ? Math.round(weight / 100) * 100 : weight;
  ctx.font = supportedWeight + ' ' + size + 'px "' + font + '", "Film Sans", sans-serif';
  ctx.textAlign = align; ctx.textBaseline = base; ctx.fillStyle = fill;
  ctx.fillText(String(content), x, y);
}
