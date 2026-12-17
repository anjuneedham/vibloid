// "The Internet Is Dying" — procedural scene engine.
// render(ctx, W, H, t, timeline, {captions}) draws one frame at time t (seconds).
// Dial (human) animates stepped at 12fps; Slops (AI) animate at full frame rate.

const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, p) => a + (b - a) * p;
const ease = (p) => (p = clamp(p), p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const easeOut = (p) => 1 - Math.pow(1 - clamp(p), 3);
const back = (p) => { p = clamp(p); const c = 1.9; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const step12 = (t) => Math.floor(t * 12) / 12;
const seg = (p, a, b) => clamp((p - a) / (b - a));
function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const hash = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };

const C = {
  cream: '#efe6d2', creamDark: '#cbbf a4'.replace(' ', ''), bezel: '#3a3a40', screen: '#123b3a', pixel: '#9ff5e1',
  hoodie: '#e07a3f', hoodieDark: '#b65a28', teal: '#2f7f7a', night: '#0b1119', gold: '#f2c14e', goldDark: '#9c7016',
  slop: '#c9d3dc', acid: '#a6ff3d', ink: '#1b1b1f',
};

function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }

// ---------- characters ----------
// Dial: origin at feet center. s = scale (1 => ~430px tall).
function dial(ctx, x, y, s, o = {}) {
  const t = step12(o.t || 0);
  const expr = o.expr || 'neutral';
  const bob = o.still ? 0 : Math.sin(t * 5) * 4;
  const sq = o.squash || 1; // vertical squash
  ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1) * (2 - sq) ** 0.5, s * sq);
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.ellipse(0, 0, 70, 12, 0, 0, TAU); ctx.fill();
  ctx.lineCap = 'round';
  // legs
  const walk = o.walk ? Math.sin(t * 10) * 14 : 0;
  ctx.strokeStyle = '#2c3440'; ctx.lineWidth = 18;
  if (!o.seated) {
    ctx.beginPath(); ctx.moveTo(-18, -120); ctx.lineTo(-22 - walk, -12); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(18, -120); ctx.lineTo(22 + walk, -12); ctx.stroke();
    ctx.fillStyle = '#f7f7f2';
    rr(ctx, -46 - walk, -18, 40, 18, 8); ctx.fill(); rr(ctx, 6 + walk, -18, 40, 18, 8); ctx.fill();
  }
  ctx.translate(0, bob);
  // arms
  const aL = o.armL ?? 0.25, aR = o.armR ?? -0.25;
  ctx.strokeStyle = C.hoodieDark; ctx.lineWidth = 20;
  const arm = (sx, a) => { ctx.beginPath(); ctx.moveTo(sx, -235); const ex = sx + Math.sin(a) * 95 * Math.sign(sx), ey = -235 + Math.cos(a) * 95; ctx.lineTo(ex, ey); ctx.stroke(); ctx.fillStyle = '#e9c9a4'; ctx.beginPath(); ctx.arc(ex, ey, 11, 0, TAU); ctx.fill(); return [ex, ey]; };
  const hl = arm(-50, aL), hr = arm(50, -aR);
  // body
  const g = ctx.createLinearGradient(0, -260, 0, -110); g.addColorStop(0, C.hoodie); g.addColorStop(1, C.hoodieDark);
  ctx.fillStyle = g; rr(ctx, -58, -265, 116, 155, 34); ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.12)'; rr(ctx, -34, -170, 68, 34, 12); ctx.fill();
  ctx.strokeStyle = '#f3e3cf'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-12, -258); ctx.lineTo(-14, -215); ctx.moveTo(12, -258); ctx.lineTo(14, -215); ctx.stroke();
  // head (CRT)
  ctx.save(); ctx.translate(0, -275); ctx.rotate(o.tilt || 0);
  ctx.fillStyle = '#d8cdb4'; rr(ctx, -86, -150, 172, 142, 26); ctx.fill();
  ctx.fillStyle = C.cream; rr(ctx, -86, -156, 172, 140, 26); ctx.fill();
  ctx.fillStyle = C.bezel; rr(ctx, -70, -142, 120, 110, 18); ctx.fill();
  ctx.fillStyle = '#b8ad95'; ctx.beginPath(); ctx.arc(66, -110, 7, 0, TAU); ctx.arc(66, -86, 7, 0, TAU); ctx.fill();
  for (let i = 0; i < 4; i++) { ctx.fillRect(58, -66 + i * 8, 16, 3); }
  ctx.strokeStyle = '#8f8678'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-20, -156); ctx.lineTo(-46, -196); ctx.moveTo(20, -156); ctx.lineTo(40, -192); ctx.stroke();
  screenFace(ctx, -62, -134, 104, 94, expr, t, o);
  ctx.restore();
  ctx.restore();
  return { hl: [x + hl[0] * s, y + (hl[1] + bob) * s], hr: [x + hr[0] * s, y + (hr[1] + bob) * s], head: [x, y - 345 * s] };
}

function screenFace(ctx, x, y, w, h, expr, t, o) {
  ctx.save(); rr(ctx, x, y, w, h, 14); ctx.clip();
  const on = o.screenOn ?? 1;
  ctx.fillStyle = expr === 'off' ? '#0a0f10' : C.screen; ctx.fillRect(x, y, w, h);
  if (expr !== 'off') {
    ctx.globalAlpha = on;
    const cx = x + w / 2 + (o.look || 0) * 14, cy = y + h / 2 - 6, P = 9;
    ctx.fillStyle = C.pixel; ctx.shadowColor = C.pixel; ctx.shadowBlur = 12;
    const blink = (Math.floor(t * 12) % 41) === 0;
    const px = (dx, dy, ww = 1, hh = 1) => ctx.fillRect(Math.round(cx + dx * P), Math.round(cy + dy * P), P * ww, P * hh);
    if (expr === 'static') {
      ctx.shadowBlur = 0; const r = rng(Math.floor(t * 12) + 7);
      for (let i = 0; i < 260; i++) { ctx.globalAlpha = r() * on; ctx.fillRect(x + r() * w, y + r() * h, 4, 3); }
    } else if (blink || expr === 'flat') { px(-3, 0, 2, 0.5); px(1, 0, 2, 0.5); if (expr === 'flat') px(-1.5, 3, 3, 0.5); }
    else if (expr === 'happy') { px(-3.5, 0); px(-2.5, -1); px(-1.5, 0); px(0.5, 0); px(1.5, -1); px(2.5, 0); px(-1.5, 3, 3, 0.6); }
    else if (expr === 'shock') { px(-3, -1, 2, 2); px(1, -1, 2, 2); px(-0.5, 2.5, 1, 1.5); }
    else if (expr === 'sad') { px(-3, 0, 2, 1); px(1, 0, 2, 1); px(-1.5, 3.4, 3, 0.5); px(-2, 3); px(1, 3); }
    else if (expr === 'sus') { px(-3, 0.5, 2, 0.6); px(1, 0.5, 2, 0.6); px(-1, 3, 2, 0.5); }
    else { px(-3, -0.5, 2, 2); px(1, -0.5, 2, 2); px(-1, 3, 2, 0.5); }
    ctx.shadowBlur = 0; ctx.globalAlpha = 0.18 * on; ctx.fillStyle = '#000';
    for (let yy = y; yy < y + h; yy += 4) ctx.fillRect(x, yy, w, 2);
    if (expr === 'sus') { ctx.globalAlpha = 0.35; ctx.fillStyle = C.pixel; ctx.fillRect(x, y + ((t * 40) % h), w, 3); }
  }
  ctx.globalAlpha = 1; const gl = ctx.createLinearGradient(x, y, x + w, y + h); gl.addColorStop(0, 'rgba(255,255,255,0.18)'); gl.addColorStop(0.5, 'rgba(255,255,255,0)');
  ctx.fillStyle = gl; ctx.fillRect(x, y, w, h); ctx.restore();
}

// Slop: chrome mannequin. origin at feet. s=1 => ~400px tall.
function slop(ctx, x, y, s, t, o = {}) {
  const fl = o.still ? 0 : Math.sin(t * 2.2 + (o.ph || 0)) * 6;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (!o.noShadow) { ctx.fillStyle = 'rgba(0,0,0,0.22)'; ctx.beginPath(); ctx.ellipse(0, 0, 60, 10, 0, 0, TAU); ctx.fill(); }
  ctx.translate(0, fl);
  const chrome = (x0, y0, x1, y1) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, '#f4f8fb'); g.addColorStop(0.35, '#9aa7b3'); g.addColorStop(0.55, '#e9eef2'); g.addColorStop(1, '#5d6873'); return g; };
  if (!o.headOnly) {
    ctx.strokeStyle = chrome(-40, 0, 40, 0); ctx.lineWidth = 18; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-16, -120); ctx.lineTo(-18, -10); ctx.moveTo(16, -120); ctx.lineTo(18, -10); ctx.stroke();
    const aL = o.armL ?? 0.15, aR = o.armR ?? 0.15;
    ctx.beginPath(); ctx.moveTo(-44, -235); ctx.lineTo(-44 - Math.sin(aL) * 95, -235 + Math.cos(aL) * 95);
    ctx.moveTo(44, -235); ctx.lineTo(44 + Math.sin(aR) * 95, -235 + Math.cos(aR) * 95); ctx.stroke();
    ctx.fillStyle = chrome(-55, -260, 55, -110); ctx.beginPath(); ctx.ellipse(0, -185, 52, 80, 0, 0, TAU); ctx.fill();
  }
  ctx.save(); ctx.translate(0, -305); ctx.rotate(o.tilt || 0);
  ctx.fillStyle = chrome(-50, -60, 50, 60); ctx.beginPath(); ctx.ellipse(0, 0, 50, 62, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.beginPath(); ctx.ellipse(-18 + (o.look || 0) * 6, -24, 12, 20, -0.4, 0, TAU); ctx.fill();
  ctx.strokeStyle = 'rgba(40,50,60,0.55)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc((o.look || 0) * 10, 14, 20, 0.2, Math.PI - 0.2); ctx.stroke();
  if (o.glow) { ctx.fillStyle = C.acid; ctx.shadowColor = C.acid; ctx.shadowBlur = 20; ctx.globalAlpha = o.glow; ctx.beginPath(); ctx.arc(-16 + (o.look || 0) * 12, -6, 5, 0, TAU); ctx.arc(16 + (o.look || 0) * 12, -6, 5, 0, TAU); ctx.fill(); ctx.globalAlpha = 1; ctx.shadowBlur = 0; }
  ctx.restore(); ctx.restore();
}

// ---------- environment helpers ----------
function bg(ctx, W, H, top, bot) { const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, top); g.addColorStop(1, bot); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function floor(ctx, W, H, gy, col) { ctx.fillStyle = col; ctx.fillRect(0, gy, W, H - gy); }
function vignette(ctx, W, H, a = 0.55) { const g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function text(ctx, s, x, y, size, o = {}) {
  ctx.save(); ctx.font = `${o.weight || 800} ${size}px ${o.font || 'Inter Display, Inter, sans-serif'}`; ctx.textAlign = o.align || 'center'; ctx.textBaseline = o.base || 'middle';
  if (o.rot) { ctx.translate(x, y); ctx.rotate(o.rot); x = 0; y = 0; }
  if (o.depth) { for (let i = o.depth; i > 0; i--) { ctx.fillStyle = o.depthCol || '#000'; ctx.fillText(s, x + i * 0.6, y + i); } }
  if (o.stroke) { ctx.lineWidth = o.strokeW || size * 0.12; ctx.strokeStyle = o.stroke; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y); }
  ctx.fillStyle = o.col || '#fff'; ctx.globalAlpha = o.alpha ?? 1; ctx.fillText(s, x, y); ctx.restore();
}
function bubble(ctx, x, y, w, h, label, t, o = {}) {
  ctx.save(); ctx.globalAlpha = o.alpha ?? 1; ctx.fillStyle = o.bg || '#fff'; rr(ctx, x, y, w, h, h * 0.3); ctx.fill();
  ctx.beginPath(); ctx.moveTo(x + 30, y + h); ctx.lineTo(x + 22, y + h + 18); ctx.lineTo(x + 52, y + h); ctx.fill();
  slop(ctx, x + h * 0.5, y + h * 0.5 + 26 * (h / 90), h / 260, t, { headOnly: true, noShadow: true, still: true });
  text(ctx, label, x + h + 10, y + h / 2, h * 0.32, { align: 'left', col: C.ink, weight: 600, font: 'Inter, Arial, sans-serif' });
  ctx.restore();
}
function sourceCard(ctx, W, H, u, s, a) { ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(0,0,0,0.55)'; const w = ctx.measureText ? 0 : 0; ctx.font = `500 ${22 * u}px Inter, sans-serif`; const tw = ctx.measureText(s).width + 40 * u; rr(ctx, 40 * u, 40 * u, tw, 46 * u, 10 * u); ctx.fill(); ctx.fillStyle = '#ddd'; ctx.textBaseline = 'middle'; ctx.fillText(s, 60 * u, 63 * u); ctx.restore(); }
function popcorn(ctx, x, y, s) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#fff6d8'; for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.arc(-30 + (i % 5) * 15, -38 - Math.floor(i / 5) * 12, 11, 0, TAU); ctx.fill(); } ctx.fillStyle = '#d33'; ctx.beginPath(); ctx.moveTo(-42, -36); ctx.lineTo(42, -36); ctx.lineTo(32, 30); ctx.lineTo(-32, 30); ctx.fill(); ctx.fillStyle = '#fff'; ctx.fillRect(-14, -36, 10, 66); ctx.fillRect(10, -36, 10, 66); ctx.restore(); }
function thumb(ctx, x, y, w, h, seed, slopP = 0) {
  const r = rng(Math.floor(hash(seed) * 1e9)); r(); const hue = Math.floor(r() * 360);
  ctx.save(); rr(ctx, x, y, w, h, 10); ctx.clip();
  ctx.fillStyle = `hsl(${hue},55%,45%)`; ctx.fillRect(x, y, w, h);
  ctx.fillStyle = `hsl(${(hue + 40) % 360},60%,65%)`; ctx.beginPath(); ctx.arc(x + w * (0.25 + r() * 0.5), y + h * 0.55, h * 0.3, 0, TAU); ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.6)'; ctx.fillRect(x + w * 0.08, y + h * 0.1, w * (0.4 + r() * 0.4), h * 0.14);
  if (slopP > 0) { // chrome melt from top
    const g = ctx.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#eef3f6'); g.addColorStop(0.5, '#8e9aa5'); g.addColorStop(1, '#dfe6ea');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, y);
    for (let i = 0; i <= 8; i++) { const dx = x + (w * i) / 8; const dd = h * slopP * (0.75 + 0.45 * Math.sin(i * 2.3 + seed)); ctx.lineTo(dx, y + dd); }
    ctx.lineTo(x + w, y); ctx.fill();
    ctx.fillStyle = C.acid; ctx.globalAlpha = slopP; ctx.font = `800 ${h * 0.16}px Inter`; ctx.fillText('AI', x + 10, y + h - 12);
  }
  ctx.restore();
}

// ---------- scenes ----------
// each: (ctx, W, H, u, lt, d, p, T) where u = min(W,H)/1080, T = global time
const S = {};

S.bedroom = (ctx, W, H, u, lt, d, p) => {
  ctx.save(); const z = 1 + 0.1 * ease(p); ctx.translate(W / 2, H * 0.6); ctx.scale(z, z); ctx.translate(-W / 2, -H * 0.6);
  bg(ctx, W, H, '#0a1220', '#05080d'); floor(ctx, W, H, H * 0.8, '#0c121b');
  ctx.fillStyle = '#16233a'; rr(ctx, W * 0.12, H * 0.14, 260 * u, 200 * u, 8); ctx.fill(); ctx.fillStyle = '#dfe8ff'; ctx.beginPath(); ctx.arc(W * 0.12 + 190 * u, H * 0.14 + 60 * u, 22 * u, 0, TAU); ctx.fill();
  const turn = seg(p, 0.55, 0.7);
  const glow = ctx.createRadialGradient(W * 0.68, H * 0.55, 10, W * 0.68, H * 0.55, 600 * u); glow.addColorStop(0, 'rgba(80,220,210,0.35)'); glow.addColorStop(1, 'rgba(80,220,210,0)'); ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);
  dial(ctx, W * 0.45, H * 0.82, 0.95 * u, { t: lt, look: turn > 0.5 ? 0 : 1, expr: p > 0.58 && p < 0.7 ? 'static' : p >= 0.7 ? 'sus' : 'neutral', armL: 0.9, armR: -0.9 });
  ctx.fillStyle = '#2a2018'; ctx.fillRect(W * 0.3, H * 0.66, W * 0.55, 26 * u); ctx.fillRect(W * 0.32, H * 0.66, 16 * u, H * 0.16); ctx.fillRect(W * 0.81, H * 0.66, 16 * u, H * 0.16);
  ctx.fillStyle = '#1b1f27'; rr(ctx, W * 0.6, H * 0.42, 300 * u, 190 * u, 12); ctx.fill(); ctx.fillStyle = '#6fe3d6'; rr(ctx, W * 0.6 + 12 * u, H * 0.42 + 12 * u, 276 * u, 166 * u, 6); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.5)'; for (let i = 0; i < 4; i++) ctx.fillRect(W * 0.6 + 30 * u, H * 0.42 + (34 + i * 34) * u, (180 - i * 25) * u, 14 * u);
  ctx.fillRect(W * 0.6 + 140 * u, H * 0.42 + 190 * u, 20 * u, 40 * u);
  ctx.restore(); vignette(ctx, W, H, 0.7);
  if (p > 0.58 && p < 0.72) glitch(ctx, W, H, lt);
};

function glitch(ctx, W, H, t) { const r = rng(Math.floor(t * 30) + 3); for (let i = 0; i < 7; i++) { const y = r() * H, h = 10 + r() * 60, dx = (r() - 0.5) * 120; ctx.drawImage(ctx.canvas, 0, y, W, h, dx, y, W, h); } ctx.fillStyle = `rgba(166,255,61,${0.08 + r() * 0.1})`; ctx.fillRect(0, r() * H, W, 4); }

S.phone = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#101a28', '#0a0f16'); floor(ctx, W, H, H * 0.82, '#0d141e');
  const dl = dial(ctx, W * 0.32, H * 0.86, 0.95 * u, { t: lt, expr: 'happy', look: 1, armR: -1.6 });
  ctx.fillStyle = '#111'; rr(ctx, dl.hr[0] - 10 * u, dl.hr[1] - 70 * u, 52 * u, 92 * u, 8 * u); ctx.fill(); ctx.fillStyle = '#6fe3d6'; rr(ctx, dl.hr[0] - 6 * u, dl.hr[1] - 66 * u, 44 * u, 84 * u, 6 * u); ctx.fill();
  const labels = ['lol so true', 'this!!!', 'Great video!!', 'who else is here in 2026', 'facts', 'needed this today'];
  for (let i = 0; i < 6; i++) { const k = (lt * 0.5 + i / 6) % 1; bubble(ctx, W * 0.5 + (i % 2) * 120 * u, H * 0.9 - k * H * 0.95, 380 * u, 74 * u, labels[i], T, { alpha: Math.sin(k * Math.PI) }); }
};

S.crack = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#0b0f15', '#06080c'); floor(ctx, W, H, H * 0.84, '#0a0d12');
  const bp = seg(p, 0, 0.25), cp = seg(p, 0.25, 0.4), pour = seg(p, 0.38, 1);
  const bx = W / 2 - 330 * u, by = H * 0.3; ctx.save(); ctx.translate(W / 2, by + 60 * u); const shake = cp > 0 && cp < 1 ? Math.sin(lt * 80) * 6 * u : 0; ctx.translate(shake, 0); ctx.scale(back(bp), back(bp)); ctx.translate(-W / 2, -(by + 60 * u));
  if (pour < 0.15) { bubble(ctx, bx, by, 660 * u, 120 * u, 'Great video!!', T); if (cp > 0) { ctx.strokeStyle = C.ink; ctx.lineWidth = 4 * u; const r = rng(4); ctx.beginPath(); for (let i = 0; i < 6; i++) { ctx.moveTo(W / 2, by + 60 * u); let x = W / 2, y = by + 60 * u; for (let k = 0; k < 4; k++) { x += (r() - 0.5) * 140 * u * cp; y += (r() - 0.5) * 70 * u * cp; ctx.lineTo(x, y); } } ctx.stroke(); } }
  ctx.restore();
  const r = rng(11);
  for (let i = 0; i < 70; i++) { const st = r() * 0.7, ft = clamp((pour - st) / 0.3); if (ft <= 0) continue; const tx = W / 2 + (r() - 0.5) * W * 0.8, ty = H * 0.84 - Math.pow(r(), 2) * 120 * u; const x = lerp(W / 2, tx, ft), y = lerp(by + 60 * u, ty, ft) - Math.sin(ft * Math.PI) * 200 * u; slop(ctx, x, y, 0.28 * u, T, { ph: i, noShadow: ft < 1, tilt: (r() - 0.5) * (1 - ft) * 3 }); }
  dial(ctx, W * 0.12, H * 0.88, 0.7 * u, { t: lt, expr: pour > 0 ? 'shock' : 'neutral', look: 1 });
  vignette(ctx, W, H);
};

S.money = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#16110a', '#070502');
  const cp = easeOut(seg(p, 0.05, 0.55)); const v = Math.round(117000000 * cp);
  const land = seg(p, 0.55, 0.6); const shake = land > 0 && land < 1 ? (1 - land) * 14 * u * Math.sin(lt * 90) : 0;
  const size = Math.min(210 * u, W / 7.2);
  text(ctx, '$' + v.toLocaleString('en-US'), W / 2 + shake, H * 0.45, size, { col: C.gold, depth: 18 * u, depthCol: C.goldDark, weight: 900 });
  text(ctx, 'top AI-slop channels · est. per year · YouTube', W / 2, H * 0.45 + size * 0.85, 34 * u, { col: '#e8d7a8', weight: 500, font: 'Inter, sans-serif', alpha: seg(p, 0.5, 0.65) });
  const n = 7; for (let i = 0; i < n; i++) { const sp = back(seg(p, 0.62 + i * 0.04, 0.72 + i * 0.04)); if (sp <= 0) continue; slop(ctx, W / 2 + (i - 3) * size * 0.8, H * 0.45 - size * 0.48 - (1 - sp) * 300 * u, 0.33 * u, T, { ph: i }); }
  sourceCard(ctx, W, H, u, 'Source: Kapwing — AI Slop Report (2025)', seg(p, 0.6, 0.7));
  vignette(ctx, W, H);
};

function pie(ctx, x, y, r, slice, pull, glow) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = '#7a5a12'; ctx.beginPath(); ctx.ellipse(0, r * 0.12, r, r * 0.95, 0, 0, TAU); ctx.fill();
  const g = ctx.createRadialGradient(-r * 0.3, -r * 0.3, 10, 0, 0, r); g.addColorStop(0, '#ffe08a'); g.addColorStop(1, '#d59b22');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, r, -Math.PI / 2 + slice * TAU, -Math.PI / 2 + TAU); ctx.fill();
  const a = -Math.PI / 2 + slice * TAU / 2; ctx.translate(Math.cos(a) * pull, Math.sin(a) * pull);
  if (glow) { ctx.shadowColor = C.acid; ctx.shadowBlur = 40 * glow; }
  ctx.fillStyle = glow ? C.acid : '#ffd36b'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, r, -Math.PI / 2, -Math.PI / 2 + slice * TAU); ctx.fill();
  ctx.restore();
}

S.pieFall = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#1a1408', '#080603'); floor(ctx, W, H, H * 0.82, '#120e06');
  const fall = seg(p, 0.1, 0.32); const r = Math.min(260 * u, H * 0.26);
  const py = lerp(-r * 1.4, H * 0.82 - r * 0.95, fall * fall);
  const hit = fall >= 1; const peek = seg(p, 0.6, 0.75);
  dial(ctx, W * 0.5 + (hit ? 210 * u * ease(peek) : 0), H * 0.84, 0.85 * u, { t: lt, expr: hit ? (peek > 0 ? 'shock' : 'static') : 'neutral', squash: hit && peek === 0 ? 0.4 : 1, look: -1 });
  pie(ctx, W * 0.5, py, r, 0.005, 0, 0);
  if (hit) text(ctx, '~$25 BILLION', W / 2, H * 0.14, 110 * u, { col: C.gold, depth: 10 * u, depthCol: C.goldDark, weight: 900 });
  if (hit) text(ctx, 'paid out by YouTube per year (estimate)', W / 2, H * 0.14 + 85 * u, 32 * u, { col: '#e8d7a8', weight: 500, font: 'Inter' });
};

S.slice = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#14100a', '#070503');
  const r = Math.min(300 * u, H * 0.3), sl = 0.0047; const pull = easeOut(seg(p, 0.15, 0.4)) * 90 * u;
  // exaggerate slice width visually so it's seeable, label states the real number
  pie(ctx, W * 0.42, H * 0.5, r, 0.012, pull, seg(p, 0.15, 0.4));
  text(ctx, 'less than 1%', W * 0.42 + r + 40 * u, H * 0.3, 70 * u, { align: 'left', col: C.acid, weight: 900 });
  text(ctx, '$117M ÷ $25B ≈ 0.5%', W * 0.42 + r + 40 * u, H * 0.3 + 64 * u, 34 * u, { align: 'left', col: '#ddd', weight: 500, font: 'Inter' });
  const tap = seg(p, 0.45, 0.6);
  dial(ctx, W * 0.78, H * 0.88, 0.75 * u, { t: lt, expr: p > 0.65 ? 'flat' : 'neutral', look: -1, armL: tap > 0 && tap < 1 ? 1.9 : 0.25, armR: p > 0.7 ? -2.4 : -0.25 });
  vignette(ctx, W, H);
};

S.feed = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#0f1013', '#0f1013');
  const cols = W > H ? 5 : 3, tw = (W - 80 * u) / cols - 20 * u, th = tw * 0.5625, rowH = th + 70 * u; const scroll = lt * 120 * u;
  for (let r = -1; r < Math.ceil(H / rowH) + 2; r++) {
    const ri = r + Math.floor(scroll / rowH); const y = r * rowH - (scroll % rowH) + 30 * u;
    for (let c = 0; c < cols; c++) { const idx = ri * cols + c; const x = 50 * u + c * (tw + 20 * u); const isSlop = hash(idx * 3.7) < 0.2 + 0.0; const mp = isSlop ? clamp((p * 1.6) - hash(idx) * 0.4) : 0; thumb(ctx, x, y, tw, th, idx + 99, mp); ctx.fillStyle = '#444'; rr(ctx, x, y + th + 14 * u, tw * 0.8, 14 * u, 6); ctx.fill(); ctx.fillStyle = '#333'; rr(ctx, x, y + th + 36 * u, tw * 0.5, 12 * u, 6); ctx.fill(); }
  }
  ctx.fillStyle = 'rgba(0,0,0,0.6)'; ctx.fillRect(0, H * 0.38, W, H * 0.24);
  text(ctx, '≈ 1 in 5', W / 2, H * 0.47, 150 * u, { col: C.acid, weight: 900, alpha: seg(p, 0.25, 0.4) });
  text(ctx, 'of videos recommended to a new account were AI slop', W / 2, H * 0.56, 32 * u, { col: '#eee', weight: 500, font: 'Inter', alpha: seg(p, 0.3, 0.45) });
  sourceCard(ctx, W, H, u, 'Source: Kapwing — AI Slop Report (2025)', seg(p, 0.3, 0.45));
};

S.conveyor = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#191c22', '#0c0e12'); floor(ctx, W, H, H * 0.8, '#121419');
  const by = H * 0.62; ctx.fillStyle = '#2b2f37'; ctx.fillRect(0, by, W, 34 * u); ctx.fillStyle = '#3a3f49';
  for (let x = -((lt * 160 * u) % (60 * u)); x < W; x += 60 * u) ctx.fillRect(x, by + 8 * u, 30 * u, 6 * u);
  const mx = W * 0.55; ctx.fillStyle = '#4b525d'; rr(ctx, mx - 140 * u, by - 260 * u, 280 * u, 260 * u, 18 * u); ctx.fill();
  ctx.fillStyle = '#16181d'; ctx.fillRect(mx - 140 * u, by - 120 * u, 280 * u, 120 * u);
  ctx.fillStyle = C.acid; ctx.globalAlpha = 0.5 + 0.5 * Math.sin(T * 8); ctx.beginPath(); ctx.arc(mx, by - 200 * u, 16 * u, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
  text(ctx, 'CONTENT-O-MATIC', mx, by - 150 * u, 22 * u, { col: '#cfd6de', weight: 800 });
  const tw = 150 * u, th = tw * 0.5625;
  for (let i = 0; i < 8; i++) { const x = ((lt * 160 * u + i * 260 * u) % (W + 300 * u)) - 200 * u; if (Math.abs(x + tw / 2 - mx) < 140 * u) continue; const out = x + tw / 2 > mx; thumb(ctx, x, by - th, tw, th, out ? 4242 : i * 13 + 5, out ? 0.35 : 0); }
  slop(ctx, mx - 220 * u, by, 0.55 * u, T, { armR: 1.4 + Math.sin(T * 4) * 0.3, look: 1 });
  dial(ctx, W * 0.86, H * 0.86, 0.75 * u, { t: lt, expr: 'flat', look: -1, armL: 1.5, armR: -1.5 });
  const bx = W * 0.86, bby = H * 0.86 - 210 * u; ctx.fillStyle = '#2e8b57'; rr(ctx, bx - 60 * u, bby - 50 * u, 120 * u, 110 * u, 10 * u); ctx.fill(); text(ctx, '♻', bx, bby + 6 * u, 64 * u, { col: '#fff', font: 'DejaVu Sans' });
};

S.politics = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#1a1410', '#0b0806');
  const tvW = Math.min(W * 0.62, 1100 * u), tvH = tvW * 0.6, tx = W / 2 - tvW / 2, ty = H * 0.08;
  ctx.fillStyle = '#2a2a30'; rr(ctx, tx - 24 * u, ty - 24 * u, tvW + 48 * u, tvH + 48 * u, 24 * u); ctx.fill();
  ctx.save(); rr(ctx, tx, ty, tvW, tvH, 10 * u); ctx.clip();
  bg(ctx, W, H, '#5d6b77', '#3c4a40'); ctx.fillStyle = '#4c6b3a'; ctx.fillRect(tx, ty + tvH * 0.62, tvW, tvH);
  ctx.strokeStyle = 'rgba(200,220,240,0.5)'; ctx.lineWidth = 2; const r = rng(5); for (let i = 0; i < 90; i++) { const x = tx + r() * tvW, y = ty + ((r() * tvH + lt * 600) % tvH); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 4, y + 16); ctx.stroke(); }
  const tug = Math.sin(lt * 3) * 18 * u; const gy = ty + tvH * 0.8;
  const pol = (x, flip, col) => { ctx.save(); ctx.translate(x, gy); ctx.scale(flip * u * 0.8, u * 0.8); ctx.fillStyle = col; rr(ctx, -30, -150, 60, 110, 20); ctx.fill(); ctx.fillStyle = '#f0d0b0'; ctx.beginPath(); ctx.arc(0, -180, 32, 0, TAU); ctx.fill(); ctx.fillStyle = '#c00'; ctx.fillRect(-5, -140, 10, 50); ctx.strokeStyle = '#222'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(-14, -40); ctx.lineTo(-24, 0); ctx.moveTo(14, -40); ctx.lineTo(24, 0); ctx.stroke(); ctx.strokeStyle = col; ctx.beginPath(); ctx.moveTo(20, -120); ctx.lineTo(80, -110); ctx.stroke(); ctx.restore(); };
  pol(W / 2 - 160 * u + tug, 1, '#2d3a5a'); pol(W / 2 + 160 * u + tug, -1, '#4a2d2d');
  ctx.fillStyle = '#efe3c0'; ctx.save(); ctx.translate(W / 2 + tug, gy - 95 * u); ctx.rotate(Math.sin(lt * 3) * 0.05); ctx.fillRect(-60 * u, -40 * u, 120 * u, 80 * u); ctx.strokeStyle = '#a77'; ctx.lineWidth = 3; ctx.strokeRect(-40 * u, -20 * u, 50 * u, 30 * u); ctx.restore();
  ctx.restore();
  // calendar
  const flip = Math.floor(seg(p, 0.1, 0.55) * 6); const days = ['FRIDAY', 'SATURDAY', 'SUNDAY', 'MONDAY', 'TUESDAY', 'TUESDAY', 'TUESDAY'];
  const cx = W - 200 * u, cy = H * 0.15; ctx.fillStyle = '#fff'; rr(ctx, cx - 120 * u, cy, 240 * u, 170 * u, 12 * u); ctx.fill(); ctx.fillStyle = '#d33'; rr(ctx, cx - 120 * u, cy, 240 * u, 50 * u, 12 * u); ctx.fill();
  text(ctx, days[flip], cx, cy + 25 * u, 30 * u, { col: '#fff', weight: 900 }); text(ctx, 'random', cx, cy + 110 * u, 44 * u, { col: C.ink, weight: 700, rot: -0.05 });
  dial(ctx, W * 0.14, H * 0.86, 0.6 * u, { t: lt, expr: 'happy', look: 1, armL: 1.3, armR: -1.3, still: true });
  popcorn(ctx, W * 0.14 + 60 * u, H * 0.86 - 150 * u, 0.8 * u);
  vignette(ctx, W, H);
};

S.blank = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#14171c', '#08090b'); floor(ctx, W, H, H * 0.82, '#0e1013');
  slop(ctx, W * 0.5, H * 0.82, 0.9 * u, T, { armL: 1.2, armR: 1.2 });
  ctx.fillStyle = '#3b2a1e'; ctx.beginPath(); ctx.moveTo(W / 2 - 170 * u, H * 0.55); ctx.lineTo(W / 2 + 170 * u, H * 0.55); ctx.lineTo(W / 2 + 130 * u, H * 0.84); ctx.lineTo(W / 2 - 130 * u, H * 0.84); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.save(); ctx.translate(W / 2, H * 0.53); ctx.rotate(-0.03); ctx.fillRect(-90 * u, -16 * u, 180 * u, 26 * u); ctx.restore();
  const sp = Math.floor(lt * 2) % 4; if (p < 0.65) text(ctx, '.'.repeat(sp), W / 2, H * 0.12, 90 * u, { col: '#8a97a4', font: 'Arial' });
  const big = seg(p, 0.65, 0.7);
  if (big > 0) { ctx.fillStyle = `rgba(0,0,0,${0.6 * big})`; ctx.fillRect(0, 0, W, H); text(ctx, "IT DOESN'T.", W / 2, H * 0.45, 170 * u * back(big), { col: '#fff', weight: 900, rot: -0.04 }); }
  const spot = ctx.createRadialGradient(W / 2, H * 0.4, 50 * u, W / 2, H * 0.5, 700 * u); spot.addColorStop(0, 'rgba(0,0,0,0)'); spot.addColorStop(1, 'rgba(0,0,0,0.75)'); ctx.fillStyle = spot; ctx.fillRect(0, 0, W, H);
};

function studio(ctx, W, H, u, warm = 1) {
  bg(ctx, W, H, warm ? '#f3e7cf' : '#c9cfd6', warm ? '#e7d3ae' : '#aab3bd'); floor(ctx, W, H, H * 0.8, warm ? '#c79e6b' : '#8e959c');
  ctx.fillStyle = 'rgba(255,255,255,0.5)'; rr(ctx, W * 0.08, H * 0.12, 320 * u, 240 * u, 10); ctx.fill();
  ctx.fillStyle = '#2f7f7a'; ctx.beginPath(); ctx.arc(W * 0.92, H * 0.72, 40 * u, 0, TAU); ctx.fill(); ctx.fillStyle = '#8a5a3c'; ctx.fillRect(W * 0.92 - 26 * u, H * 0.72, 52 * u, 70 * u);
}
function desk(ctx, W, H, u, x) { ctx.fillStyle = '#7a5232'; ctx.fillRect(x - 260 * u, H * 0.64, 520 * u, 24 * u); ctx.fillRect(x - 240 * u, H * 0.64, 18 * u, H * 0.16); ctx.fillRect(x + 222 * u, H * 0.64, 18 * u, H * 0.16); ctx.fillStyle = '#26282d'; rr(ctx, x - 40 * u, H * 0.47, 230 * u, 140 * u, 10); ctx.fill(); ctx.fillStyle = '#9fe3d6'; rr(ctx, x - 30 * u, H * 0.47 + 10 * u, 210 * u, 120 * u, 6); ctx.fill(); ctx.fillStyle = '#26282d'; ctx.fillRect(x + 66 * u, H * 0.6, 18 * u, 40 * u); }

S.helper = (ctx, W, H, u, lt, d, p, T) => {
  studio(ctx, W, H, u); desk(ctx, W, H, u, W * 0.45);
  dial(ctx, W * 0.38, H * 0.82, 0.9 * u, { t: lt, expr: p > 0.75 ? 'happy' : 'neutral', look: 1, armR: p > 0.72 ? -1.5 : -0.9, armL: 0.9 });
  const sx = lerp(W * 0.85, W * 0.62, ease(seg(p, 0, 0.35)));
  slop(ctx, sx, H * 0.82, 0.55 * u, T, { armL: p > 0.72 ? 1.5 : 0.8, look: -1 });
  if (p < 0.6) { ctx.fillStyle = '#fff'; rr(ctx, sx - 70 * u, H * 0.82 - 190 * u, 34 * u, 40 * u, 6); ctx.fill(); ctx.fillStyle = '#6b3e1f'; ctx.fillRect(sx - 66 * u, H * 0.82 - 186 * u, 26 * u, 8 * u); }
  for (let i = 0; i < 4; i++) { const k = seg(p, 0.3 + i * 0.08, 0.4 + i * 0.08); ctx.fillStyle = ['#f6f6f6', '#ffe9a8', '#cdeffd', '#f6f6f6'][i]; ctx.fillRect(lerp(W * 0.25 + i * 30 * u, W * 0.55, k), lerp(H * 0.6 - i * 10 * u, H * 0.62 - i * 6 * u, k), 90 * u, 14 * u); }
  const bump = seg(p, 0.76, 0.86); if (bump > 0 && bump < 1) { ctx.strokeStyle = '#ffb300'; ctx.lineWidth = 5 * u; const bx = (W * 0.38 + sx) / 2, byy = H * 0.82 - 230 * u; for (let i = 0; i < 8; i++) { const a = i * TAU / 8, r0 = 30 * u * bump, r1 = 80 * u * bump; ctx.beginPath(); ctx.moveTo(bx + Math.cos(a) * r0, byy + Math.sin(a) * r0); ctx.lineTo(bx + Math.cos(a) * r1, byy + Math.sin(a) * r1); ctx.stroke(); } }
};

S.takeover = (ctx, W, H, u, lt, d, p, T) => {
  const ph = p < 0.33 ? 0 : p < 0.66 ? 1 : 2;
  studio(ctx, W, H, u, 1 - ph * 0.4); desk(ctx, W, H, u, W * 0.4);
  if (ph === 0) { dial(ctx, W * 0.72, H * 0.84, 0.85 * u, { t: lt, expr: 'sus', look: -1 }); slop(ctx, W * 0.36, H * 0.82, 0.8 * u, T, { armL: 1.7 + Math.sin(T * 18) * 0.1, armR: 1.7 + Math.cos(T * 18) * 0.1 }); }
  if (ph === 1) { dial(ctx, W * 0.82, H * 0.84, 0.85 * u, { t: lt, expr: 'shock', look: -1 }); slop(ctx, W * 0.55, H * 0.82, 0.8 * u, T, { armL: 2.2, armR: 2.2, look: 1 }); ctx.fillStyle = '#1d1f24'; rr(ctx, W * 0.55 - 60 * u, H * 0.82 - 330 * u, 120 * u, 80 * u, 10); ctx.fill(); ctx.fillStyle = '#333'; ctx.beginPath(); ctx.arc(W * 0.55, H * 0.82 - 290 * u, 26 * u, 0, TAU); ctx.fill(); ctx.fillStyle = '#e33'; ctx.beginPath(); ctx.arc(W * 0.55 + 44 * u, H * 0.82 - 318 * u, 6 * u, 0, TAU); ctx.fill(); }
  if (ph === 2) {
    ctx.fillStyle = '#7a5232'; rr(ctx, W * 0.4 - 60 * u, H * 0.68, 120 * u, 20 * u, 6); ctx.fill(); slop(ctx, W * 0.4, H * 0.8, 0.8 * u, T, { armL: 1.6, armR: 1.6 });
    // window with Dial outside
    const wx = W * 0.7, wy = H * 0.2, ww = 380 * u, wh = 420 * u; ctx.fillStyle = '#7fa6c9'; ctx.fillRect(wx, wy, ww, wh);
    ctx.save(); ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip(); bg(ctx, W, H, '#7fa6c9', '#5d7f9c'); dial(ctx, wx + ww / 2, wy + wh + 60 * u, 0.85 * u, { t: lt, expr: 'sad', look: -1 }); ctx.fillStyle = 'rgba(255,255,255,0.15)'; ctx.fillRect(wx, wy, ww, wh); ctx.restore();
    ctx.strokeStyle = '#efe6d2'; ctx.lineWidth = 14 * u; ctx.strokeRect(wx, wy, ww, wh); ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh); ctx.moveTo(wx, wy + wh / 2); ctx.lineTo(wx + ww, wy + wh / 2); ctx.stroke();
  }
};

S.city = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#8d98a3', '#5b636b'); const r = rng(21);
  for (let layer = 0; layer < 2; layer++) { ctx.fillStyle = layer ? '#3f464d' : '#6c757e'; let x = -20; while (x < W) { const w = (80 + r() * 140) * u, h = (layer ? 200 : 300) * u + r() * 320 * u; ctx.fillRect(x, H * 0.78 - h, w, h); if (layer) { ctx.fillStyle = 'rgba(166,255,61,0.25)'; for (let yy = H * 0.78 - h + 20 * u; yy < H * 0.76; yy += 40 * u) for (let xx = x + 12 * u; xx < x + w - 20 * u; xx += 30 * u) if (r() < 0.4) ctx.fillRect(xx, yy, 12 * u, 18 * u); ctx.fillStyle = '#3f464d'; } x += w + 8 * u; } }
  floor(ctx, W, H, H * 0.78, '#30353a');
  for (let i = 0; i < 9; i++) { const sp = 40 * u * (0.6 + hash(i)), dir = i % 2 ? 1 : -1; const x = ((hash(i + 9) * W + dir * T * sp) % (W + 200) + W + 200) % (W + 200) - 100; slop(ctx, x, H * 0.8 + (i % 3) * 30 * u, (0.16 + (i % 3) * 0.03) * u, T, { ph: i }); }
  const z = 1 - 0.15 * ease(p); dial(ctx, W / 2, H * 0.9, 0.38 * u * z, { t: lt, expr: 'sad', still: true });
  vignette(ctx, W, H, 0.6);
};

S.turn = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#20252b', '#0c0f12'); floor(ctx, W, H, H * 0.82, '#15191d');
  const n = W > H ? 5 : 3; for (let i = 0; i < n; i++) { const k = ease(seg(p, 0.15 + i * 0.07, 0.35 + i * 0.07)); slop(ctx, W * 0.15 + i * (W * 0.62 / (n - 1)), H * 0.82, 0.62 * u, T, { look: lerp(0, 1, k), tilt: 0.12 * k, glow: k, still: true }); }
  dial(ctx, W * 0.9, H * 0.86, 0.7 * u, { t: lt, expr: p > 0.5 ? 'shock' : 'neutral', look: -1 });
  vignette(ctx, W, H, 0.7);
};

S.backout = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#20252b', '#0c0f12'); floor(ctx, W, H, H * 0.82, '#15191d');
  const n = W > H ? 5 : 3; for (let i = 0; i < n; i++) slop(ctx, W * 0.3 + i * (W * 0.6 / (n - 1)), H * 0.82, 0.62 * u, T, { look: -1, tilt: -0.1, glow: 1, still: true });
  dial(ctx, lerp(W * 0.18, -W * 0.15, ease(seg(p, 0.15, 0.95))), H * 0.86, 0.7 * u, { t: lt, expr: 'flat', look: 1, walk: true, flip: false });
  vignette(ctx, W, H, 0.7);
};

function stadium(ctx, W, H, u, T, opts = {}) {
  bg(ctx, W, H, '#05070b', '#0a0d12');
  const lights = opts.lights ?? 1; const nL = 6;
  for (let i = 0; i < nL; i++) { const on = lights * nL > i; const x = W * (0.1 + i * 0.16); ctx.fillStyle = on ? '#fffbe0' : '#222'; ctx.beginPath(); ctx.arc(x, 50 * u, 18 * u, 0, TAU); ctx.fill(); if (on) { const g = ctx.createRadialGradient(x, 50 * u, 5, x, 50 * u, 500 * u); g.addColorStop(0, 'rgba(255,250,220,0.25)'); g.addColorStop(1, 'rgba(255,250,220,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); } }
  if (opts.screen !== false) { const sw = Math.min(W * 0.5, 900 * u), sh = sw * 0.5; ctx.fillStyle = '#111'; ctx.fillRect(W / 2 - sw / 2 - 12 * u, H * 0.08 - 12 * u, sw + 24 * u, sh + 24 * u); ctx.fillStyle = '#9fb2c0'; ctx.fillRect(W / 2 - sw / 2, H * 0.08, sw, sh); ctx.save(); ctx.beginPath(); ctx.rect(W / 2 - sw / 2, H * 0.08, sw, sh); ctx.clip(); slop(ctx, W / 2, H * 0.08 + sh * 1.25, sh / 380, T, { headOnly: false, noShadow: true, glow: 0.8 }); ctx.restore(); }
  const rows = 6; for (let r = 0; r < rows; r++) { const y = H * 0.55 + r * 70 * u; ctx.fillStyle = `hsl(210,10%,${12 + r * 3}%)`; ctx.fillRect(0, y + 20 * u, W, 50 * u); const sp = 70 * u; for (let x = (r % 2) * sp / 2; x < W; x += sp) { if (opts.crowd !== false) slop(ctx, x, y + 120 * u, 0.36 * u, T, { headOnly: true, noShadow: true, ph: x + r, glow: 0.6 }); else { ctx.fillStyle = '#273039'; rr(ctx, x - 22 * u, y - 4 * u, 44 * u, 30 * u, 6); ctx.fill(); } } }
}

S.stadium = (ctx, W, H, u, lt, d, p, T) => { ctx.save(); const z = lerp(2.2, 1, ease(seg(p, 0, 0.8))); ctx.translate(W / 2, H * 0.3); ctx.scale(z, z); ctx.translate(-W / 2, -H * 0.3); stadium(ctx, W, H, u, T); ctx.restore(); vignette(ctx, W, H); };

S.comments = (ctx, W, H, u, lt, d, p, T) => {
  bg(ctx, W, H, '#0e1116', '#0e1116'); const n = W > H ? 3 : 1, pw = Math.min(360 * u, W / n - 60 * u), phh = pw * 1.9;
  for (let i = 0; i < n; i++) {
    const x = W / 2 + (i - (n - 1) / 2) * (pw + 60 * u) - pw / 2, y = H / 2 - phh / 2 + (W > H ? 0 : -60 * u);
    ctx.fillStyle = '#000'; rr(ctx, x - 12 * u, y - 12 * u, pw + 24 * u, phh + 24 * u, 40 * u); ctx.fill(); ctx.fillStyle = '#16191f'; rr(ctx, x, y, pw, phh, 30 * u); ctx.fill();
    ctx.save(); rr(ctx, x, y, pw, phh, 30 * u); ctx.clip(); const off = (T * 90 * u + i * 50 * u) % (110 * u);
    for (let k = -1; k < 12; k++) bubble(ctx, x + 14 * u, y + 90 * u + k * 110 * u - off, pw - 28 * u, 80 * u, ['Great video!!', 'So true!!', 'Amazing content!', 'Great video!!'][(k + i + 40) % 4], T + k);
    ctx.restore();
  }
  const likes = Math.floor(1000 + Math.pow(p, 2) * 4999000); ctx.fillStyle = 'rgba(0,0,0,0.65)'; rr(ctx, W / 2 - 260 * u, 20 * u, 520 * u, 90 * u, 45 * u); ctx.fill();
  text(ctx, '♥ ' + likes.toLocaleString('en-US'), W / 2, 65 * u, 50 * u, { col: '#ff4d6d', weight: 900, font: 'DejaVu Sans' });
};

S.alone = (ctx, W, H, u, lt, d, p, T) => { stadium(ctx, W, H, u, T, { crowd: false, screen: false, lights: 0.5 }); dial(ctx, W * 0.5, H * 0.55 + 4 * 70 * u + 50 * u, 0.42 * u, { t: lt, expr: Math.floor(lt * 6) % 5 === 0 ? 'static' : 'sad', still: true, armL: 0.6, armR: -0.6 }); vignette(ctx, W, H, 0.8); };

S.lightsOut = (ctx, W, H, u, lt, d, p, T) => { stadium(ctx, W, H, u, T, { crowd: false, screen: false, lights: 0.5 * (1 - seg(p, 0.05, 0.85)) }); dial(ctx, W * 0.5, H * 0.55 + 4 * 70 * u + 50 * u, 0.42 * u, { t: lt, expr: 'sad', still: true }); ctx.fillStyle = `rgba(0,0,0,${0.85 * seg(p, 0.1, 0.95)})`; ctx.fillRect(0, 0, W, H); };

S.ending = (ctx, W, H, u, lt, d, p, T) => {
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const on = seg(p, 0.15, 0.35);
  if (on > 0) { const fl = on < 1 ? (Math.floor(lt * 24) % 2 ? 1 : 0.3) : 1; const g = ctx.createRadialGradient(W / 2, H * 0.42, 10, W / 2, H * 0.42, 500 * u); g.addColorStop(0, `rgba(80,230,210,${0.25 * fl})`); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); dial(ctx, W / 2, H * 0.72, 0.9 * u, { t: lt, expr: p > 0.45 ? 'happy' : 'neutral', screenOn: fl, still: true }); }
  else dial(ctx, W / 2, H * 0.72, 0.9 * u, { t: lt, expr: 'off', still: true });
  const tp = seg(p, 0.6, 0.72); if (tp > 0) text(ctx, "Comment something a bot wouldn't.", W / 2, H * 0.14, Math.min(56 * u, W / 18), { col: '#fff', weight: 800, alpha: tp });
};

// ---------- timelines ----------
// [scene, seconds, caption]. Adjust seconds to match your recorded VO.
const LONG = [
  ['bedroom', 10, 'The internet was a place for people to escape the real world. So when did we start trying to escape the internet?'],
  ['phone', 4.5, "At least we're interacting with other people, right?"],
  ['crack', 6, 'Well… not really. Take a look at this.'],
  ['money', 10, '117 million dollars generated in a year. On YouTube alone.'],
  ['pieFall', 10, "We don't know exactly what YouTube pays out each year, but the data puts it around 25 billion."],
  ['slice', 8, "Less than one percent may not seem like a lot. But the amount they're making isn't really the issue."],
  ['feed', 10, "Around one in five videos you're being shown is likely AI. And most of that is slop."],
  ['conveyor', 10, "Regurgitated garbage isn't the same as recycling."],
  ['politics', 17, "You open YouTube looking for a really interesting video about corrupt politicians fighting over land they don't own, somewhere they don't live… on a random Tuesday."],
  ['blank', 10, "What does an AI really know about that? Here's the answer. It doesn't."],
  ['helper', 15, "Don't get me wrong. I have a small business. I use AI daily. I'm not against it."],
  ['takeover', 15, "The issue is when it does all the work. End to end. What's the point of making content you didn't put any effort into?"],
  ['city', 15, 'If a robot could do every task for us, what would our purpose be? Why would we even need to exist?'],
  ['turn', 10, "Wouldn't they be better off building their own society, without anyone telling them what to do?"],
  ['backout', 10, 'But them trying to escape our reality is probably an issue for another generation. Hopefully.'],
  ['stadium', 10, "Here's the thing. They're also the ones consuming the content."],
  ['comments', 15, "They're making content for themselves — to watch, enjoy, and comment on each other's posts."],
  ['alone', 5, 'Welcome to the internet.'],
  ['lightsOut', 5, "It's dying."],
  ['ending', 10, 'Can it be saved?'],
];
const SHORT = [
  ['bedroom', 6, 'The internet was a place to escape the real world. When did we start trying to escape the internet?'],
  ['crack', 4, "At least we're talking to real people, right? Not really."],
  ['money', 6, '117 million dollars a year. On YouTube alone.'],
  ['feed', 6, "One in five videos you're shown is likely AI. Most of it is slop."],
  ['conveyor', 5, "Regurgitated garbage isn't recycling."],
  ['blank', 6, "What does an AI know about anything? It doesn't."],
  ['stadium', 5, "And they're the ones watching it."],
  ['comments', 5, 'Making content for each other. Commenting on each other.'],
  ['lightsOut', 3, 'Welcome to the internet. It\u2019s dying.'],
  ['ending', 5, 'Can it be saved?'],
];

let grain;
function render(ctx, W, H, t, timeline, opt = {}) {
  const u = Math.min(W, H) / 1080; let acc = 0, i = 0;
  while (i < timeline.length - 1 && t >= acc + timeline[i][1]) { acc += timeline[i][1]; i++; }
  const [name, d, cap] = timeline[i]; const lt = t - acc;
  ctx.save(); S[name](ctx, W, H, u, lt, d, clamp(lt / d), t); ctx.restore();
  if (!grain) { grain = document.createElement('canvas'); grain.width = grain.height = 256; const g = grain.getContext('2d'); const id = g.createImageData(256, 256); for (let k = 0; k < id.data.length; k += 4) { const v = Math.random() * 255; id.data[k] = id.data[k + 1] = id.data[k + 2] = v; id.data[k + 3] = 18; } g.putImageData(id, 0, 0); }
  ctx.save(); const pat = ctx.createPattern(grain, 'repeat'); ctx.translate(Math.floor(hash(Math.floor(t * 12)) * 256), Math.floor(hash(Math.floor(t * 12) + 1) * 256)); ctx.fillStyle = pat; ctx.fillRect(-256, -256, W + 512, H + 512); ctx.restore();
  // short hard-cut flash at scene starts
  if (lt < 0.08 && i > 0) { ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(0, 0, W, H); }
  return { cap, u };
}

function drawCaption(ctx, W, H, u, cap) {
  if (!cap) return; const size = Math.min(44 * u, W / 24); ctx.save(); ctx.font = `800 ${size}px Inter Display, Inter, sans-serif`;
  const maxW = W * (W > H ? 0.78 : 0.86); const words = cap.split(' '); const lines = []; let cur = '';
  for (const w of words) { const tst = cur ? cur + ' ' + w : w; if (ctx.measureText(tst).width > maxW && cur) { lines.push(cur); cur = w; } else cur = tst; } lines.push(cur);
  const lh = size * 1.25, by = (W > H ? H - 70 * u : H * 0.93) - (lines.length - 1) * lh;
  lines.forEach((l, k) => text(ctx, l, W / 2, by + k * lh, size, { stroke: '#000', strokeW: size * 0.22, col: '#fff', weight: 800 }));
  ctx.restore();
}

window.VIDEO = { render, drawCaption, LONG, SHORT };
