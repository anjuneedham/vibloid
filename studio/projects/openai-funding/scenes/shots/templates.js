// templates.js: parametric shot kinds for the OpenAI funding explainer. Each shot in story/shots.json
// carries {"params": {"k": "<kind>", ...}}. Timings inside a shot use word times when the words exist,
// otherwise even spacing, so the picture still works when the real voiceover is re-timed.
import { E, V, S, registerShot, mood, layer, blurLayer, veil, backdrop, ease, prog, clamp, lerp, wordTime, seg, circle, ring, rr, poly, glow, alpha, shade, mix, text, measure, FONTS, linGrad } from '/engine/core.js';
import { drawFigure, POSES, posesAt, breathe, walkPose, bigFace } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';
import * as UI from '/engine/ui2d.js';
import { SETS } from '../sets/sets.js';
import { OUT } from '../cast.js';

const RED = '#ff4d5e';
const col = (c) => { const u = S().ui; return ({ good: u.good, gold: u.gold, red: RED, blue: u.blueprint, cream: u.cream, accent: u.accent })[c] || c || u.gold; };
const tw = (info, words, fb) => { for (const w of words || []) { if (typeof w === 'number') return w; const x = wordTime(w, info.shot.start); if (x != null && x <= info.shot.end) return Math.max(0.1, x - info.shot.start); } return fb; };
const stepOf = (info, n) => Math.min(1.1, Math.max(0.35, (info.dur - 0.9) / Math.max(1, n)));
const fit = (g, str, size, maxW, font = FONTS.title, weight = 700) => Math.min(size, maxW / Math.max(1, measure(g, str, size, font, weight) / size));
const camMove = (kind, t, dur) => {
  const k = ease.inOut(t / dur);
  switch (kind) {
    case 'pull': return { z: 1.09 - 0.08 * k };
    case 'left': return { z: 1.04, x: 40 - 80 * k };
    case 'right': return { z: 1.04, x: -40 + 80 * k };
    case 'roll': return { z: 1 + 0.05 * k, r: 0.012 * Math.sin(t * 0.8) };
    default: return { z: 1 + 0.07 * k, x: -14 * k };
  }
};

// ---------- shared overlays ----------
function srcChip(g, t, str) {
  const a = ease.out(prog(t, 0.7, 1.1)); if (a <= 0 || !str) return;
  const sz = V(26, 30), x = V(70, 50), y = E.H - V(120, 300);
  g.save(); g.globalAlpha *= a; const w = measure(g, str, sz, FONTS.ui, 800) + 40;
  rr(g, x, y - sz * 0.95, w, sz * 1.9, sz * 0.95); g.fillStyle = 'rgba(6,10,20,.82)'; g.fill(); g.strokeStyle = alpha(S().ui.cream, 0.28); g.lineWidth = 2; g.stroke();
  text(g, str, x + 20, y, { size: sz, font: FONTS.ui, weight: 800, color: S().ui.cream, align: 'left' }); g.restore();
}
function stamp(g, t, o) {
  const { str, color = 'red', at = 0.5, x = E.W / 2, y = E.H * 0.5, size = V(110, 84), rot = -0.09 } = o;
  const k = ease.outBack(prog(t, at, at + 0.3)); if (k <= 0) return;
  const c = col(color); g.save(); g.translate(x, y); g.rotate(rot); const sc = 1.35 - 0.35 * k; g.scale(sc, sc); g.globalAlpha *= clamp(k * 1.6);
  const sz = fit(g, str, size, E.W * 0.8, FONTS.title, 700), w = measure(g, str, sz, FONTS.title, 700) + sz * 0.8, h = sz * 1.5;
  rr(g, -w / 2, -h / 2, w, h, 14); g.fillStyle = 'rgba(8,10,18,.72)'; g.fill(); g.strokeStyle = c; g.lineWidth = 8; g.stroke();
  text(g, str, 0, 4, { size: sz, color: c, spacing: 4, glow: 16, glowColor: alpha(c, 0.5) }); g.restore();
}
function finish(g, t, info, p) {
  if (p.callout) { const c = p.callout; UI.callout(g, t, { at: [E.W * c.at[0], E.H * c.at[1]], to: [E.W * c.to[0], E.H * c.to[1]], str: c.str, start: c.start ?? 0.6 }); }
  if (p.stamp) { const st = typeof p.stamp === 'string' ? { str: p.stamp } : p.stamp; stamp(g, t, { ...st, y: st.y != null ? E.H * st.y : undefined, at: tw(info, st.atw, st.at ?? Math.min(info.dur * 0.5, 1.3)) }); }
  if (p.src) srcChip(g, t, p.src);
}
function bgVoid(g, t, o = {}) {
  const M = mood(o.mood || 'void'), u = S().ui; backdrop(g, M.sky);
  g.strokeStyle = alpha(u.blueprint, 0.05); g.lineWidth = 1; const d = (t * 8) % 80;
  for (let x = -80 + d; x < E.W + 80; x += 80) seg(g, [[x, -10], [x, E.H + 10]], 1, g.strokeStyle);
  for (let y = -80 + d; y < E.H + 80; y += 80) seg(g, [[-10, y], [E.W + 10, y]], 1, g.strokeStyle);
  glow(g, E.W * 0.5 + Math.sin(t * 0.4) * 220, E.H * 0.5, 900, u.blueprint, 0.06); FX.dust(g, t, { count: 26, a: 0.3 });
  return M;
}
const zoomed = (g, t, info, fn, amt = 0.03) => { const s = 1 + amt * ease.inOut(t / info.dur); g.save(); g.translate(E.W / 2, E.H / 2); g.scale(s, s); g.translate(-E.W / 2, -E.H / 2); fn(); g.restore(); };

// ---------- scene: a set with 0-4 figures ----------
function scene(g, t, info, p) {
  const cam = camMove(p.cam, t, info.dur), setf = SETS[p.set || 'office'];
  const { GY, M } = setf(g, t, cam, { mood: p.mood, chart: p.chart, door: typeof p.door === 'number' ? p.door : (p.doorAnim ? 0.1 + 0.9 * ease.inOut(prog(t, 0.5, info.dur - 0.5)) : 0.25), rain: p.rain, lit: p.lit });
  layer(g, cam, 1, (g) => (p.cast || []).forEach((c, i) => {
    const s = (c.s ?? 1) * V(1.35, 1.5); let x = E.W * c.x, f = c.f ?? 1, pose;
    if (c.walk) { const u = clamp(t / info.dur); x = E.W * lerp(c.walk[0], c.walk[1], u); f = c.walk[1] >= c.walk[0] ? 1 : -1; pose = walkPose(t * Math.PI * 2 * 0.9 + i); }
    else { const pp = c.pose || 'stand'; pose = typeof pp === 'string' ? POSES[pp] : posesAt(t, pp.map(([tt, n]) => [tt, POSES[n]])); pose = breathe(pose, t, 1, i + 2); }
    drawFigure(g, { x, y: GY, s, facing: f, outfit: OUT[c.w || 'EXTRA'], pose, expr: c.e || 'neutral', rim: { color: M.rim, dir: [0, -1], w: 4.5 }, blink: (t + i * 0.7) % 3.3 > 3.2, prop: c.prop ? { type: c.prop } : undefined });
  }));
  FX.dust(g, t, { count: 30 }); finish(g, t, info, p);
}

// ---------- face: giant close-up over a blurred set ----------
function face(g, t, info, p) {
  const cam = camMove('push', t, info.dur), setf = SETS[p.set || 'office'], M = mood(p.mood || 'interiorCool');
  blurLayer(g, 12, (g) => setf(g, t, cam, { mood: p.mood, chart: p.chart }));
  veil(g, '#000', 0.38);
  const k = ease.inOut(t / info.dur), r = V(300, 330) * (1 + 0.05 * k), ex = p.expr || 'neutral';
  const ex2 = p.expr2 && t > info.dur * 0.5 ? p.expr2 : ex;
  bigFace(g, E.W / 2 + (p.dx || 0), E.H * 0.64, r, { outfit: OUT[p.w || 'HOST'], expr: ex2, blink: t % 3.4 > 3.3, look: p.look, rimColor: M.rim, rimSide: p.side ?? -1 });
  FX.dust(g, t, { count: 24 }); finish(g, t, info, p);
}

// ---------- stat: one big counting number ----------
function statNum(g, t, info, o, cx, cy, scale = 1) {
  const c = col(o.color), t0 = tw(info, o.at, 0.35), k = ease.out(prog(t, t0, t0 + 0.9)), v = o.val * k;
  const str = (o.pre || '') + v.toFixed(o.dec || 0) + (o.suf || ''), big = V(230, 190) * scale, maxW = E.W * (o.wide || 0.86);
  const sz = fit(g, (o.pre || '') + o.val.toFixed(o.dec || 0) + (o.suf || ''), big, maxW, FONTS.ui, 900);
  const a = ease.out(prog(t, t0 - 0.2, t0 + 0.2));
  if (o.label) text(g, o.label, cx, cy - sz * 0.85, { size: fit(g, o.label, V(52, 46) * scale, maxW, FONTS.ui, 900), color: S().ui.cream, font: FONTS.ui, weight: 900, spacing: 3, alpha: a });
  glow(g, cx, cy, sz * 2.2, c, 0.12 * a);
  text(g, str, cx, cy, { size: sz, color: c, font: FONTS.ui, weight: 900, glow: 34, glowColor: alpha(c, 0.55), alpha: a });
  if (o.sub) text(g, o.sub, cx, cy + sz * 0.82, { size: fit(g, o.sub, V(40, 38) * scale, maxW, FONTS.ui, 800), color: alpha(S().ui.cream, 0.8), font: FONTS.ui, weight: 800, spacing: 2, alpha: clamp(a * 1.3 - 0.2) });
}
function stat(g, t, info, p) { bgVoid(g, t); zoomed(g, t, info, () => statNum(g, t, info, p, E.W / 2, E.H * 0.5)); finish(g, t, info, p); }
function stat2(g, t, info, p) {
  bgVoid(g, t); if (p.head) text(g, p.head, E.W / 2, E.H * V(0.15, 0.1), { size: V(48, 44), color: S().ui.gold, font: FONTS.ui, weight: 900, spacing: 4, glow: 14, glowColor: alpha(S().ui.gold, 0.5) });
  zoomed(g, t, info, () => {
    if (E.vertical) { statNum(g, t, info, { ...p.a, wide: 0.9 }, E.W / 2, E.H * 0.34, 0.8); statNum(g, t, info, { ...p.b, wide: 0.9 }, E.W / 2, E.H * 0.7, 0.8); }
    else { statNum(g, t, info, { ...p.a, wide: 0.42 }, E.W * 0.27, E.H * 0.52, 0.72); statNum(g, t, info, { ...p.b, wide: 0.42 }, E.W * 0.73, E.H * 0.52, 0.72); }
  }, 0.02);
  finish(g, t, info, p);
}

// ---------- bars: labelled horizontal bars ----------
function bars(g, t, info, p) {
  bgVoid(g, t); const rows = p.rows, n = rows.length, max = p.max || Math.max(...rows.map((r) => r.val || 1)), u = S().ui;
  const x0 = E.W * V(0.12, 0.08), x1 = E.W * V(0.88, 0.92), rowH = V(190, 230), y0 = E.H * 0.5 - (n * rowH) / 2 + rowH * 0.5;
  if (p.head) text(g, p.head, E.W / 2, E.H * V(0.13, 0.1), { size: V(46, 42), color: u.cream, font: FONTS.ui, weight: 900, spacing: 3 });
  zoomed(g, t, info, () => rows.forEach((r, i) => {
    const ts = r.t ?? tw(info, r.at, 0.4 + i * stepOf(info, n)), k = ease.out(prog(t, ts, ts + 0.9)), y = y0 + i * rowH, c = col(r.color);
    const stAt = r.strike ? tw(info, r.strikeAt, info.dur * 0.6) : 1e9, struck = t > stAt, al = struck ? 0.45 : 1;
    g.save(); g.globalAlpha *= al * clamp(k * 3);
    text(g, r.label, x0, y - 62, { size: V(38, 36), color: u.cream, font: FONTS.ui, weight: 900, align: 'left', spacing: 2 });
    rr(g, x0, y - 28, x1 - x0, 56, 28); g.fillStyle = alpha(c, 0.1); g.fill();
    const w = Math.max(56, (x1 - x0) * (r.val / max) * k);
    if (r.outline) { rr(g, x0, y - 28, w, 56, 28); g.strokeStyle = c; g.lineWidth = 5; g.setLineDash([16, 12]); g.stroke(); g.setLineDash([]); }
    else { rr(g, x0, y - 28, w, 56, 28); g.fillStyle = c; g.fill(); glow(g, x0 + w, y, 70, c, 0.45); }
    if (r.text && k > 0.25) text(g, r.text, Math.min(x0 + w + 30, x1 - 30), y - (x0 + w + 30 > x1 - 200 ? 70 : 0), { size: V(64, 58), color: c, font: FONTS.ui, weight: 900, align: x0 + w + 30 > x1 - 200 ? 'right' : 'left', glow: 14, glowColor: alpha(c, 0.6), alpha: clamp((k - 0.25) * 3) });
    if (struck) seg(g, [[x0 - 10, y], [x1 + 10, y]], 7, RED);
    g.restore();
  }), 0.02);
  if (p.note) text(g, p.note, E.W / 2, E.H * V(0.88, 0.86), { size: V(28, 28), color: alpha(u.cream, 0.7), font: FONTS.ui, weight: 800, spacing: 1.5, alpha: ease.out(prog(t, 0.8, 1.2)) });
  finish(g, t, info, p);
}

// ---------- gauge: needle vs a target tick ----------
function gauge(g, t, info, p) {
  bgVoid(g, t); const u = S().ui, cx = E.W / 2, cy = E.H * V(0.68, 0.6), R = V(400, 380), A0 = Math.PI, A1 = Math.PI * 2, max = 1.2;
  const ang = (v) => A0 + (A1 - A0) * (v / max), t1 = tw(info, p.at, 0.5), k = ease.outBack(prog(t, t1, t1 + 1.4)), v = p.pct * k;
  g.lineCap = 'round'; g.lineWidth = 44; g.strokeStyle = alpha(u.blueprint, 0.14); g.beginPath(); g.arc(cx, cy, R, A0, A1); g.stroke();
  g.strokeStyle = RED; g.beginPath(); g.arc(cx, cy, R, ang(p.pct), ang(1)); g.globalAlpha *= 0.35 * ease.out(prog(t, t1 + 1, t1 + 1.6)); g.stroke(); g.globalAlpha = 1;
  g.strokeStyle = u.good; g.beginPath(); g.arc(cx, cy, R, A0, ang(Math.max(0.001, v))); g.stroke();
  const tx = cx + Math.cos(ang(1)) * R, ty = cy + Math.sin(ang(1)) * R;
  seg(g, [[cx + Math.cos(ang(1)) * (R - 44), cy + Math.sin(ang(1)) * (R - 44)], [cx + Math.cos(ang(1)) * (R + 44), cy + Math.sin(ang(1)) * (R + 44)]], 8, u.gold);
  text(g, p.targetLabel || 'TARGET', tx, ty + 80, { size: V(34, 32), color: u.gold, font: FONTS.ui, weight: 900, spacing: 3 });
  const na = ang(v), nx = cx + Math.cos(na) * (R - 70), ny = cy + Math.sin(na) * (R - 70);
  seg(g, [[cx, cy], [nx, ny]], 10, u.cream); circle(g, cx, cy, 24, u.cream); glow(g, nx, ny, 60, u.cream, 0.5);
  const gap = ease.out(prog(t, t1 + 1.2, t1 + 1.7));
  text(g, p.gapText || '-20%', cx, cy - R * 0.38, { size: V(170, 150), color: RED, font: FONTS.ui, weight: 900, glow: 30, glowColor: alpha(RED, 0.5), alpha: gap });
  text(g, p.label || '', cx, cy + V(150, 140), { size: V(44, 40), color: u.cream, font: FONTS.ui, weight: 900, spacing: 3, alpha: ease.out(prog(t, 0.3, 0.7)) });
  finish(g, t, info, p);
}

// ---------- flow: blueprint node diagram with money packets ----------
const ICONS = {
  money: (g, x, y, r, c) => text(g, '$', x, y + 3, { size: r * 1.5, color: c, font: FONTS.ui, weight: 900 }),
  tower: (g, x, y, r, c) => { g.fillStyle = c; g.fillRect(x - r * 0.3, y - r * 0.7, r * 0.6, r * 1.4); g.fillStyle = 'rgba(0,0,0,.45)'; for (let i = 0; i < 4; i++) g.fillRect(x - r * 0.15, y - r * 0.5 + i * r * 0.3, r * 0.3, r * 0.14); },
  bank: (g, x, y, r, c) => { poly(g, [[x - r * 0.75, y - r * 0.2], [x, y - r * 0.8], [x + r * 0.75, y - r * 0.2]], c); for (const d of [-0.5, 0, 0.5]) g.fillRect(x + d * r - r * 0.09, y - r * 0.1, r * 0.18, r * 0.65); g.fillRect(x - r * 0.8, y + r * 0.6, r * 1.6, r * 0.12); },
  fund: (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.moveTo(x, y); g.arc(x, y, r * 0.7, -Math.PI / 2, Math.PI * 0.9); g.fill(); g.strokeStyle = c; g.lineWidth = 4; g.beginPath(); g.arc(x + 6, y - 6, r * 0.7, Math.PI * 0.9, Math.PI * 1.5); g.stroke(); },
  person: (g, x, y, r, c) => { circle(g, x, y - r * 0.45, r * 0.26, c); g.fillStyle = c; g.beginPath(); g.ellipse(x, y + r * 0.55, r * 0.55, r * 0.5, 0, Math.PI, Math.PI * 2); g.fill(); },
  chip: (g, x, y, r, c) => { g.fillStyle = c; g.fillRect(x - r * 0.45, y - r * 0.45, r * 0.9, r * 0.9); g.fillStyle = 'rgba(0,0,0,.5)'; g.fillRect(x - r * 0.22, y - r * 0.22, r * 0.44, r * 0.44); for (let i = -1; i <= 1; i++) { g.fillStyle = c; g.fillRect(x + i * r * 0.28 - 3, y - r * 0.7, 6, r * 0.25); g.fillRect(x + i * r * 0.28 - 3, y + r * 0.45, 6, r * 0.25); } },
  chart: (g, x, y, r, c) => { seg(g, [[x - r * 0.7, y + r * 0.4], [x - r * 0.2, y - r * 0.1], [x + r * 0.15, y + r * 0.2], [x + r * 0.7, y - r * 0.5]], 7, c); },
  question: (g, x, y, r, c) => text(g, '?', x, y + 3, { size: r * 1.5, color: c, font: FONTS.ui, weight: 900 }),
};
function flow(g, t, info, p) {
  UI.blueprint(g); const nodes = p.nodes, n = nodes.length, u = S().ui, R = V(84, 92), st = stepOf(info, n + (p.edges?.length || n - 1));
  const pos = nodes.map((nd, i) => nd.x != null ? [E.W * nd.x, E.H * nd.y] : E.vertical ? [E.W / 2, E.H * (n === 1 ? 0.5 : 0.2 + 0.6 * i / (n - 1))] : [E.W * (n === 1 ? 0.5 : (n === 2 ? 0.3 : n === 3 ? 0.2 : 0.14) + (n === 2 ? 0.4 : n === 3 ? 0.6 : 0.72) * i / (n - 1)), E.H * 0.46]);
  const tn = nodes.map((nd, i) => tw(info, nd.at, 0.3 + i * st));
  const edges = p.edges || nodes.slice(1).map((_, i) => ({ a: i, b: i + 1 }));
  edges.forEach((e, ei) => {
    const [ax, ay] = pos[e.a], [bx, by] = pos[e.b], te = Math.max(tn[e.b] - 0.1, tn[e.a] + 0.2), c = col(e.c || 'gold'), kk = ease.out(prog(t, te, te + 0.5)); if (kk <= 0) return;
    const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, sx = ax + ux * (R + 12), sy = ay + uy * (R + 12), ex = bx - ux * (R + 12), ey = by - uy * (R + 12);
    g.setLineDash([12, 12]); seg(g, [[sx, sy], [sx + (ex - sx) * kk, sy + (ey - sy) * kk]], 3, alpha(e.brk ? RED : u.blueprint, 0.5)); g.setLineDash([]);
    for (let k = 0; k < 3; k++) { let q = (((t - te) * 0.45 + k / 3) % 1); if (e.brk) q *= 0.55; const px = lerp(sx, ex, q), py = lerp(sy, ey, q); glow(g, px, py, 36, c, 0.8); circle(g, px, py, 8, '#fff8e0'); }
    if (e.brk && t > te + 1.0) { const mx = lerp(sx, ex, 0.62), my = lerp(sy, ey, 0.62), k2 = ease.outBack(prog(t, te + 1.0, te + 1.3)); seg(g, [[mx - 22 * k2, my - 22 * k2], [mx + 22 * k2, my + 22 * k2]], 9, RED); seg(g, [[mx - 22 * k2, my + 22 * k2], [mx + 22 * k2, my - 22 * k2]], 9, RED); }
    if (e.label) text(g, e.label, (sx + ex) / 2, (sy + ey) / 2 - (E.vertical ? 0 : 56), { size: V(34, 34), color: c, font: FONTS.ui, weight: 900, spacing: 2, alpha: kk, align: E.vertical ? 'left' : 'center' });
  });
  nodes.forEach((nd, i) => {
    const [x, y] = pos[i], k = ease.outBack(prog(t, tn[i], tn[i] + 0.45)); if (k <= 0) return; const c = col(nd.c || 'blue');
    g.save(); g.translate(x, y); g.scale(k, k); ring(g, 0, 0, R, 5, c); circle(g, 0, 0, R - 6, alpha(c, 0.1)); glow(g, 0, 0, R * 1.7, c, 0.18); (ICONS[nd.ic] || ICONS.money)(g, 0, 0, R * 0.62, c); g.restore();
    text(g, nd.l, x, y + R + V(52, 56), { size: fit(g, nd.l, V(40, 38), E.W * 0.74 / Math.max(2, n), FONTS.ui, 900), color: u.cream, font: FONTS.ui, weight: 900, spacing: 2, alpha: clamp(k), align: 'center' });
    if (nd.sub) text(g, nd.sub, x, y + R + V(98, 100), { size: fit(g, nd.sub, V(28, 28), E.W * 0.74 / Math.max(2, n), FONTS.ui, 800), color: alpha(u.cream, 0.65), font: FONTS.ui, weight: 800, alpha: clamp(k) });
  });
  finish(g, t, info, p);
}

// ---------- receipt: a long paper receipt unrolls ----------
function receipt(g, t, info, p) {
  bgVoid(g, t, { mood: 'night' }); const pw = V(760, 860), ph = 250 + p.items.length * 170, top = (E.H - ph) / 2 - 20, k = ease.out(prog(t, 0.1, 1.2)), h = ph * k, x = (E.W - pw) / 2, items = p.items;
  g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 40; g.fillStyle = '#f3ecdc'; g.fillRect(x, top, pw, h); g.restore();
  g.save(); g.beginPath(); g.rect(x, top, pw, h); g.clip();
  text(g, p.head || 'RECEIPT', E.W / 2, top + 80, { size: fit(g, p.head || 'RECEIPT', V(54, 50), pw - 200, FONTS.ui, 900), color: '#2a2230', font: FONTS.ui, weight: 900, spacing: 3 });
  seg(g, [[x + 40, top + 130], [x + pw - 40, top + 130]], 3, '#2a2230');
  items.forEach((it, i) => {
    const ts = it.t ?? tw(info, it.at, 1.0 + i * stepOf(info, items.length)), a = ease.out(prog(t, ts, ts + 0.3)), y = top + 230 + i * 150, c = it.color ? col(it.color) : '#2a2230';
    g.globalAlpha = a; text(g, it.l, x + 44, y, { size: V(34, 32), color: '#4a4050', font: FONTS.ui, weight: 800, align: 'left', spacing: 1 });
    text(g, it.v, x + pw - 44, y + 56, { size: V(76, 70), color: c, font: FONTS.ui, weight: 900, align: 'right' });
    if (it.strike && t > tw(info, it.strikeAt, info.dur * 0.55)) seg(g, [[x + 36, y + 50], [x + pw - 36, y + 50]], 9, RED);
    g.globalAlpha = 1;
  });
  g.restore();
  g.fillStyle = '#f3ecdc'; for (let i = 0; i < pw / 30; i++) poly(g, [[x + i * 30, top + h - 1], [x + i * 30 + 15, top + h + 16 * k], [x + i * 30 + 30, top + h - 1]], '#f3ecdc');
  finish(g, t, info, p);
}

// ---------- conveyor: index funds and a new listing dropping on ----------
function conv(g, t, info, p) {
  bgVoid(g, t, { mood: 'night' }); const u = S().ui, by = E.H * V(0.62, 0.58), tiles = p.tiles || ['INDEX FUND', 'ETF', 'PENSION', 'RETIREMENT PLAN'];
  g.fillStyle = '#0a0f1c'; g.fillRect(-10, by + 70, E.W + 20, 40); g.fillStyle = shade('#0a0f1c', 0.12); g.fillRect(-10, by + 62, E.W + 20, 10);
  for (let x = -60 + ((t * 140) % 60); x < E.W + 60; x += 60) seg(g, [[x, by + 80], [x - 14, by + 104]], 3, alpha(u.blueprint, 0.25));
  const tw2 = V(330, 360), th = V(130, 140);
  tiles.forEach((s, i) => { const x = ((i * 470 + t * 140) % (E.W + 470)) - 235; rr(g, x - tw2 / 2, by - th, tw2, th, 18); g.fillStyle = u.card; g.fill(); g.strokeStyle = u.cardLine; g.lineWidth = 3; g.stroke(); text(g, s, x, by - th / 2, { size: fit(g, s, V(34, 32), tw2 - 30, FONTS.ui, 900), color: u.text, font: FONTS.ui, weight: 900, spacing: 1 }); });
  const td = tw(info, p.at, 1.0), dk = ease.outBack(prog(t, td, td + 0.7)), nx = E.W * 0.5 + (t > td + 0.7 ? (t - td - 0.7) * 140 : 0), ny = lerp(-th, by - th, dk);
  if (dk > 0) { rr(g, nx - tw2 / 2, ny, tw2, th, 18); g.fillStyle = 'rgba(40,30,0,.92)'; g.fill(); g.strokeStyle = u.gold; g.lineWidth = 6; g.stroke(); glow(g, nx, ny + th / 2, 260, u.gold, 0.3); text(g, p.newTile || 'NEW LISTING', nx, ny + th / 2, { size: fit(g, p.newTile || 'NEW LISTING', V(40, 36), tw2 - 30, FONTS.ui, 900), color: u.gold, font: FONTS.ui, weight: 900, spacing: 2 }); }
  if (p.cap) { const ca = ease.out(prog(t, td + 0.8, td + 1.3)), cw = V(330, 360); text(g, p.cap, E.W / 2, by - th - 120, { size: V(36, 34), color: u.cream, font: FONTS.ui, weight: 900, spacing: 2, alpha: ca }); rr(g, E.W / 2 - cw / 2, by - th - 80, cw, 22, 11); g.fillStyle = alpha(u.cream, 0.15 * ca); g.fill(); rr(g, E.W / 2 - cw / 2, by - th - 80, cw * 0.3 * ease.out(prog(t, td + 1.0, td + 1.8)), 22, 11); g.fillStyle = u.gold; g.fill(); }
  finish(g, t, info, p);
}

// ---------- card: a big line of text (optionally struck through) ----------
function card(g, t, info, p) {
  const u = S().ui; if (p.bg && p.bg !== 'void') { const cam = camMove('push', t, info.dur); blurLayer(g, 10, (g) => SETS[p.bg](g, t, cam, { mood: p.mood })); veil(g, '#000', 0.5); FX.dust(g, t, { count: 26 }); } else bgVoid(g, t);
  const lines = Array.isArray(p.str) ? p.str : [p.str], c = col(p.color), k = ease.outBack(prog(t, 0.15, 0.55)), sz = V(120, 96);
  if (!p.bg || p.bg === 'void') { FX.rings(g, E.W / 2, E.H * 0.5, t, { count: 3, r0: 160, r1: 700, color: c, a: 0.12, speed: 0.35, w: 2 }); glow(g, E.W / 2, E.H * 0.5, 800, c, 0.06 + 0.02 * Math.sin(t * 1.5)); }
  g.save(); g.translate(E.W / 2, E.H * 0.5); const sc = (0.9 + 0.1 * k) * (1 + 0.025 * t / info.dur); g.scale(sc, sc); g.globalAlpha *= clamp(k * 1.5);
  const szs = lines.map((l) => fit(g, l, sz, E.W * 0.86)), lh = szs[0] * 1.15, y0 = -((lines.length - 1) * lh) / 2 - (p.sub ? sz * 0.3 : 0);
  lines.forEach((l, i) => text(g, l, 0, y0 + i * lh, { size: szs[i], color: c, glow: 30, glowColor: alpha(c, 0.6), spacing: 3 }));
  if (p.strike) { const sa = ease.out(prog(t, tw(info, p.strikeAt, 1.0), tw(info, p.strikeAt, 1.0) + 0.3)), wd = measure(g, lines[0], szs[0]) * 0.55; seg(g, [[-wd, y0 + ((lines.length - 1) * lh) / 2], [-wd + 2 * wd * sa, y0 + ((lines.length - 1) * lh) / 2]], 12, RED); }
  if (p.sub) text(g, p.sub, 0, y0 + (lines.length - 1) * lh + szs[0] * 0.95, { size: fit(g, p.sub, V(48, 40), E.W * 0.8, FONTS.ui, 800), color: alpha(u.cream, 0.85), font: FONTS.ui, weight: 800, spacing: 2, alpha: ease.out(prog(t, 0.7, 1.1)) });
  { const uw = E.W * 0.34 * ease.out(prog(t, 0.3, 0.9)); seg(g, [[E.W / 2 - uw, E.H * 0.5 + (lines.length * sz * 0.62) + (p.sub ? 70 : 20)], [E.W / 2 + uw, E.H * 0.5 + (lines.length * sz * 0.62) + (p.sub ? 70 : 20)]], 4, alpha(c, 0.6)); }
  g.restore(); finish(g, t, info, p);
}

// ---------- formula: ["1 MONTH", "x", "12", "=", "ANNUALIZED"] ----------
function formula(g, t, info, p) {
  UI.blueprint(g); const u = S().ui, parts = p.parts, st = stepOf(info, parts.length), sz = V(76, 56);
  const widths = parts.map((s) => measure(g, s.s, sz, FONTS.ui, 900) + (s.box ? 70 : 20)), gap = V(34, 20), total = widths.reduce((a, b) => a + b, 0) + gap * (parts.length - 1);
  if (E.vertical) { let y = E.H * 0.3; parts.forEach((s, i) => { const k = ease.outBack(prog(t, 0.3 + i * st, 0.7 + i * st)); if (k > 0) text(g, s.s, E.W / 2, y, { size: sz, color: col(s.c || 'cream'), font: FONTS.ui, weight: 900, alpha: clamp(k) }); y += sz * 1.6; }); }
  else { let x = (E.W - total) / 2; parts.forEach((s, i) => { const w = widths[i], k = ease.outBack(prog(t, 0.3 + i * st, 0.7 + i * st)), c = col(s.c || 'cream'); if (k > 0) { g.save(); g.translate(x + w / 2, E.H * 0.48); g.scale(k, k); if (s.box) { rr(g, -w / 2, -sz * 0.95, w, sz * 1.9, 18); g.fillStyle = alpha(c, 0.1); g.fill(); g.strokeStyle = c; g.lineWidth = 4; g.stroke(); } text(g, s.s, 0, 3, { size: sz, color: c, font: FONTS.ui, weight: 900, glow: s.c ? 18 : 0, glowColor: alpha(c, 0.5) }); g.restore(); } x += w + gap; }); }
  if (p.sub) text(g, p.sub, E.W / 2, E.H * V(0.72, 0.7), { size: V(40, 36), color: alpha(u.cream, 0.8), font: FONTS.ui, weight: 800, spacing: 2, alpha: ease.out(prog(t, 0.3 + parts.length * st, 1.2 + parts.length * st)) });
  finish(g, t, info, p);
}

// ---------- reports: stacked report cards, each with outlet and date ----------
function reports(g, t, info, p) {
  bgVoid(g, t); const u = S().ui, cards = p.cards, st = stepOf(info, cards.length), cw = E.W * V(0.7, 0.88), ch = V(190, 230), y0 = E.H * 0.5 - (cards.length * (ch + 30)) / 2 + ch / 2;
  if (p.head) text(g, p.head, E.W / 2, E.H * V(0.12, 0.1), { size: V(46, 42), color: u.gold, font: FONTS.ui, weight: 900, spacing: 4 });
  cards.forEach((c, i) => {
    const ts = c.t ?? tw(info, c.at, 0.4 + i * st), k = ease.out(prog(t, ts, ts + 0.5)); if (k <= 0) return; const x = (E.W - cw) / 2 + (1 - k) * 260, y = y0 + i * (ch + 30) + 20, cc = col(c.c || 'blue');
    g.save(); g.globalAlpha *= k; rr(g, x, y - ch / 2, cw, ch, 22); g.fillStyle = u.card; g.fill(); g.strokeStyle = alpha(cc, 0.6); g.lineWidth = 3; g.stroke();
    text(g, c.tag, x + 44, y - ch * 0.26, { size: V(28, 28), color: cc, font: FONTS.ui, weight: 900, align: 'left', spacing: 3 });
    text(g, c.head, x + 44, y + ch * 0.06, { size: fit(g, c.head, V(50, 44), cw - 90, FONTS.ui, 900), color: u.cream, font: FONTS.ui, weight: 900, align: 'left' });
    if (c.sub) text(g, c.sub, x + 44, y + ch * 0.32, { size: fit(g, c.sub, V(30, 28), cw - 90, FONTS.ui, 800), color: alpha(u.cream, 0.7), font: FONTS.ui, weight: 800, align: 'left' });
    g.restore();
  });
  finish(g, t, info, p);
}

export const KINDS = { scene, face, stat, stat2, bars, gauge, flow, receipt, conv, card, formula, reports };

// every shot id points at one dispatcher; the kind comes from the shot's params
const dispatch = { draw(g, t, info) {
  const fn = KINDS[info.k];
  if (!fn) { text(g, 'UNKNOWN KIND ' + info.k, E.W / 2, E.H / 2, { size: 60, color: '#ff4d5e' }); return; }
  fn(g, t, info, info);
} };
for (let i = 1; i <= 400; i++) registerShot('s' + String(i).padStart(3, '0'), dispatch);
