"""Render the 'Blueprint Velocity' animation for Speed Is a Secret Genius.

Usage: python3 render.py OUTDIR [--fps 24] [--preview SECONDS]
Produces OUTDIR/video_silent.mp4. All visuals are generated procedurally (rights: own).
"""
import math, os, random, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from scenes import timeline, TARGET  # noqa

W, H = 1920, 1080
BLUE = (11, 47, 110)
BLUE2 = (8, 34, 82)
LINE = (242, 242, 238)
DIM = (120, 160, 215)
GRID = (30, 74, 145)
ORANGE = (255, 106, 19)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
_fc = {}


def F(size, mono=False):
    k = (size, mono)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FM if mono else FB, size)
    return _fc[k]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ramp(p, a, b):
    return ease((p - a) / max(1e-6, b - a))


# ---------- background ----------
def make_bg():
    img = Image.new("RGB", (W, H), BLUE)
    d = ImageDraw.Draw(img)
    # radial-ish vignette
    for r in range(0, 900, 6):
        c = tuple(int(BLUE[j] + (BLUE2[j] - BLUE[j]) * (r / 900) ** 2) for j in range(3))
    for y in range(0, H, 4):
        f = abs(y - H / 2) / (H / 2)
        c = tuple(int(BLUE[j] + (BLUE2[j] - BLUE[j]) * f ** 1.6) for j in range(3))
        d.rectangle([0, y, W, y + 4], fill=c)
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=GRID if x % 200 else (40, 90, 168), width=1)
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=GRID if y % 200 else (40, 90, 168), width=1)
    # drawing border + title block
    d.rectangle([30, 30, W - 30, H - 30], outline=DIM, width=2)
    d.rectangle([40, 40, W - 40, H - 40], outline=GRID, width=1)
    d.rectangle([W - 520, H - 110, W - 40, H - 40], fill=BLUE2, outline=DIM, width=2)
    d.line([(W - 360, H - 110), (W - 360, H - 40)], fill=DIM, width=2)
    d.text((W - 505, H - 98), "DWG", font=F(16, True), fill=DIM)
    d.text((W - 505, H - 74), "SPD-001", font=F(22, True), fill=LINE)
    # paper grain
    rnd = random.Random(7)
    for _ in range(9000):
        x, y = rnd.randrange(W), rnd.randrange(H)
        d.point((x, y), fill=(22, 62, 130))
    return img


# ---------- shapes (normalized 0..1 polylines) ----------
def mirror(half):
    return half + [(1 - x, y) for x, y in reversed(half)]


SHAPES = {
    "jet": [
        [(0.02, 0.5), (0.12, 0.44), (0.6, 0.42), (0.88, 0.45), (0.98, 0.5), (0.88, 0.55), (0.6, 0.58), (0.12, 0.56), (0.02, 0.5)],
        [(0.42, 0.42), (0.55, 0.08), (0.62, 0.08), (0.6, 0.42)],
        [(0.42, 0.58), (0.55, 0.92), (0.62, 0.92), (0.6, 0.58)],
        [(0.1, 0.44), (0.05, 0.25), (0.12, 0.25), (0.2, 0.43)],
        [(0.78, 0.46), (0.84, 0.47), (0.84, 0.53), (0.78, 0.54)],
    ],
    "tower": [
        [(0.3, 1.0), (0.3, 0.45), (0.36, 0.45), (0.36, 0.3), (0.42, 0.3), (0.42, 0.2), (0.46, 0.2), (0.48, 0.05), (0.5, 0.0),
         (0.52, 0.05), (0.54, 0.2), (0.58, 0.2), (0.58, 0.3), (0.64, 0.3), (0.64, 0.45), (0.7, 0.45), (0.7, 1.0), (0.3, 1.0)],
        [(0.5, 0.2), (0.5, 1.0)], [(0.4, 0.45), (0.4, 1.0)], [(0.6, 0.45), (0.6, 1.0)],
    ] + [[(0.3, y / 20), (0.7, y / 20)] for y in range(10, 20)],
    "rocket": [
        [(0.44, 1.0), (0.44, 0.35), (0.46, 0.25), (0.48, 0.15), (0.5, 0.05), (0.52, 0.15), (0.54, 0.25), (0.56, 0.35), (0.56, 1.0), (0.44, 1.0)],
        [(0.44, 0.55), (0.56, 0.55)], [(0.44, 0.75), (0.56, 0.75)], [(0.46, 0.25), (0.54, 0.25)],
        [(0.44, 0.9), (0.4, 1.0)], [(0.56, 0.9), (0.6, 1.0)], [(0.5, 0.0), (0.5, 0.05)],
    ],
    "glider": [
        [(0.05, 0.35), (0.95, 0.35), (0.95, 0.4), (0.05, 0.4), (0.05, 0.35)],
        [(0.05, 0.6), (0.95, 0.6), (0.95, 0.65), (0.05, 0.65), (0.05, 0.6)],
    ] + [[(x, 0.4), (x, 0.6)] for x in (0.15, 0.3, 0.45, 0.55, 0.7, 0.85)] + [
        [(0.5, 0.4), (0.5, 0.2), (0.62, 0.2)], [(0.4, 0.5), (0.5, 0.52), (0.6, 0.5)],
    ],
    "bigplane": [
        [(0.0, 0.5), (0.2, 0.4), (0.85, 0.4), (1.0, 0.5), (0.85, 0.6), (0.2, 0.6), (0.0, 0.5)],
        [(0.3, 0.4), (0.45, 0.0), (0.6, 0.0), (0.55, 0.4)], [(0.3, 0.6), (0.45, 1.0), (0.6, 1.0), (0.55, 0.6)],
        [(0.05, 0.42), (0.0, 0.2), (0.1, 0.2), (0.15, 0.4)],
    ],
    "pot": [mirror([(0.38, 0.0), (0.36, 0.08), (0.4, 0.15), (0.3, 0.35), (0.25, 0.6), (0.3, 0.85), (0.38, 1.0)]),
            [(0.34, 0.08), (0.66, 0.08)], [(0.26, 0.55), (0.74, 0.55)]],
    "tent": [[(0.1, 0.9), (0.5, 0.15), (0.9, 0.9), (0.1, 0.9)], [(0.5, 0.15), (0.5, 0.05)], [(0.5, 0.05), (0.58, 0.08), (0.5, 0.11)],
             [(0.42, 0.9), (0.5, 0.6), (0.58, 0.9)], [(0.3, 0.55), (0.7, 0.55)]],
    "screen": [[(0.1, 0.05), (0.9, 0.05), (0.9, 0.75), (0.1, 0.75), (0.1, 0.05)], [(0.15, 0.1), (0.85, 0.1), (0.85, 0.7), (0.15, 0.7), (0.15, 0.1)],
               [(0.4, 0.75), (0.36, 0.92), (0.64, 0.92), (0.6, 0.75)], [(0.25, 0.95), (0.75, 0.95)]],
    "none": [],
}


def plen(pl):
    return sum(math.dist(pl[i], pl[i + 1]) for i in range(len(pl) - 1))


def draw_shape(d, name, box, frac, color=LINE, width=4, dims=True):
    x0, y0, x1, y1 = box
    sw, sh = x1 - x0, y1 - y0
    polys = SHAPES[name]
    if not polys:
        return
    total = sum(plen(p) for p in polys)
    budget = frac * total
    for pl in polys:
        L = plen(pl)
        if budget <= 0:
            break
        pts = [(x0 + pl[0][0] * sw, y0 + pl[0][1] * sh)]
        remain = min(budget, L)
        for i in range(len(pl) - 1):
            a, b = pl[i], pl[i + 1]
            seg = math.dist(a, b)
            if remain >= seg:
                pts.append((x0 + b[0] * sw, y0 + b[1] * sh))
                remain -= seg
            else:
                f = remain / seg if seg else 0
                pts.append((x0 + (a[0] + (b[0] - a[0]) * f) * sw, y0 + (a[1] + (b[1] - a[1]) * f) * sh))
                break
        budget -= L
        if len(pts) > 1:
            d.line(pts, fill=color, width=width, joint="curve")
        if budget < 0 and len(pts) > 1:  # pen tip
            px, py = pts[-1]
            d.ellipse([px - 7, py - 7, px + 7, py + 7], outline=ORANGE, width=3)
    if dims and frac > 0.3:
        a = int(255 * ramp(frac, 0.3, 0.7))
        c = tuple(int(DIM[j] * a / 255 + BLUE[j] * (1 - a / 255)) for j in range(3))
        d.line([(x0, y1 + 30), (x1, y1 + 30)], fill=c, width=2)
        for xx in (x0, x1):
            d.line([(xx, y1 + 18), (xx, y1 + 42)], fill=c, width=2)
        d.line([(x1 + 30, y0), (x1 + 30, y1)], fill=c, width=2)
        for yy in (y0, y1):
            d.line([(x1 + 18, yy), (x1 + 42, yy)], fill=c, width=2)
        d.text((x0 + 10, y1 + 46), f"{int(sw)} x {int(sh)}  SCALE 1:{len(name) * 12}", font=F(18, True), fill=c)


# ---------- text helpers ----------
def text_c(d, xy, s, font, fill, anchor="mm"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def mix(c1, c2, f):
    return tuple(int(c1[j] + (c2[j] - c1[j]) * f) for j in range(3))


def counter(d, cx, cy, val, p, size=150, frm=None, label=None, seed=1):
    n = len(val)
    bw, bh = int(size * 0.78), int(size * 1.2)
    gap = int(size * 0.12)
    tw = n * bw + (n - 1) * gap
    x = cx - tw // 2
    rnd = random.Random(seed * 1000 + int(p * 60))
    for i, ch in enumerate(val):
        settle = 0.18 + 0.08 * i
        if p < settle:
            if frm and p > settle - 0.12:
                show = frm[i] if i < len(frm) else ch
            else:
                show = ch if not ch.isdigit() else str(rnd.randrange(10))
        else:
            show = ch
        bx = x + i * (bw + gap)
        d.rounded_rectangle([bx, cy - bh // 2, bx + bw, cy + bh // 2], radius=12, fill=(14, 22, 40), outline=(60, 70, 90), width=3)
        d.line([(bx, cy), (bx + bw, cy)], fill=(5, 8, 15), width=4)
        col = ORANGE if p >= settle else (230, 140, 80)
        text_c(d, (bx + bw // 2, cy + 4), show, F(int(size * 1.0), True), col)
    if label:
        text_c(d, (cx, cy + bh // 2 + 60), label, F(52), LINE)


def wrap(s, font, maxw, d):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def streak(d, p):
    # orange speed lines sweep during scene entry
    if p > 1:
        return
    rnd = random.Random(3)
    for k in range(8):
        y = rnd.randrange(80, H - 80)
        L = rnd.randrange(200, 700)
        off = (p * 1.6 - 0.3) * (W + L) - rnd.random() * 300
        d.line([(off - L, y), (off, y)], fill=ORANGE, width=rnd.choice([2, 3, 5]))


# ---------- scene painters ----------
def paint(img, d, sc, t):
    v = sc["vis"]
    k = v["k"]
    dur = sc["dur"]
    p = t / dur
    T = t  # seconds into scene
    a_in = ramp(T, 0.0, 0.5)
    if k == "counter":
        shape = v.get("shape", "none")
        if shape != "none":
            draw_shape(d, shape, (180, 260, 860, 760), ramp(T, 0.1, min(3.0, dur * 0.6)))
            counter(d, 1340, 470, v["val"], (1.0 if v.get("settled") else ramp(T, 0.3, 2.0)), size=150, frm=v.get("frm"), label=v.get("label"), seed=sc["i"])
            if v.get("fly"):
                fx = -400 + ramp(p, 0.55, 0.95) * (W + 800)
                draw_shape(d, "jet", (fx, 820, fx + 300, 920), 1.0, ORANGE, 3, dims=False)
        else:
            counter(d, W // 2, 470, v["val"], ramp(T, 0.3, 2.0), size=200, label=v.get("label"), seed=sc["i"])
    elif k == "typing":
        draw_shape(d, "screen", (460, 140, 1460, 940), 1.0, LINE, 4, dims=False)
        code = ["function speed(idea) {", "  while (!perfect) {", "    ship(idea);", "    learn(feedback);", "  }", "}", "// built in 10 days, 1995"]
        n = int(ramp(T, 0.3, dur * 0.85) * sum(len(c) for c in code))
        y = 230
        for c in code:
            s = c[:max(0, n)]
            n -= len(c)
            d.text((620, y), s, font=F(40, True), fill=ORANGE if c.startswith("//") else LINE)
            y += 62
        if int(T * 2) % 2 == 0:
            d.rectangle([620, y, 642, y + 40], fill=ORANGE)
    elif k == "big":
        lines = v["lines"]
        y = H // 2 - (len(lines) - 1) * 70
        for i, s in enumerate(lines):
            f = ramp(T, 0.15 + 0.35 * i, 0.6 + 0.35 * i)
            col = ORANGE if v.get("accent") == i else LINE
            col = mix(BLUE, col, f)
            text_c(d, (W // 2, y + i * 140 + int((1 - f) * 30)), s, F(118), col)
        u = ramp(T, 0.6, 1.4)
        d.line([(W // 2 - 500 * u, y + len(lines) * 140 - 40), (W // 2 + 500 * u, y + len(lines) * 140 - 40)], fill=ORANGE, width=6)
        if v.get("note"):
            text_c(d, (W // 2, H - 170), v["note"], F(30, True), mix(BLUE, DIM, ramp(T, 1.0, 1.8)))
    elif k in ("loop", "shrink"):
        cx, cy = W // 2, H // 2 + 10
        if k == "loop":
            r = 300
            labels = v["labels"]
            sp = 0.5 + T * 0.18
        else:
            r = int(330 - 230 * ramp(p, 0.2, 0.8))
            labels = [v["a"], v["b"]]
            sp = 0.6 + T * 0.1
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LINE, width=5)
        for i, lab in enumerate(labels):
            ang = -math.pi / 2 + i * 2 * math.pi / len(labels)
            lx, ly = cx + math.cos(ang) * (r + 110), cy + math.sin(ang) * (r + 70)
            f = ramp(T, 0.2 + 0.4 * i, 0.6 + 0.4 * i)
            d.ellipse([cx + math.cos(ang) * r - 14, cy + math.sin(ang) * r - 14, cx + math.cos(ang) * r + 14, cy + math.sin(ang) * r + 14], fill=LINE)
            text_c(d, (lx, ly), lab, F(56), mix(BLUE, LINE, f))
        # speed of dot increases over time
        omega = 1.0 + 3.0 * p
        ang = -math.pi / 2 + sp * omega * 2
        for tr in range(10):
            aa = ang - tr * 0.06
            rr = 16 - tr
            d.ellipse([cx + math.cos(aa) * r - rr, cy + math.sin(aa) * r - rr, cx + math.cos(aa) * r + rr, cy + math.sin(aa) * r + rr], fill=mix(BLUE, ORANGE, 1 - tr / 10))
        if k == "shrink":
            lab = v["a"] if p < 0.5 else v["b"]
            if v.get("timeline"):
                text_c(d, (cx, cy), "LOOP: " + lab, F(64), ORANGE)
            else:
                text_c(d, (cx, cy), "LOOP", F(64), ORANGE)
    elif k == "card":
        sl = ramp(T, 0.0, 0.6)
        x = int(-W + sl * W)
        d.rectangle([x + 140, 360, x + W - 140, 720], fill=BLUE2, outline=LINE, width=4)
        if v["num"]:
            d.text((x + 200, 400), v["num"], font=F(70, True), fill=ORANGE)
        text_c(d, (x + W // 2, 590 if v["num"] else 540), v["title"], F(100), LINE)
        d.line([(x + 200, 690), (x + 200 + 600 * ramp(T, 0.5, 1.3), 690)], fill=ORANGE, width=6)
    elif k == "shape":
        fly = v.get("fly")
        box = (560, 250, 1360, 790)
        if fly and T > 3.2:
            dx = math.sin(T * 1.3) * 60
            dy = math.sin(T * 2.1) * 30 - 40 * math.sin(T * 0.7)
            box = (box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy)
        draw_shape(d, v["shape"], box, ramp(T, 0.2, min(3.0, dur * 0.6)))
        text_c(d, (W // 2, 150), v["title"], F(64), mix(BLUE, LINE, a_in))
        if v["shape"] == "bigplane":
            for i, tag in enumerate(["$$$", "MONTHS PER TEST"]):
                f = ramp(T, 2.0 + i, 2.6 + i)
                text_c(d, (W // 2 + (i * 2 - 1) * 520, 900), tag, F(48, True), mix(BLUE, ORANGE, f))
    elif k == "split":
        for side in (0, 1):
            x0 = 160 + side * 840
            hi = v["win"] and side == 0
            d.rectangle([x0, 200, x0 + 760, 880], outline=ORANGE if hi else LINE, width=8 if hi else 3)
            text_c(d, (x0 + 380, 260), "QUANTITY" if side == 0 else "QUALITY", F(70), ORANGE if hi else LINE)
            text_c(d, (x0 + 380, 330), "50 LBS = A" if side == 0 else "ONE PERFECT POT", F(34, True), DIM)
            if side == 0:
                n = 1 + int((ramp(T, 0.2, dur * 0.8) if not v["win"] else 1.0) * 23)
                for j in range(n):
                    cx = x0 + 110 + (j % 6) * 108
                    cy = 430 + (j // 6) * 110
                    draw_shape(d, "pot", (cx - 40, cy, cx + 40, cy + 90), 1.0, ORANGE if hi else LINE, 3, dims=False)
            else:
                draw_shape(d, "pot", (x0 + 230, 420, x0 + 530, 840), ramp(T, 0.3, dur * 0.8 if not v["win"] else 0.31), LINE, 4, dims=False)
        if v["win"]:
            text_c(d, (W // 2, 960), "THE BEST POTS CAME FROM HERE ←", F(44), mix(BLUE, ORANGE, ramp(T, 0.5, 1.2)))
    elif k == "bullets":
        draw_shape(d, v["shape"], (180, 250, 860, 820), ramp(T, 0.1, 2.5))
        for i, it in enumerate(v["items"]):
            f = ramp(p, 0.42 + 0.15 * i, 0.5 + 0.15 * i)
            y = 360 + i * 150
            d.line([(960, y), (960 + 60 * f, y)], fill=ORANGE, width=6)
            d.text((1050, y - 35), it, font=F(64), fill=mix(BLUE, LINE, f))
    elif k == "tower":
        floors = int(ramp(p, 0.05, 0.9) * 102)
        x0, x1, base = 760, 1160, 940
        fh = 6.5
        for f in range(floors):
            y = base - f * fh
            w = (x1 - x0) * (1.0 if f < 72 else 0.8 if f < 86 else 0.55)
            cx = (x0 + x1) / 2
            d.line([(cx - w / 2, y), (cx + w / 2, y)], fill=LINE if f < floors - 1 else ORANGE, width=3)
        if floors:
            d.line([(x0, base), (x0, base - min(floors, 72) * fh)], fill=LINE, width=4)
            d.line([(x1, base), (x1, base - min(floors, 72) * fh)], fill=LINE, width=4)
        text_c(d, (1500, 470), f"{floors:03d}", F(160, True), ORANGE)
        text_c(d, (1500, 590), "FLOORS", F(48), LINE)
        text_c(d, (W // 2, 140), v["label"], F(72), mix(BLUE, LINE, a_in))
    elif k == "moon":
        cx, cy = 1180, 540
        d.ellipse([cx - 170, cy - 170, cx + 170, cy + 170], outline=LINE, width=5)
        for (ox, oy, rr) in [(-60, -40, 30), (50, 60, 22), (40, -80, 16), (-30, 90, 18)]:
            d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], outline=DIM, width=3)
        d.ellipse([cx - 290, cy - 210, cx + 290, cy + 210], outline=DIM, width=2)
        ang = T * 0.9
        sx, sy = cx + math.cos(ang) * 290, cy + math.sin(ang) * 210
        d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=ORANGE)
        counter(d, 420, 430, "~4", ramp(T, 0.2, 1.4), size=130, seed=9)
        text_c(d, (420, 600), "MONTHS", F(52), LINE)
        text_c(d, (420, 760), "DEC 24, 1968", F(44, True), mix(BLUE, ORANGE, ramp(p, 0.6, 0.8)))
    elif k == "recap":
        for i, (val, lab) in enumerate(v["vals"]):
            cx = 300 + i * 440
            f = ramp(T, 0.2 + 0.4 * i, 0.6 + 0.4 * i)
            counter(d, cx, 470, val, ramp(T, 0.3 + 0.4 * i, 1.5 + 0.4 * i), size=90, seed=20 + i)
            text_c(d, (cx, 610), lab, F(40), mix(BLUE, LINE, f))
        text_c(d, (W // 2, 820), "LESS TIME. FASTER LEARNING.", F(64), mix(BLUE, ORANGE, ramp(p, 0.45, 0.6)))
    elif k == "papers":
        n = int(ramp(p, 0.0, 0.9) * 40)
        rnd = random.Random(5)
        for j in range(n):
            x = 960 + rnd.randint(-380, 380)
            y = 900 - j * 14 - rnd.randint(0, 6)
            a = rnd.uniform(-0.15, 0.15)
            pts = [(-130, -90), (130, -90), (130, 90), (-130, 90)]
            pts = [(x + px * math.cos(a) - py * math.sin(a) * 0.3, y + px * math.sin(a) * 0.3 + py * 0.25) for px, py in pts]
            d.polygon(pts, fill=BLUE2, outline=LINE)
        for i, s in enumerate(["PLANNING", "RESEARCHING", "WAITING"]):
            f = ramp(p, 0.15 + 0.2 * i, 0.25 + 0.2 * i)
            text_c(d, (W // 2, 170 + i * 90), s + "…", F(64), mix(BLUE, LINE, f))
    elif k == "doors":
        for side in (0, 1):
            x0 = 300 + side * 820
            d.rectangle([x0, 260, x0 + 420, 820], outline=LINE, width=5)
            sw = math.sin(T * 1.6) * 0.5 + 0.5 if side == 1 else ramp(T, 0.3, 1.2)
            dw = int(420 * (1 - 0.7 * sw))
            d.polygon([(x0, 260), (x0 + dw, 260 + 50 * sw), (x0 + dw, 820 - 50 * sw), (x0, 820)], outline=ORANGE if side else DIM, width=5)
            text_c(d, (x0 + 210, 200), "ONE-WAY" if side == 0 else "TWO-WAY", F(60), LINE if side else DIM)
            text_c(d, (x0 + 210, 880), "TAKE YOUR TIME" if side == 0 else "DECIDE FAST", F(40, True), DIM if side == 0 else ORANGE)
        # 70% meter
        f = ramp(p, 0.55, 0.8)
        d.rectangle([660, 960, 1260, 1000], outline=LINE, width=3)
        d.rectangle([660, 960, 660 + int(600 * 0.7 * f), 1000], fill=ORANGE)
        d.text((1280, 958), f"{int(70 * f)}% INFO", font=F(36, True), fill=LINE)
    elif k == "cheap":
        draw_shape(d, "bigplane", (980, 330, 1760, 700), 1.0, DIM, 3, dims=False)
        text_c(d, (1370, 780), "1 BIG ATTEMPT", F(48), DIM)
        n = 1 + int(ramp(p, 0.05, 0.85) * 11)
        for j in range(n):
            cx = 230 + (j % 4) * 170
            cy = 330 + (j // 4) * 150
            draw_shape(d, "glider", (cx - 70, cy - 40, cx + 70, cy + 40), 1.0, ORANGE, 2, dims=False)
        text_c(d, (480, 780), f"{n} CHEAP ATTEMPTS", F(48), ORANGE)
    elif k == "flipseq":
        vals = v["vals"]
        idx = min(len(vals) - 1, int(p / 0.1)) if p < 0.3 else len(vals) - 1
        lp = (p - idx * 0.1) * dur if p < 0.3 else T
        counter(d, W // 2, 430, vals[idx], ramp(lp, 0.0, 1.0), size=200, seed=40 + idx)
        text_c(d, (W // 2, 640), "DAYS", F(60), LINE)
        text_c(d, (W // 2, 820), "NOT MORE TIME. USED DIFFERENTLY.", F(56), mix(BLUE, ORANGE, ramp(p, 0.5, 0.65)))
    elif k == "end":
        text_c(d, (W // 2, 380), "SPEED IS A SKILL.", F(110), mix(BLUE, LINE, a_in))
        text_c(d, (W // 2, 520), "START YOUR 10 DAYS.", F(80), mix(BLUE, ORANGE, ramp(T, 0.6, 1.4)))
        bx = ramp(T, 1.0, 1.8)
        d.rounded_rectangle([W // 2 - 260, 640, W // 2 + 260, 740], radius=20, outline=mix(BLUE, LINE, bx), width=4)
        text_c(d, (W // 2, 690), "SUBSCRIBE", F(54), mix(BLUE, LINE, bx))
    # section label in the title block
    d.text((W - 345, H - 98), "SECTION", font=F(16, True), fill=DIM)
    d.text((W - 345, H - 74), sc["sec"][:22], font=F(22, True), fill=LINE)
    if T < 0.45 and sc["i"] > 0:
        streak(d, T / 0.45)


SCENES, _ = timeline()


def intro(scene_img, t):
    """First second: a giant '10' slams in with a flash, shockwave, shake and radial speed lines."""
    img = make_bg_cached().copy()
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2 - 40
    rnd = random.Random(int(t * 48))
    sh = max(0.0, 1 - t / 0.5) * 28
    ox, oy = rnd.uniform(-sh, sh), rnd.uniform(-sh, sh)
    # radial speed lines converging on center
    for k in range(48):
        a = k * 2 * math.pi / 48 + 0.05 * math.sin(k)
        r1 = 260 + 900 * ease(min(1, t / 0.35)) + (k % 5) * 30
        r0 = r1 + 260 + (k % 3) * 120
        col = ORANGE if k % 4 == 0 else LINE
        d.line([(cx + math.cos(a) * r1, cy + math.sin(a) * r1), (cx + math.cos(a) * r0, cy + math.sin(a) * r0)], fill=col, width=4 if k % 4 else 7)
    # shockwave rings
    for j, delay in enumerate((0.0, 0.12)):
        tt = t - delay
        if 0 < tt < 0.7:
            rr = 120 + tt * 1900
            wv = max(1, int(16 * (1 - tt / 0.7)))
            d.ellipse([cx - rr, cy - rr * 0.62, cx + rr, cy + rr * 0.62], outline=ORANGE if j == 0 else LINE, width=wv)
    # the number: slams from 3x to 1x in 0.18s
    sc = 1 + 2.0 * (1 - ease(min(1, t / 0.18)))
    m = ease((t - 0.72) / 0.3) if t > 0.72 else 0.0  # fly to the counter slot
    sc *= 1 - m * 0.73
    cx, cy = cx + (1340 - cx) * m, cy + (474 - cy) * m
    size = int(560 * sc)
    f = F(size, True)
    txt = "10"
    if size < 2200:
        d.text((cx + ox + 14, cy + oy + 14), txt, font=f, fill=(5, 15, 40), anchor="mm")
        d.text((cx + ox, cy + oy), txt, font=f, fill=ORANGE, anchor="mm")
    if t > 0.3:
        a = ease((t - 0.3) / 0.15)
        d.text((cx + ox, cy + (330 - 180 * m) + oy + (1 - a) * 40), "DAYS", font=F(int(130 - 78 * m)), fill=mix(BLUE, LINE, a), anchor="mm")
    # flash
    if t < 0.12:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 236, 210)), 0.85 * (1 - t / 0.12))
    # hand off to the normal first scene
    if t > 0.98:
        img = Image.blend(img, scene_img, ease((t - 0.98) / 0.12))
    return img


_BG = []


def make_bg_cached():
    if not _BG:
        _BG.append(make_bg())
    return _BG[0]


def frame_at(bg, t):
    sc = SCENES[-1]
    for s in SCENES:
        if s["t0"] <= t < s["t0"] + s["dur"]:
            sc = s
            break
    img = bg.copy()
    d = ImageDraw.Draw(img)
    paint(img, d, sc, t - sc["t0"])
    # global fade in/out
    total = SCENES[-1]["t0"] + SCENES[-1]["dur"]
    if t < 1.1:
        img = intro(img, t)
    g = min(1.0, max(0.0, (total - t) / 1.5))
    if g < 1:
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, g)
    return img


def render_chunk(args):
    idx, f0, f1, fps, outdir = args
    bg = make_bg()
    out = os.path.join(outdir, f"chunk_{idx:02d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame_at(bg, f / fps).tobytes())
    p.stdin.close()
    p.wait()
    return out


def main():
    outdir = sys.argv[1]
    fps = 24
    total = SCENES[-1]["t0"] + SCENES[-1]["dur"]
    if "--preview" in sys.argv:
        total = float(sys.argv[sys.argv.index("--preview") + 1])
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(make_bg(), t).save(os.path.join(outdir, f"still_{t:06.1f}.png"))
        return
    os.makedirs(outdir, exist_ok=True)
    nf = int(total * fps)
    n = 8
    edges = [nf * i // n for i in range(n + 1)]
    with Pool(4) as pool:
        chunks = pool.map(render_chunk, [(i, edges[i], edges[i + 1], fps, outdir) for i in range(n)])
    lst = os.path.join(outdir, "chunks.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(c)}'\n" for c in chunks)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(outdir, "video_silent.mp4")], check=True)
    for c in chunks:
        os.remove(c)
    os.remove(lst)


if __name__ == "__main__":
    main()
