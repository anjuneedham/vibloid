// sets.js: three reusable locations. All anchored to GY (ground line) and CX (centre), extended past the frame.
import { E, V, mood, layer, backdrop, rr, seg, circle, ring, linGrad, glow, alpha, shade, rng, ease, prog, clamp } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';

export const GYf = () => E.H * V(0.8, 0.68);

// a line chart that draws itself on a monitor. trend > 0 up, < 0 down
function chartLine(g, x, y, w, h, t, trend, color, seed = 1) {
  const r = rng(seed), n = 26, pts = [];
  let v = 0.5;
  for (let i = 0; i < n; i++) { v += (r() - 0.5) * 0.16 + trend * 0.03; v = clamp(v, 0.08, 0.92); pts.push([x + 10 + (w - 20) * (i / (n - 1)), y + h - 10 - (h - 20) * v]); }
  const k = clamp(t * 0.5 % 1.6 / 1.2);
  g.strokeStyle = color; g.lineWidth = 3; g.lineJoin = 'round'; g.beginPath();
  const m = Math.max(2, Math.floor(n * k));
  for (let i = 0; i < m; i++) i ? g.lineTo(pts[i][0], pts[i][1]) : g.moveTo(pts[i][0], pts[i][1]);
  g.stroke();
}

// office at night: city window, desk with two monitors
export function office(g, t, cam, o = {}) {
  const M = mood(o.mood || 'interiorCool'), GY = GYf(), CX = E.W / 2, trend = o.chart === 'down' ? -1 : o.chart === 'flat' ? 0 : 1;
  layer(g, cam, 0.35, (g) => {
    g.fillStyle = linGrad(g, 0, -E.H, 0, GY, [M.dark, M.wall]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    const wx = CX + V(160, -300), wy = GY - V(640, 1020), ww = V(880, 620), wh = V(480, 520);
    FX.windowFrame(g, { x: wx, y: wy, w: ww, h: wh, cols: 3, frame: shade(M.wall, -0.55), bar: 10, blinds: 0 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, M.sky); g.fillRect(x, y, w, h);
      FX.moon(g, x + w * 0.8, y + h * 0.24, 30);
      FX.skyline(g, { x, y: y + h, w, maxH: h * 0.7, color: alpha(shade(M.wall, -0.3), 0.92), windowColor: alpha(M.practical, 0.85), seed: 7 });
    });
    for (const x of [CX - V(900, 520), CX - V(780, 400)]) { g.fillStyle = shade(M.wall, 0.14); g.fillRect(x, GY - V(560, 900), 90, 8); }
  });
  layer(g, cam, 0.7, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 30, 0, GY + 700, [shade(M.floor, 0.06), M.dark]); g.fillRect(-E.W, GY - 30, E.W * 3, E.H * 2);
    FX.floorLines(g, GY - 30, GY + 700, 'rgba(0,0,0,.22)', 0.07);
    const dx = CX - V(760, 520), dw = V(1020, 1040);
    g.fillStyle = shade(M.wall, -0.45); g.fillRect(dx, GY - 120, dw, 120);
    g.fillStyle = shade(M.wall, -0.1); g.fillRect(dx - 16, GY - 136, dw + 32, 18);
    const mw = V(300, 360), mh = V(180, 220), my = GY - 150 - mh - V(40, 40);
    [dx + dw * 0.2, dx + dw * 0.62].forEach((mx, i) => FX.screen(g, { x: mx, y: my, w: mw, h: mh, glowC: i ? '#ffb86b' : '#7fd0d6', a: 0.3 }, (g, x, y, w, h) => {
      g.fillStyle = 'rgba(0,0,0,.15)'; g.fillRect(x, y, w, h);
      for (let k = 1; k < 4; k++) { g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(x, y + (h * k) / 4, w, 1.5); }
      chartLine(g, x, y, w, h, t, i ? -trend : trend, i ? '#ff6b6b' : '#7dffb0', 3 + i * 5);
    }));
    FX.pool(g, CX, GY + 14, 460, 70, M.key, 0.16);
  });
  return { GY, CX, M };
}

// bank hall: columns, marble floor, round vault door. door: 0 = wide open, 1 = shut
export function bank(g, t, cam, o = {}) {
  const M = mood(o.mood || 'interiorCool'), GY = GYf(), CX = E.W / 2, door = o.door ?? 0.25;
  layer(g, cam, 0.35, (g) => {
    g.fillStyle = linGrad(g, 0, -E.H, 0, GY, [M.dark, shade(M.wall, 0.05)]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    for (let i = -4; i <= 6; i++) { const x = CX + i * V(300, 280) - 60; g.fillStyle = shade(M.wall, 0.12); g.fillRect(x, GY - V(760, 1200), 90, V(760, 1200)); g.fillStyle = shade(M.wall, 0.3); g.fillRect(x + 70, GY - V(760, 1200), 14, V(760, 1200)); }
    const vx = CX + V(80, 0), vy = GY - V(330, 560), R = V(250, 290);
    g.fillStyle = '#05070d'; circle(g, vx, vy, R * 1.05, '#05070d'); glow(g, vx, vy, R * 1.6, M.key, 0.12 + 0.18 * (1 - door));
    const sx = 0.22 + 0.78 * door, cx = vx + (1 - door) * R * 1.25;   // swung door: narrower and pushed aside
    g.save(); g.translate(cx, vy); g.scale(sx, 1);
    circle(g, 0, 0, R, shade(M.wall, 0.28)); ring(g, 0, 0, R * 0.92, 10, shade(M.wall, -0.2)); ring(g, 0, 0, R * 0.6, 6, shade(M.wall, 0.5));
    for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2 + 0.3 * door; seg(g, [[0, 0], [Math.cos(a) * R * 0.5, Math.sin(a) * R * 0.5]], 9, shade(M.wall, 0.55)); }
    circle(g, 0, 0, R * 0.12, shade(M.wall, 0.6)); g.restore();
  });
  layer(g, cam, 0.7, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 30, 0, GY + 700, [shade(M.floor, 0.14), M.dark]); g.fillRect(-E.W, GY - 30, E.W * 3, E.H * 2);
    for (let i = -10; i <= 14; i++) seg(g, [[CX + i * 140, GY - 30], [CX + i * 340 - 200, GY + 700]], 1.5, 'rgba(255,255,255,.05)');
    FX.counter(g, { x: CX - V(980, 700), y: GY - 30, w: V(560, 420), h: 120, color: shade(M.wall, -0.4), top: shade(M.wall, 0.05), doors: 5 });
    FX.pool(g, CX, GY + 20, 520, 80, M.key, 0.2);
  });
  FX.lightCone(g, CX, -40, { angle: Math.PI / 2, spread: 0.5, len: GY + 80, color: M.key, a: 0.08 });
  return { GY, CX, M };
}

// city street at night with an anonymous glowing tower (no real branding)
export function street(g, t, cam, o = {}) {
  const M = mood(o.mood || 'night'), GY = GYf(), CX = E.W / 2;
  layer(g, cam, 0.15, (g) => { backdrop(g, M.sky); FX.stars(g, t, { area: [0, 0, E.W, E.H * 0.5], count: 70, seed: 4 }); FX.moon(g, CX - V(520, 260), E.H * V(0.2, 0.18), V(46, 52)); });
  layer(g, cam, 0.35, (g) => FX.skyline(g, { x: -400, y: GY - V(60, 0), w: E.W + 800, maxH: V(560, 900), color: alpha(shade(M.wall, -0.25), 0.95), windowColor: alpha(M.practical, 0.6), seed: 12 }));
  layer(g, cam, 0.55, (g) => {
    const tx = CX + V(300, 140), tw = V(260, 300), th = V(760, 1160), ty = GY - th + 20;
    g.fillStyle = shade(M.wall, -0.1); g.fillRect(tx, ty, tw, th);
    const r = rng(9);
    for (let yy = ty + 24; yy < GY - 30; yy += 30) for (let xx = tx + 16; xx < tx + tw - 20; xx += 28) { if (r() < (o.lit ?? 0.65)) { g.fillStyle = alpha(M.practical, 0.85); g.fillRect(xx, yy, 14, 16); } }
    seg(g, [[tx + tw / 2, ty], [tx + tw / 2, ty - 90]], 6, shade(M.wall, 0.2)); glow(g, tx + tw / 2, ty - 92, 44 + 10 * Math.sin(t * 3), '#ff5a5a', 0.7);
    glow(g, tx + tw / 2, ty + th * 0.4, tw * 1.6, M.rim, 0.07);
  });
  layer(g, cam, 0.85, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 10, 0, GY + 500, [shade(M.road, 0.05), M.dark]); g.fillRect(-E.W, GY - 10, E.W * 3, E.H * 2);
    FX.lampPost(g, CX - V(560, 330), GY, V(340, 420), { light: M.practical, a: 0.2 });
    FX.lampPost(g, CX + V(700, 420), GY, V(340, 420), { light: M.practical, a: 0.2 });
    FX.pool(g, CX - V(500, 300), GY + 18, 260, 36, M.practical, 0.25);
  });
  if (o.rain) FX.rain(g, t, { count: 140 });
  return { GY, CX, M };
}

export const SETS = { office, bank, street };
