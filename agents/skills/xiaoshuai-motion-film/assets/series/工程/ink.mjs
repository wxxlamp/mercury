import {filmFont} from './type.mjs';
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

export {strokeRoute} from './route.mjs';
export function line(ctx, x1, y1, x2, y2, color, width = 2) {
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
  ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
}
export function oval(ctx, x, y, rx, ry, fill, stroke = null, lw = 2) {
  ctx.beginPath(); ctx.ellipse(x, y, Math.abs(rx), Math.abs(ry), 0, 0, Math.PI * 2);
  paint(ctx, fill, stroke, lw);
}
export function txt(ctx, content, x, y, size = 24, opts = {}) {
  const {fill = P.ink, align = 'left', base = 'alphabetic'} = opts;
  ctx.font = filmFont(size);
  ctx.textAlign = align; ctx.textBaseline = base; ctx.fillStyle = fill;
  ctx.fillText(String(content), x, y);
}
