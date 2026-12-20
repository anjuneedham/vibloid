"""Shots for "Ancient Sumer: The Schoolboy's Homework Pile" (v2 script, ~10.5 min).
Shots A-E are the approved 30 s test (0:00-0:30). Everything after follows the v2 script sections.
Each entry in SHOTS: (name, duration_s, fn(tl, fid, dur) -> uint8 RGB). Times are estimated from
the script at ~2.45 spoken words/s; retime the beats here once the voiceover is recorded."""
import numpy as np, cv2
import assets as A
from engine import *

FLOOR = A.FLOOR_Y
BOY_SEAT = dict(X=-40, Y=FLOOR + 10, H=470, soft=1.1)
TEACHER = dict(X=-300, Y=FLOOR + 40, H=860, soft=1.8)
STRIKES = [0.70, 1.62]

TXT = {}
def T(key, *a, **k):
    if key not in TXT: TXT[key] = Text(*a, **k)
    return TXT[key]

def fitT(key, txt, size, maxw, **k):
    """Text that shrinks until it fits maxw (centre-safe clip shots)."""
    t = T(key, txt, size, **k)
    while t.width > maxw and size > 20:
        size = int(size * 0.92); TXT.pop(key); t = T(key, txt, size, **k)
    return t

def say(fr, tl, key, txt, size, y, t0, t1=99, font=FONT_T, sc=False, track=0.08, sweep=None, x=960, stagger=0.025,
        dur=0.45, track_in=0.2, color=None, backing=0.5, maxw=1500, glow=0.35):
    Tx = fitT(key, txt, size, maxw, font=font, track=track, smallcaps=sc)
    put_text(fr, Tx, x, y, tl, t0, t1, stagger=stagger, dur=dur, track_in=track_in, sweep=sweep, color=color, backing=backing, glow=glow)
    return Tx

def lamp_screen(cam):
    x, y, _ = proj(*A.LAMP_XY, 10.0, cam); return (x, y)

def edges(tl, dur, pos=(1180, 380)):
    """Standard transitions: lamp-flare fade in, light-leak wipe out."""
    flare = (pos, 1.8 * (1 - ease(tl / 0.4))) if tl < 0.4 else None
    leak = (lerp(-0.3, 0.6, ease((tl - dur + 0.55) / 0.55)), 1.6 * ease((tl - dur + 0.55) / 0.55)) if tl > dur - 0.55 else None
    return flare, leak

def scrim(fr, side='right', amt=0.55):
    x = np.linspace(0, 1, W)[None, :, None]
    if side == 'right': m = A.sstep(0.5, 0.7, x)
    elif side == 'left': m = A.sstep(0.5, 0.3, x)
    else: m = 1 - 0.0 * x
    y = np.linspace(0, 1, H)[:, None, None]
    fr *= 1 - amt * m * (1 - 0.6 * A.sstep(0.6, 1.0, y))

# =====================================================================================
#  APPROVED TEST (0:00 - 0:30)
# =====================================================================================
def shot_A(tl, fid, dur=2.6):
    g = tl
    p = ease(g / 2.6)
    cam = (lerp(-120, -60, p), lerp(-30, -10, p), lerp(0.35, 1.0, p))
    imp = [s + 0.10 for s in STRIKES]
    cam = nudge_cam(cam, g, imp)
    fl = max([0] + [np.exp(-(g - s) / 0.35) * (g >= s) for s in imp])
    def shadows(q, c, t):
        draw_shadows(q, c, t, dict(BOY_SEAT, flinch=fl), dict(TEACHER, angs=cane_angles(t, STRIKES)))
    fr = diorama(g, cam, shadows)
    put_text(fr, T('again', 'AGAIN.', 150, track=0.12), 960, 330, g, 1.70, stagger=0.03, dur=0.25, track_in=0.25, sweep=1.85)
    fla = flash_at(g, imp, 0.6)
    flare = (lamp_screen(cam), 1.8 * ease((g - 2.15) / 0.45)) if g > 2.15 else None
    return post(fr, g, fla, flare=flare, fid=fid)

_H = {}
def hero():
    if _H: return _H
    for k in ('bg', 'alb0', 'alb1', 'd0', 'd1', 's0', 's1', 'a'):
        _H[k] = A.load('hero_' + k).astype(np.float32) / 255
    return _H

TALLY_T = [0.25, 0.85, 1.45]
LABELS = [('Talking', 3.70), ('Standing up', 4.60), ('Bad handwriting', 5.70)]

def shot_B(tl, fid, dur=6.8):
    h = hero()
    p = ease(tl / 6.8)
    s = lerp(0.88, 0.98, p); rot = lerp(-1.2, 0.6, p)
    cx, cy = lerp(1560, 1500, p), lerp(700, 680, p)
    M = cv2.getRotationMatrix2D((cx, cy), rot, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    punches = [l[1] for l in LABELS]
    for pp in punches:
        if pp <= tl < pp + 0.5:
            M[:, :2] *= 1 + np.exp(-(tl - pp) / 0.15) * 0.012
    y0, y1, x0, x1 = 420, 920, 560, 1040
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    tip = None
    for i, (ts, (a0, b0, a1, b1)) in enumerate(zip(TALLY_T, A.TALLY)):
        pr = np.clip((tl - ts) / 0.42, 0, 1)
        if pr <= 0: continue
        pa = np.array([a0 * A.HB_W, b0 * A.HB_H]); pb = np.array([a1 * A.HB_W, b1 * A.HB_H])
        pe = pa + (pb - pa) * ease(pr)
        cv2.line(m, (int(pa[0] - x0), int(pa[1] - y0 - 20)), (int(pe[0] - x0), int(pe[1] - y0)), 1.0, 34, cv2.LINE_AA)
        if pr < 1: tip = pe
    m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
    alb = h['alb0'].copy(); d = h['d0'].copy(); spc = h['s0'].copy()
    alb[y0:y1, x0:x1] += (h['alb1'][y0:y1, x0:x1] - alb[y0:y1, x0:x1]) * m
    d[y0:y1, x0:x1] += (h['d1'][y0:y1, x0:x1] - d[y0:y1, x0:x1]) * m[..., 0]
    spc[y0:y1, x0:x1] += (h['s1'][y0:y1, x0:x1] - spc[y0:y1, x0:x1]) * m[..., 0]
    wp = lambda im: cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bg, alb, a = wp(h['bg']), wp(alb), wp(h['a'])[..., None]
    ds = wp(np.dstack([d, spc, np.zeros_like(d)]))
    fl = flicker(tl + 2.6)
    lit = alb * (0.16 + 1.15 * fl * ds[..., 0:1] * LAMPC * 1.1) + ds[..., 1:2] * 0.55 * fl * A.hexc('#ffe0b0')
    fr = bg * fl * (1 - a) + lit * a
    vis = ease(np.clip((tl - 0.05) / 0.25, 0, 1)) * (1 - ease(np.clip((tl - 1.95) / 0.35, 0, 1)))
    if vis > 0:
        if tip is None:
            last = [(ts, st) for ts, st in zip(TALLY_T, A.TALLY) if tl >= ts]
            st = (last[-1][1] if last else A.TALLY[0])
            tip = np.array([st[2] * A.HB_W, st[3] * A.HB_H]) if last else np.array([st[0] * A.HB_W, st[1] * A.HB_H])
        ts_ = M @ np.array([tip[0], tip[1], 1.0])
        lift = (1 - vis) * 400
        dirv = np.array([np.cos(-0.95), np.sin(-0.95)])
        tipp = ts_ + np.array([lift, -lift * 0.6])
        nrm = np.array([-dirv[1], dirv[0]])
        body = lambda o: np.int32([tipp + o, tipp + dirv * 60 + nrm * 9 + o, tipp + dirv * 1100 + nrm * 17 + o, tipp + dirv * 1100 - nrm * 17 + o, tipp + dirv * 60 - nrm * 9 + o])
        shq = np.zeros((H // 2, W // 2), np.float32)
        cv2.fillPoly(shq, [body(np.array([70, 55])) // 2], 0.6, cv2.LINE_AA)
        shq = cv2.resize(cv2.GaussianBlur(shq, (0, 0), 9), (W, H))
        fr *= (1 - shq * vis)[..., None]
        bm = np.zeros((H, W), np.float32); cv2.fillPoly(bm, [body(0)], 1.0, cv2.LINE_AA)
        rim = np.zeros((H, W), np.float32)
        cv2.line(rim, tuple(np.int32(tipp + dirv * 60 + nrm * -8)), tuple(np.int32(tipp + dirv * 1100 - nrm * 15)), 1.0, 3, cv2.LINE_AA)
        rim = cv2.GaussianBlur(rim, (0, 0), 1.5)
        col = A.hexc('#3a2a1a') * (0.5 + 0.3 * fl)
        fr = fr * (1 - bm[..., None] * vis) + (col * bm[..., None] + rim[..., None] * A.hexc('#ffc27a') * 0.9 * fl) * vis
    scr = np.linspace(0, 1, W)[None, :, None]
    sa = ease((tl - 2.5) / 0.6) * (1 - ease((tl - 6.3) / 0.5))
    if sa > 0:
        fr *= 1 - 0.55 * sa * A.sstep(0.55, 0.72, scr) * np.concatenate([np.ones((720, 1, 1)), np.linspace(1, 0.4, H - 720)[:, None, None]])
    put_text(fr, T('crime', 'Your crime?', 58, font=FONT_I), 1560, 300, tl, 2.70, t1=6.2, stagger=0.03, dur=0.4)
    rows = [410, 500, 590]
    for i, ((lab, t0), y) in enumerate(zip(LABELS, rows)):
        st = A.TALLY[i]
        top = M @ np.array([st[0] * A.HB_W, st[1] * A.HB_H - 30, 1.0])
        pl = np.clip((tl - t0 + 0.25) / 0.35, 0, 1) * (1 - ease((tl - 6.25) / 0.4))
        if pl > 0:
            elbow = (top[0] + 40, y - 14)
            seg1 = ease(pl)
            pts = [tuple(np.int32(top)), tuple(np.int32(lerp(np.array(top), np.array(elbow), min(1, seg1 * 2))))]
            cv2.line(fr, pts[0], pts[1], tuple(float(c) * pl for c in A.hexc('#d4a937')), 2, cv2.LINE_AA)
            if seg1 > 0.5: rule(fr, elbow[0], 1280, y - 14, (seg1 - 0.5) * 2, pl)
            cv2.circle(fr, pts[0], 5, tuple(float(c) * pl for c in A.hexc('#ffe7a8')), -1, cv2.LINE_AA)
        Tl = T('lab%d' % i, lab, 52, track=0.14, smallcaps=True)
        put_text(fr, Tl, 1300 + Tl.width / 2, y, tl, t0, t1=6.2, stagger=0.02, dur=0.35, track_in=0.2, sweep=t0 + 0.1)
    fla = flash_at(tl, punches, 0.55)
    flare = ((1500, 250), 1.8 * (1 - ease(tl / 0.45))) if tl < 0.45 else None
    leak = (lerp(-0.3, 0.6, ease((tl - 6.25) / 0.55)), 1.6 * ease((tl - 6.25) / 0.55)) if tl > 6.25 else None
    return post(fr, tl, fla, flare=flare, leak=leak, fid=fid)

def shot_C(tl, fid, dur=8.0):
    g = tl + 9.4
    p = ease(tl / 7.8)
    cam = (lerp(-60, 330, p), lerp(-20, -70, p), lerp(0.2, 5.7, p))
    cam = nudge_cam(cam, g, [14.0])
    fr = diorama(g, cam, lambda q, c, t: draw_shadows(q, c, t, dict(BOY_SEAT), None), moon=1.0 + 0.4 * p)
    put_text(fr, T('wrote', 'A Sumerian schoolboy wrote it down', 46, track=0.16, smallcaps=True), 960, 250, g, 12.0, t1=16.4, stagger=0.018, dur=0.4, track_in=0.15)
    put_text(fr, T('4000', '4,000 years ago', 150, track=0.04), 960, 430, g, 13.55, t1=16.4, stagger=0.04, dur=0.45, track_in=0.3, sweep=14.15)
    rule(fr, 960 - 260 * eo((g - 14.0) / 0.6), 960 + 260 * eo((g - 14.0) / 0.6), 475, 1.0 if g > 14.0 else 0, 1 - ease((g - 16.4) / 0.6))
    fla = flash_at(g, [14.0], 0.8)
    leak = (lerp(0.6, 1.4, ease(tl / 0.6)), 1.6 * (1 - ease(tl / 0.6))) if tl < 0.6 else None
    flare = ((1180, 380), 1.8 * ease((tl - 7.55) / 0.45)) if tl > 7.55 else None
    return post(fr, g, fla, leak=leak, flare=flare, fid=fid)

def ring_glint(fr, cam, g, at):
    rx, ry, k = proj(905, 119, 10.0, cam)
    gl = flash_at(g, at, 1.0) + 0.25
    qx, qy = layers()['q']
    d = np.sqrt((qx - rx) ** 2 + (qy - ry) ** 2)
    star = (np.exp(-np.abs(qx - rx) / 70) * np.exp(-((qy - ry) / 2.5) ** 2) + np.exp(-np.abs(qy - ry) / 45) * np.exp(-((qx - rx) / 2.5) ** 2) + np.exp(-d / 10)) * gl
    fr += cv2.resize(star.astype(np.float32), (W, H))[..., None] * A.hexc('#fff0c0') * 0.8

def shot_D(tl, fid, dur=2.6):
    g = tl + 17.4
    p = ease(tl / 2.6)
    cam = (lerp(770, 800, p), lerp(55, 62, p), lerp(6.55, 6.95, p))
    cam = nudge_cam(cam, g, [19.0], 30)
    fr = diorama(g, cam, None, wall_blur=1.0, fg=False)
    ring_glint(fr, cam, g, [19.05])
    put_text(fr, T('bribed', 'He bribed his teacher.', 76, font=FONT_I), 960, 230, g, 17.6, stagger=0.02, dur=0.4, track_in=0.1, glow=0.2)
    put_text(fr, T('dinner', 'With dinner.', 132, font=FONT_I), 960, 390, g, 19.0, stagger=0.035, dur=0.3, track_in=0.2, sweep=19.15)
    fla = flash_at(g, [19.0], 0.7)
    flare = None
    if tl < 0.4: flare = ((1180, 380), 1.8 * (1 - ease(tl / 0.4)))
    elif tl > 2.2: flare = (lamp_screen(cam), 1.8 * ease((tl - 2.2) / 0.4))
    return post(fr, g, fla, flare=flare, fid=fid)

def shot_E(tl, fid, dur=10.0):
    g = tl + 20.0
    p = ease(tl / 10.0)
    cam = (lerp(420, 120, p), lerp(20, -10, p), lerp(1.7, 0.45, p))
    fr = diorama(g, cam, lambda q, c, t: draw_shadows(q, c, t, dict(BOY_SEAT), None))
    put_text(fr, T('kicker', 'A poem the experts call', 44, track=0.18, smallcaps=True), 960, 300, g, 20.6, t1=26.0, stagger=0.02, dur=0.4, track_in=0.15)
    put_text(fr, T('title', 'SCHOOLDAYS', 176, track=0.16), 960, 470, g, 21.0, t1=26.0, stagger=0.06, dur=0.7, track_in=0.35, sweep=22.6)
    pr = eo((g - 22.0) / 0.8); fo = 1 - ease((g - 26.0) / 0.6)
    if g > 22.0: rule(fr, 960 - 330 * pr, 960 + 330 * pr, 515, 1.0, fo)
    put_text(fr, T('sub', 'SUMER  ·  C. 2000 BCE', 36, track=0.24), 960, 585, g, 22.4, t1=26.0, stagger=0.02, dur=0.4, track_in=0.15)
    put_text(fr, T('diary', 'A diary of the worst school day ever', 56, font=FONT_I), 960, 380, g, 26.8, stagger=0.02, dur=0.4, track_in=0.1)
    flare = (lamp_screen(cam), 1.8 * (1 - ease(tl / 0.5))) if tl < 0.5 else None
    leak = (lerp(-0.3, 0.6, ease((tl - 9.45) / 0.55)), 1.6 * ease((tl - 9.45) / 0.55)) if tl > 9.45 else None
    return post(fr, g, 0.0, flare=flare, leak=leak, fid=fid)

# =====================================================================================
#  GENERIC BUILDERS
# =====================================================================================
def room(cam0, cam1, figs=None, texts=(), punches=(), extra=None, **dio):
    """A diorama shot: camera eases cam0 -> cam1; figs(t) -> dict of shadow figures; texts = list of say() kwargs."""
    def fn(tl, fid, dur):
        p = ease(tl / dur)
        cam = tuple(lerp(a, b, p) for a, b in zip(cam0, cam1))
        cam = nudge_cam(cam, tl, punches)
        d = {k: (v(tl) if callable(v) else v) for k, v in dio.items()}
        sh = None
        if figs:
            def sh(q, c, t):
                f = figs(t); draw_shadows(q, c, t, f.get('boy'), f.get('teacher'), f.get('oldman'))
        fr = diorama(tl + 40, cam, sh, **d)
        if extra: extra(fr, tl, cam, dur)
        for tx in texts: say(fr, tl, **tx)
        flare, leak = edges(tl, dur)
        return post(fr, tl, flash_at(tl, punches, 0.6), flare=flare, leak=leak, fid=fid)
    return fn

def tablet_maps_view(maps, M, fl, light=1.0, warm=LAMPC):
    wp = lambda im: cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wc = lambda im: cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    bg, alb, a = wp(maps['bg']), wc(maps['alb0']), wc(maps['a'])[..., None]
    ds = wc(np.dstack([maps['d0'], maps['s0'], np.zeros_like(maps['d0'])]))
    lit = alb * (0.16 + 1.15 * fl * light * ds[..., 0:1] * warm * 1.1) + ds[..., 1:2] * 0.55 * fl * light * A.hexc('#ffe0b0')
    return bg * fl * (1 - a) + lit * a

def push_M(tl, dur, z0, z1, c0, c1, r0=0.0, r1=0.0):
    p = ease(tl / dur)
    s = lerp(z0, z1, p); rot = lerp(r0, r1, p)
    cx, cy = lerp(c0[0], c1[0], p), lerp(c0[1], c1[1], p)
    M = cv2.getRotationMatrix2D((cx, cy), rot, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return M

def tablet(maps_fn, z0, z1, c0, c1, r0=0.0, r1=0.0, texts=(), punches=(), side=None, scrim_amt=0.55, extra=None, light=lambda t: 1.0, warm=None):
    def fn(tl, fid, dur):
        maps = maps_fn()
        M = push_M(tl, dur, z0, z1, c0, c1, r0, r1)
        for pp in punches:
            if pp <= tl < pp + 0.5: M[:, :2] *= 1 + np.exp(-(tl - pp) / 0.15) * 0.012
        fl = flicker(tl + 3.0)
        fr = tablet_maps_view(maps, M, fl, light(tl), warm if warm is not None else LAMPC)
        if side: scrim(fr, side, scrim_amt * ease(tl / 0.8))
        if extra: extra(fr, tl, M, dur)
        motes(fr, tl, seed=fid // 900, n=70, amt=0.35)
        for tx in texts: say(fr, tl, **tx)
        flare, leak = edges(tl, dur)
        return post(fr, tl, flash_at(tl, punches, 0.55), flare=flare, leak=leak, fid=fid)
    return fn

def Mpt(M, x, y):
    return M @ np.array([x, y, 1.0])

# =====================================================================================
#  NEW DIORAMAS (pre-rendered once, cached)
# =====================================================================================
_C = {}
def cached(name, builder):
    if name in _C: return _C[name]
    keys = builder.__defaults__[0] if builder.__defaults__ else None
    got = {}
    probe = A.load(name + '_a')
    if probe is None:
        print('building', name, flush=True)
        out = builder()
        for k, v in out.items():
            if isinstance(v, np.ndarray): A.save(name + '_' + k, v)
        A.save(name + '_meta', np.zeros((1, 1)))
        np.save(A.os.path.join(A.CACHE, name + '_pts.npy'), np.array(out.get('pts', {}), dtype=object), allow_pickle=True)
    for k in ('bg', 'alb0', 'd0', 's0', 'a', 'extra'):
        v = A.load(name + '_' + k)
        if v is not None: got[k] = v.astype(np.float32) / 255
    got['pts'] = np.load(A.os.path.join(A.CACHE, name + '_pts.npy'), allow_pickle=True).item()
    _C[name] = got
    return got

def plain_tablet():
    h = hero()
    return dict(bg=h['bg'], alb0=h['alb0'], d0=h['d0'], s0=h['s0'], a=h['a'])

def dark_bg(seed=4, warmth=0.5):
    bg = hero()['bg'] * warmth
    return bg

def slab_canvas(tw, th, ox, oy, seed, clay, rows, rect=None, ws=13, edge=150, bulge=0.45, rough=0.5, L=(0.75, -0.55, 0.55), mod=None, bgk=0.6):
    W2, H2 = A.HB_W, A.HB_H
    alb, hgt, a, inc, _ = A.tablet_maps(tw, th, seed, rows=rows, rect=rect, bulge=bulge, wedge_size=ws, edge=edge, rough=rough, clay=clay)
    pts = {}
    if mod: alb, hgt, pts = mod(alb, hgt, a, tw, th)
    d0, s0, _ = A.shade_hf(hgt, L, 1.0); s0 = s0 ** 36
    def full(m, c=False):
        o = np.zeros((H2, W2, 3) if c else (H2, W2), np.float32); o[oy:oy + th, ox:ox + tw] = m; return o
    pts = {k: (v[0] + ox, v[1] + oy) for k, v in pts.items()}
    return dict(bg=hero()['bg'] * bgk, alb0=full(alb, True), d0=full(d0), s0=full(s0), a=full(a), pts=pts)

# ---- the battlefield map (Lagash / Umma / the Gu-edena)
def build_map():
    def mod(alb, hgt, a, tw, th):
        inc = np.zeros((th, tw), np.float32)
        rng = np.random.default_rng(3)
        # the river and the boundary canal
        xs = np.linspace(60, tw - 60, 60)
        river = np.stack([xs, th * 0.22 + 60 * np.sin(xs / 260) + 30 * np.sin(xs / 90)], 1)
        cv2.polylines(inc, [np.int32(river)], False, 1.0, 22, cv2.LINE_AA)
        canal = np.stack([np.full(30, tw * 0.5) + 40 * np.sin(np.linspace(0, 3, 30)), np.linspace(th * 0.25, th * 0.92, 30)], 1)
        cv2.polylines(inc, [np.int32(canal)], False, 0.8, 10, cv2.LINE_AA)
        umma, lagash = (int(tw * 0.22), int(th * 0.55)), (int(tw * 0.80), int(th * 0.62))
        for c, r in ((umma, 70), (lagash, 85)):
            cv2.circle(inc, c, r, 1.0, 10, cv2.LINE_AA)
            for k in range(8):      # little house blocks
                ang = rng.uniform(0, 6.28); rr = rng.uniform(0, r * 0.65)
                p = (int(c[0] + rr * np.cos(ang)), int(c[1] + rr * np.sin(ang)))
                cv2.rectangle(inc, (p[0] - 9, p[1] - 7), (p[0] + 9, p[1] + 7), 0.7, -1)
        # the Gu-edena: hatched field strip between them
        fx0, fx1, fy0, fy1 = int(tw * 0.36), int(tw * 0.64), int(th * 0.38), int(th * 0.86)
        for x in range(fx0, fx1, 22):
            cv2.line(inc, (x, fy0), (x - 30, fy1), 0.22, 2, cv2.LINE_AA)
        inc = cv2.GaussianBlur(inc, (0, 0), 1.6)
        hgt = hgt - inc * 18
        alb = alb * (1 - 0.4 * inc[..., None])
        pts = dict(umma=umma, lagash=lagash, field0=(fx0, fy0), field1=(fx1, fy1), canal_top=(int(tw * 0.5), int(th * 0.25)), canal_bot=(int(tw * 0.5), int(th * 0.92)))
        return alb, hgt, pts
    return slab_canvas(1900, 1150, 250, 100, 901, A.hexc('#7d6a52'), False, bulge=0.25, edge=200, rough=0.45, mod=mod, bgk=0.45)

# ---- the Stele of the Vultures (carved, symbolic)
def vulture(img, cx, cy, s, ang):
    c, sn = np.cos(ang), np.sin(ang)
    P = np.array([(0, 0), (-0.9, -0.35), (-1.7, -0.15), (-1.0, 0.05), (-0.35, 0.18), (0.25, 0.25), (0.55, 0.1), (0.75, 0.15), (0.55, -0.05),
                  (0.3, -0.05), (1.0, -0.4), (1.7, -0.25), (0.9, 0.0)], np.float32) * s
    P = P @ np.float32([[c, sn], [-sn, c]]) + np.float32([cx, cy])
    cv2.fillPoly(img, [np.int32(P * 4)], 1.0, cv2.LINE_AA, shift=2)

def build_stele():
    def mod(alb, hgt, a, tw, th):
        rel = np.zeros((th, tw), np.float32)
        rng = np.random.default_rng(8)
        for k in range(7):
            vulture(rel, rng.uniform(tw * 0.2, tw * 0.8), rng.uniform(th * 0.10, th * 0.42), rng.uniform(55, 85), rng.uniform(-0.4, 0.4))
        # a band and the edge of a carved register
        cv2.rectangle(rel, (int(tw * 0.08), int(th * 0.47)), (int(tw * 0.92), int(th * 0.49)), 1.0, -1)
        rel = cv2.GaussianBlur(rel, (0, 0), 3)
        hgt = hgt + rel * 22
        return alb * (1 + 0.08 * rel[..., None]), hgt, dict(top=(tw // 2, int(th * 0.25)))
    return slab_canvas(1050, 1250, 675, 50, 77, A.hexc('#837a6c'), True, rect=(0.12, 0.54, 0.88, 0.93), ws=12, edge=160, bulge=0.35, rough=0.7, mod=mod, bgk=0.45)

# ---- Enmetena's boundary pillar (with a deliberately messy god's name)
def build_pillar():
    def mod(alb, hgt, a, tw, th):
        inc = np.zeros((th, tw), np.float32)
        rng = np.random.default_rng(12)
        x0, x1, y0, y1 = int(tw * 0.26), int(tw * 0.74), int(th * 0.43), int(th * 0.52)
        hgt[y0:y1, x0:x1] = cv2.GaussianBlur(hgt[y0:y1, x0:x1], (0, 0), 6)   # smoothed-over patch
        for k in range(26):
            A.wedge(inc, rng.uniform(x0, x1), rng.uniform(y0 + 10, y1 - 10), rng.uniform(-1.2, 1.2), rng.uniform(8, 20), rng.uniform(0.6, 1.0), tail=rng.uniform(0.4, 3.5))
        inc = cv2.GaussianBlur(inc, (0, 0), 1.2)
        hgt = hgt - inc * 16
        return alb * (1 - 0.4 * inc[..., None]), hgt, dict(messy0=(x0, y0), messy1=(x1, y1))
    return slab_canvas(800, 1250, 800, 50, 55, A.hexc('#8a7a64'), True, rect=(0.12, 0.07, 0.88, 0.93), ws=11, edge=140, bulge=0.4, rough=0.6, mod=mod, bgk=0.4)

# ---- seal-stamp clay (subscribe)
def build_clay():
    return slab_canvas(2100, 1000, 150, 170, 444, A.hexc('#8a6446'), False, bulge=0.2, edge=220, rough=0.4, bgk=0.35)

# ---- Puabi's headdress (gold leaves, lapis and carnelian), in darkness
def build_headdress():
    Wc, Hc = A.HB_W, A.HB_H
    rgb = np.zeros((Hc, Wc, 3), np.float32); spec = np.zeros((Hc, Wc), np.float32); phase = np.zeros((Hc, Wc), np.float32)
    rng = np.random.default_rng(21)
    cx, cy = Wc * 0.5, Hc * 0.62
    # the head: a dark, faceless form
    head = np.zeros((Hc, Wc), np.float32)
    cv2.ellipse(head, (int(cx), int(cy + 40)), (250, 300), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    cv2.rectangle(head, (int(cx - 170), int(cy + 200)), (int(cx + 170), Hc), 1.0, -1)
    head = cv2.GaussianBlur(head, (0, 0), 6)
    rgb += head[..., None] * A.hexc('#120c08')
    def leaf(px, py, ang, L, Wd, ph):
        m = np.zeros((Hc, Wc), np.float32)
        cv2.ellipse(m, (int(px), int(py)), (int(Wd), int(L)), np.degrees(ang), 0, 360, 1.0, -1, cv2.LINE_AA)
        x0, x1, y0, y1 = int(px - L - 4), int(px + L + 4), int(py - L - 4), int(py + L + 4)
        sub = m[y0:y1, x0:x1]
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        u = ((xx - px) * np.cos(ang) + (yy - py) * np.sin(ang)) / Wd
        sh = 0.45 + 0.75 * np.clip(0.6 + 0.6 * u, 0, 1) - 0.25 * np.exp(-(u / 0.12) ** 2)
        col = A.hexc('#d4a937') * sh[..., None]
        rgb[y0:y1, x0:x1] = rgb[y0:y1, x0:x1] * (1 - sub[..., None]) + col * sub[..., None]
        spec[y0:y1, x0:x1] = np.maximum(spec[y0:y1, x0:x1], sub * np.clip(1 - np.abs(u - 0.35) * 2.5, 0, 1))
        phase[y0:y1, x0:x1] = np.where(sub > 0.5, ph, phase[y0:y1, x0:x1])
    for ring_i, R in enumerate((300, 345, 390)):
        for a in np.linspace(np.radians(200), np.radians(340), 22 + ring_i * 3):
            px, py = cx + R * np.cos(a), cy - 80 + R * np.sin(a) * 0.82
            leaf(px, py, a + np.pi / 2 + rng.uniform(-0.15, 0.15), 34, 15, rng.uniform(0, 6.28))
    # bead bands: lapis and carnelian
    for k, a in enumerate(np.linspace(np.radians(195), np.radians(345), 46)):
        for R, off in ((262, 0), (280, 1)):
            px, py = cx + R * np.cos(a), cy - 80 + R * np.sin(a) * 0.82
            col = A.hexc('#1f3a7a') if (k + off) % 3 else A.hexc('#c2493d')
            m = np.zeros((Hc, Wc), np.float32); cv2.circle(m, (int(px), int(py)), 8, 1.0, -1, cv2.LINE_AA)
            rgb[:] = rgb * (1 - m[..., None]) + col * m[..., None] * 0.9
            spec[:] = np.maximum(spec, m * 0.5)
    # the tall comb with rosettes
    for k in range(7):
        a = np.radians(240 + k * 10)
        x0, y0 = cx + 120 * np.cos(a), cy - 300 + 60 * np.sin(a)
        x1, y1 = cx + 330 * np.cos(a), cy - 300 + 330 * np.sin(a)
        cv2.line(rgb, (int(x0), int(y0)), (int(x1), int(y1)), tuple(float(c) * 0.8 for c in A.hexc('#d4a937')), 7, cv2.LINE_AA)
        for j in range(8):
            pa = j / 8 * 6.28
            leaf(x1 + 22 * np.cos(pa), y1 + 22 * np.sin(pa), pa + np.pi / 2, 16, 8, rng.uniform(0, 6.28))
        m = np.zeros((Hc, Wc), np.float32); cv2.circle(m, (int(x1), int(y1)), 9, 1.0, -1, cv2.LINE_AA)
        rgb[:] = rgb * (1 - m[..., None]) + A.hexc('#1f3a7a') * m[..., None]
    # crescent earrings
    for sgn in (-1, 1):
        m = np.zeros((Hc, Wc), np.float32)
        cv2.circle(m, (int(cx + sgn * 270), int(cy + 160)), 70, 1.0, -1, cv2.LINE_AA)
        cv2.circle(m, (int(cx + sgn * 270), int(cy + 115)), 62, 0.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 1)
        rgb[:] = rgb * (1 - m[..., None]) + A.hexc('#d4a937') * m[..., None] * 0.85
        spec[:] = np.maximum(spec, m * 0.7)
    return dict(alb0=rgb, d0=spec, s0=phase / 6.283, a=np.ones((Hc, Wc), np.float32) * 0, bg=np.zeros((Hc, Wc, 3), np.float32))

# ---- the attendants: rows of kneeling silhouettes, each with a small cup
def build_attendants():
    Wc, Hc = A.HB_W, A.HB_H
    img = np.zeros((Hc, Wc, 3), np.float32)
    yy, xx = np.mgrid[0:Hc, 0:Wc].astype(np.float32)
    floor = A.sstep(Hc * 0.35, Hc, yy) * (0.35 + 0.65 * A.fbm(Hc, Wc, 5, 5, 20))
    img += floor[..., None] * A.hexc('#3a2a1d') * 0.6
    glow = np.exp(-(((xx - Wc * 0.85) / (Wc * 0.4)) ** 2 + ((yy - Hc * 0.35) / (Hc * 0.5)) ** 2))
    img += glow[..., None] * A.hexc('#ffb565') * 0.18
    poly = A.smooth_poly([(-0.05, -0.55), (-0.2, -0.45), (-0.27, -0.25), (-0.3, -0.05), (-0.38, 0.0), (0.32, 0.0), (0.25, -0.12),
                          (0.18, -0.30), (0.12, -0.46), (0.05, -0.55)], 8)
    rows = [(0.50, 9, 0.42), (0.62, 8, 0.58), (0.76, 7, 0.78), (0.93, 6, 1.0)]
    for ry, n, sc in rows:
        y = Hc * ry; h = 330 * sc
        lay = np.zeros((Hc, Wc), np.float32); rim = np.zeros((Hc, Wc), np.float32); cups = np.zeros((Hc, Wc), np.float32)
        for i in range(n):
            x = Wc * (0.5 + (i - (n - 1) / 2) * 0.105 * (0.6 + 0.5 * sc))
            P = poly * h + np.float32([x, y])
            cv2.fillPoly(lay, [np.int32(P * 4)], 1.0, cv2.LINE_AA, shift=2)
            cv2.ellipse(lay, (int(x), int(y - h * 0.62)), (int(h * 0.09), int(h * 0.1)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
            cv2.polylines(rim, [np.int32(P[: len(P) // 2] * 4)], False, 1.0, 2, cv2.LINE_AA, shift=2)
            c = (int(x + h * 0.42), int(y - h * 0.02))
            cv2.ellipse(cups, (c[0], c[1] - int(h * 0.04)), (int(h * 0.05), int(h * 0.05)), 0, 0, 180, 1.0, -1, cv2.LINE_AA)
            cv2.ellipse(cups, (c[0], c[1] - int(h * 0.045)), (int(h * 0.05), int(h * 0.012)), 0, 0, 360, 1.0, 2, cv2.LINE_AA)
        blur = 1 + (1 - sc) * 6
        lay = cv2.GaussianBlur(lay, (0, 0), blur); rim = cv2.GaussianBlur(rim, (0, 0), blur + 1); cups = cv2.GaussianBlur(cups, (0, 0), blur * 0.6)
        img = img * (1 - lay[..., None]) + lay[..., None] * A.hexc('#0b0806')
        img += rim[..., None] * A.hexc('#ffb565') * 0.25 * sc
        img = img * (1 - cups[..., None]) + cups[..., None] * A.hexc('#b7862c') * (0.4 + 0.5 * sc)
    return dict(bg=np.clip(img, 0, 1), alb0=np.zeros((Hc, Wc, 3), np.float32), d0=np.zeros((Hc, Wc), np.float32), s0=np.zeros((Hc, Wc), np.float32), a=np.zeros((Hc, Wc), np.float32))

# ---- a single gold cup on a ledge, in the dark (the poison cup)
def build_cup():
    Wc, Hc = A.HB_W, A.HB_H
    bg = hero()['bg'] * 0.3
    yy, xx = np.mgrid[0:Hc, 0:Wc].astype(np.float32)
    cx, top, bot, rt, rb = Wc * 0.42, Hc * 0.40, Hc * 0.74, 170, 120
    t = np.clip((yy - top) / (bot - top), 0, 1)
    r = rt + (rb - rt) * t + np.sin(t * np.pi) * 30
    inside = ((yy >= top) & (yy <= bot) & (np.abs(xx - cx) <= r)).astype(np.float32)
    nx = np.clip((xx - cx) / np.maximum(r, 1), -1, 1)
    dif = np.clip(0.75 * nx + 0.55 * np.sqrt(1 - nx ** 2), 0, 1)
    spx = np.clip(1 - np.abs(nx - 0.55) * 6, 0, 1) ** 3
    gold = A.hexc('#d4a937') * (0.15 + 0.9 * dif[..., None]) + spx[..., None] * A.hexc('#fff0c0') * 0.6
    em = np.zeros((Hc, Wc), np.float32)
    cv2.ellipse(em, (int(cx), int(top)), (rt, int(rt * 0.22)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    inside = cv2.GaussianBlur(np.maximum(inside, em), (0, 0), 1.2)
    gold = gold * (1 - cv2.GaussianBlur(em, (0, 0), 2)[..., None] * 0.85)
    ledge = (yy > bot) * (yy < bot + 40)
    bg = bg + ledge[..., None] * A.hexc('#4a3626') * 0.5
    shadow = cv2.GaussianBlur(((np.abs(xx - cx) < rb * 1.4) & (np.abs(yy - bot - 4) < 6)).astype(np.float32), (0, 0), 10)
    bg *= (1 - 0.7 * shadow[..., None])
    img = bg * (1 - inside[..., None]) + gold * inside[..., None]
    return dict(bg=np.clip(img, 0, 1), alb0=np.zeros((Hc, Wc, 3), np.float32), d0=np.zeros((Hc, Wc), np.float32), s0=np.zeros((Hc, Wc), np.float32), a=np.zeros((Hc, Wc), np.float32))

MAP = lambda: cached('map', build_map)
STELE = lambda: cached('stele', build_stele)
PILLAR = lambda: cached('pillar', build_pillar)
CLAY = lambda: cached('clay', build_clay)

# =====================================================================================
#  SECTION SHOTS
# =====================================================================================
GOLD = A.hexc('#d4a937'); INKC = A.hexc('#1a120c'); TEALC = A.hexc('#2a7f7f'); REDC = A.hexc('#c2493d')

def tx(key, txt, size, y, t0, t1=99, **k):
    return dict(key=key, txt=txt, size=size, y=y, t0=t0, t1=t1, **k)

def sc(key, txt, y, t0, t1=99, size=44, **k):
    return dict(key=key, txt=txt, size=size, y=y, t0=t0, t1=t1, sc=True, track=0.18, **k)

def it(key, txt, size, y, t0, t1=99, **k):
    return dict(key=key, txt=txt, size=size, y=y, t0=t0, t1=t1, font=FONT_I, **k)

# ---------------- 0:30 THE SCHOOLBOY (canings parade)
CANE = [(9.0, 'Gate'), (12.0, 'Drawing'), (15.0, 'Sumerian'), (18.0, 'Teacher')]
def figs_parade(t):
    f = {}
    k = max([i for i, (t0, _) in enumerate(CANE) if t >= t0 - 1.6] + [-1])
    fl = max([0] + [np.exp(-(t - s - 0.1) / 0.35) * (t >= s + 0.1) for s, _ in CANE])
    f['boy'] = dict(BOY_SEAT, flinch=fl)
    if k >= 0:
        t0 = CANE[k][0]
        enter = ease((t - (t0 - 1.6)) / 1.2); leave = ease((t - (t0 + 1.0)) / 1.2) if k < len(CANE) - 1 else 0
        X = lerp(-900, -300, enter) + lerp(0, 700, leave)
        f['teacher'] = dict(TEACHER, X=X, H=TEACHER['H'] * (0.94 + 0.03 * k), a=1 - leave * 0.9, angs=cane_angles(t, [t0]))
    return f

def parade_labels(fr, tl, cam, dur):
    for i, (t0, lab) in enumerate(CANE):
        say(fr, tl, 'cane%d' % i, lab, 56, 250, t0 - 0.6, t0 + 1.6, sc=True, track=0.2, sweep=t0 + 0.05)

S_PARADE = room((-200, -40, 0.6), (-60, -20, 1.3), figs_parade,
                [sc('pl0', 'He shows up · recites · eats lunch', 300, 1.0, 6.5), it('pl1', 'Then it all goes wrong.', 84, 420, 4.5, 7.4),
                 tx('nine0', 'About', 60, 300, 22.5, sweep=None), tx('nine1', 'NINE', 220, 520, 23.0, sweep=23.4), sc('nine2', 'beatings in one day', 650, 23.8)],
                punches=[t + 0.1 for t, _ in CANE] + [23.0], extra=parade_labels)

# ---------------- the father's dinner (lamp ledge close-up, items listed)
FEAST = [('A seat of honour', 6.5), ('Date wine', 9.0), ('Oil', 11.0), ('A new robe', 12.8), ('A ring', 14.6)]
def feast_extra(fr, tl, cam, dur):
    ring_glint(fr, cam, tl, [14.8])
    for i, (lab, t0) in enumerate(FEAST):
        say(fr, tl, 'feast%d' % i, lab, 64, 200 + i * 86, t0, dur - 0.7, sc=True, track=0.14, x=1420, sweep=t0 + 0.1 if i == 4 else None)
S_FEAST = room((775, 50, 6.5), (805, 62, 6.95), None,
               [it('home0', 'So he goes home and tells Dad.', 72, 220, 0.6, 5.2, x=960),
                it('home1', 'Dad invites the teacher over.', 72, 330, 3.0, 5.2, x=960)],
               punches=[14.6], extra=feast_extra, wall_blur=1.0, fg=False)

S_LOVES = room((-260, -60, 0.9), (-120, -40, 1.6),
               lambda t: dict(teacher=dict(TEACHER, X=-420, angs=None), oldman=dict(X=160, Y=FLOOR + 30, H=780, flip=-1, soft=1.6)),
               [it('lv0', 'And the teacher?', 70, 230, 0.5, 4.8), tx('lv1', 'He LOVES this kid.', 110, 380, 2.0, 7.0, sweep=2.5),
                it('lv2', '“Top of the class.”', 84, 330, 7.5, 12.5),
                it('lv3', 'He just got better at paying for it.', 72, 330, 13.0, sweep=13.5)],
               punches=[2.0])

def clip_lines(lines):
    """Centre-safe (9:16) clip card: every line fits in a 560 px column."""
    out = []
    for i, (txt, size, y, t0, kind) in enumerate(lines):
        d = dict(key='clip_%s_%d' % (lines[0][0][:6], i), txt=txt, size=size, y=y, t0=t0, maxw=560, track=0.04)
        if kind == 'i': d['font'] = FONT_I
        if kind == 's': d.update(sc=True, track=0.16)
        if kind == 'p': d['sweep'] = t0 + 0.3
        out.append(d)
    return out

S_CLIP1 = tablet(plain_tablet, 1.05, 1.22, (1550, 650), (1480, 660), -0.8, 0.4, side='all', scrim_amt=0.62,
                 texts=clip_lines([('4,000 years ago', 40, 200, 0.4, 's'), ('a kid got caned', 76, 300, 0.9, ''), ('nine times', 110, 420, 1.6, 'p'),
                                   ('in one day', 64, 500, 2.2, 'i'), ('so his dad bribed the teacher', 54, 600, 4.0, 'i'),
                                   ('with dinner and a ring.', 54, 670, 5.0, 'i'), ('Grades: fixed.', 96, 300, 8.6, 'p')]),
                 punches=[1.6, 8.6])

def stack_extra(fr, tl, cam, dur):
    say(fr, tl, 'dk0', 'What did a kid like this', 62, 230, 1.0, sc=False, font=FONT_I)
    say(fr, tl, 'dk1', 'actually COPY all day?', 84, 330, 2.0, sweep=2.6)
    say(fr, tl, 'dk2', 'Way darker.', 120, 520, 7.6, sweep=7.9)
S_STACK = room((-640, -100, 4.0), (-560, -40, 1.2), lambda t: dict(boy=dict(BOY_SEAT)), (), punches=[7.6], extra=stack_extra,
               lamp_gain=lambda t: 1 - 0.45 * ease((t - 6.5) / 2.0), fill=1.5)

# ---------------- 1:50 TABLET ONE: THE JOKES
S_J1 = tablet(plain_tablet, 0.80, 1.05, (1300, 680), (1480, 640), 1.5, -0.5, side='right',
              texts=[sc('j1a', 'Tablet one', 220, 0.6, x=1500), tx('j1b', 'Proverbs', 120, 340, 1.0, x=1560, sweep=1.6),
                     it('j1c', 'The oldest joke on record', 58, 470, 7.0, x=1500),
                     sc('j1d', 'Sumer · c. 1900 BCE', 560, 9.0, x=1500, size=40),
                     sc('j1e', 'Univ. of Wolverhampton list, 2008', 640, 10.5, x=1500, size=32)])

S_J2 = tablet(plain_tablet, 1.25, 1.45, (1640, 560), (1600, 600), 0.6, -0.4, side='all', scrim_amt=0.6,
              texts=[it('j2a', 'Something that has never happened', 64, 260, 0.6), it('j2b', 'in all of history:', 64, 340, 2.0),
                     tx('j2c', 'a young wife NOT farting', 92, 470, 4.5, sweep=5.0), tx('j2d', 'on her husband’s lap.', 92, 570, 6.0),
                     sc('j2e', 'paraphrased · translations vary', 660, 8.0, size=30)], punches=[4.5])

S_J3 = room((-320, -50, 1.0), (-180, -30, 1.8),
            lambda t: dict(boy=dict(BOY_SEAT), teacher=dict(TEACHER, X=lerp(-620, -380, ease(t / 6)), angs=None, a=0.85)),
            [it('j3a', '“What kind of scribe', 66, 220, 0.5, 6.0), it('j3b', 'doesn’t even know Sumerian?”', 66, 300, 1.4, 6.0),
             it('j3c', '“The most backward in the school.”', 70, 260, 6.5, 11.0),
             it('j3d', '“The good thing is the beer.', 72, 230, 12.0), it('j3e', 'The bad thing is the journey.”', 72, 320, 13.6, sweep=14.0)],
            punches=[6.5])

S_J4 = tablet(plain_tablet, 0.75, 1.0, (1200, 700), (1350, 650), -2.0, 0.0, side='right',
              texts=[it('j4a', 'He was copying ADVICE.', 66, 240, 0.8, 5.0, x=1500),
                     sc('j4b', 'Tablet two', 250, 5.5, x=1500), tx('j4c', 'The Instructions', 92, 360, 6.0, x=1500, sweep=6.6),
                     tx('j4d', 'of Shuruppak', 92, 460, 6.4, x=1500)])

# ---------------- 3:00 TABLET TWO: SHURUPPAK
OLD = dict(X=-180, Y=FLOOR + 30, H=820, soft=1.6, wag=1.0)
S_K1 = room((-420, -60, 0.8), (-250, -40, 1.7), lambda t: dict(oldman=OLD, boy=dict(BOY_SEAT, X=260, H=430)),
            [tx('k1a', 'Shuruppak', 130, 300, 0.8, sweep=1.4), sc('k1b', 'advice to his son, Ziusudra', 400, 2.2),
             sc('k1c', 'oldest copies · mid-3rd millennium BCE', 470, 4.5, size=34)])

ADVICE = ['Don’t buy a donkey that brays.', 'Don’t put your field next to a road.', 'Don’t dig a well in your field.',
          'Don’t build next to the public square.', 'Don’t judge anything while drinking beer.']
def advice_extra(fr, tl, M, dur):
    for i, a in enumerate(ADVICE):
        t0 = 1.0 + i * 5.6
        say(fr, tl, 'adv%d' % i, a, 74, 300, t0, t0 + 5.0, font=FONT_I, sweep=t0 + 0.4)
        say(fr, tl, 'advn%d' % i, ['i', 'ii', 'iii', 'iv', 'v'][i], 48, 190, t0, t0 + 5.0, sc=True, track=0.3)
S_K2 = tablet(plain_tablet, 1.1, 1.3, (1500, 600), (1660, 620), -0.5, 0.6, side='all', scrim_amt=0.58, extra=advice_extra,
              punches=[1.0 + i * 5.6 for i in range(5)])

S_K3 = room((-260, -50, 1.2), (-160, -40, 2.2), lambda t: dict(oldman=dict(OLD, wag=0.0), boy=dict(BOY_SEAT, X=260, H=430)),
            [it('k3a', 'Sounds like your grandad, right?', 66, 230, 0.6, 5.0),
             sc('k3b', 'Remember the son', 260, 6.0), tx('k3c', 'Ziusudra', 150, 420, 6.6, sweep=7.2),
             it('k3d', 'He comes back at the end.', 60, 520, 9.0)], punches=[6.6])

def map_view(tl, M, cities=1.0, field=0.0):
    pts = MAP()['pts']
    return pts

def map_extra_factory(phase):
    def ex(fr, tl, M, dur):
        pts = MAP()['pts']
        qx, qy = layers()['q']
        for name, t0 in (('lagash', 0.8), ('umma', 1.6)):
            amt = ease((tl - t0) / 0.8) * (cities_dim(phase, tl) if name == 'lagash' else 1.0)
            if amt <= 0: continue
            x, y = Mpt(M, *pts[name])
            g = np.exp(-((qx - x) ** 2 + (qy - y) ** 2) / (2 * 120 ** 2)) * amt
            fr += cv2.resize(g.astype(np.float32), (W, H))[..., None] * A.hexc('#ffc46a') * 0.5
        f0, f1 = pts['field0'], pts['field1']
        fa = ease((tl - 3.0) / 1.0) if phase in ('intro', 'war') else (1.0 if phase != 'fall' else 0.6)
        if fa > 0:
            poly = np.float32([Mpt(M, f0[0], f0[1]), Mpt(M, f1[0], f0[1]), Mpt(M, f1[0] - 30, f1[1]), Mpt(M, f0[0] - 30, f1[1])])
            m = np.zeros((H // 4, W // 4), np.float32); cv2.fillPoly(m, [np.int32(poly / 4)], 1.0, cv2.LINE_AA)
            m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 3), (W, H))[..., None]
            fr[:] = fr * (1 - 0.35 * fa * m) + m * 0.35 * fa * A.hexc('#7d9a5a') * fr.mean()
        if phase == 'war':      # ink phalanx marching out from Lagash
            p = ease((tl - 6.0) / 8.0)
            lx, ly = pts['lagash']; tx_, ty_ = (f0[0] + f1[0]) / 2 + 60, (f0[1] + f1[1]) / 2
            for r in range(4):
                for c in range(9):
                    bx = lerp(lx - 40, tx_, p) + c * 18 - r * 6; by = lerp(ly - 60, ty_, p) + r * 22 - 80
                    if p <= 0: continue
                    a, b = Mpt(M, bx, by), Mpt(M, bx + 4, by - 34)
                    cv2.line(fr, tuple(np.int32(a)), tuple(np.int32(b)), tuple(float(v) * 0.85 for v in INKC), 3, cv2.LINE_AA)
        if phase == 'border':   # Mesilim's border line, drawn then broken
            p = ease((tl - 1.0) / 2.5)
            a, b = pts['canal_top'], pts['canal_bot']
            n = 24
            for i in range(int(n * p)):
                if tl > 8.0 and i % 5 == 2: continue
                y0 = lerp(a[1], b[1], i / n); y1 = lerp(a[1], b[1], (i + 0.6) / n)
                cv2.line(fr, tuple(np.int32(Mpt(M, a[0] - 60, y0))), tuple(np.int32(Mpt(M, a[0] - 60, y1))), tuple(float(v) for v in REDC), 5, cv2.LINE_AA)
        if phase == 'divert':   # Il diverts the boundary channel's water
            p = ease((tl - 3.0) / 6.0)
            a, b = pts['canal_top'], pts['canal_bot']
            path = [Mpt(M, a[0], lerp(a[1], b[1], s)) for s in np.linspace(0, 0.6, 12)] + [Mpt(M, lerp(a[0], pts['umma'][0] + 80, s), lerp(a[1], b[1], 0.6) - s * 40) for s in np.linspace(0, 1, 14)]
            k = max(2, int(len(path) * p))
            cv2.polylines(fr, [np.int32(path[:k])], False, tuple(float(v) * 1.2 for v in TEALC), 9, cv2.LINE_AA)
    return ex

def cities_dim(phase, tl):
    if phase == 'fall': return 1 - 0.85 * ease((tl - 12.0) / 2.0)
    return 1.0

S_K4 = tablet(MAP, 0.62, 0.74, (1200, 700), (1250, 660), 0.0, 0.0, extra=map_extra_factory('intro'), light=lambda t: 0.6,
              texts=[it('k4a', 'Don’t put your field where people can get at it.', 58, 160, 0.5, 6.0),
                     tx('k4b', 'LAGASH', 64, 300, 1.0, x=1500, sc=False, track=0.2), tx('k4c', 'UMMA', 64, 260, 1.8, x=450, track=0.2),
                     sc('k4d', '2,500 years before Christ', 160, 7.0, size=48)], punches=[7.0])

# ---------------- 4:20 TABLET THREE: THE WATER WAR
S_W1 = tablet(MAP, 0.70, 0.86, (1500, 720), (1300, 680), 0.6, -0.6, extra=map_extra_factory('war'), light=lambda t: 0.6,
              texts=[tx('w1a', 'Eannatum', 110, 190, 0.6, sweep=1.2), sc('w1b', 'ruler of Lagash', 270, 1.6),
                     it('w1c', 'Water. Farmland. Food. Everything.', 62, 160, 9.0), tx('w1d', 'the Gu-edena', 70, 260, 10.5, font=FONT_I)])
S_W2 = tablet(MAP, 0.80, 0.70, (1200, 640), (1200, 700), 0.0, 0.0, extra=map_extra_factory('border'), light=lambda t: 0.6,
              texts=[sc('w2a', 'The referee', 160, 0.6, 7.3), tx('w2b', 'Mesilim of Kish', 90, 260, 1.0, 7.3, sweep=1.6),
                     it('w2c', 'Didn’t stick.', 96, 220, 8.0), sc('w2d', 'fighting on and off for generations', 300, 10.0, size=40),
                     it('w2e', 'the earliest well-documented war between states', 52, 380, 12.5)], punches=[8.0])

def stele_extra(fr, tl, M, dur):
    # slow light sweep across the carving
    p = (tl / dur) * 1.4 - 0.2
    x = np.linspace(0, 1, W)[None, :, None]
    fr *= 0.85 + 0.35 * np.exp(-((x - p) / 0.18) ** 2)
S_W3 = tablet(STELE, 0.54, 0.62, (1200, 700), (1200, 640), 0.0, 0.0, extra=stele_extra, side=None,
              texts=[sc('w3a', 'Carved to remember', 140, 0.8, x=400, size=36), tx('w3b', 'The Stele', 80, 240, 1.4, x=400),
                     tx('w3c', 'of the Vultures', 80, 330, 1.8, x=400, sweep=2.4), sc('w3d', 'now in the Louvre', 420, 3.2, x=400, size=34),
                     it('w3e', 'Why vultures?', 70, 240, 9.0, x=1560), it('w3f', 'They carry off', 56, 330, 11.5, x=1560),
                     it('w3g', 'what’s left of the enemy.', 56, 400, 12.3, x=1560)])
S_W4 = tablet(MAP, 0.72, 0.80, (1100, 700), (1250, 680), -0.4, 0.4, extra=map_extra_factory('fall'), light=lambda t: 0.6,
              texts=[sc('w4a', 'Umma swears an oath', 170, 0.6, 5.8, size=42), it('w4b', 'Did that end it?', 76, 260, 2.4, 5.8),
                     tx('w4c', 'Il', 120, 210, 6.5, x=520, sweep=7.0), it('w4d', 'steals the river', 58, 290, 7.4, x=520),
                     tx('w4e', 'Lugalzagesi', 96, 210, 12.0, x=1420, sweep=12.5), it('w4f', 'brings Lagash down', 58, 290, 12.8, x=1420)],
              punches=[12.0])

def pillar_extra(fr, tl, M, dur):
    pts = PILLAR()['pts']
    m0, m1 = pts['messy0'], pts['messy1']
    a = ease((tl - 9.0) / 0.8) * (1 - ease((tl - 15.5) / 0.6))
    if a > 0:
        p0, p1 = Mpt(M, *m0), Mpt(M, *m1)
        cv2.rectangle(fr, tuple(np.int32(p0 - 10)), tuple(np.int32(p1 + 10)), tuple(float(v) * a for v in GOLD), 2, cv2.LINE_AA)
    g = ease((tl - 16.0) / 3.0)     # "aged": grime creeps over the stone
    if g > 0:
        n = cv2.resize(layers()['haze'], (W, H))
        fr *= (1 - 0.45 * g * A.sstep(0.4, 0.7, n))[..., None]
S_W5 = tablet(PILLAR, 0.66, 0.78, (1200, 690), (1200, 690), 0.0, 0.0, extra=pillar_extra,
              light=lambda t: 0.75 + 0.6 * ease((t - 4.0) / 0.3),
              warm=None,
              texts=[sc('w5a', 'The craziest part', 160, 0.5, x=400), tx('w5b', 'Enmetena', 90, 260, 1.2, x=400, sweep=1.8),
                     sc('w5c', 'a boundary marker', 330, 2.0, x=400, size=34),
                     sc('w5d', '2018 · decoded by Irving Finkel', 200, 4.4, 8.0, x=1560, size=30),
                     it('w5e', 'The rival god’s name:', 56, 300, 8.5, 15.5, x=1560), it('w5f', 'messy on purpose?', 64, 380, 9.6, 15.5, x=1560, sweep=10.0),
                     it('w5g', 'And the stone’s age...', 56, 300, 16.0, x=1560), tx('w5h', 'faked?', 110, 430, 17.4, x=1560, sweep=17.8)],
              punches=[4.0, 17.4])

S_CLIP2 = tablet(PILLAR, 1.0, 1.15, (1200, 600), (1200, 640), 0.0, 0.0, side='all', scrim_amt=0.6,
                 texts=clip_lines([('4,400 years ago', 40, 200, 0.4, 's'), ('a king may have', 64, 300, 0.9, 'i'), ('faked the age', 92, 400, 1.6, 'p'),
                                   ('of a border stone', 64, 480, 2.4, 'i'), ('The first fake news', 70, 600, 6.0, ''), ('was carved in rock.', 70, 680, 7.0, 'p')]),
                 punches=[1.6, 7.0])

def seal_shot(tl, fid, dur):
    maps = CLAY()
    M = push_M(tl, dur, 0.80, 0.86, (1200, 680), (1200, 660))
    fl = flicker(tl)
    # impression: text + zigzag border, revealed by the rolling cylinder
    if 'imp' not in _C:
        im = Image.new('L', (A.HB_W, A.HB_H)); d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT_T, 210)
        d.text((A.HB_W / 2, A.HB_H * 0.53), 'SUBSCRIBE', font=f, fill=255, anchor='mm')
        for yb in (A.HB_H * 0.36, A.HB_H * 0.70):
            pts = [(x, yb + (18 if (x // 40) % 2 else -18)) for x in range(300, A.HB_W - 300, 40)]
            d.line(pts, fill=255, width=12)
        _C['imp'] = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 2.5)
    roll = lerp(250, A.HB_W - 250, ease((tl - 0.8) / 4.0))
    xs = np.arange(A.HB_W)[None, :]
    mask = _C['imp'] * (xs < roll)
    hgt0 = maps['d0']  # use cached shading as a base
    imp = cv2.warpAffine(mask, M, (W, H))
    fr = tablet_maps_view(maps, M, fl)
    gx = cv2.Sobel(imp, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(imp, cv2.CV_32F, 0, 1, ksize=5)
    shade = np.clip(1 + (gx * -0.5 + gy * 0.6) * 0.14, 0.2, 2.0)
    fr *= shade[..., None] * (1 - 0.55 * imp[..., None])
    # the cylinder seal
    lift = ease((tl - 5.0) / 0.8)
    cxs, cys = Mpt(M, roll, A.HB_H * 0.53)
    if lift < 1:
        x0, x1 = int(cxs - 70), int(cxs + 70); y0, y1 = int(cys - 330 - lift * 600), int(cys + 330 - lift * 600)
        xx = np.linspace(-1, 1, max(2, x1 - x0))
        sh = (0.25 + 0.9 * np.clip(0.4 + 0.6 * xx, 0, 1))[None, :, None]
        y0c, y1c, x0c, x1c = max(0, y0), min(H, y1), max(0, x0), min(W, x1)
        if y1c > y0c and x1c > x0c:
            fr[y0c:y1c, x0c:x1c] = A.hexc('#6e6658') * sh[:, x0c - x0:x1c - x0] * fl
    thunk = 5.9
    fla = flash_at(tl, [thunk], 0.7)
    if tl > thunk:
        say(fr, tl, 'subA', 'If that changed how you see history', 54, 200, thunk + 0.2, font=FONT_I)
        say(fr, tl, 'subB', 'it’s free.', 64, 880 - 220, thunk + 1.2, font=FONT_I)
    flare, leak = edges(tl, dur)
    return post(fr, tl, fla, flare=flare, leak=leak, fid=fid)

# ---------------- 6:20 TABLET FOUR: PUABI
HD = lambda: cached('headdress', build_headdress)
def puabi_shot(tl, fid, dur):
    h = HD()
    M = push_M(tl, dur, 0.70, 0.86, (1200, 640), (1200, 560))
    wp = lambda im, b=cv2.BORDER_CONSTANT: cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=b)
    rgb = wp(h['alb0']); spec = wp(h['d0']); ph = wp(h['s0']) * 6.283
    fl = flicker(tl)
    reveal = ease(tl / 3.0)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    sx = lerp(-0.2, 1.2, (tl % 6.0) / 6.0)
    beam = cv2.resize(np.exp(-(((xx * 4 / W) - sx) / 0.25) ** 2).astype(np.float32), (W, H))[..., None]
    gl = (np.clip(np.sin(tl * 1.6 + ph), 0, 1) ** 12)[..., None] * spec[..., None]
    fr = rgb * (0.35 + 0.9 * fl * reveal) * (0.6 + 0.8 * beam) + gl * A.hexc('#fff0c0') * 1.4 * reveal
    motes(fr, tl, seed=3, n=90, amt=0.3, center=(960, 400))
    for txd in [tx('pu0', 'Puabi', 120, 170, 1.5, sweep=2.1), sc('pu1', 'Ur · c. 2600–2500 BCE', 240, 2.4, size=38),
                it('pu2', 'Her seal says “queen”.', 64, 160, 12.0, 18.0), it('pu3', 'No husband named.', 64, 240, 13.5, 18.0),
                sc('pu4', 'she may have ruled in her own right', 160, 18.5, size=38)]:
        say(fr, tl, **txd)
    flare, leak = edges(tl, dur, pos=(960, 300))
    return post(fr, tl, flash_at(tl, [1.5], 0.4), flare=flare, leak=leak, fid=fid)

ATT = lambda: cached('attendants', build_attendants)
CUP = lambda: cached('cup', build_cup)
def att_extra(fr, tl, M, dur):
    fr *= (0.55 + 0.45 * (1 - ease((tl - 20.0) / 4.0)))
S_P2 = tablet(ATT, 0.95, 1.15, (1200, 760), (1200, 700), 0.0, 0.0, extra=att_extra,
              texts=[it('p2a', 'But Puabi wasn’t buried alone.', 70, 200, 0.6), sc('p2b', 'attendants · dressed for a royal occasion', 290, 3.5, size=38),
                     sc('p2c', 'Woolley’s theory', 200, 11.0, 17.0, size=40), it('p2d', 'a little cup... and sleep.', 70, 290, 12.0, 17.0),
                     it('p2e', 'Peaceful. Loyal.', 84, 250, 18.0)])
S_P3 = tablet(CUP, 0.85, 1.0, (1100, 700), (1050, 680), 0.0, 0.0,
              texts=[tx('p3a', '?', 300, 560, 1.0, x=1340, sweep=1.4), sc('p3b', '2011 · skulls re-examined', 200, 4.0, x=1400, size=38),
                     it('p3c', 'head injuries.', 76, 300, 6.0, x=1400), it('p3d', 'Some didn’t volunteer.', 64, 420, 9.5, x=1400, sweep=10.0)],
              punches=[6.0], light=lambda t: 0.8)
S_P4 = room((-100, -30, 1.0), (60, -40, 1.6), lambda t: dict(boy=dict(BOY_SEAT)),
            [it('p4a', 'This time, the victim was', 66, 260, 1.0), tx('p4b', 'the whole city.', 120, 400, 2.6, sweep=3.0)],
            punches=[2.6], lamp_gain=0.65)

# ---------------- 7:50 TABLET FIVE: THE LAMENT FOR UR
DUSK = A.hexc('#e0904a')
S_L1 = room((150, -60, 3.5), (330, -70, 5.6), None,
            [sc('l1a', 'Ur · c. 2000 BCE', 230, 0.8), tx('l1b', 'The city falls', 110, 360, 1.6, sweep=2.2),
             sc('l1c', 'the Lament for Ur · 438 lines', 230, 9.0, size=40)],
            sky_tint=lambda t: (DUSK, 0.55), smoke=lambda t: ease((t - 4.0) / 6.0) * 0.9, moon=0.8)

def ningal_extra(fr, tl, cam, dur):
    pass
S_L2 = room((-60, -40, 2.0), (120, -60, 3.0), lambda t: dict(boy=dict(BOY_SEAT, X=60, H=520, soft=1.4)),
            [tx('l2a', 'Ningal', 120, 220, 0.8, sweep=1.4, t1=7.0), sc('l2b', 'wife of the moon god', 300, 1.8, 7.0),
             it('l2c', '“Let not my city be destroyed.”', 74, 260, 8.0, 15.5), sc('l2d', 'ETCSL translation', 340, 9.0, 15.5, size=30),
             tx('l2e', 'They said no.', 130, 330, 16.5, sweep=16.8)],
            punches=[16.5], sky_tint=(DUSK, 0.3), lamp_gain=lambda t: 1 - 0.4 * ease((t - 16.5) / 1.0))
S_L3 = room((250, -60, 4.6), (330, -70, 5.8), None,
            [it('l3a', 'Not even a goddess', 80, 230, 1.0), it('l3b', 'could save Ur.', 80, 320, 2.2),
             sc('l3c', 'Ningal, driven from her own house', 230, 7.0, size=40)],
            sky_mix=lambda t: ease((t - 1.5) / 5.0), smoke=lambda t: 0.9 - 0.5 * ease((t - 6) / 4), sky_tint=(DUSK, 0.45), moon=0.7)
S_CLIP3 = room((300, -70, 5.4), (330, -70, 5.9), None,
               clip_lines([('A goddess begged', 70, 220, 0.4, 'i'), ('the gods to spare', 70, 300, 1.4, 'i'), ('her city.', 70, 380, 2.2, 'i'),
                           ('They said no.', 100, 520, 4.5, 'p'), ('the saddest thing Sumer ever wrote', 40, 620, 7.0, 's')]),
               punches=[4.5], sky='sky_ruin', smoke=0.5, sky_tint=(DUSK, 0.35), moon=0.7)
S_L4 = room((-200, -40, 0.9), (-80, -20, 1.6), lambda t: dict(boy=dict(BOY_SEAT)),
            [it('l4a', 'Our schoolboy was copying', 66, 240, 1.0), it('l4b', 'poems like this one.', 66, 320, 2.2),
             sc('l4c', 'about a world that had just ended', 420, 5.0, size=40)])

# ---------------- 9:00 THE TWIST
def kinglist_extra(fr, tl, cam, dur):
    n = 28800 * ease((tl - 3.0) / 6.0) if tl < 10.5 else (28800 if tl < 11.2 else 36000 * ease((tl - 11.2) / 1.5) + 0)
    if tl >= 11.2: n = max(28800, n)
    if tl > 2.8:
        Tn = Text('{:,} years'.format(int(n)), 150, track=0.04)
        put_text(fr, Tn, 960, 400, tl, 2.8, t1=dur - 2.5 if tl < 16 else 16.0, stagger=0.0, dur=0.3, track_in=0.0, sweep=9.2 if tl < 10 else 12.8)
def kl_tint(t):
    day = 0.5 + 0.5 * np.sin(t * 6.0) if 3.0 < t < 13.0 else 0.0
    return (A.hexc('#ffd59a'), 0.55 * day)
S_T1 = room((300, -70, 5.0), (330, -70, 5.7), None,
            [sc('t1a', 'One last tablet', 200, 0.4, 2.8), tx('t1b', 'The Sumerian King List', 76, 220, 0.6, 2.8, sweep=1.2),
             sc('t1c', 'Alulim · the first king', 230, 3.2, 10.5, size=40), sc('t1d', 'the next king', 230, 11.0, 16.0, size=40),
             it('t1e', 'Then a flood.', 110, 380, 17.0, sweep=17.3)],
            punches=[9.0, 17.0], extra=kinglist_extra, sky_tint=kl_tint, moon=lambda t: 1.0 + 0.5 * np.sin(t * 6.0) * (3 < t < 13))

S_T2 = tablet(plain_tablet, 0.85, 1.1, (1600, 640), (1500, 660), 0.0, 1.0, side='all', scrim_amt=0.55,
              texts=[sc('t2a', 'eight kings before the flood', 230, 0.6), tx('t2b', 'hundreds of thousands', 96, 350, 1.6, sweep=2.2),
                     sc('t2c', 'of years', 430, 2.6), it('t2d', 'Myth and history, on the same tablet.', 62, 560, 5.5)])

RAIN = {}
def rain(fr, tl, amt):
    if 'r' not in RAIN:
        rng = np.random.default_rng(6); r = np.zeros((H // 2 * 2, W // 2), np.float32)
        for _ in range(900):
            x, y, l = rng.integers(0, W // 2), rng.integers(0, H), rng.integers(10, 40)
            cv2.line(r, (x, y), (x - 3, y + l), rng.uniform(0.2, 1.0), 1, cv2.LINE_AA)
        RAIN['r'] = cv2.GaussianBlur(r, (0, 0), 0.6)
    r = np.roll(RAIN['r'], int(tl * 900) % RAIN['r'].shape[0], 0)[:H // 2 * 2:2]
    fr += cv2.resize(r, (W, H))[..., None] * MOON * 0.35 * amt

def flood_extra(fr, tl, cam, dur):
    rain(fr, tl, ease((tl - 1.0) / 3.0))
    lvl = lerp(H * 1.02, H * 0.70, ease((tl - 9.0) / 10.0))
    yl = int(lvl)
    if yl < H:
        n = H - yl
        src = fr[max(0, yl - n):yl][::-1]
        if src.shape[0] < n: src = np.concatenate([src, np.zeros((n - src.shape[0], W, 3), np.float32)])
        xs = np.arange(W, dtype=np.float32)[None, :]; ys = np.arange(n, dtype=np.float32)[:, None]
        mapx = (xs + 6 * np.sin(ys / 9 + tl * 4)).astype(np.float32); mapy = np.repeat(ys, W, 1).astype(np.float32)
        refl = cv2.remap(np.ascontiguousarray(src), mapx, mapy, cv2.INTER_LINEAR)
        fr[yl:] = refl * 0.45 * A.hexc('#7fa0b0') + A.hexc('#0b1620') * 0.6
        cv2.line(fr, (0, yl), (W, yl), tuple(float(v) * 0.5 for v in MOON), 2, cv2.LINE_AA)

S_T3 = room((-380, -60, 1.2), (-160, -50, 2.4), lambda t: dict(oldman=dict(OLD, wag=0.0), boy=dict(BOY_SEAT, X=240, H=450)),
            [sc('t3a', 'his father', 200, 1.0, 7.0, size=40), tx('t3b', 'Ubara-Tutu', 100, 300, 1.4, 7.0, sweep=2.0),
             it('t3c', 'last king before the flood', 58, 380, 2.6, 7.0),
             sc('t3d', 'in Sumerian tradition', 200, 9.0, size=40), tx('t3e', 'Ziusudra', 110, 300, 9.6, sweep=10.2), it('t3f', 'is the FLOOD HERO.', 72, 390, 11.0),
             sc('t3g', 'Gilgamesh calls him Utnapishtim', 470, 16.0, size=36)],
            punches=[11.0], extra=flood_extra, sky_tint=(A.hexc('#4b4f57'), 0.6), lamp_gain=lambda t: 1 - 0.35 * ease((t - 9) / 6))

S_T4 = room((-120, -40, 1.0), (40, -30, 2.0), lambda t: dict(boy=dict(BOY_SEAT)),
            [it('t4a', 'The oldest dad advice ever written', 64, 220, 0.6), it('t4b', 'was supposedly given to the man', 64, 300, 2.4),
             tx('t4c', 'who rode out the end of the world.', 76, 400, 4.0, sweep=4.6),
             sc('t4d', 'and a beaten, bribing schoolboy copied it out by hand', 520, 9.0, size=34)])

def outro(tl, fid, dur):
    cam = (lerp(-60, -20, ease(tl / dur)), -20, lerp(1.0, 1.6, ease(tl / dur)))
    fr = diorama(tl + 90, cam, lambda q, c, t: draw_shadows(q, c, t, dict(BOY_SEAT), None))
    fr *= 0.85
    say(fr, tl, 'oq0', 'What are YOU writing down today', 76, 300, 1.0, sweep=1.6)
    say(fr, tl, 'oq1', 'that someone will laugh at', 76, 390, 2.6, font=FONT_I)
    say(fr, tl, 'oq2', 'in four thousand years?', 76, 470, 3.6, font=FONT_I)
    pr = eo((tl - 5.0) / 0.8)
    if tl > 5.0: rule(fr, 960 - 300 * pr, 960 + 300 * pr, 520, 1.0)
    say(fr, tl, 'oq3', 'Tell me in the comments', 40, 590, 6.5, sc=True, track=0.2)
    fla = flash_at(tl, [dur - 2.0], 0.5)
    fade = ease((tl - dur + 1.2) / 1.2)
    flare, _ = edges(tl, dur)
    return post(fr, tl, fla, flare=flare, fid=fid, fade=fade)

def room_fn(f): return f
SHOTS_DEF = [
    ('A', 2.6, shot_A), ('B', 6.8, shot_B), ('C', 8.0, shot_C), ('D', 2.6, shot_D), ('E', 10.0, shot_E),
    # 0:30 the schoolboy
    ('F1', 30.0, S_PARADE), ('F2', 18.0, S_FEAST), ('F3', 18.0, S_LOVES), ('F4', 12.0, S_CLIP1), ('F5', 10.0, S_STACK),
    # tablet one
    ('J1', 14.0, S_J1), ('J2', 11.0, S_J2), ('J3', 18.0, S_J3), ('J4', 10.0, S_J4),
    # tablet two
    ('K1', 12.0, S_K1), ('K2', 29.0, S_K2), ('K3', 13.0, S_K3), ('K4', 12.0, S_K4),
    # tablet three
    ('W1', 16.0, S_W1), ('W2', 16.0, S_W2), ('W3', 16.0, S_W3), ('W4', 17.0, S_W4), ('W5', 21.0, S_W5),
    ('W6', 10.0, S_CLIP2), ('W7', 9.0, seal_shot),
    # tablet four
    ('P1', 24.0, puabi_shot), ('P2', 27.0, S_P2), ('P3', 14.0, S_P3), ('P4', 7.0, S_P4),
    # tablet five
    ('L1', 15.0, S_L1), ('L2', 22.0, S_L2), ('L3', 12.0, S_L3), ('L4', 12.0, S_CLIP3), ('L5', 9.0, S_L4),
    # the twist
    ('T1', 20.0, S_T1), ('T2', 10.0, S_T2), ('T3', 21.0, S_T3), ('T4', 14.0, S_T4), ('T5', 12.0, outro),
]
SHOTS = []
_t = 0.0
for name, d, fn in SHOTS_DEF:
    SHOTS.append((name, _t, _t + d, fn)); _t += d
TOTAL = _t

def frame_at(gt, fid=None):
    for name, s, e, fn in SHOTS:
        if s <= gt < e or (name == SHOTS[-1][0] and gt >= e):
            return fn(gt - s, int(round(gt * FPS)) if fid is None else fid, e - s)
