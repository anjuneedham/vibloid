// Story scenes for "Speed Is a Secret Genius", built from the Blueprint Velocity primitives in style.js.
const cv = document.getElementById('c'), X = cv.getContext('2d');
const OFF = document.createElement('canvas'); OFF.width = W; OFF.height = H; const OX = OFF.getContext('2d');
const TOTAL = TL[TL.length - 1].t0 + TL[TL.length - 1].dur;
const mirror = h => h.concat(h.slice().reverse().map(([x, y]) => [1 - x, y]));

const SH = {
  jet: [[[0.02, .5], [.12, .44], [.6, .42], [.88, .45], [.98, .5], [.88, .55], [.6, .58], [.12, .56], [.02, .5]], [[.42, .42], [.55, .08], [.62, .08], [.6, .42]], [[.42, .58], [.55, .92], [.62, .92], [.6, .58]], [[.1, .44], [.05, .25], [.12, .25], [.2, .43]], [[.1, .56], [.05, .75], [.12, .75], [.2, .57]], [[.78, .46], [.84, .47], [.84, .53], [.78, .54]], [[.2, .5], [.86, .5]]],
  tower: [[[.3, 1], [.3, .45], [.36, .45], [.36, .3], [.42, .3], [.42, .2], [.46, .2], [.48, .05], [.5, 0], [.52, .05], [.54, .2], [.58, .2], [.58, .3], [.64, .3], [.64, .45], [.7, .45], [.7, 1], [.3, 1]], [[.5, .2], [.5, 1]], [[.4, .45], [.4, 1]], [[.6, .45], [.6, 1]]],
  rocket: [[[.44, 1], [.44, .35], [.46, .25], [.48, .15], [.5, .05], [.52, .15], [.54, .25], [.56, .35], [.56, 1], [.44, 1]], [[.44, .55], [.56, .55]], [[.44, .75], [.56, .75]], [[.46, .25], [.54, .25]], [[.44, .9], [.39, 1]], [[.56, .9], [.61, 1]], [[.5, 0], [.5, .05]]],
  glider: [[[.05, .35], [.95, .35], [.95, .4], [.05, .4], [.05, .35]], [[.05, .6], [.95, .6], [.95, .65], [.05, .65], [.05, .6]], ...[.15, .3, .45, .55, .7, .85].map(x => [[x, .4], [x, .6]]), [[.5, .4], [.5, .2], [.62, .2]], [[.3, .4], [.45, .6]], [[.55, .4], [.7, .6]]],
  bigplane: [[[0, .5], [.2, .4], [.85, .4], [1, .5], [.85, .6], [.2, .6], [0, .5]], [[.3, .4], [.45, 0], [.6, 0], [.55, .4]], [[.3, .6], [.45, 1], [.6, 1], [.55, .6]], [[.05, .42], [0, .2], [.1, .2], [.15, .4]], ...[.3, .4, .5, .6, .7].map(x => [[x, .44], [x, .56]])],
  pot: [mirror([[.38, 0], [.36, .08], [.4, .15], [.3, .35], [.25, .6], [.3, .85], [.38, 1]]), [[.34, .08], [.66, .08]], [[.26, .55], [.74, .55]]],
  tent: [[[.1, .9], [.5, .15], [.9, .9], [.1, .9]], [[.5, .15], [.5, .02]], [[.5, .02], [.6, .06], [.5, .1]], [[.42, .9], [.5, .6], [.58, .9]], [[.3, .55], [.7, .55]], [[.5, .15], [.3, .9]], [[.5, .15], [.7, .9]]],
  screen: [[[.1, .05], [.9, .05], [.9, .75], [.1, .75], [.1, .05]], [[.14, .1], [.86, .1], [.86, .7], [.14, .7], [.14, .1]], [[.4, .75], [.36, .92], [.64, .92], [.6, .75]], [[.25, .95], [.75, .95]]],
  brain: [circlePts(.5, .5, .42, .36, 40).map(([x, y]) => [x, y]), [[.5, .14], [.5, .86]], [[.2, .4], [.35, .45], [.3, .6]], [[.8, .4], [.65, .45], [.7, .6]]],
};

// ---------- reusable story beats ----------
function blueprintHero(ctx, name, box, T, dur, notes = []) {
  const f = ramp(T, 0.1, Math.min(2.8, dur * 0.55));
  drawPolys(ctx, SH[name], box, f, { width: 4 });
  const [x0, y0, x1, y1] = box;
  dimLine(ctx, x0, y1 + 40, x1, y1 + 40, `${Math.round(x1 - x0)} MM`, ramp(T, 1.2, 2.2));
  dimLine(ctx, x1 + 40, y0, x1 + 40, y1, `${Math.round(y1 - y0)}`, ramp(T, 1.5, 2.5));
  notes.forEach((n, i) => callout(ctx, lerp(x0, x1, n[0]), lerp(y0, y1, n[1]), n[2], n[3], n[4], T - 1.6 - i * 0.5));
}
function title(ctx, s, T, y = 150, size = 72) { kinetic(ctx, s, W / 2, y, size, T, { w: 800 }); }
function stamp(ctx, s, x, y, T, at) {
  const f = (T - at) / 0.25; if (f < 0) return; const sc = 1 + 1.5 * (1 - easeOut(f));
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.08); ctx.scale(sc, sc); ctx.globalAlpha = clamp(f * 2);
  ctx.strokeStyle = C.orange; ctx.lineWidth = 6; ctx.font = font(64, 800); const w = ctx.measureText(s).width + 50;
  ctx.strokeRect(-w / 2, -50, w, 90); ctx.fillStyle = C.orange; ctx.textAlign = 'center'; ctx.fillText(s, 0, 20); ctx.restore();
}
function loopDiagram(ctx, cx, cy, r, labels, T, speedUp = 3, counterLbl) {
  const n = labels.length;
  glow(ctx, C.line, 4, () => { ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2 * ramp(T, 0, 0.8)); });
  labels.forEach((lab, i) => {
    const a = -Math.PI / 2 + i * 2 * Math.PI / n, nx = cx + Math.cos(a) * r, ny = cy + Math.sin(a) * r, f = ramp(T, 0.3 + 0.3 * i, 0.7 + 0.3 * i);
    ctx.save(); ctx.globalAlpha = f; ctx.fillStyle = C.ink; ctx.strokeStyle = C.line; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(nx, ny, 26, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
    label(ctx, lab, cx + Math.cos(a) * (r + 120), cy + Math.sin(a) * (r + 80) + 18, 58, C.line, 'center', 800, 'Cond', f);
    // arrowheads between nodes
    const am = a + Math.PI / n, axp = cx + Math.cos(am) * r, ayp = cy + Math.sin(am) * r;
    ctx.save(); ctx.globalAlpha = f; ctx.translate(axp, ayp); ctx.rotate(am + Math.PI / 2); ctx.fillStyle = C.dim; ctx.beginPath(); ctx.moveTo(14, 0); ctx.lineTo(-10, -10); ctx.lineTo(-10, 10); ctx.fill(); ctx.restore();
  });
  // runner accelerates; phase = integral of speed
  const phase = T * 0.8 + T * T * 0.04 * speedUp, ang = -Math.PI / 2 + phase * 2;
  for (let k = 14; k >= 0; k--) { const aa = ang - k * 0.045, rr = 18 - k; ctx.fillStyle = hexA(C.orange, 1 - k / 15); ctx.beginPath(); ctx.arc(cx + Math.cos(aa) * r, cy + Math.sin(aa) * r, Math.max(2, rr), 0, 7); ctx.fill(); }
  if (counterLbl) { const laps = Math.floor(phase / Math.PI); label(ctx, String(laps).padStart(3, '0'), cx, cy + 10, 120, C.orange, 'center', 800, 'Mono'); label(ctx, counterLbl, cx, cy + 70, 36, C.dim, 'center', 600); }
}
function dunes(ctx, T, off = 0) {
  ctx.save(); ctx.strokeStyle = hexA(C.dim, 0.9); ctx.lineWidth = 3;
  for (let L = 0; L < 3; L++) {
    ctx.globalAlpha = 0.35 + L * 0.25; ctx.beginPath();
    for (let x = 0; x <= W; x += 12) { const y = 760 + L * 70 + Math.sin((x + off * (L + 1) * 40) / (260 - L * 50)) * (40 - L * 8); x ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.stroke();
  }
  ctx.restore();
}
function calendarTear(ctx, x, y, from, to, T, a, b, unit = 'DAY') {
  const p = ramp(T, a, b), v = Math.round(lerp(from, to, p)), frac = (lerp(from, to, p) % 1 + 1) % 1;
  ctx.save(); ctx.fillStyle = C.line; ctx.beginPath(); ctx.roundRect(x - 130, y - 150, 260, 300, 10); ctx.fill();
  ctx.fillStyle = C.orange; ctx.fillRect(x - 130, y - 150, 260, 66);
  ctx.fillStyle = C.ink; ctx.font = font(30, 800); ctx.textAlign = 'center'; ctx.fillText(unit, x, y - 105);
  ctx.font = font(150, 800, 'Mono'); ctx.fillText(String(v), x, y + 90);
  if (p > 0 && p < 1) { ctx.globalAlpha = 1 - frac; ctx.translate(x + frac * 260, y - frac * 160); ctx.rotate(frac * 0.8); ctx.fillStyle = '#DDE3EE'; ctx.fillRect(-130, -84, 260, 234); }
  ctx.restore();
}

// ---------- scene painters: (ctx, scene, T) ----------
const P = {};
P.counter = (ctx, s, T) => {
  const v = s.vis, d = s.dur;
  if (v.shape === 'none') {
    flap(ctx, W / 2, 440, v.val, ramp(T, 0.2, 1.8), 220, { label: v.label, lt: T - 1.2 });
    if (s.i >= 38) { // 10-day challenge: ten boxes fill
      for (let k = 0; k < 10; k++) { const f = ramp(T, 3 + k * 0.5, 3.3 + k * 0.5), x = W / 2 - 495 + k * 110; ctx.save(); ctx.strokeStyle = C.line; ctx.lineWidth = 3; ctx.strokeRect(x, 830, 90, 90); ctx.fillStyle = hexA(C.orange, f); ctx.fillRect(x + 8, 838, 74, 74); ctx.restore(); label(ctx, 'D' + (k + 1), x + 45, 890, 34, f > 0.5 ? C.ink : C.dim, 'center', 800, 'Mono'); }
    }
    return;
  }
  const box = v.shape === 'tower' ? [330, 200, 690, 860] : v.shape === 'screen' ? [170, 230, 870, 830] : [150, 290, 900, 760];
  const notes = { jet: [[.95, .5, 960, 230, 'J33 TURBOJET'], [.58, .1, 820, 180, 'SWEEP 0°']], tower: [[.5, 0, 860, 200, '1,454 FT TIP'], [.3, .7, 160, 640, '102 FLOORS']], glider: [[.5, .35, 980, 220, '40 FT SPAN'], [.5, .2, 830, 170, 'FORWARD ELEVATOR']] }[v.shape] || [];
  blueprintHero(ctx, v.shape, box, v.settled ? 9 : T, d, v.settled ? [] : notes);
  flap(ctx, 1380, 470, v.val, v.settled ? 1 : ramp(T, 0.35, 2.2), 170, { from: v.frm, label: v.label, lt: v.settled ? 9 : T - 1.4 });
  if (v.fly) { const fx = -500 + ramp(T / d, 0.5, 0.95) * (W + 1000); drawPolys(ctx, SH.jet, [fx, 860, fx + 320, 960], 1, { color: C.orange, width: 3, pen: false }); ctx.save(); ctx.strokeStyle = hexA(C.orange, 0.5); ctx.lineWidth = 2; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(fx - 20, 895 + k * 10); ctx.lineTo(fx - 300 - k * 60, 895 + k * 10); ctx.stroke(); } ctx.restore(); }
};
P.typing = (ctx, s, T) => {
  const d = s.dur, out = ramp(T, d * 0.5, d * 0.75);
  ctx.save(); ctx.translate(lerp(0, -430, out), 0); ctx.translate(960, 540); ctx.scale(lerp(1, 0.62, out), lerp(1, 0.62, out)); ctx.translate(-960, -540);
  drawPolys(ctx, SH.screen, [460, 120, 1460, 960], ramp(T, 0, 1), { width: 4 });
  const code = ['function speed(idea) {', '  while (!perfect) {', '    ship(idea);', '    learn(feedback);', '  }', '}', '// v1: 10 days, May 1995'];
  let n = Math.floor(ramp(T, 0.6, d * 0.45) * code.join('').length), y = 230;
  ctx.font = font(44, 500, 'Mono');
  for (const c of code) { const sl = c.slice(0, Math.max(0, n)); n -= c.length; ctx.fillStyle = c.startsWith('//') ? C.orange : C.line; ctx.fillText(sl, 600, y); y += 64; }
  if (Math.floor(T * 2.5) % 2 === 0) { ctx.fillStyle = C.orange; ctx.fillRect(600, y - 40, 24, 46); }
  ctx.restore();
  // the code spreads to a globe of websites
  if (out > 0) {
    const gx = 1300, gy = 530, R = 330, r = rng(4);
    glow(ctx, C.line, 3, () => { ctx.beginPath(); ctx.arc(gx, gy, R * out, 0, 7); }, out);
    for (let k = -2; k <= 2; k++) glow(ctx, C.dim, 2, () => { ctx.beginPath(); ctx.ellipse(gx, gy, R * out * Math.cos(k * 0.5) , R * out, 0, 0, 7); }, out * 0.6);
    for (let k = -2; k <= 2; k++) glow(ctx, C.dim, 2, () => { ctx.beginPath(); ctx.ellipse(gx, gy + k * R * 0.35 * out, R * out * Math.sqrt(1 - Math.pow(k * 0.35, 2)), R * 0.12 * out, 0, 0, 7); }, out * 0.6);
    const lit = ramp(T, d * 0.6, d * 0.95);
    for (let k = 0; k < 90; k++) { const a = r() * 7, b = (r() - 0.5) * 2.6, x = gx + Math.cos(a) * Math.cos(b / 2) * R * 0.95 * out, y = gy + Math.sin(b / 2) * R * 0.95 * out; if (Math.cos(a) < -0.2) continue; const on = r() < lit; ctx.fillStyle = on ? C.orange : hexA(C.dim, 0.6); if (on) { ctx.shadowColor = C.orange; ctx.shadowBlur = 14; } ctx.beginPath(); ctx.arc(x, y, on ? 6 : 3, 0, 7); ctx.fill(); ctx.shadowBlur = 0; }
    label(ctx, `${Math.round(lit * 98)}% OF WEBSITES`, gx, gy + R + 90, 48, C.line, 'center', 800, 'Cond', out);
  }
};
P.big = (ctx, s, T) => {
  const v = s.vis, L = v.lines, y0 = H / 2 - (L.length - 1) * 75 + 30;
  L.forEach((ln, i) => kinetic(ctx, ln, W / 2, y0 + i * 150, 130, T - 0.15 - i * 0.35, { accent: v.accent === i ? ln.split(' ').map((_, k) => k) : [], glow: v.accent === i }));
  const u = ramp(T, 0.9, 1.6); ctx.save(); ctx.fillStyle = C.orange; ctx.shadowColor = C.orange; ctx.shadowBlur = 20; ctx.fillRect(W / 2 - 520 * u, y0 + L.length * 150 - 80, 1040 * u, 7); ctx.restore();
  if (v.accent === 1 && s.i === 5) { const tt = T - 0.5; if (tt > 0 && tt < 1) for (let j = 0; j < 2; j++) { const rr = Math.max(1, 100 + (tt - j * 0.1) * 1600); ctx.save(); ctx.strokeStyle = hexA(j ? C.line : C.orange, 1 - tt); ctx.lineWidth = 8 * (1 - tt); ctx.beginPath(); ctx.ellipse(W / 2, H / 2, rr, rr * 0.55, 0, 0, 7); ctx.stroke(); ctx.restore(); } }
  if (s.i === 4) { drawPolys(ctx, SH.brain, [W / 2 - 110, 120, W / 2 + 110, 300], ramp(T, 0.2, 2), { width: 3, color: C.dim }); const bulb = ramp(T, 2.2, 2.6); ctx.save(); ctx.globalAlpha = bulb; ctx.fillStyle = C.amber; ctx.shadowColor = C.amber; ctx.shadowBlur = 60; ctx.beginPath(); ctx.arc(W / 2, 210, 22, 0, 7); ctx.fill(); ctx.restore(); }
  if (v.note) label(ctx, v.note, W / 2, H - 170, 30, C.dim, 'center', 500, 'Mono', ramp(T, 1.2, 2));
};
P.loop = (ctx, s, T) => loopDiagram(ctx, W / 2 - 200, H / 2 + 20, 290, s.vis.labels, T, 3, s.i === 6 ? 'ATTEMPTS' : 'POTS') ||
  (() => { // skill curve grows on the right
    const x0 = 1320, y0 = 820, f = ramp(T, 1, s.dur * 0.9);
    ctx.save(); ctx.strokeStyle = C.dim; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x0, 360); ctx.lineTo(x0, y0); ctx.lineTo(x0 + 420, y0); ctx.stroke(); ctx.restore();
    label(ctx, 'SKILL', x0 - 20, 350, 34, C.dim, 'right', 600);
    glow(ctx, C.orange, 5, () => { ctx.beginPath(); for (let k = 0; k <= 60 * f; k++) { const x = k / 60; const px = x0 + x * 400, py = y0 - Math.pow(x, 2.2) * 440; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } });
  })();
P.card = (ctx, s, T) => {
  const v = s.vis, sl = easeOut(T / 0.6), x = (1 - sl) * -W;
  ctx.save(); ctx.translate(x, 0);
  ctx.fillStyle = hexA(C.deep, 0.92); ctx.strokeStyle = C.line; ctx.lineWidth = 4; ctx.beginPath(); ctx.rect(150, 340, W - 300, 400); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = hexA(C.dim, 0.5); ctx.lineWidth = 1.5; ctx.strokeRect(166, 356, W - 332, 368);
  if (v.num) label(ctx, v.num, 220, 430, 72, C.orange, 'left', 800, 'Mono');
  kinetic(ctx, v.title, W / 2, v.num ? 610 : 590, v.num ? 120 : 140, T - 0.35);
  ctx.fillStyle = C.orange; ctx.fillRect(220, 680, 640 * ramp(T, 0.6, 1.3), 7);
  ctx.restore();
  if (s.i === 7) { // preview icons of the four stories
    ['glider', 'jet', 'tower', 'rocket'].forEach((n, k) => drawPolys(ctx, SH[n], [300 + k * 360, 800, 520 + k * 360, 960], ramp(T, 1.2 + k * 0.4, 2.2 + k * 0.4), { width: 2.5, color: C.dim }));
  }
};
P.shape = (ctx, s, T) => {
  const v = s.vis, d = s.dur;
  title(ctx, v.title, T - 0.1);
  if (v.shape === 'glider') { // dunes story: glide, crash, repeat; counter ticks up
    dunes(ctx, T, T);
    const cyc = 3.0, k = Math.floor(T / cyc), ph = (T % cyc) / cyc, crash = k % 2 === 1;
    const gx = lerp(200, 1500, ph), gy = 520 + Math.sin(ph * Math.PI) * -120 + (crash && ph > 0.6 ? Math.pow((ph - 0.6) / 0.4, 2) * 260 : 0);
    ctx.save(); ctx.translate(gx, gy); ctx.rotate(crash && ph > 0.6 ? (ph - 0.6) * 1.6 : Math.sin(ph * 6) * 0.05);
    drawPolys(ctx, SH.glider, [-300, -120, 300, 120], k === 0 ? ramp(T, 0, 1.5) : 1, { width: 3 }); ctx.restore();
    if (crash && ph > 0.95) stamp(ctx, 'CRASH. FIX.', gx, gy - 140, ph * cyc, 0.95 * cyc);
    const glides = Math.floor(1 + Math.pow(ramp(T, 0, d), 1.6) * 311);
    label(ctx, `GLIDE #${String(glides).padStart(3, '0')}`, 1700, 300, 64, C.orange, 'right', 800, 'Mono');
    label(ctx, 'KITTY HAWK, N.C. 1900–1902', 1700, 350, 30, C.dim, 'right', 500, 'Mono');
    return;
  }
  if (v.shape === 'bigplane') { // slow, expensive retries
    blueprintHero(ctx, 'bigplane', [520, 300, 1400, 700], T, d);
    calendarTear(ctx, 260, 560, 1, 7, T, 1.5, d * 0.9, 'MONTH');
    const cost = Math.round(ramp(T, 1.5, d * 0.9) * 50); label(ctx, `$${cost},000`, 1640, 560, 84, C.orange, 'center', 800, 'Mono'); label(ctx, 'PER ATTEMPT', 1640, 610, 32, C.dim, 'center', 600);
    stamp(ctx, 'FAILED', 960, 840, T, d * 0.7); return;
  }
  if (v.shape === 'pot') { // potter's wheel
    const cx = W / 2, cy = 820, sp = T * 6;
    glow(ctx, C.line, 4, () => { ctx.beginPath(); ctx.ellipse(cx, cy, 340, 70, 0, 0, 7); });
    for (let k = 0; k < 12; k++) { const a = sp + k * Math.PI / 6, x = cx + Math.cos(a) * 340, y = cy + Math.sin(a) * 70; if (Math.sin(a) > 0) { ctx.fillStyle = C.dim; ctx.fillRect(x - 3, y - 3, 6, 6); } }
    const h = ramp(T, 0.5, d * 0.8); drawPolys(ctx, SH.pot, [cx - 150, cy - 20 - 420 * h, cx + 150, cy - 20], ramp(T, 0.5, d * 0.8), { width: 4 });
    label(ctx, 'GROUP A', 360, 520, 64, C.line, 'center', 800, 'Cond', ramp(T, 1.5, 2)); label(ctx, 'GROUP B', W - 360, 520, 64, C.line, 'center', 800, 'Cond', ramp(T, 2, 2.5));
    return;
  }
  if (v.shape === 'rocket') { // launch tower + rocket draw + countdown
    blueprintHero(ctx, 'rocket', [760, 230, 1160, 900], T, d, [[.5, .05, 1300, 260, 'SATURN V · 363 FT'], [.44, .55, 560, 520, '3 STAGES']]);
    drawPolys(ctx, [[[.1, 1], [.1, 0]], [[.3, 1], [.3, 0]], ...[...Array(10)].map((_, k) => [[.1, k / 10], [.3, (k + 1) / 10]]), [[.3, .3], [.6, .3]]], [600, 200, 780, 900], ramp(T, 0.5, 3), { width: 2.5, color: C.dim });
    calendarTear(ctx, 1560, 640, 0, 120, T, 2.5, d * 0.95, 'DAYS LEFT'.slice(0, 9)); return;
  }
};
P.split = (ctx, s, T) => {
  const v = s.vis, d = s.dur;
  for (const side of [0, 1]) {
    const x0 = 150 + side * 840, hi = v.win && side === 0, a = ramp(T, side * 0.3, 0.5 + side * 0.3);
    ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = hi ? C.orange : C.line; ctx.lineWidth = hi ? 8 : 3; if (hi) { ctx.shadowColor = C.orange; ctx.shadowBlur = 30; } ctx.strokeRect(x0, 190, 780, 700); ctx.restore();
    label(ctx, side ? 'QUALITY' : 'QUANTITY', x0 + 390, 270, 80, hi ? C.orange : C.line, 'center', 800, 'Cond', a);
    label(ctx, side ? 'ONE PERFECT POT' : '50 LBS = A', x0 + 390, 320, 30, C.dim, 'center', 500, 'Mono', a);
    if (!side) {
      const n = v.win ? 24 : 1 + Math.floor(ramp(T, 0.3, d * 0.85) * 23);
      for (let j = 0; j < n; j++) { const q = j / 23, cx = x0 + 110 + (j % 6) * 112, cy = 400 + Math.floor(j / 6) * 118, wob = (1 - q) * 0.25; const pts = SH.pot.map(pl => pl.map(([x, y]) => [x + (x - 0.5) * wob * Math.sin(j * 3.1), y])); drawPolys(ctx, pts, [cx - 42, cy, cx + 42, cy + 96], 1, { width: 2.5, color: hi ? C.orange : C.line, pen: false }); }
      if (!v.win) label(ctx, `${Math.round(ramp(T, 0.3, d * 0.85) * 50)} LBS`, x0 + 390, 860, 44, C.orange, 'center', 800, 'Mono');
    } else {
      // draw, erase, redraw: stuck theorizing
      const cyc = 2.4, ph = (T % cyc) / cyc, fr = v.win ? 0.35 : (ph < 0.7 ? ph / 0.7 : 1 - (ph - 0.7) / 0.3);
      drawPolys(ctx, SH.pot, [x0 + 240, 400, x0 + 540, 840], fr, { width: 4, color: v.win ? C.dim : C.line });
      label(ctx, '?', x0 + 640, 470, 90, C.dim, 'center', 800, 'Cond', 0.5 + 0.5 * Math.sin(T * 3));
    }
  }
  if (v.win) { kinetic(ctx, 'THE BEST POTS CAME FROM HERE', 550, 980, 52, T - 0.4, { color: C.orange }); }
};
P.shrink = (ctx, s, T) => {
  const v = s.vis, d = s.dur, cx = W / 2, cy = H / 2 + 10, p = ramp(T, d * 0.2, d * 0.75), r = lerp(360, 110, p);
  glow(ctx, C.line, 5, () => { ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); });
  const phase = T * (1 + 8 * p); for (let k = 12; k >= 0; k--) { const a = phase - k * 0.06; ctx.fillStyle = hexA(C.orange, 1 - k / 13); ctx.beginPath(); ctx.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 16 - k, 0, 7); ctx.fill(); }
  label(ctx, v.a, cx - r - 40, cy + 16, 54, C.line, 'right'); label(ctx, v.b, cx + r + 40, cy + 16, 54, C.line, 'left');
  if (v.timeline) { label(ctx, 'FEEDBACK EVERY', cx, cy - 20, 40, C.dim, 'center', 600); const lab = p < 0.5 ? '1 YEAR' : '1 DAY'; label(ctx, lab, cx, cy + 50, 74, C.orange, 'center', 800, 'Mono');
    const laps = Math.floor(phase / 6.283); label(ctx, `ADJUSTMENTS: ${laps}`, cx, 950, 46, C.orange, 'center', 800, 'Mono'); }
  else label(ctx, 'LOOP', cx, cy + 24, 66, C.orange, 'center', 800, 'Mono');
};
P.bullets = (ctx, s, T) => {
  const v = s.vis;
  blueprintHero(ctx, 'tent', [150, 240, 830, 860], T, s.dur);
  // tiny team inside tent
  for (let k = 0; k < 5; k++) { const f = ramp(T, 2 + k * 0.15, 2.3 + k * 0.15), x = 380 + k * 55, y = 780; ctx.save(); ctx.globalAlpha = f; ctx.strokeStyle = C.orange; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y - 40, 10, 0, 7); ctx.moveTo(x, y - 30); ctx.lineTo(x, y); ctx.stroke(); ctx.restore(); }
  v.items.forEach((it, i) => { const t0 = s.dur * (0.42 + 0.15 * i), f = ramp(T, t0, t0 + 0.4), y = 380 + i * 160; ctx.fillStyle = C.orange; ctx.fillRect(980, y - 20, 70 * f, 8); kinetic(ctx, it, 1080, y, 72, T - t0, { align: 'left' }); });
};
P.tower = (ctx, s, T) => {
  const d = s.dur, p = ramp(T, 0.2, d * 0.92), floors = Math.floor(p * 102), base = 950, fh = 6.6, x0 = 780, x1 = 1140, cxm = (x0 + x1) / 2;
  for (let f = 0; f < floors; f++) { const y = base - f * fh, w = (x1 - x0) * (f < 72 ? 1 : f < 86 ? 0.8 : 0.55); ctx.strokeStyle = f === floors - 1 ? C.orange : hexA(C.line, 0.85); ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(cxm - w / 2, y); ctx.lineTo(cxm + w / 2, y); ctx.stroke(); }
  const top = base - floors * fh; glow(ctx, C.line, 4, () => { ctx.beginPath(); ctx.moveTo(x0, base); ctx.lineTo(x0, Math.max(top, base - 72 * fh)); ctx.moveTo(x1, base); ctx.lineTo(x1, Math.max(top, base - 72 * fh)); });
  // crane riding the top
  glow(ctx, C.dim, 3, () => { ctx.beginPath(); ctx.moveTo(cxm, top); ctx.lineTo(cxm, top - 120); ctx.lineTo(cxm + 260, top - 120); ctx.moveTo(cxm, top - 120); ctx.lineTo(cxm - 90, top - 120); ctx.moveTo(cxm + 200, top - 120); ctx.lineTo(cxm + 200, top - 40 - 30 * Math.sin(T * 2)); });
  ctx.fillStyle = C.orange; ctx.fillRect(cxm + 170, top - 40 - 30 * Math.sin(T * 2), 60, 10);
  label(ctx, String(floors).padStart(3, '0'), 1520, 470, 170, C.orange, 'center', 800, 'Mono'); label(ctx, 'FLOORS', 1520, 540, 50, C.line, 'center', 600);
  label(ctx, `WEEK ${Math.floor(p * 23)}`, 400, 470, 90, C.line, 'center', 800, 'Mono'); label(ctx, 'STEEL FRAME', 400, 530, 40, C.dim, 'center', 600);
  title(ctx, s.vis.label, T);
};
P.moon = (ctx, s, T) => {
  const d = s.dur, ex = 360, ey = 600, mx = 1450, my = 470;
  glow(ctx, C.line, 4, () => { ctx.beginPath(); ctx.arc(ex, ey, 120, 0, 7); }); label(ctx, 'EARTH', ex, ey + 180, 36, C.dim, 'center', 600);
  glow(ctx, C.line, 4, () => { ctx.beginPath(); ctx.arc(mx, my, 80, 0, 7); }); label(ctx, 'MOON', mx, my + 140, 36, C.dim, 'center', 600);
  // free-return trajectory drawn as a figure path
  const path = []; for (let k = 0; k <= 200; k++) { const u = k / 200; let x, y; if (u < 0.45) { const q = u / 0.45; x = lerp(ex + 130, mx - 60, q); y = ey - 200 * Math.sin(q * Math.PI) * 0.8 + lerp(0, my - ey + 100, q); } else if (u < 0.75) { const a = Math.PI * 0.8 + (u - 0.45) / 0.3 * Math.PI * 2 * 1.0; x = mx + Math.cos(a) * 150; y = my + Math.sin(a) * 150; } else { const q = (u - 0.75) / 0.25; x = lerp(mx - 150, ex + 120, q); y = my + 150 * (1 - q) + lerp(0, ey - my, q) + 160 * Math.sin(q * Math.PI); } path.push([x, y]); }
  const f = ramp(T, 0.4, d * 0.85); const n = Math.floor(path.length * f);
  ctx.save(); ctx.setLineDash([10, 12]); glow(ctx, C.dim, 2.5, () => { ctx.beginPath(); path.slice(0, Math.max(2, n)).forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); }); ctx.restore();
  if (n > 1) { const [x, y] = path[n - 1]; ctx.save(); ctx.fillStyle = C.orange; ctx.shadowColor = C.orange; ctx.shadowBlur = 25; ctx.beginPath(); ctx.arc(x, y, 10, 0, 7); ctx.fill(); ctx.restore(); }
  flap(ctx, 960, 200, '~4', ramp(T, 0.1, 1.3), 100, {}); label(ctx, 'MONTHS TO PREPARE', 960, 310, 40, C.line, 'center', 600);
  const xm = ramp(T, d * 0.62, d * 0.72); if (xm > 0) { stamp(ctx, 'DEC 24, 1968', 1450, 780, T, d * 0.62); }
};
P.recap = (ctx, s, T) => {
  const icons = ['glider', 'jet', 'tower', 'rocket'];
  s.vis.vals.forEach(([val, lab], i) => { const cx = 300 + i * 440, f = ramp(T, 0.2 + 0.35 * i, 0.6 + 0.35 * i); drawPolys(ctx, SH[icons[i]], [cx - 120, 220, cx + 120, 380], f, { width: 2.5, color: C.dim }); flap(ctx, cx, 520, val, ramp(T, 0.3 + 0.35 * i, 1.6 + 0.35 * i), 90, {}); label(ctx, lab, cx, 640, 40, C.line, 'center', 600, 'Cond', f); });
  kinetic(ctx, 'LESS TIME. FASTER LEARNING.', W / 2, 860, 84, T - s.dur * 0.45, { accent: [0, 1, 2, 3] });
};
P.papers = (ctx, s, T) => {
  const d = s.dur, n = Math.floor(ramp(T, 0, d * 0.9) * 46), r = rng(5);
  for (let j = 0; j < n; j++) { const x = 1220 + (r() - 0.5) * 360, y = 930 - j * 13, a = (r() - 0.5) * 0.12; ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = C.deep; ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.beginPath(); ctx.rect(-150, -12, 300, 24); ctx.fill(); ctx.stroke(); ctx.restore(); }
  // clock spinning fast: time passing while planning
  const cx = 480, cy = 560; glow(ctx, C.line, 4, () => { ctx.beginPath(); ctx.arc(cx, cy, 200, 0, 7); });
  for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; ctx.strokeStyle = C.dim; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 175, cy + Math.sin(a) * 175); ctx.lineTo(cx + Math.cos(a) * 195, cy + Math.sin(a) * 195); ctx.stroke(); }
  const am = T * 6, ah = T * 0.5; ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = C.orange; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.sin(am) * 160, cy - Math.cos(am) * 160); ctx.stroke(); ctx.strokeStyle = C.line; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.sin(ah) * 100, cy - Math.cos(ah) * 100); ctx.stroke(); ctx.restore();
  label(ctx, `WEEK ${1 + Math.floor(T * 0.9)}`, cx, cy + 290, 56, C.orange, 'center', 800, 'Mono');
  ['PLANNING…', 'RESEARCHING…', 'WAITING…'].forEach((w, i) => kinetic(ctx, w, 1220, 200 + i * 95, 70, T - d * (0.15 + 0.2 * i)));
};
P.doors = (ctx, s, T) => {
  const d = s.dur;
  const door = (x0, open, color, label1, label2, a) => {
    ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = C.dim; ctx.lineWidth = 3; ctx.strokeRect(x0, 250, 420, 580);
    const w = 420 * (1 - 0.75 * open), sk = 60 * open; ctx.beginPath(); ctx.moveTo(x0, 250); ctx.lineTo(x0 + w, 250 + sk); ctx.lineTo(x0 + w, 830 - sk); ctx.lineTo(x0, 830); ctx.closePath(); ctx.fillStyle = hexA(C.deep, 0.8); ctx.fill(); ctx.restore();
    glow(ctx, color, 4, () => { ctx.beginPath(); ctx.moveTo(x0, 250); ctx.lineTo(x0 + w, 250 + sk); ctx.lineTo(x0 + w, 830 - sk); ctx.lineTo(x0, 830); ctx.closePath(); }, a);
    label(ctx, label1, x0 + 210, 210, 64, color, 'center', 800, 'Cond', a); label(ctx, label2, x0 + 210, 900, 40, color, 'center', 500, 'Mono', a);
  };
  door(300, ramp(T, 0.5, 1.4), C.dim, 'ONE-WAY', 'TAKE YOUR TIME', ramp(T, 0, 0.5));
  if (T > 1.5) { label(ctx, '✕', 510, 560, 160, hexA(C.dim, 0.5), 'center'); }
  door(1200, 0.5 + 0.5 * Math.sin(T * 2.2), C.orange, 'TWO-WAY', 'DECIDE FAST', ramp(T, 0.4, 0.9));
  const f = ramp(T, d * 0.55, d * 0.8); ctx.save(); ctx.strokeStyle = C.line; ctx.lineWidth = 3; ctx.strokeRect(660, 965, 600, 40); ctx.fillStyle = C.orange; ctx.shadowColor = C.orange; ctx.shadowBlur = 20; ctx.fillRect(664, 969, 592 * 0.7 * f, 32); ctx.restore();
  label(ctx, `${Math.round(70 * f)}% OF THE INFO`, 1290, 997, 38, C.line, 'left', 800, 'Mono', ramp(T, d * 0.5, d * 0.6));
};
P.cheap = (ctx, s, T) => {
  const d = s.dur, n = 1 + Math.floor(ramp(T, 0.2, d * 0.85) * 15), r = rng(3);
  drawPolys(ctx, SH.bigplane, [1080, 360, 1780, 680], ramp(T, 0, 1.5), { width: 3, color: C.dim }); label(ctx, '1 BIG BET', 1430, 780, 56, C.dim);
  for (let j = 0; j < n; j++) { const cx = 220 + (j % 5) * 150, cy = 330 + Math.floor(j / 5) * 150, b = Math.sin(T * 2 + j) * 8; drawPolys(ctx, SH.glider, [cx - 60, cy - 30 + b, cx + 60, cy + 30 + b], ramp(T, 0.2 + j * 0.12, 0.6 + j * 0.12), { width: 2, color: C.orange, pen: false }); if (j % 4 === 2) label(ctx, '✓', cx + 55, cy - 25, 40, C.line); }
  label(ctx, `${n} SMALL BETS`, 520, 780, 56, C.orange);
  kinetic(ctx, 'SMALL BETS, MANY TIMES.', W / 2, 940, 64, T - d * 0.75);
};
P.flipseq = (ctx, s, T) => {
  const d = s.dur, vals = s.vis.vals, seg = d * 0.12, idx = Math.min(vals.length - 1, Math.floor(T / seg)), lt = T - idx * seg;
  flap(ctx, W / 2, 420, vals[idx], ramp(lt, 0, seg * 0.8), 220, { from: idx ? vals[idx - 1].padStart(vals[idx].length, ' ') : null });
  label(ctx, 'DAYS', W / 2, 640, 70, C.line, 'center', 600);
  kinetic(ctx, 'NOT MORE TIME. USED DIFFERENTLY.', W / 2, 820, 76, T - d * 0.5, { accent: [4, 5] });
};
P.end = (ctx, s, T) => {
  kinetic(ctx, 'SPEED IS A SKILL.', W / 2, 400, 140, T);
  kinetic(ctx, 'START YOUR 10 DAYS.', W / 2, 540, 96, T - 0.6, { color: C.orange, glow: true });
  const b = ramp(T, 1.2, 1.8); ctx.save(); ctx.globalAlpha = b; ctx.strokeStyle = C.line; ctx.lineWidth = 4; ctx.beginPath(); ctx.roundRect(W / 2 - 280, 640, 560, 110, 24); ctx.stroke(); ctx.restore();
  label(ctx, 'SUBSCRIBE', W / 2, 717, 64, C.line, 'center', 800, 'Cond', b);
};

// ---------- composition ----------
function sceneAt(t) { for (const s of TL) if (t >= s.t0 && t < s.t0 + s.dur) return s; return TL[TL.length - 1]; }
function renderScene(ctx, s, T, t) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H);
  camera(ctx, T, s.dur, s.i); drawBG(ctx, t); dust(ctx, t);
  (P[s.vis.k] || (() => { }))(ctx, s, T);
  ctx.restore();
  hud(ctx, s.sec, t, TOTAL);
}
function intro(ctx, t) {
  const cx0 = W / 2, cy0 = H / 2 - 40, r = rng(Math.floor(t * 48) + 1), sh = Math.max(0, 1 - t / 0.5) * 30;
  const ox = (r() - 0.5) * 2 * sh, oy = (r() - 0.5) * 2 * sh;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); drawBG(ctx, t); ctx.restore();
  for (let k = 0; k < 56; k++) { const a = k * Math.PI * 2 / 56 + 0.05 * Math.sin(k), r1 = 260 + 1000 * easeOut(t / 0.35) + (k % 5) * 30, r0 = r1 + 260 + (k % 3) * 140; ctx.save(); ctx.strokeStyle = k % 4 ? hexA(C.line, 0.8) : C.orange; ctx.lineWidth = k % 4 ? 4 : 8; ctx.beginPath(); ctx.moveTo(cx0 + Math.cos(a) * r1, cy0 + Math.sin(a) * r1); ctx.lineTo(cx0 + Math.cos(a) * r0, cy0 + Math.sin(a) * r0); ctx.stroke(); ctx.restore(); }
  [0, 0.12].forEach((dl, j) => { const tt = t - dl; if (tt > 0 && tt < 0.7) { const rr = 120 + tt * 2000; ctx.save(); ctx.strokeStyle = j ? C.line : C.orange; ctx.lineWidth = 18 * (1 - tt / 0.7); ctx.shadowColor = C.orange; ctx.shadowBlur = 30; ctx.beginPath(); ctx.ellipse(cx0, cy0, rr, rr * 0.6, 0, 0, 7); ctx.stroke(); ctx.restore(); } });
  let sc = 1 + 2 * (1 - easeOut(t / 0.18)); const m = t > 0.72 ? ease((t - 0.72) / 0.3) : 0; sc *= 1 - m * 0.7;
  const cx = lerp(cx0, 1380, m), cy = lerp(cy0, 474, m);
  ctx.save(); ctx.font = font(560 * sc, 800, 'Mono'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = '#04102A'; ctx.fillText('10', cx + ox + 16, cy + oy + 18);
  ctx.fillStyle = C.orange; ctx.shadowColor = C.orange; ctx.shadowBlur = 60; ctx.fillText('10', cx + ox, cy + oy); ctx.restore();
  if (t > 0.3) { const a = easeOut((t - 0.3) / 0.15); label(ctx, 'DAYS', cx + ox, cy + lerp(370, 200, m) + oy + (1 - a) * 40, lerp(150, 60, m), C.line, 'center', 800, 'Cond', a); }
  if (t < 0.12) { ctx.save(); ctx.fillStyle = `rgba(255,236,210,${0.9 * (1 - t / 0.12)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
window.renderFrame = function (t) {
  const s = sceneAt(t), T = t - s.t0;
  renderScene(X, s, T, t);
  // scan-line wipe from the previous scene
  if (s.i > 0 && T < 0.55) {
    const prev = TL[s.i - 1]; renderScene(OX, prev, prev.dur - 0.001, t);
    const sx = W * easeOut(T / 0.55); X.save(); X.beginPath(); X.rect(sx, 0, W - sx, H); X.clip(); X.drawImage(OFF, 0, 0); X.restore(); scanBar(X, sx);
  }
  if (t < 1.1) { OX.save(); OX.setTransform(1, 0, 0, 1, 0, 0); intro(OX, t); OX.restore(); X.save(); X.globalAlpha = t > 0.98 ? 1 - ease((t - 0.98) / 0.12) : 1; X.drawImage(OFF, 0, 0); X.restore(); }
  const g = clamp((TOTAL - t) / 1.5); if (g < 1) { X.save(); X.fillStyle = `rgba(0,0,0,${1 - g})`; X.fillRect(0, 0, W, H); X.restore(); }
};
window.TOTAL = TOTAL;
