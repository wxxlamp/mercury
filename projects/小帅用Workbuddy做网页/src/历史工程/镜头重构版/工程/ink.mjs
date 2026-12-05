export const P = {
  paper: '#F7F3E9', ink: '#232940', teal: '#287D79', red: '#EF684D',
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
  ctx.beginPath(); ctx.roundRect(x, y, w, h, r); paint(ctx, fill, stroke, lw);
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
