// Blueprint Velocity: the channel's reusable visual language.
// Every primitive here is deterministic in time t, so any frame can be rendered independently.
const W = 1920, H = 1080;
// never let a negative radius throw mid-render
{ const e = CanvasRenderingContext2D.prototype.ellipse, a = CanvasRenderingContext2D.prototype.arc;
  CanvasRenderingContext2D.prototype.ellipse = function (x, y, rx, ry, ...r) { return e.call(this, x, y, Math.max(0, rx), Math.max(0, ry), ...r); };
  CanvasRenderingContext2D.prototype.arc = function (x, y, rad, ...r) { return a.call(this, x, y, Math.max(0, rad), ...r); }; }
const C = {
  blue: '#0B2F6E', deep: '#051840', line: '#F2F2EE', dim: '#7FA3D8', grid: '#1D4890',
  grid2: '#2A5AA8', orange: '#FF6A13', amber: '#FFB067', ink: '#0A1630',
};
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const easeOut = x => 1 - Math.pow(1 - clamp(x), 3);
const easeBack = x => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const ramp = (t, a, b) => ease((t - a) / Math.max(1e-6, b - a));
const lerp = (a, b, f) => a + (b - a) * f;
function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const font = (size, w = 800, fam = 'Cond') => `${w} ${size}px ${fam}`;
function hexA(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }

// ---------- background (pre-rendered, oversized for camera moves) ----------
const BG = document.createElement('canvas'); BG.width = W * 1.2; BG.height = H * 1.2;
(function () {
  const g = BG.getContext('2d'), w = BG.width, h = BG.height;
  const grd = g.createRadialGradient(w / 2, h / 2, 100, w / 2, h / 2, w * 0.65);
  grd.addColorStop(0, '#103C86'); grd.addColorStop(0.6, C.blue); grd.addColorStop(1, C.deep);
  g.fillStyle = grd; g.fillRect(0, 0, w, h);
  for (let x = 0; x < w; x += 24) { g.strokeStyle = x % 120 ? hexA('#2A5AA8', 0.22) : hexA('#3B6CC0', 0.45); g.lineWidth = x % 120 ? 1 : 1.5; g.beginPath(); g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, h); g.stroke(); }
  for (let y = 0; y < h; y += 24) { g.strokeStyle = y % 120 ? hexA('#2A5AA8', 0.22) : hexA('#3B6CC0', 0.45); g.lineWidth = y % 120 ? 1 : 1.5; g.beginPath(); g.moveTo(0, y + 0.5); g.lineTo(w, y + 0.5); g.stroke(); }
  const r = rng(9), img = g.getImageData(0, 0, w, h), d = img.data;
  for (let i = 0; i < d.length; i += 4) { const n = (r() - 0.5) * 14; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  g.putImageData(img, 0, 0);
  // faint ghost construction marks
  g.strokeStyle = hexA('#7FA3D8', 0.08); g.lineWidth = 2;
  for (let k = 0; k < 14; k++) { g.beginPath(); g.arc(r() * w, r() * h, 60 + r() * 260, 0, Math.PI * 2); g.stroke(); }
})();

// ---------- glow strokes & drawing-on ----------
function glow(ctx, color, width, fn, alpha = 1) {
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = color;
  ctx.globalAlpha = 0.14 * alpha; ctx.lineWidth = width * 5; fn(); ctx.stroke();
  ctx.globalAlpha = 0.28 * alpha; ctx.lineWidth = width * 2.4; fn(); ctx.stroke();
  ctx.globalAlpha = alpha; ctx.lineWidth = width; fn(); ctx.stroke();
  ctx.restore();
}
function plen(p) { let L = 0; for (let i = 0; i < p.length - 1; i++) L += Math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]); return L; }
function circlePts(cx, cy, rx, ry, n = 48, a0 = 0, a1 = Math.PI * 2) { const o = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; o.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); } return o; }
// draw normalized polylines into a box, revealing `frac` of total length. Returns pen tip.
function drawPolys(ctx, polys, box, frac, o = {}) {
  const [x0, y0, x1, y1] = box, sw = x1 - x0, sh = y1 - y0;
  const P = polys.map(pl => pl.map(([x, y]) => [x0 + x * sw, y0 + y * sh]));
  const total = P.reduce((a, p) => a + plen(p), 0); let budget = clamp(frac) * total, tip = null;
  const color = o.color || C.line, width = o.width || 4;
  for (const pl of P) {
    if (budget <= 0) break; const L = plen(pl); let rem = Math.min(budget, L); const pts = [pl[0]];
    for (let i = 0; i < pl.length - 1; i++) { const a = pl[i], b = pl[i + 1], s = Math.hypot(b[0] - a[0], b[1] - a[1]); if (rem >= s) { pts.push(b); rem -= s; } else { const f = s ? rem / s : 0; pts.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); tip = pts[pts.length - 1]; break; } }
    budget -= L;
    glow(ctx, color, width, () => { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const q of pts) ctx.lineTo(q[0], q[1]); }, o.alpha ?? 1);
  }
  if (tip && frac < 1 && o.pen !== false) penTip(ctx, tip[0], tip[1]);
  return tip;
}
function penTip(ctx, x, y) {
  ctx.save(); ctx.fillStyle = C.orange; ctx.shadowColor = C.orange; ctx.shadowBlur = 24;
  ctx.beginPath(); ctx.arc(x, y, 7, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  ctx.save(); ctx.strokeStyle = hexA(C.orange, 0.5); ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(x, y, 16, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
}
// dimension line with ticks + label (engineering annotation)
function dimLine(ctx, x0, y0, x1, y1, label, a) {
  if (a <= 0) return; ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = C.dim; ctx.fillStyle = C.dim; ctx.lineWidth = 2;
  const mx = lerp(x0, x1, a), my = lerp(y0, y1, a);
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(mx, my); ctx.stroke();
  const nx = -(y1 - y0), ny = x1 - x0, nl = Math.hypot(nx, ny) || 1;
  for (const [x, y] of [[x0, y0], [mx, my]]) { ctx.beginPath(); ctx.moveTo(x + nx / nl * 12, y + ny / nl * 12); ctx.lineTo(x - nx / nl * 12, y - ny / nl * 12); ctx.stroke(); }
  ctx.font = font(24, 500, 'Mono'); ctx.textAlign = 'center'; ctx.fillText(label, (x0 + x1) / 2 + nx / nl * 30, (y0 + y1) / 2 + ny / nl * 30 + 8);
  ctx.restore();
}
// callout: dot on target, leader line, label that types on
function callout(ctx, tx, ty, lx, ly, label, t, color = C.line) {
  const a = ramp(t, 0, 0.3), b = ramp(t, 0.2, 0.6); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = C.orange; ctx.beginPath(); ctx.arc(tx, ty, 7, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = C.dim; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(lerp(tx, lx, b), lerp(ty, ly, b)); ctx.stroke();
  if (b >= 1) { ctx.lineTo(lx + (lx > tx ? 1 : -1) * 220 * ramp(t, 0.55, 0.8), ly); ctx.stroke(); }
  const n = Math.floor(label.length * ramp(t, 0.6, 1.1)); ctx.fillStyle = color; ctx.font = font(30, 500, 'Mono');
  ctx.textAlign = lx > tx ? 'left' : 'right'; ctx.fillText(label.slice(0, n), lx + (lx > tx ? 10 : -10), ly - 14); ctx.restore();
}

// ---------- kinetic type ----------
// words rise out of a mask, staggered. Returns width.
function kinetic(ctx, text, x, y, size, t, o = {}) {
  const words = text.split(' '); ctx.save(); ctx.font = font(size, o.w || 800); ctx.textBaseline = 'alphabetic';
  const sp = size * 0.26, widths = words.map(w => ctx.measureText(w).width); const total = widths.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
  let cx = o.align === 'left' ? x : x - total / 2;
  words.forEach((w, i) => {
    const f = easeOut((t - (o.delay || 0) - i * (o.stagger ?? 0.09)) / 0.45);
    ctx.save(); ctx.beginPath(); ctx.rect(cx - 10, y - size * 1.05, widths[i] + 20, size * 1.3); ctx.clip();
    ctx.fillStyle = (o.accent && o.accent.includes(i)) ? C.orange : (o.color || C.line);
    if (o.glow) { ctx.shadowColor = ctx.fillStyle; ctx.shadowBlur = 30; }
    ctx.fillText(w, cx, y + (1 - f) * size * 1.1); ctx.restore(); cx += widths[i] + sp;
  });
  ctx.restore(); return total;
}
function label(ctx, s, x, y, size, color = C.line, align = 'center', w = 800, fam = 'Cond', a = 1) {
  ctx.save(); ctx.globalAlpha = a; ctx.font = font(size, w, fam); ctx.fillStyle = color; ctx.textAlign = align; ctx.fillText(s, x, y); ctx.restore();
}

// ---------- split-flap counter with real flips ----------
function flapDigit(ctx, x, y, w, h, prev, next, f, accent) {
  const r = 14;
  const card = (clipTop, ch, scaleY) => {
    ctx.save(); ctx.beginPath(); if (clipTop) ctx.rect(x, y, w, h / 2); else ctx.rect(x, y + h / 2, w, h / 2); ctx.clip();
    ctx.translate(0, y + h / 2); ctx.scale(1, scaleY); ctx.translate(0, -(y + h / 2));
    const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#1A2846'); g.addColorStop(0.5, '#0E1830'); g.addColorStop(1, '#16223E');
    ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill();
    ctx.fillStyle = accent; ctx.font = font(h * 0.86, 800, 'Mono'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.shadowColor = accent; ctx.shadowBlur = 18; ctx.fillText(ch, x + w / 2, y + h / 2 + h * 0.04); ctx.restore();
  };
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 14; ctx.fillStyle = '#0B1428';
  ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); ctx.restore();
  card(true, next, 1); card(false, f < 1 ? prev : next, 1);
  if (f < 1) { if (f < 0.5) card(true, prev, 1 - f * 2); else card(false, next, (f - 0.5) * 2); }
  ctx.fillStyle = 'rgba(0,0,0,0.65)'; ctx.fillRect(x, y + h / 2 - 2, w, 4);
  ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.stroke();
}
// p: 0..1 settle progress. digits cycle then lock left-to-right.
function flap(ctx, cx, cy, val, p, size = 160, o = {}) {
  const n = val.length, w = size * 0.74, h = size * 1.18, gap = size * 0.1, tw = n * w + (n - 1) * gap; let x = cx - tw / 2;
  for (let i = 0; i < n; i++) {
    const ch = val[i], lock = 0.35 + 0.18 * i, steps = 9 + i * 3;
    let prev = ch, next = ch, f = 1;
    if (p < lock && /\d/.test(ch)) {
      const q = clamp(p / lock) * steps, k = Math.floor(q); f = q - k;
      const seq = j => (o.from && j === steps - 1) ? (o.from[i] || ch) : String((parseInt(ch) + 7 + j * 3 + i) % 10);
      prev = k === 0 ? (o.from ? (o.from[i] || ch) : '0') : seq(k - 1); next = k >= steps - 1 ? ch : seq(k);
    }
    flapDigit(ctx, x, cy - h / 2, w, h, prev, next, f, p >= lock ? C.orange : C.amber); x += w + gap;
  }
  if (o.label) kinetic(ctx, o.label, cx, cy + h / 2 + size * 0.5, Math.max(40, size * 0.32), o.lt ?? 99, { w: 600, stagger: 0.05 });
}

// ---------- camera, HUD, particles, transitions ----------
function camera(ctx, T, dur, seed) {
  const r = rng(seed * 7 + 3), p = clamp(T / Math.max(dur, 0.01));
  const s = 1.0 + 0.045 * ease(p), dx = (r() - 0.5) * 40 * p, dy = (r() - 0.5) * 24 * p;
  ctx.translate(W / 2 + dx, H / 2 + dy); ctx.scale(s, s); ctx.translate(-W / 2, -H / 2);
  return s;
}
function drawBG(ctx, t) { const ox = -W * 0.1 + Math.sin(t * 0.05) * 30, oy = -H * 0.1 + Math.cos(t * 0.04) * 20; ctx.drawImage(BG, ox, oy); }
function dust(ctx, t) {
  const r = rng(77); ctx.save();
  for (let i = 0; i < 70; i++) { const x = (r() * W + t * (8 + r() * 22)) % W, y = (r() * H - t * (3 + r() * 8) + H * 10) % H, a = 0.08 + 0.18 * r() * (0.5 + 0.5 * Math.sin(t * (0.5 + r()) + i)); ctx.fillStyle = hexA('#CFE0FF', a); ctx.beginPath(); ctx.arc(x, y, 1 + r() * 2.2, 0, 7); ctx.fill(); }
  ctx.restore();
}
function hud(ctx, sec, t, total) {
  ctx.save(); ctx.strokeStyle = hexA(C.dim, 0.7); ctx.lineWidth = 2; ctx.strokeRect(28, 28, W - 56, H - 56);
  ctx.strokeStyle = hexA(C.dim, 0.3); ctx.lineWidth = 1; ctx.strokeRect(38, 38, W - 76, H - 76);
  for (const [x, y] of [[60, 60], [W - 60, 60], [60, H - 60]]) { ctx.strokeStyle = hexA(C.dim, 0.6); ctx.beginPath(); ctx.moveTo(x - 14, y); ctx.lineTo(x + 14, y); ctx.moveTo(x, y - 14); ctx.lineTo(x, y + 14); ctx.stroke(); ctx.beginPath(); ctx.arc(x, y, 7, 0, 7); ctx.stroke(); }
  const bx = W - 540, by = H - 112; ctx.fillStyle = hexA(C.deep, 0.85); ctx.fillRect(bx, by, 500, 72); ctx.strokeStyle = hexA(C.dim, 0.8); ctx.lineWidth = 2; ctx.strokeRect(bx, by, 500, 72);
  ctx.beginPath(); ctx.moveTo(bx + 150, by); ctx.lineTo(bx + 150, by + 72); ctx.stroke();
  ctx.fillStyle = C.dim; ctx.font = font(15, 500, 'Mono'); ctx.fillText('DWG', bx + 14, by + 22); ctx.fillText('SECTION', bx + 166, by + 22);
  ctx.fillStyle = C.line; ctx.font = font(22, 800, 'Mono'); ctx.fillText('SPD-001', bx + 14, by + 52); ctx.fillText(sec.slice(0, 24), bx + 166, by + 52);
  // progress tick along bottom border
  ctx.fillStyle = C.orange; ctx.fillRect(28, H - 31, (W - 56) * clamp(t / total), 3);
  ctx.restore();
}
function scanBar(ctx, x) {
  ctx.save(); const g = ctx.createLinearGradient(x - 160, 0, x + 6, 0); g.addColorStop(0, hexA(C.orange, 0)); g.addColorStop(1, hexA(C.orange, 0.35));
  ctx.fillStyle = g; ctx.fillRect(x - 160, 0, 166, H); ctx.fillStyle = C.orange; ctx.shadowColor = C.orange; ctx.shadowBlur = 30; ctx.fillRect(x - 3, 0, 6, H);
  ctx.restore();
}
