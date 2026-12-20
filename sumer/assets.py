"""Procedural asset generation for the Sumer edubba diorama (pre-rendered once, cached).
All images are float32 RGB(A) in 0..1, RGB channel order. Cached as uint8 .npy.
World units: wall pixels at depth D=10 (see engine.py for the camera model).
Fix 1 (handoff section 4): the wall is irregular, plastered mud-brick with cracks and worn edges."""
import os, numpy as np, cv2

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
os.makedirs(CACHE, exist_ok=True)

# ---------------------------------------------------------------- helpers
def fbm(h, w, seed, octaves=5, base=4, persist=0.55):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = base * (2 ** o)
        g = rng.random((max(2, int(h * s / max(h, w)) + 2), s + 2)).astype(np.float32)
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= persist
    out /= tot
    return np.clip((out - out.mean()) / (out.std() + 1e-6) * 0.18 + 0.5, 0, 1)

def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def hexc(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

def shade_hf(hgt, Ldir, strength=1.0):
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) * strength
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) * strength
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx * nz, -gy * nz
    L = np.array(Ldir, np.float32); L /= np.linalg.norm(L)
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hh = L + np.array([0, 0, 1], np.float32); Hh /= np.linalg.norm(Hh)
    sp = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1)
    return dif, sp, nz

def save(name, arr):
    np.save(os.path.join(CACHE, name + '.npy'), (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))

def load(name):
    p = os.path.join(CACHE, name + '.npy')
    return np.load(p) if os.path.exists(p) else None

def premul(rgba):
    out = rgba.copy(); out[..., :3] *= rgba[..., 3:4]; return out

def smooth_poly(pts, n=12, closed=True):
    P = np.array(pts, np.float32); m = len(P); out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out, np.float32)

# ---------------------------------------------------------------- clay tablet
def wedge(img, x, y, ang, size, depth=1.0, tail=2.2):
    c, s = np.cos(ang), np.sin(ang)
    def R(px, py): return (x + px * c - py * s, y + px * s + py * c)
    head = np.array([R(0, -size * 0.55), R(0, size * 0.55), R(size * 0.9, 0)], np.float32)
    tailp = np.array([R(size * 0.6, -size * 0.12), R(size * 0.6, size * 0.12), R(size * (0.6 + tail), 0)], np.float32)
    cv2.fillPoly(img, [np.round(head * 4).astype(np.int32)], depth, cv2.LINE_AA, shift=2)
    cv2.fillPoly(img, [np.round(tailp * 4).astype(np.int32)], depth * 0.7, cv2.LINE_AA, shift=2)

def tablet_maps(W, H, seed, rows=True, rect=None, tally=None, bulge=0.5, edge=None, wedge_size=None, clay=None, rough=1.0):
    rng = np.random.default_rng(seed)
    edge = edge or min(W, H) * 0.16
    mask = np.zeros((H, W), np.uint8)
    pad = int(min(W, H) * 0.03) + 2
    rr = int(min(W, H) * 0.14)
    cv2.rectangle(mask, (pad + rr, pad), (W - pad - rr, H - pad), 255, -1)
    cv2.rectangle(mask, (pad, pad + rr), (W - pad, H - pad - rr), 255, -1)
    for cx, cy in [(pad + rr, pad + rr), (W - pad - rr, pad + rr), (pad + rr, H - pad - rr), (W - pad - rr, H - pad - rr)]:
        cv2.circle(mask, (cx, cy), rr, 255, -1, cv2.LINE_AA)
    wob = (fbm(H, W, seed + 7, 3, 3) - 0.5)
    m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), max(1, min(W, H) * 0.01)) + wob * 0.35
    alpha = sstep(0.42, 0.58, m)
    dist = cv2.distanceTransform((alpha > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    prof = np.sqrt(np.clip(1 - (1 - np.clip(dist / edge, 0, 1)) ** 2, 0, 1))
    hgt = prof * bulge * edge
    n1 = fbm(H, W, seed + 1, 6, 6)
    n2 = fbm(H, W, seed + 2, 4, 40)
    hgt += ((n1 - 0.5) * edge * 0.12 + (n2 - 0.5) * edge * 0.03) * rough
    pits = (rng.random((H, W)) > (0.9985 if rough >= 1 else 0.99985)).astype(np.float32)
    pits = cv2.GaussianBlur(pits, (0, 0), 1.2) * 6
    hgt -= pits * edge * 0.05
    inc = np.zeros((H, W), np.float32)
    ws = wedge_size or max(3.0, min(W, H) * 0.035)
    if rows:
        x0, y0, x1, y1 = rect or (0.1, 0.1, 0.9, 0.9)
        ruling = ws * 2.6
        y = y0 * H + ruling * 0.6
        while y < y1 * H - ruling * 0.3:
            cv2.line(inc, (int(x0 * W), int(y + ruling * 0.5)), (int(x1 * W), int(y + ruling * 0.5)), 0.35, max(1, int(ws * 0.12)), cv2.LINE_AA)
            x = x0 * W + rng.random() * ws
            while x < x1 * W - ws * 2:
                k = rng.random()
                if k < 0.45:
                    wedge(inc, x, y, 0.0, ws, 1.0, tail=rng.uniform(1.2, 2.4))
                elif k < 0.7:
                    wedge(inc, x + ws * 0.4, y - ws * 0.6, np.pi / 2, ws * 0.9, 1.0, tail=1.4)
                elif k < 0.85:
                    wedge(inc, x, y - ws * 0.3, np.pi / 4, ws * 0.8, 0.9, tail=0.8)
                    wedge(inc, x, y + ws * 0.4, -np.pi / 4, ws * 0.8, 0.9, tail=0.8)
                else:
                    wedge(inc, x, y, 0.0, ws * 0.7, 1.0, tail=0.3)
                x += ws * rng.uniform(1.6, 2.8)
                if rng.random() < 0.08: x += ws * 3
            y += ruling
    inc = cv2.GaussianBlur(inc, (0, 0), max(0.6, ws * 0.06))
    hgt -= inc * edge * 0.10
    tal = None
    if tally is not None:
        tal = np.zeros((H, W), np.float32)
        for (xa, ya, xb, yb) in tally:
            cv2.line(tal, (int(xa * W), int(ya * H)), (int(xb * W), int(yb * H)), 1.0, max(2, int(ws * 0.55)), cv2.LINE_AA)
            wedge(tal, xa * W - ws * 0.1, ya * H - ws * 0.3, np.pi / 2 + np.arctan2(xb - xa, yb - ya) * -1, ws * 1.4, 1.0, tail=0.2)
        tal = cv2.GaussianBlur(tal, (0, 0), max(0.8, ws * 0.12))
    base = clay if clay is not None else hexc('#8a6446') * rng.uniform(0.85, 1.12)
    tint = np.stack([n1 * 0.25 + 0.88, n1 * 0.22 + 0.89, n1 * 0.18 + 0.91], -1)
    alb = base[None, None, :] * tint * (0.92 + 0.16 * n2[..., None])
    alb = alb * (1 - 0.45 * np.clip(inc, 0, 1)[..., None])
    return alb.astype(np.float32), hgt.astype(np.float32), alpha.astype(np.float32), inc, tal

def lit_tablet(W, H, seed, L=(0.55, -0.6, 0.6), amb=0.38, **kw):
    alb, hgt, a, inc, _ = tablet_maps(W, H, seed, **kw)
    dif, sp, _ = shade_hf(hgt, L, 1.0)
    rgb = alb * (amb + 0.95 * dif[..., None]) + (sp ** 24)[..., None] * 0.18 * hexc('#ffe2b0')
    return np.dstack([np.clip(rgb, 0, 1), a]).astype(np.float32)

# ---------------------------------------------------------------- wall
WALL_W, WALL_H = 2560, 1440
FLOOR_Y = 470
DOOR = dict(x0=240, x1=540, top=-220, r=150)
NICHE = dict(x0=600, x1=960, y0=-120, y1=125)
LAMP_XY = (868, 92)

def door_mask(W, H, ox, oy, scale=1.0, grow=0):
    m = np.zeros((H, W), np.uint8)
    d = DOOR; x0, x1 = d['x0'] - grow, d['x1'] + grow
    cx = (d['x0'] + d['x1']) / 2
    P = lambda x, y: (int((x * scale) + ox), int((y * scale) + oy))
    cv2.rectangle(m, P(x0, d['top']), P(x1, FLOOR_Y + 5), 255, -1)
    cv2.ellipse(m, P(cx, d['top']), (int((d['r'] + grow) * scale), int((d['r'] + grow) * scale)), 0, 180, 360, 255, -1, cv2.LINE_AA)
    return m

def mudbrick(H, W, seed):
    """Irregular hand-made mud brick: warped courses, varied brick lengths, chipped edges, cracks.
    Returns (albedo HxWx3, height HxW, noise fields)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nf = fbm(H, W, seed + 11, 6, 30); nm = fbm(H, W, seed + 12, 5, 6); nl = fbm(H, W, seed + 13, 4, 2)
    wx = (fbm(H, W, seed + 16, 4, 5) - 0.5) * 46; wy = (fbm(H, W, seed + 17, 4, 4) - 0.5) * 26
    Y = yy + wy; X = xx + wx                                   # courses sag and wander
    bh = 52.0
    row = np.floor(Y / bh)
    rr = (np.sin(row * 91.7) * 4375.5) % 1.0
    bw = 118.0 + rr * 60.0                                       # each course has its own brick length
    off = ((np.sin(row * 12.3) * 9137.1) % 1.0) * bw
    u = (X + off) / bw
    col = np.floor(u + 0.22 * np.sin(row * 3.1 + np.floor(u) * 1.7))  # ragged head joints
    idv = row * 131.0 + col * 17.0
    rnd = (np.sin(idv * 12.9898) * 43758.5453) % 1.0
    rnd2 = (np.sin(idv * 78.233) * 12543.11) % 1.0
    lx = ((X + off) - (col - 0.22 * np.sin(row * 3.1 + np.floor(u) * 1.7)) * bw)
    lx = np.mod(lx, bw); ly = np.mod(Y, bh)
    e = np.minimum(np.minimum(lx, bw - lx), np.minimum(ly, bh - ly))
    mw = 5.5 + (nm - 0.5) * 8 + rnd2 * 2.5
    chip = (fbm(H, W, seed + 18, 5, 60) - 0.5) * 14               # worn, chipped arrises
    bm = sstep(mw - 2.5, mw + 3.5, e + chip)
    hgt = bm * (0.45 + 0.55 * sstep(0, 18, e + chip * 0.5)) * 6 + (nf - 0.5) * 4 + (rnd2 - 0.5) * bm * 2.5
    # cracks: ridged noise, thin dark lines, mostly within bricks
    cn = fbm(H, W, seed + 19, 5, 9)
    crack = sstep(0.004, 0.0, np.abs(cn - 0.5)) * sstep(0.6, 0.72, fbm(H, W, seed + 20, 3, 3))
    crack = cv2.GaussianBlur(crack.astype(np.float32), (0, 0), 0.7)
    hgt -= crack * 2.5
    dif, _, _ = shade_hf(hgt.astype(np.float32), (0.6, -0.5, 0.9), 0.5)
    brick = hexc('#7a5a3e')[None, None] * (0.80 + 0.32 * rnd[..., None]) * (0.84 + 0.3 * nf[..., None])
    brick = brick * np.stack([1 + 0.07 * (rnd2 - .5), np.ones_like(rnd), 1 - 0.09 * (rnd2 - .5)], -1)
    straw = (fbm(H, W, seed + 21, 3, 120) > 0.72).astype(np.float32) * 0.06    # chopped-straw flecks
    brick = brick * (1 + straw[..., None])
    mortar = hexc('#5a4430')[None, None] * (0.85 + 0.3 * nf[..., None])
    alb = brick * bm[..., None] + mortar * (1 - bm[..., None])
    alb *= (0.55 + 0.65 * dif[..., None])
    alb *= (1 - 0.35 * crack[..., None])
    alb *= (0.76 + 0.42 * nl[..., None])
    # mud plaster, worn through in places
    pln = fbm(H, W, seed + 14, 5, 4)
    pl = sstep(0.53, 0.60, pln + (nf - 0.5) * 0.14)
    plc = hexc('#7d6248')[None, None] * (0.8 + 0.35 * fbm(H, W, seed + 15, 6, 20)[..., None]) * (0.85 + 0.3 * nl[..., None])
    pdif, _, _ = shade_hf((pl * 5 + fbm(H, W, seed + 22, 5, 40) * 3).astype(np.float32), (0.6, -0.5, 0.9), 0.6)
    plc = plc * (0.7 + 0.45 * pdif[..., None]) * (1 - 0.5 * crack[..., None])
    alb = alb * (1 - pl[..., None]) + plc * pl[..., None]
    edgep = np.clip(cv2.Laplacian(cv2.GaussianBlur(pl.astype(np.float32), (0, 0), 2), cv2.CV_32F) * 40, -1, 1)
    alb *= (1 - 0.3 * np.clip(-edgep, 0, 1))[..., None]
    return alb, nf, nm, nl

def make_wall():
    W, H = WALL_W, WALL_H; ox, oy = W // 2, H // 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xx - ox, yy - oy
    alb, nf, nm, nl = mudbrick(H, W, 0)
    soot = np.exp(-(((X - LAMP_XY[0]) / 90) ** 2) - (np.clip(LAMP_XY[1] - 60 - Y, 0, None) / 420) ** 2) * (Y < LAMP_XY[1] - 60)
    soot = cv2.GaussianBlur(soot.astype(np.float32), (0, 0), 25) * (0.6 + 0.4 * nm)
    alb *= (1 - 0.6 * soot[..., None])
    alb *= (1 - 0.25 * sstep(250, FLOOR_Y, Y))[..., None]
    fl = sstep(FLOOR_Y - 2, FLOOR_Y + 4, Y)
    nfl = fbm(H, W, 21, 6, 12)
    floor = hexc('#4a3626')[None, None] * (0.75 + 0.5 * nfl[..., None]) * (0.7 + 0.3 * sstep(FLOOR_Y + 300, FLOOR_Y, Y))[..., None]
    alb = alb * (1 - fl[..., None]) + floor * fl[..., None]
    alb *= (1 - 0.45 * np.exp(-((Y - FLOOR_Y) / 10) ** 2))[..., None]
    n = NICHE; nmask = np.zeros((H, W), np.uint8)
    cv2.rectangle(nmask, (n['x0'] + ox, n['y0'] + 60 + oy), (n['x1'] + ox, n['y1'] + oy), 255, -1)
    cv2.ellipse(nmask, ((n['x0'] + n['x1']) // 2 + ox, n['y0'] + 60 + oy), ((n['x1'] - n['x0']) // 2, 60), 0, 180, 360, 255, -1, cv2.LINE_AA)
    nm_f = cv2.GaussianBlur(nmask.astype(np.float32) / 255, (0, 0), 3)
    inner = cv2.GaussianBlur(cv2.erode(nmask, np.ones((25, 25), np.uint8)).astype(np.float32) / 255, (0, 0), 14)
    alb *= (1 - 0.35 * nm_f - 0.25 * inner)[..., None]
    lip = ((Y > n['y1']) & (Y < n['y1'] + 16) & (X > n['x0'] - 30) & (X < n['x1'] + 30)).astype(np.float32)
    lip = cv2.GaussianBlur(lip, (0, 0), 1.5)
    alb = alb * (1 - lip[..., None]) + (hexc('#8a6a4a') * (0.8 + 0.3 * nf[..., None])) * lip[..., None]
    alb *= (1 - 0.5 * cv2.GaussianBlur(((Y > n['y1'] + 16) & (Y < n['y1'] + 40) & (X > n['x0'] - 30) & (X < n['x1'] + 30)).astype(np.float32), (0, 0), 8))[..., None]
    dm = door_mask(W, H, ox, oy).astype(np.float32) / 255
    dm = cv2.GaussianBlur(dm, (0, 0), 1.0)
    reveal = door_mask(W, H, ox, oy).astype(np.float32) / 255
    rv = np.zeros_like(reveal)
    jx = DOOR['x1'] - 34
    rv[(X > jx) & (reveal > 0.5)] = 1
    rv = cv2.GaussianBlur(rv, (0, 0), 1.2)
    jamb = hexc('#3e2c1e')[None, None] * (0.7 + 0.5 * nf[..., None]) * (0.6 + 0.6 * ((X - jx) / 34).clip(0, 1))[..., None]
    alpha = 1 - dm + rv
    alb = alb * (1 - rv[..., None]) + jamb * rv[..., None]
    ring = cv2.GaussianBlur(door_mask(W, H, ox, oy, grow=22).astype(np.float32) / 255, (0, 0), 10) - dm
    alb *= (1 - 0.35 * np.clip(ring, 0, 1))[..., None]
    return np.dstack([np.clip(alb, 0, 1), np.clip(alpha, 0, 1)]).astype(np.float32)

# ---------------------------------------------------------------- sky / ziggurat (far layer)
SKY_W, SKY_H, SKY_PS = 1700, 1000, 6.5
SKY_CENTER = (1500.0, 300.0)
ZIG_X = 1700.0
HORIZON_Y = 1600.0

def zig_mask(W, H, zx, hz, rng, ruin=0.0):
    zm = np.zeros((H, W), np.uint8)
    tiers = [(170, 0, 62), (120, 62, 112), (78, 112, 150), (34, 150, 178)]
    for i, (hw, b, tp) in enumerate(tiers):
        if ruin > 0 and i >= 4 - int(ruin * 3.2): continue
        cv2.fillPoly(zm, [np.array([(zx - hw, hz - b), (zx + hw, hz - b), (zx + hw - 8, hz - tp), (zx - hw + 8, hz - tp)], np.int32)], 255, cv2.LINE_AA)
    if ruin < 0.3:
        cv2.fillPoly(zm, [np.array([(zx - 10, hz), (zx + 10, hz), (zx + 6, hz - 150), (zx - 6, hz - 150)], np.int32)], 255)
        cv2.rectangle(zm, (int(zx - 16), int(hz - 196)), (int(zx + 16), int(hz - 178)), 255, -1)
    for k in range(70):
        x0 = rng.uniform(0, W); w = rng.uniform(10, 45); h = rng.uniform(6, 26)
        if ruin > 0: h *= rng.uniform(0.2, 0.7)
        cv2.rectangle(zm, (int(x0), int(hz - h)), (int(x0 + w), int(hz + 2)), 255, -1)
    if ruin > 0:   # rubble: erode with noise
        n = fbm(H, W, 99, 4, 30)
        zf = zm.astype(np.float32) / 255 * (n > 0.32 + 0.1 * ruin)
        zm = (zf * 255).astype(np.uint8)
    return zm

def make_sky(ruin=0.0):
    W, H = SKY_W, SKY_H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hz = (HORIZON_Y - SKY_CENTER[1]) / SKY_PS + H / 2
    t = np.clip(yy / hz, 0, 1)
    top, mid, low = hexc('#060b16'), hexc('#13253a'), hexc('#3a4e5e')
    sky = top * (1 - t[..., None]) ** 1.5 + mid * (1 - np.abs(t - 0.6)[..., None]) * 0.6 + low * (t[..., None] ** 3)
    mx, my = (ZIG_X + 900 - SKY_CENTER[0]) / SKY_PS + W / 2, hz - 420
    d = np.sqrt((xx - mx) ** 2 + (yy - my) ** 2)
    moon_n = fbm(H, W, 31, 4, 40)
    disc = sstep(23, 20, d)[..., None] * hexc('#f3ecd8') * (0.85 + 0.25 * moon_n[..., None])
    halo = (np.exp(-d / 60) * 0.35 + np.exp(-d / 220) * 0.18)[..., None] * hexc('#9fb6c8')
    sky = sky * (1 - sstep(23, 20, d)[..., None]) + disc + halo
    rng = np.random.default_rng(5)
    st = np.zeros((H, W), np.float32)
    for _ in range(420):
        x, y = rng.integers(0, W), rng.integers(0, int(hz * 0.8))
        st[y, x] = rng.uniform(0.25, 1.0) ** 2
    st = cv2.GaussianBlur(st, (0, 0), 0.7) * 3 * (1 - np.exp(-d / 300))
    sky += st[..., None] * hexc('#dfe8ff')
    cl = fbm(H, W, 33, 5, 3)
    sky = sky * (1 - 0.25 * sstep(0.55, 0.8, cl)[..., None]) + sstep(0.55, 0.8, cl)[..., None] * hexc('#2a3a4c') * 0.5 * (1 + np.exp(-d / 250)[..., None] * 2)
    zx = (ZIG_X - SKY_CENTER[0]) / SKY_PS + W / 2
    zf = zig_mask(W, H, zx, hz, rng, ruin).astype(np.float32) / 255
    rim = np.clip(zf - np.roll(np.roll(zf, -2, 1), 2, 0), 0, 1)
    sil = hexc('#0b1119') * (0.8 + 0.4 * fbm(H, W, 34, 4, 20)[..., None])
    sky = sky * (1 - zf[..., None]) + sil * zf[..., None] + rim[..., None] * hexc('#8fa7b8') * 0.5
    g = sstep(hz - 1, hz + 2, yy)
    grd = hexc('#1c2530') * (0.8 + 0.4 * fbm(H, W, 35, 4, 18)[..., None]) * (0.6 + 0.6 * np.clip((yy - hz) / 300, 0, 1))[..., None]
    sky = sky * (1 - g[..., None]) + grd * g[..., None]
    sky = sky + np.exp(-((yy - hz) / 60) ** 2)[..., None] * hexc('#56697a') * 0.35
    sky = cv2.GaussianBlur(np.clip(sky, 0, 1).astype(np.float32), (0, 0), 1.6)
    return sky.astype(np.float32), zf

# ---------------------------------------------------------------- shelves
SH_PS = 0.5
SH_X0, SH_X1, SH_Y0, SH_Y1 = -1120.0, -430.0, -470.0, 470.0
SH_D = 9.0

def reed_strip(img, x0, y0, x1, y1, vertical, seed, base):
    rng = np.random.default_rng(seed)
    n = 6
    if vertical:
        w = (x1 - x0) / n
        for i in range(n):
            xa = x0 + i * w; xx = np.linspace(-1, 1, max(2, int(w)))
            prof = np.sqrt(np.clip(1 - xx ** 2, 0, 1))
            sh = (0.35 + 0.75 * np.clip(prof * 0.7 + xx * 0.35, 0, 1))[None, :, None]
            col = base * rng.uniform(0.8, 1.15)
            img[int(y0):int(y1), int(xa):int(xa) + len(xx), :3] = col * sh
            img[int(y0):int(y1), int(xa):int(xa) + len(xx), 3] = 1
    else:
        h = (y1 - y0) / n
        for i in range(n):
            ya = y0 + i * h; yy = np.linspace(-1, 1, max(2, int(h)))
            prof = np.sqrt(np.clip(1 - yy ** 2, 0, 1))
            sh = (0.35 + 0.75 * np.clip(prof * 0.7 - yy * 0.35, 0, 1))[:, None, None]
            col = base * rng.uniform(0.8, 1.15)
            img[int(ya):int(ya) + len(yy), int(x0):int(x1), :3] = col * sh
            img[int(ya):int(ya) + len(yy), int(x0):int(x1), 3] = 1

def paste(dst, src, x, y):
    h, w = src.shape[:2]; H, W = dst.shape[:2]
    x, y = int(x), int(y)
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if xa >= xb or ya >= yb: return
    s = src[ya - y:yb - y, xa - x:xb - x]; d = dst[ya:yb, xa:xb]
    a = s[..., 3:4]
    d[..., :3] = s[..., :3] * a + d[..., :3] * (1 - a)
    d[..., 3:4] = a + d[..., 3:4] * (1 - a)

def make_shelves():
    W = int((SH_X1 - SH_X0) / SH_PS); H = int((SH_Y1 - SH_Y0) / SH_PS)
    reedc = hexc('#9c8458')
    shelf_y = [0.10, 0.34, 0.58, 0.82]
    rng = np.random.default_rng(3)
    tabs = [lit_tablet(int(rng.uniform(70, 100)), int(rng.uniform(95, 130)), 100 + i, rows=True, rect=(0.12, 0.1, 0.88, 0.9), wedge_size=3.2) for i in range(14)]
    flat = [lit_tablet(int(rng.uniform(110, 150)), int(rng.uniform(36, 48)), 200 + i, rows=False, bulge=0.8) for i in range(6)]
    img = np.zeros((H, W, 4), np.float32); img[int(H * 0.04):int(H * 0.98), int(W * 0.03):int(W * 0.97)] = [0, 0, 0, 0.35]
    img[..., 3] = cv2.GaussianBlur(img[..., 3], (0, 0), 20)
    for k, fy in enumerate(shelf_y):
        bottom = int((shelf_y[k + 1] if k + 1 < len(shelf_y) else 1.0) * H)
        base_y = bottom - 30
        x = 60
        while x < W - 160:
            r = rng.random()
            if r < 0.72:
                t = tabs[rng.integers(0, len(tabs))]
                ang = rng.uniform(-9, 9)
                M = cv2.getRotationMatrix2D((t.shape[1] / 2, t.shape[0] / 2), ang, 1.0)
                tr = cv2.warpAffine(t, M, (t.shape[1], t.shape[0]))
                tr = tr * np.array([*(np.ones(3) * rng.uniform(0.75, 1.05)), 1], np.float32)
                cs = np.zeros((26, t.shape[1] + 30, 4), np.float32); ca = np.zeros((26, t.shape[1] + 30), np.float32)
                cv2.ellipse(ca, (cs.shape[1] // 2, 13), (cs.shape[1] // 2 - 6, 7), 0, 0, 360, 0.6, -1)
                cs[..., 3] = cv2.GaussianBlur(ca, (0, 0), 4)
                paste(img, cs, x - 15, base_y - 13)
                paste(img, tr, x, base_y - t.shape[0])
                x += t.shape[1] * rng.uniform(0.55, 0.95)
            elif r < 0.86:
                n = rng.integers(2, 5); y = base_y
                for j in range(n):
                    f = flat[rng.integers(0, len(flat))]
                    paste(img, f, x + rng.uniform(-6, 6), y - f.shape[0] + 6)
                    y -= f.shape[0] - 10
                x += 150
            else:
                jw, jh = int(rng.uniform(80, 110)), int(rng.uniform(100, 150))
                jar = np.zeros((jh, jw, 4), np.float32)
                yy, xx = np.mgrid[0:jh, 0:jw].astype(np.float32)
                bodyw = (0.5 - 0.42 * ((yy / jh - 0.55) ** 2) * 3) * jw * 0.95
                m = (np.abs(xx - jw / 2) < np.clip(bodyw, jw * 0.18, jw * 0.5)).astype(np.float32)
                m[:int(jh * 0.06)] *= 0
                nx = np.clip((xx - jw / 2) / (np.clip(bodyw, 1, None)), -1, 1)
                dif = np.clip(0.55 * nx + 0.8 * np.sqrt(1 - nx ** 2), 0, 1)
                col = hexc('#7d5236') if rng.random() < 0.6 else hexc('#a07a4e')
                jar[..., :3] = col * (0.35 + 0.8 * dif[..., None]) * (0.9 + 0.2 * fbm(jh, jw, int(x), 3, 6)[..., None])
                jar[..., 3] = cv2.GaussianBlur(m, (0, 0), 0.8)
                paste(img, jar, x, base_y - jh + 4)
                x += jw + 10
            x += rng.uniform(6, 30)
        reed_strip(img, 10, bottom - 32, W - 10, bottom - 4, False, 40 + k, reedc * 0.85)
        for lx in range(60, W - 40, 170):
            cv2.line(img, (lx, bottom - 34), (lx + 20, bottom - 2), (0.22, 0.16, 0.1, 1), 6, cv2.LINE_AA)
    for px in [0, W // 2 - 22, W - 46]:
        reed_strip(img, px, 0, px + 46, H, True, 70 + px, reedc * 0.95)
        for ly in range(40, H, 140):
            cv2.line(img, (px - 2, ly), (px + 48, ly + 16), (0.2, 0.14, 0.09, 1), 7, cv2.LINE_AA)
    reed_strip(img, 0, 0, W, 36, False, 99, reedc)
    img[..., :3] *= (0.9 + 0.2 * fbm(H, W, 77, 4, 8))[..., None]
    return np.clip(img, 0, 1)

# ---------------------------------------------------------------- lamp ledge sprite
LD_PS = 1 / 4.5
LD_X0, LD_X1, LD_Y0, LD_Y1 = 600.0, 960.0, -60.0, 150.0
LD_D = 9.6

def make_ledge():
    W = int((LD_X1 - LD_X0) / LD_PS); H = int((LD_Y1 - LD_Y0) / LD_PS)
    img = np.zeros((H, W, 4), np.float32)
    P = lambda x, y: ((x - LD_X0) / LD_PS, (y - LD_Y0) / LD_PS)
    S = 1 / LD_PS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    flame = np.array(P(*LAMP_XY), np.float32)
    ledge_y = P(0, NICHE['y1'])[1]
    m = np.zeros((H, W), np.uint8)
    cxl, cyl = P(800, 108)
    cv2.ellipse(m, (int(cxl), int(cyl)), (int(52 * S), int(17 * S)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    sp = np.array([P(830, 98), P(866, 96), P(870, 103), P(866, 110), P(832, 120)], np.int32)
    cv2.fillPoly(m, [sp], 255, cv2.LINE_AA)
    cv2.ellipse(m, (int(P(746, 104)[0]), int(P(746, 104)[1])), (int(9 * S), int(12 * S)), 0, 0, 360, 255, int(4 * S), cv2.LINE_AA)
    cv2.ellipse(m, (int(cxl), int(P(0, 124)[1])), (int(30 * S), int(4 * S)), 0, 0, 360, 255, -1)
    mf = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)
    dist = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5)
    hl = np.sqrt(np.clip(1 - (1 - np.clip(dist / (16 * S), 0, 1)) ** 2, 0, 1)) * 16 * S
    hole = np.exp(-(((xx - P(806, 0)[0]) / (8 * S)) ** 2 + ((yy - P(0, 100)[1]) / (3.2 * S)) ** 2))
    hl -= hole * 8 * S
    dif, spc, _ = shade_hf(hl, (0.9, -0.7, 0.5), 0.9)
    lampc = hexc('#9a6a44') * (0.85 + 0.3 * fbm(H, W, 41, 5, 30)[..., None])
    lamp_rgb = lampc * (0.25 + 1.0 * dif[..., None]) * (1 - 0.7 * hole[..., None]) + (spc ** 30)[..., None] * 0.35 * hexc('#ffd9a0')
    soot = np.exp(-(((xx - flame[0]) / (9 * S)) ** 2 + ((yy - flame[1] - 6 * S) / (6 * S)) ** 2))
    lamp_rgb *= (1 - 0.7 * soot[..., None])
    lamp = np.dstack([lamp_rgb, mf])
    def vessel(cx, top, bot, rtop, rbot, col, seed, rim=True):
        out = np.zeros((H, W, 4), np.float32)
        t = np.clip((yy - top) / (bot - top), 0, 1)
        r = rtop + (rbot - rtop) * t + np.sin(t * np.pi) * (rtop * 0.18)
        inside = (yy >= top) & (yy <= bot) & (np.abs(xx - cx) <= r)
        nx = np.clip((xx - cx) / np.maximum(r, 1), -1, 1)
        dif = np.clip(0.75 * nx + 0.55 * np.sqrt(1 - nx ** 2), 0, 1)
        spx = np.clip(1 - np.abs(nx - 0.55) * 6, 0, 1) ** 3
        c = col * (0.22 + 1.0 * dif[..., None]) * (0.88 + 0.24 * fbm(H, W, seed, 4, 25)[..., None]) + spx[..., None] * 0.18 * hexc('#ffdcae')
        out[..., :3] = c; out[..., 3] = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 1.0)
        if rim:
            em = np.zeros((H, W), np.float32)
            cv2.ellipse(em, (int(cx), int(top)), (int(rtop), int(rtop * 0.22)), 0, 0, 360, 1, -1, cv2.LINE_AA)
            em = cv2.GaussianBlur(em, (0, 0), 1)
            out[..., :3] = out[..., :3] * (1 - em[..., None]) + em[..., None] * col * 0.12
            out[..., 3] = np.maximum(out[..., 3], em)
        return out
    cup = vessel(P(722, 0)[0], P(0, 72)[1], ledge_y, 17 * S, 13 * S, hexc('#7a4a30'), 51)
    bowl = vessel(P(655, 0)[0], P(0, 103)[1], ledge_y, 34 * S, 18 * S, hexc('#8c6440'), 52, rim=False)
    rng = np.random.default_rng(9)
    dates = np.zeros((H, W, 4), np.float32)
    for k in range(16):
        dx = rng.uniform(-28, 28); dy = rng.uniform(-12, 2) - (1 - abs(dx) / 30) * 8
        cx, cy = P(655 + dx, 103 + dy)
        dm = np.zeros((H, W), np.float32)
        ang = rng.uniform(0, 180)
        cv2.ellipse(dm, (int(cx), int(cy)), (int(7 * S), int(4 * S)), ang, 0, 360, 1, -1, cv2.LINE_AA)
        dm = cv2.GaussianBlur(dm, (0, 0), 1.0)
        dd = cv2.distanceTransform((dm > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
        hh = np.sqrt(np.clip(dd / (4 * S), 0, 1)) * 10
        d2, s2, _ = shade_hf(hh, (0.9, -0.6, 0.6), 1.0)
        col = hexc('#4a1e10') * rng.uniform(0.8, 1.2)
        rgb = col * (0.3 + 0.9 * d2[..., None]) + (s2 ** 40)[..., None] * 0.7 * hexc('#ffcf90')
        a = dm[..., None]
        dates[..., :3] = rgb * a + dates[..., :3] * (1 - a); dates[..., 3:4] = a + dates[..., 3:4] * (1 - a)
    dates[..., 3] *= (yy < P(0, 104)[1] + 2).astype(np.float32)
    ring = np.zeros((H, W, 4), np.float32)
    rcx, rcy = P(905, 121)
    rm = np.zeros((H, W), np.float32)
    cv2.ellipse(rm, (int(rcx), int(rcy)), (int(9 * S), int(3.6 * S)), -8, 0, 360, 1, int(2.6 * S), cv2.LINE_AA)
    rm = cv2.GaussianBlur(rm, (0, 0), 1.0)
    ang = np.arctan2((yy - rcy) / 3.6, (xx - rcx) / 9)
    rcol = hexc('#d4a937') * (0.45 + 0.75 * np.clip(np.cos(ang - 2.6), 0, 1)[..., None]) + (np.clip(np.cos(ang - 2.9), 0, 1) ** 30)[..., None] * hexc('#fff2c0')
    ring[..., :3] = rcol; ring[..., 3] = rm
    shadow = np.zeros((H, W), np.float32)
    for (x0, w) in [(655, 36), (722, 18), (800, 55), (905, 11)]:
        cx, cy = P(x0 + 6, NICHE['y1'] + 1)
        cv2.ellipse(shadow, (int(cx), int(cy)), (int(w * S), int(3 * S)), 0, 0, 360, 0.75, -1)
    img[..., 3] = cv2.GaussianBlur(shadow, (0, 0), 3 * S)
    for layer in (bowl, dates, cup, lamp, ring):
        a = layer[..., 3:4]
        img[..., :3] = layer[..., :3] * a + img[..., :3] * (1 - a)
        img[..., 3:4] = a + img[..., 3:4] * (1 - a)
    return np.clip(img, 0, 1)

# ---------------------------------------------------------------- foreground bench
FG_PS = 1.0
FG_X0, FG_X1, FG_Y0, FG_Y1 = -1500.0, 1500.0, 150.0, 420.0
FG_D = 4.2

def make_fg():
    W = int((FG_X1 - FG_X0) / FG_PS); H = int((FG_Y1 - FG_Y0) / FG_PS)
    img = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = fbm(H, W, 61, 5, 10)
    top = 60
    bench = (yy > top + 8 * np.sin(xx / 300)).astype(np.float32)
    img[..., :3] = hexc('#2a1d13') * (0.7 + 0.5 * n[..., None]) * (1.2 - 0.6 * np.clip((yy - top) / 120, 0, 1))[..., None]
    edge = np.exp(-((yy - top - 8 * np.sin(xx / 300)) / 3) ** 2)
    img[..., :3] += edge[..., None] * hexc('#c58a4c') * 0.35
    img[..., 3] = bench
    t = lit_tablet(170, 120, 333, rows=True, rect=(0.1, 0.12, 0.9, 0.88), wedge_size=4)
    t[..., :3] *= 0.6
    M = cv2.getRotationMatrix2D((85, 60), 12, 1.0)
    t = cv2.warpAffine(t, M, (170, 120))
    paste(img, t, 1000, top - 70)
    cv2.line(img, (1220, top - 6), (1430, top - 40), (0.25, 0.18, 0.11, 1), 9, cv2.LINE_AA)
    cv2.line(img, (1220, top - 10), (1430, top - 44), (0.7, 0.5, 0.3, 1), 2, cv2.LINE_AA)
    pm = premul(img)
    pm = cv2.GaussianBlur(pm, (0, 0), 7)
    a = np.clip(pm[..., 3:4], 1e-4, 1)
    img = np.dstack([pm[..., :3] / a, pm[..., 3]])
    return np.clip(img, 0, 1)

# ---------------------------------------------------------------- hero tablet for close-up shot B
HB_W, HB_H = 2400, 1350
TALLY = [(0.300, 0.395, 0.292, 0.625), (0.338, 0.390, 0.333, 0.630), (0.378, 0.398, 0.372, 0.622)]

def make_hero():
    W, H = HB_W, HB_H
    bgw = make_wall()[..., :3]
    crop = bgw[200:200 + 760, 1000:1000 + 1350]
    bg = cv2.resize(crop, (W, H)) * 0.55
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg *= (0.25 + 0.95 * np.exp(-(((xx - W * 0.92) / (W * 0.45)) ** 2 + ((yy - H * 0.2) / (H * 0.6)) ** 2)))[..., None] * hexc('#ffc98a')
    rng = np.random.default_rng(4)
    bok = np.zeros((H, W), np.float32)
    for _ in range(28):
        cv2.circle(bok, (int(rng.uniform(W * 0.6, W)), int(rng.uniform(0, H * 0.6))), int(rng.uniform(18, 60)), rng.uniform(0.05, 0.22), -1, cv2.LINE_AA)
    bg += cv2.GaussianBlur(bok, (0, 0), 6)[..., None] * hexc('#ffcf8a')
    bg = cv2.GaussianBlur(bg.astype(np.float32), (0, 0), 14)
    mat = (np.sin(xx / 9 + np.sin(yy / 50)) * 0.5 + 0.5) * 0.12 + 0.05
    bg = bg * 0.85 + (mat * (yy > H * 0.75))[..., None] * hexc('#9c8458') * 0.7
    tw, th = 1500, 1060
    alb, hgt, a, inc, tal = tablet_maps(tw, th, 777, rows=True, rect=(0.46, 0.1, 0.92, 0.9), bulge=0.45,
                                       tally=[((x0 * W - 380) / tw, (y0 * H - 145) / th, (x1 * W - 380) / tw, (y1 * H - 145) / th) for (x0, y0, x1, y1) in TALLY],
                                       wedge_size=13, edge=150, rough=0.35)
    def full(m):
        o = np.zeros((H, W), np.float32); o[145:145 + th, 380:380 + tw] = m; return o
    def full3(m):
        o = np.zeros((H, W, 3), np.float32); o[145:145 + th, 380:380 + tw] = m; return o
    h0 = hgt; h1 = hgt - tal * 150 * 0.16
    L = (0.75, -0.55, 0.55)
    d0, s0, _ = shade_hf(h0, L, 1.0); d1, s1, _ = shade_hf(h1, L, 1.0)
    s0 = s0 ** 36; s1 = s1 ** 36
    alb1 = alb * (1 - 0.35 * np.clip(tal, 0, 1))[..., None]
    return dict(bg=bg, alb0=full3(alb), alb1=full3(alb1), d0=full(d0), d1=full(d1), s0=full(s0), s1=full(s1), a=full(a))

def build_all(force=False):
    jobs = [('wall', make_wall), ('sky', lambda: make_sky()[0]), ('sky_ruin', lambda: make_sky(1.0)[0]),
            ('shelves', make_shelves), ('ledge', make_ledge), ('fg', make_fg)]
    for name, fn in jobs:
        if force or load(name) is None:
            print('building', name, flush=True); save(name, fn())
    if force or load('hero_bg') is None:
        print('building hero', flush=True)
        for k, v in make_hero().items(): save('hero_' + k, v)

if __name__ == '__main__':
    import sys
    build_all(force='-f' in sys.argv)
