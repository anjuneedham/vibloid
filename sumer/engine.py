"""Sumer: 2.5D diorama engine. RGB float32 frames, 1920x1080.
Camera: x_s = F*(X-camX)/(D-camZ)+960 ; layers sit at depth D, F=9.2 (wall D=10 => 0.92 px/unit).
Handoff fixes applied here: 2 (flowing robe shadow, blur grows away from the wall),
3 (cool moon-bounce fill so the left shelves don't read black), 4 (feathered dark backing behind text)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import assets as A

W, H, FPS = 1920, 1080, 30
F = 9.2
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_T = os.path.join(HERE, 'fonts', 'CrimsonText-SemiBold.ttf')
FONT_I = os.path.join(HERE, 'fonts', 'CrimsonText-Italic.ttf')
GOLD_T, GOLD_B = A.hexc('#ffe7a8'), A.hexc('#b7862c')
LAMPC = A.hexc('#ffb565'); AMB = A.hexc('#3e5068') * 0.20; MOON = A.hexc('#9fb8d0')
cv2.setNumThreads(1)

def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def eo(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 3
def lerp(a, b, p): return a + (b - a) * p

# ------------------------------------------------------------------ layers
class Layer:
    def __init__(s, img, D, ps, X0, Y0):
        s.img = img; s.D = D; s.ps = ps; s.X0 = X0; s.Y0 = Y0
    def M(s, cam):
        cx, cy, cz = cam
        k = F / (s.D - cz); a = k * s.ps
        return np.float32([[a, 0, k * (s.X0 - cx) + W / 2], [0, a, k * (s.Y0 - cy) + H / 2]])
    def warp(s, cam):
        return cv2.warpAffine(s.img, s.M(cam), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

def proj(X, Y, D, cam):
    k = F / (D - cam[2]); return (k * (X - cam[0]) + W / 2, k * (Y - cam[1]) + H / 2, k)

_L = {}
def layers():
    if _L: return _L
    def f(n): return A.load(n).astype(np.float32) / 255
    wall = A.premul(f('wall')); sh = A.premul(f('shelves')); ld = A.premul(f('ledge')); fg = A.premul(f('fg'))
    sx0, sy0 = A.SKY_CENTER[0] - A.SKY_W / 2 * A.SKY_PS, A.SKY_CENTER[1] - A.SKY_H / 2 * A.SKY_PS
    _L['sky'] = Layer(f('sky'), 60.0, A.SKY_PS, sx0, sy0)
    _L['sky_ruin'] = Layer(f('sky_ruin'), 60.0, A.SKY_PS, sx0, sy0)
    _L['wall'] = Layer(wall, 10.0, 1.0, -A.WALL_W / 2, -A.WALL_H / 2)
    _L['wallblur'] = Layer(cv2.GaussianBlur(wall, (0, 0), 2.2), 10.0, 1.0, -A.WALL_W / 2, -A.WALL_H / 2)
    _L['shelves'] = Layer(sh, A.SH_D, A.SH_PS * A.SH_D / 10, A.SH_X0 * A.SH_D / 10, A.SH_Y0 * A.SH_D / 10)
    _L['ledge'] = Layer(ld, 10.0 - 0.02, A.LD_PS, A.LD_X0, A.LD_Y0)
    _L['fg'] = Layer(fg, A.FG_D, A.FG_PS * 0.62, A.FG_X0 * 0.62, A.FG_Y0 * 0.62)
    rng = np.random.default_rng(1)
    _L['grain'] = [(rng.normal(0, 1, (H, W)).astype(np.float32)) for _ in range(6)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    _L['vig'] = (1 - 0.62 * A.sstep(0.45, 1.25, r))[..., None].astype(np.float32)
    _L['haze'] = A.fbm(540, 960, 501, 5, 3).astype(np.float32)
    qy, qx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    _L['q'] = (qx * 4, qy * 4)
    x = np.linspace(0, 1, 256)
    R = np.clip(x ** 1.06 + 0.05 * np.sin(np.pi * x) * x, 0, 1)
    G = np.clip(x ** 1.02, 0, 1)
    B = np.clip(0.035 + x * 0.92 + 0.05 * (1 - x) * x * 2 - 0.06 * x ** 3, 0, 1)
    _L['lut'] = (np.dstack([R, G, B]) * 255).astype(np.uint8).reshape(256, 1, 3)
    n = 420
    _L['dust'] = np.stack([rng.uniform(-1100, 1300, n), rng.uniform(-600, 500, n), rng.uniform(4.6, 9.8, n),
                           rng.uniform(0, 6.28, n), rng.uniform(0.3, 1.0, n)], 1)
    return _L

# ------------------------------------------------------------------ shadow figures (world coords on wall)
BOY = [(0.10, -0.73), (-0.02, -0.70), (-0.13, -0.60), (-0.20, -0.45), (-0.23, -0.28), (-0.24, -0.10), (-0.18, -0.05),
       (0.05, -0.08), (0.22, -0.13), (0.26, -0.11), (0.28, 0.0), (0.37, 0.0), (0.35, -0.04), (0.31, -0.18), (0.27, -0.24),
       (0.12, -0.26), (0.07, -0.31), (0.12, -0.37), (0.27, -0.41), (0.34, -0.43), (0.34, -0.47), (0.23, -0.49),
       (0.15, -0.53), (0.15, -0.62), (0.17, -0.70)]
# Fix 2: robed teacher. Sloped shoulders, a sleeve hanging from the cane arm, a draped hem that flares and folds.
TEACH = [(-0.02, -0.875), (-0.075, -0.855), (-0.14, -0.80), (-0.165, -0.70), (-0.17, -0.58), (-0.19, -0.45), (-0.205, -0.30),
         (-0.235, -0.15), (-0.27, -0.04), (-0.30, 0.0), (-0.20, -0.012), (-0.10, 0.004), (0.0, -0.01), (0.10, 0.005), (0.19, -0.008),
         (0.24, 0.0), (0.205, -0.10), (0.17, -0.25), (0.145, -0.42), (0.13, -0.58), (0.16, -0.66), (0.21, -0.70), (0.19, -0.76),
         (0.11, -0.82), (0.06, -0.86)]
OLDMAN = [(-0.03, -0.80), (-0.10, -0.76), (-0.17, -0.66), (-0.22, -0.50), (-0.24, -0.30), (-0.28, -0.10), (-0.32, 0.0),
          (0.22, 0.0), (0.16, -0.18), (0.12, -0.40), (0.14, -0.55), (0.24, -0.60), (0.30, -0.66), (0.26, -0.70), (0.12, -0.70),
          (0.09, -0.74), (0.06, -0.78)]
_SP = {}
def sp(name, pts):
    if name not in _SP: _SP[name] = A.smooth_poly(pts, 8)
    return _SP[name]

def depth_blur(tmp, soft_near, soft_far, y_feet, y_head):
    """Fix 2: contact-sharp at the feet, softer the farther the body is from the wall (higher up)."""
    a = cv2.GaussianBlur(tmp, (0, 0), soft_near); b = cv2.GaussianBlur(tmp, (0, 0), soft_far)
    yy = np.arange(tmp.shape[0], dtype=np.float32)[:, None]
    w = np.clip((y_feet - yy) / max(1.0, (y_feet - y_head)), 0, 1)
    return a * (1 - w) + b * w

def draw_shadows(q, cam, t, boy=None, teacher=None, oldman=None, scale=0.25):
    def T(pts, X, Y, Hh, flip=1, rot=0):
        P = pts.copy(); P[:, 0] *= flip
        if rot:
            c, s_ = np.cos(rot), np.sin(rot); P = P @ np.float32([[c, s_], [-s_, c]])
        _, _, k = proj(0, 0, 10.0, cam)
        return np.stack([(k * (X + P[:, 0] * Hh - cam[0]) + W / 2) * scale, (k * (Y + P[:, 1] * Hh - cam[1]) + H / 2) * scale], 1)
    tmp = np.zeros_like(q)
    if boy:
        X, Y, Hh = boy['X'], boy['Y'], boy['H']; fl = boy.get('flinch', 0)
        pb = T(sp('boy', BOY), X - fl * 18, Y, Hh * (1 - 0.06 * fl), rot=-0.12 * fl)
        cv2.fillPoly(tmp, [np.round(pb * 8).astype(np.int32)], 1.0, cv2.LINE_AA, shift=3)
        hx, hy = X + (0.20 - 0.25 * fl) * Hh, Y - (0.80 - 0.1 * fl) * Hh
        c = T(np.float32([[0, 0]]), hx, hy, 1)[0]; _, _, k = proj(0, 0, 10, cam)
        cv2.ellipse(tmp, (int(c[0] * 8), int(c[1] * 8)), (int(0.078 * Hh * k * scale * 8), int(0.09 * Hh * k * scale * 8)), 25, 0, 360, 1.0, -1, cv2.LINE_AA, shift=3)
        st = T(np.float32([[0.33, -0.46], [0.52, -0.62]]), X, Y, Hh)
        cv2.line(tmp, tuple(np.int32(st[0])), tuple(np.int32(st[1])), 1.0, 1, cv2.LINE_AA)
        q[:] = np.maximum(q, cv2.GaussianBlur(tmp, (0, 0), boy.get('soft', 1.6)) * boy.get('a', 1.0))
        tmp[:] = 0
    for who, pts in (('teach', TEACH), ('old', OLDMAN)):
        fig = teacher if who == 'teach' else oldman
        if not fig: continue
        X, Y, Hh = fig['X'], fig['Y'], fig['H']
        sway = 0.012 * np.sin(t * 1.3)
        P = sp(who, pts).copy(); P[:, 0] += sway * (P[:, 1] < -0.05) * (1 + P[:, 1])   # hem sways slightly
        pt = T(P, X, Y, Hh, flip=fig.get('flip', 1))
        cv2.fillPoly(tmp, [np.round(pt * 8).astype(np.int32)], 1.0, cv2.LINE_AA, shift=3)
        hd = (0.0, -0.94) if who == 'teach' else (0.02, -0.86)
        c = T(np.float32([hd]), X, Y, Hh, flip=fig.get('flip', 1))[0]; _, _, k = proj(0, 0, 10, cam)
        cv2.ellipse(tmp, (int(c[0] * 8), int(c[1] * 8)), (int(0.062 * Hh * k * scale * 8), int(0.074 * Hh * k * scale * 8)), 0, 0, 360, 1.0, -1, cv2.LINE_AA, shift=3)
        if who == 'old':      # beard + raised finger
            b = T(np.float32([[0.06, -0.84], [0.11, -0.70], [0.0, -0.74]]), X, Y, Hh, flip=fig.get('flip', 1))
            cv2.fillPoly(tmp, [np.round(b * 8).astype(np.int32)], 1.0, cv2.LINE_AA, shift=3)
            wag = fig.get('wag', 0) * np.sin(t * 7)
            f0 = T(np.float32([[0.29, -0.66], [0.31 + wag * 0.03, -0.80]]), X, Y, Hh, flip=fig.get('flip', 1))
            cv2.line(tmp, tuple(np.int32(f0[0] * 8)), tuple(np.int32(f0[1] * 8)), 1.0, max(1, int(Hh * k * scale * 0.025)), cv2.LINE_AA, shift=3)
        if who == 'teach' and fig.get('angs'):
            sh = T(np.float32([[0.16, -0.72]]), X, Y, Hh)[0]
            angs = fig['angs']
            for j, ang in enumerate(angs):
                al = (j + 1) / len(angs); al = al ** 2 if len(angs) > 1 else 1
                Lp = Hh * k * scale
                hand = sh + Lp * 0.30 * np.array([np.cos(ang), np.sin(ang)])
                tip = hand + Lp * 0.62 * np.array([np.cos(ang + 0.25), np.sin(ang + 0.25)])
                # sleeve: a tapered drape from shoulder to wrist
                nrm = np.array([-np.sin(ang), np.cos(ang)])
                slv = np.array([sh - nrm * Lp * 0.05, hand - nrm * Lp * 0.022, hand + nrm * Lp * 0.03, sh + nrm * Lp * 0.10])
                cv2.fillPoly(tmp, [np.int32(slv * 8)], al, cv2.LINE_AA, shift=3)
                cv2.line(tmp, tuple(np.int32(hand * 8)), tuple(np.int32(tip * 8)), al * (0.9 if len(angs) == 1 else 0.55), max(1, int(Lp * 0.012) + 1), cv2.LINE_AA, shift=3)
        feet = T(np.float32([[0, 0]]), X, Y, Hh)[0][1]; head = T(np.float32([[0, -1.0]]), X, Y, Hh)[0][1]
        s0 = fig.get('soft', 1.8)
        q[:] = np.maximum(q, depth_blur(tmp, s0 * 0.6, s0 * 2.2, feet, head) * fig.get('a', 1.0))
        tmp[:] = 0

def cane_angles(t, strikes, up=-1.75, down=0.25, dur=0.11):
    def ang(tt):
        a = up
        for s in strikes:
            if s - 0.35 < tt < s: a = up - 0.25 * ease((tt - s + 0.35) / 0.35)
            elif s <= tt < s + dur: a = lerp(up - 0.25, down, ease((tt - s) / dur))
            elif s + dur <= tt < s + 0.9: a = lerp(down, up, ease((tt - s - dur - 0.15) / 0.6))
        return a
    moving = any(s <= t < s + dur + 0.03 for s in strikes)
    if moving:
        return [ang(t - 1 / FPS + j / 9 / FPS) for j in range(10)]
    return [ang(t)]

# ------------------------------------------------------------------ text
class Text:
    def __init__(s, txt, size, font=FONT_T, track=0.0, smallcaps=False):
        s.glyphs = []; x = 0
        big = ImageFont.truetype(font, size); small = ImageFont.truetype(font, int(size * 0.78))
        first = True
        for ch in txt:
            f = big
            if smallcaps:
                f = big if (first and ch.isalpha()) else small
                first = (ch == ' ')
                ch = ch.upper()
            bb = f.getbbox(ch, anchor='ls')
            w, h = max(1, bb[2] - bb[0]), max(1, bb[3] - bb[1])
            im = Image.new('L', (w + 4, h + 4)); ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), ch, font=f, fill=255, anchor='ls')
            s.glyphs.append((np.asarray(im, np.float32) / 255, x + bb[0] - 2, bb[1] - 2))
            x += f.getlength(ch) + track * size
        s.width = x - track * size; s.size = size
        s.top = min(g[2] for g in s.glyphs); s.bot = max(g[2] + g[0].shape[0] for g in s.glyphs)

def put_text(fr, T, cx, base, t, t0, t1=99, stagger=0.035, dur=0.5, track_in=0.35, sweep=None, color=None, alpha=1.0, glow=0.35, backing=0.5):
    """Kinetic gold text: per-letter fade + track-in, optional light sweep. In-place on fr.
    Fix 4: `backing` darkens a feathered patch behind the words so they hold on bright wall."""
    if t < t0 or t > t1 + 0.6: return
    out = 1 - ease((t - t1) / 0.6)
    pad = int(40 + T.size * 0.5)
    wid = T.width
    cw, ch = int(wid * (1 + track_in) + pad * 2), int(T.bot - T.top + pad * 2)
    m = np.zeros((ch, cw), np.float32)
    for i, (g, gx, gy) in enumerate(T.glyphs):
        a = eo((t - t0 - i * stagger) / dur) * out * alpha
        if a <= 0: continue
        rel = (gx + g.shape[1] / 2) - wid / 2
        x = int(cw / 2 + rel * (1 + track_in * (1 - a)) - g.shape[1] / 2); y = int(pad + gy - T.top)
        if 0 <= x and x + g.shape[1] <= cw:
            m[y:y + g.shape[0], x:x + g.shape[1]] = np.maximum(m[y:y + g.shape[0], x:x + g.shape[1]], g * a)
    if m.max() <= 0: return
    x0, y0 = int(cx - cw / 2), int(base + T.top - pad)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + cw), min(H, y0 + ch)
    if xa >= xb or ya >= yb: return
    m = m[ya - y0:yb - y0, xa - x0:xb - x0]
    reg = fr[ya:yb, xa:xb]
    if backing > 0:
        lum = float(reg.mean())
        k = backing * np.clip((lum - 0.12) / 0.35, 0.25, 1.0)          # only as much as the wall needs
        bk = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=max(1, int(T.size * 0.05))), (0, 0), T.size * 0.22)
        bk = np.clip(bk * 2.2, 0, 1)
        reg *= (1 - k * bk)[..., None]
    sh = cv2.GaussianBlur(m, (0, 0), T.size * 0.06)
    reg *= (1 - 0.55 * np.roll(np.roll(sh, 3, 0), 2, 1))[..., None]
    gy = np.linspace(0, 1, m.shape[0])[:, None, None]
    col = (GOLD_T * (1 - gy) + GOLD_B * gy) if color is None else np.broadcast_to(np.asarray(color, np.float32), (m.shape[0], 1, 3))
    gain = np.ones((1, m.shape[1], 1), np.float32)
    if sweep is not None and sweep <= t <= sweep + 1.0:
        s = lerp(-0.2, 1.2, (t - sweep) / 1.0) * m.shape[1]
        xs = np.arange(m.shape[1])
        gain = gain + 1.4 * np.exp(-((xs - s) / (m.shape[1] * 0.06)) ** 2)[None, :, None]
    gl = cv2.GaussianBlur(m, (0, 0), T.size * 0.12)
    reg += gl[..., None] * A.hexc('#ffb45a') * glow
    reg[:] = reg * (1 - m[..., None]) + np.clip(col * gain, 0, 1.6) * m[..., None]

def rule(fr, x0, x1, y, p, a=1.0):
    if p <= 0 or a < 0.03: return
    xe = int(lerp(x0, x1, eo(p)))
    cv2.line(fr, (int(x0), int(y)), (xe, int(y)), tuple(float(c) * a for c in A.hexc('#d4a937')), 2, cv2.LINE_AA)

# ------------------------------------------------------------------ the diorama render
def flicker(t):
    return 1 + 0.07 * np.sin(t * 13.1) + 0.05 * np.sin(t * 23.7 + 1) + 0.04 * np.sin(t * 7.3 + 2) + 0.03 * np.sin(t * 41 + 0.5)

def diorama(t, cam, shadows=None, wall_blur=0.0, lamp_gain=1.0, fg=True, moon=1.0, sky='sky', sky_tint=None, fill=1.0, sky_mix=0.0, smoke=0.0):
    L = layers()
    far = L[sky].warp(cam)
    if sky_mix > 0:
        far = far * (1 - sky_mix) + L['sky_ruin'].warp(cam) * sky_mix
    if smoke > 0:   # rolling smoke in the doorway view
        n = cv2.resize(np.roll(L['haze'], int(t * 40) % 540, 0), (W, H))
        n = A.sstep(0.35, 0.75, n)[..., None] * smoke
        far = far * (1 - 0.8 * n) + n * A.hexc('#5a4a40') * 0.9
    if sky_tint is not None:
        far = far * (1 - sky_tint[1]) + (far.mean(2, keepdims=True) * 0.5 + 0.5) * sky_tint[0] * sky_tint[1]
    wl = (L['wallblur'] if wall_blur > 0.5 else L['wall']).warp(cam)
    C = wl[..., :3]; Aa = wl[..., 3:4]
    for name in ('shelves', 'ledge'):
        l = L[name].warp(cam); a = l[..., 3:4]
        C = l[..., :3] + C * (1 - a); Aa = a + Aa * (1 - a)
    qx, qy = L['q']
    lx, ly, k = proj(*A.LAMP_XY, 10.0, cam)
    fl = flicker(t) * lamp_gain
    r = 900 * k
    d2 = ((qx - lx) ** 2 + ((qy - ly) * 1.15) ** 2) / (r * r)
    lamp = fl / (1 + d2 * 2.6) ** 1.5
    sm = np.zeros_like(qx)
    if shadows: shadows(sm, cam, t)
    lamp = lamp * (1 - 0.88 * sm)
    # Fix 3: cool moon bounce from off-screen left, a weak second source that lifts the shelves
    bx, by, _ = proj(-1500, -150, 10.0, cam)
    bounce = 0.30 * fill / (1 + (((qx - bx) ** 2 + (qy - by) ** 2) / (1300 * k) ** 2) * 1.6) ** 1.2
    lit = AMB[None, None] * (1 - 0.6 * sm[..., None]) + lamp[..., None] * LAMPC[None, None] * 1.55 + bounce[..., None] * MOON[None, None] * moon * (1 - 0.5 * sm[..., None])
    lit = cv2.resize(lit, (W, H), interpolation=cv2.INTER_LINEAR)
    out = far * 0.62 * moon * (1 - Aa) + C * lit
    dx0, dy0, kd = proj(A.DOOR['x0'], A.DOOR['top'] - A.DOOR['r'], 10, cam)
    dx1, dy1, _ = proj(A.DOOR['x1'], A.FLOOR_Y, 10, cam)
    q = np.zeros((H // 4, W // 4), np.float32)
    poly = np.float32([[dx0, dy0], [dx1, dy0], [dx1 - 520 * kd, dy1 + 260 * kd], [dx0 - 900 * kd, dy1 + 260 * kd]]) / 4
    cv2.fillPoly(q, [np.int32(poly)], 1.0, cv2.LINE_AA)
    hz = L['haze']; o = int(t * 12) % 480
    hq = cv2.resize(np.roll(hz, o, 1)[::2, ::2], (W // 4, H // 4))
    q = cv2.GaussianBlur(q, (0, 0), 9) * (0.55 + 0.9 * hq)
    out += cv2.resize(q, (W, H))[..., None] * MOON * 0.11 * moon
    if fg and L['fg'].D - cam[2] > 1.3:
        f_ = L['fg'].warp(cam); a = f_[..., 3:4]
        out = f_[..., :3] * (0.18 + 0.22 * fl) + out * (1 - a)
    flame(out, t, lx, ly, k, fl)
    hz2 = cv2.resize(np.roll(hz, -int(t * 20) % 540, 0)[::2, ::2], (W // 4, H // 4))
    hzq = (hz2 - 0.35).clip(0, 1) * (0.25 + lamp * 0.6)
    out += cv2.resize(hzq, (W, H))[..., None] * A.hexc('#c08a5a') * 0.10
    dust(out, t, cam, lx, ly, r)
    return out

def flame(out, t, lx, ly, k, fl):
    s = k * 1.0
    if s < 0.3 or fl <= 0.05: return
    hgt = (16 + 2.5 * np.sin(t * 17) + 1.5 * np.sin(t * 29)) * s
    wid = 5.5 * s
    sway = 1.5 * s * np.sin(t * 9)
    x0, y0, x1, y1 = int(lx - 80 * s), int(ly - 90 * s), int(lx + 80 * s), int(ly + 40 * s)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    v = (ly - yy) / hgt
    u = (xx - lx - sway * np.clip(v, 0, 1) ** 2) / (wid * (1 - np.clip(v, 0, 1)) ** 0.8 * np.clip(v * 4 + 0.3, 0, 1) + 1e-3)
    core = np.clip(1 - u * u, 0, 1) * (v > -0.15) * (v < 1)
    core = cv2.GaussianBlur(core.astype(np.float32), (0, 0), max(0.6, s * 0.8))
    col = np.dstack([np.ones_like(v), 0.55 + 0.4 * np.clip(1 - v, 0, 1), 0.2 + 0.6 * np.clip(0.6 - v, 0, 1) ** 2])
    out[y0:y1, x0:x1] += core[..., None] * col * 2.2 * min(1.0, fl)
    qx, qy = layers()['q']
    d = np.sqrt((qx - lx) ** 2 + (qy - ly + 8 * s) ** 2)
    g = (np.exp(-d / (40 * s)) * 0.55 + np.exp(-d / (200 * s)) * 0.22) * fl
    out += cv2.resize(g.astype(np.float32), (W, H))[..., None] * A.hexc('#ffb060')

def dust(out, t, cam, lx, ly, r):
    D = layers()['dust']
    X = D[:, 0] + np.sin(t * 0.3 + D[:, 3]) * 25 + t * 6
    Y = D[:, 1] - t * 7 * D[:, 4] + np.cos(t * 0.5 + D[:, 3]) * 10
    Y = (Y + 600) % 1100 - 600
    dz = D[:, 2] - cam[2]
    ok = dz > 0.6
    k = F / np.where(ok, dz, 1)
    xs = k * (X - cam[0]) + W / 2; ys = k * (Y - cam[1]) + H / 2
    near = np.exp(-((xs - lx) ** 2 + (ys - ly) ** 2) / (2 * (r * 1.1) ** 2))
    lay = np.zeros((H // 2, W // 2), np.float32); big = np.zeros((H // 4, W // 4), np.float32)
    for i in np.nonzero(ok & (xs > -50) & (xs < W + 50) & (ys > -50) & (ys < H + 50))[0]:
        b = (0.12 + 0.9 * near[i]) * D[i, 4] * (0.6 + 0.4 * np.sin(t * 3 + D[i, 3] * 5))
        if dz[i] < 2.2:
            cv2.circle(big, (int(xs[i] / 4), int(ys[i] / 4)), int(3 + 4 / dz[i]), b * 0.25, -1, cv2.LINE_AA)
        else:
            cv2.circle(lay, (int(xs[i] * 4), int(ys[i] * 4)), max(2, int(5 * k[i] / 2 * 0.25 * 4)), b, -1, cv2.LINE_AA, shift=3)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8)
    out += cv2.resize(lay, (W, H))[..., None] * A.hexc('#ffd59a') * 0.9
    out += cv2.resize(cv2.GaussianBlur(big, (0, 0), 1.5), (W, H))[..., None] * A.hexc('#ffcf90')

def motes(out, t, seed=0, n=160, col='#ffd59a', amt=0.6, center=None):
    """Lightweight dust for non-room dioramas (screen space)."""
    rng = np.random.default_rng(seed)
    P = rng.uniform(0, 1, (n, 4))
    lay = np.zeros((H // 2, W // 2), np.float32)
    for x, y, ph, z in P:
        xs = (x * W + np.sin(t * 0.3 + ph * 6) * 30 + t * 8 * z) % W
        ys = (y * H - t * 12 * z) % H
        b = (0.3 + 0.7 * z) * (0.6 + 0.4 * np.sin(t * 3 + ph * 20))
        if center is not None:
            b *= 0.25 + np.exp(-((xs - center[0]) ** 2 + (ys - center[1]) ** 2) / (2 * 500 ** 2))
        cv2.circle(lay, (int(xs / 2 * 8), int(ys / 2 * 8)), int((1 + 2 * z) * 8), b, -1, cv2.LINE_AA, shift=3)
    out += cv2.resize(cv2.GaussianBlur(lay, (0, 0), 0.8), (W, H))[..., None] * A.hexc(col) * amt

# ------------------------------------------------------------------ post
def post(fr, t, flash=0.0, leak=None, flare=None, fid=0, fade=0.0):
    L = layers()
    if flare is not None:
        (fx, fy), amt = flare
        qx, qy = L['q']; d = np.sqrt((qx - fx) ** 2 + (qy - fy) ** 2)
        g = (np.exp(-d / 500) * 1.3 + 0.5) * amt
        fr += cv2.resize(g.astype(np.float32), (W, H))[..., None] * A.hexc('#ffc27a')
        st = np.exp(-((qy - fy) / 6) ** 2) * np.exp(-np.abs(qx - fx) / 700) * amt * 0.8
        fr += cv2.resize(st.astype(np.float32), (W, H))[..., None] * A.hexc('#ffd8a0')
    if leak is not None:
        p, amt = leak
        qx, qy = L['q']
        u = (qx + qy * 0.35) / (W * 1.2) - p
        band = np.exp(-(u / 0.16) ** 2) * amt
        col = np.dstack([band * 1.3, band * 0.62 + np.exp(-(u / 0.07) ** 2) * amt * 0.5, band * 0.25])
        fr += cv2.resize(col.astype(np.float32), (W, H))
    if flash > 0:
        fr *= 1 + flash * 0.35
        fr += A.hexc('#ff9a40') * flash * 0.05
    q = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = np.clip(q - 0.62, 0, None)
    b = cv2.GaussianBlur(b, (0, 0), 4) * 0.6 + cv2.GaussianBlur(b, (0, 0), 16) * 0.6
    fr += cv2.resize(b, (W, H))
    fr = fr / (1 + 0.22 * fr) * 1.22
    fr *= L['vig']
    if fade > 0: fr *= (1 - fade)
    u8 = (np.clip(fr, 0, 1) * 255).astype(np.uint8)
    for c, s in ((0, 1.0016), (2, 0.9984)):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        u8[..., c] = cv2.warpAffine(np.ascontiguousarray(u8[..., c]), M, (W, H), borderMode=cv2.BORDER_REFLECT)
    u8 = cv2.LUT(u8, L['lut'])
    g = L['grain'][fid % 6]
    out = u8.astype(np.int16) + (g * 5.5).astype(np.int16)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

def nudge_cam(cam, t, punches, amt=55):
    cx, cy, cz = cam
    for p in punches:
        if p <= t < p + 0.6:
            e = np.exp(-(t - p) / 0.12) * np.sin((t - p) * 40) * 0.5 + np.exp(-(t - p) / 0.18)
            cz += 0.05 * e; cy += amt * 0.06 * e
    return (cx, cy, cz)

def flash_at(t, punches, k=1.0):
    v = 0
    for p in punches:
        if t >= p: v += np.exp(-(t - p) / 0.16) * k
        elif t > p - 0.04: v += (1 - (p - t) / 0.04) * k
    return v
