#!/usr/bin/env python3
"""Animated render for the UCL Matchday 6 recap.

Draws every frame with Pillow and pipes them to ffmpeg. Scene lengths match the
script's chapter timestamps. After recording, retime SCENES to your voiceover and
mux the audio with mux.sh.

Usage: python3 render.py [out.mp4] [--preview]   (--preview = 1 frame per scene as PNG)
"""
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_fc = {}
def F(size, bold=True):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, size)
    return _fc[k]

NAVY, BLUE, GOLD, WHITE, RED, GREEN = (8, 12, 48), (27, 42, 138), (255, 212, 0), (255, 255, 255), (225, 6, 0), (20, 120, 60)
TEAM = {  # club colours only, no crests
    "BARCELONA": ((165, 0, 68), (0, 77, 152)), "MAN CITY": ((108, 171, 221), WHITE),
    "BAYERN": ((220, 5, 45), WHITE), "SLAVIA PRAGUE": (WHITE, (200, 16, 46)),
    "ARSENAL": ((239, 1, 7), WHITE), "REAL MADRID": (WHITE, (254, 190, 16)),
    "LIVERPOOL": ((200, 16, 46), (0, 178, 169)), "PORTO": ((0, 61, 165), WHITE),
    "DORTMUND": ((253, 225, 0), (0, 0, 0)), "INTER": ((0, 32, 91), (0, 0, 0)),
}

def ease(t):  # easeOutBack-ish clamp
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def prog(t, a, d=0.5): return ease((t - a) / d)

# ---------- shared drawing ----------
_bg = {}
def background(t, tint=BLUE):
    key = tint
    if key not in _bg:
        im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
        for y in range(H):
            k = y / H; c = tuple(int(NAVY[i] * (1 - k) + tint[i] * k) for i in range(3))
            d.line([(0, y), (W, y)], fill=c)
        _bg[key] = im
    im = _bg[key].copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    off = (t * 60) % 240
    for x in range(-H, W + 240, 240):
        x0 = x + off
        d.polygon([(x0, H), (x0 + 90, H), (x0 + 90 + H * 0.6, 0), (x0 + H * 0.6, 0)], fill=(255, 255, 255, 10))
    im.paste(ov, (0, 0), ov)
    return im

def text_c(d, xy, s, font, fill=WHITE, anchor="mm", shadow=True):
    if shadow: d.text((xy[0] + 4, xy[1] + 4), s, font=font, fill=(0, 0, 0), anchor=anchor)
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

def lower_third(d, t, title, sub=""):
    p = prog(t, 0.2)
    x = int(-700 + 740 * p)
    d.rectangle([x, 600, x + 660, 660], fill=GOLD)
    d.text((x + 20, 630), title, font=F(30), fill=NAVY, anchor="lm")
    if sub:
        d.rectangle([x, 660, x + 660, 695], fill=NAVY)
        d.text((x + 20, 677), sub, font=F(20, False), fill=WHITE, anchor="lm")

def scoreboard(d, t, home, hs, away, as_, y=170, start=0.3):
    p = prog(t, start, 0.6)
    w = int(1000 * p); x0 = W // 2 - w // 2
    if w < 20: return
    d.rounded_rectangle([x0, y - 60, x0 + w, y + 60], 18, fill=(0, 0, 0))
    if p > 0.95:
        for i, (team, side) in enumerate(((home, -1), (away, 1))):
            c1, c2 = TEAM.get(team, (WHITE, NAVY))
            bx = W // 2 + side * 440
            d.rectangle([bx - 40 if side < 0 else bx, y - 60, bx if side < 0 else bx + 40, y + 60], fill=c1)
            d.text((W // 2 + side * 250, y), team, font=F(34), fill=WHITE, anchor="mm")
        d.rectangle([W // 2 - 90, y - 50, W // 2 + 90, y + 50], fill=GOLD)
        d.text((W // 2, y), f"{hs} - {as_}", font=F(56), fill=NAVY, anchor="mm")

def pitch(im, t, box=(140, 260, 1140, 580), c1=WHITE, c2=GOLD, goals=(), seed=0):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    for i in range(10):
        xa = x0 + (x1 - x0) * i / 10
        d.rectangle([xa, y0, xa + (x1 - x0) / 10, y1], fill=GREEN if i % 2 else (26, 135, 70))
    L = (240, 240, 240); mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle(box, outline=L, width=3); d.line([(mx, y0), (mx, y1)], fill=L, width=3)
    d.ellipse([mx - 50, my - 50, mx + 50, my + 50], outline=L, width=3)
    for side in (x0, x1):
        s = 1 if side == x0 else -1
        d.rectangle([min(side, side + s * 120), my - 90, max(side, side + s * 120), my + 90], outline=L, width=3)
    # players: dots that drift
    for team, col, base in ((0, c1, x0 + 120), (1, c2, x1 - 120)):
        for k in range(6):
            ph = seed + k * 1.7 + team * 3
            px = base + (1 if team == 0 else -1) * (k % 3) * 120 + math.sin(t * 0.9 + ph) * 40
            py = y0 + 40 + (k * 47) % (y1 - y0 - 80) + math.cos(t * 1.1 + ph) * 25
            d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=col, outline=(0, 0, 0), width=2)
    # ball
    bx = mx + math.sin(t * 0.7 + seed) * (x1 - x0) * 0.38
    by = my + math.sin(t * 1.3 + seed) * (y1 - y0) * 0.35
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=WHITE, outline=(0, 0, 0), width=2)

def goal_timeline(d, t, events, start, y=640, every=3.0):
    """events: list of (minute, label, colour). Revealed one per `every` seconds."""
    x0, x1 = 120, 1160
    d.line([(x0, y), (x1, y)], fill=WHITE, width=4)
    for m in (0, 45, 90):
        x = x0 + (x1 - x0) * m / 90; d.line([(x, y - 10), (x, y + 10)], fill=WHITE, width=3)
        d.text((x, y + 28), f"{m}'", font=F(18, False), fill=WHITE, anchor="mm")
    for i, (minute, label, col) in enumerate(events):
        p = prog(t, start + i * every, 0.4)
        if p <= 0: continue
        x = x0 + (x1 - x0) * min(minute, 95) / 95; r = int(16 * p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=WHITE, width=2)
        d.text((x, y - 36), label, font=F(18), fill=WHITE, anchor="mm")

def stamp(im, t, s, at, color=RED, center=(W // 2, 360), size=110):
    p = prog(t, at, 0.35)
    if p <= 0: return
    f = F(int(size * (2 - p)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    bb = d.textbbox(center, s, font=f, anchor="mm")
    d.rectangle([bb[0] - 25, bb[1] - 15, bb[2] + 25, bb[3] + 15], outline=color + (255,), width=10)
    d.text(center, s, font=f, fill=color + (255,), anchor="mm")
    layer = layer.rotate(-8, center=center)
    a = layer.split()[3].point(lambda v: int(v * p)); layer.putalpha(a)
    im.paste(layer, (0, 0), layer)

def goal_tally(d, t, home, hs, away, as_, start, y=640, every=1.2):
    """Goal count per side (used where the exact goal order isn't verified)."""
    for side, n, team in ((-1, hs, home), (1, as_, away)):
        col = TEAM.get(team, (WHITE, NAVY))[0]
        for k in range(n):
            p = prog(t, start + k * every + (0 if side < 0 else 0.6), 0.3)
            if p <= 0: continue
            x = W // 2 + side * (110 + k * 70); r = int(24 * p)
            d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=col, width=6)
    d.text((W // 2, y), "GOALS", font=F(22), fill=GOLD, anchor="mm")

def card(d, t, at, x, y, w, h, title, lines, accent=GOLD):
    p = prog(t, at, 0.5)
    if p <= 0: return
    yy = y + int((1 - p) * 60)
    d.rounded_rectangle([x, yy, x + w, yy + h], 16, fill=(10, 16, 60), outline=accent, width=4)
    d.text((x + 24, yy + 34), title, font=F(28), fill=accent, anchor="lm")
    for i, ln in enumerate(lines):
        d.text((x + 24, yy + 84 + i * 40), ln, font=F(24, False), fill=WHITE, anchor="lm")

def chapter_flash(d, t, label):
    if t < 1.2:
        a = 1 - t / 1.2
        d.rectangle([0, 0, W, 60], fill=tuple(int(c * a) for c in GOLD))
        d.text((W // 2, 30), label, font=F(28), fill=NAVY, anchor="mm")

# ---------- scenes ----------
def s_intro(t):
    im = background(t, (60, 10, 30)); d = ImageDraw.Draw(im)
    if t < 2: d.rectangle([0, 0, W, H], fill=(0, 0, 0))
    scoreboard(d, t, "BAYERN", 3, "SLAVIA PRAGUE", 5, y=300, start=1.5)
    stamp(im, t, "5 GOALS CONCEDED", 6, size=70, center=(W // 2, 480))
    d = ImageDraw.Draw(im)
    items = [("REAL MADRID beat ARSENAL", 12), ("BARCELONA go TOP", 16), ("LIVERPOOL lose at home", 20)]
    if t > 11:
        im = background(t, (60, 10, 30)); d = ImageDraw.Draw(im)
        for i, (s, a) in enumerate(items):
            p = prog(t, a, 0.5)
            if p > 0: text_c(d, (W // 2 + int((1 - p) * 900), 220 + i * 110), s, F(56), GOLD if i == 1 else WHITE)
    if t > 29:
        p = prog(t, 29, 0.6)
        text_c(d, (W // 2, 620), "CHAMPIONS LEAGUE  •  MATCHDAY 6", F(int(40 * p) or 1))
    return im

def match_scene(home, hs, away, as_, events, cards, stamps=(), tint=BLUE, label="", seed=0):
    def scene(t):
        im = background(t, tint)
        c1 = TEAM.get(home, (WHITE, NAVY))[0]; c2 = TEAM.get(away, (WHITE, NAVY))[0]
        pitch(im, t, box=(140, 270, 1140, 560), c1=c1, c2=c2, seed=seed)
        d = ImageDraw.Draw(im)
        scoreboard(d, t, home, hs, away, as_, y=150, start=0.5)
        if events: goal_timeline(d, t, events, start=4, y=650, every=4)
        else: goal_tally(d, t, home, hs, away, as_, start=4)
        for c in cards:
            card(d, t, *c)
        for s in stamps:
            stamp(im, t, *s); d = ImageDraw.Draw(im)
        chapter_flash(d, t, label)
        return im
    return scene

# Barça order is verified (goal, Haaland equaliser, late Raphinha winner); other games show tallies only.
# Exact goal minutes aren't verified, so markers are placed for order only. Labels name verified scorers only.
H_, A_ = WHITE, GOLD
s_barca = match_scene("BARCELONA", 2, "MAN CITY", 1,
    [(30, "BARÇA", H_), (70, "HAALAND", A_), (88, "RAPHINHA", H_)],
    [(30, 330, 290, 620, 230, "BARCELONA GO TOP", ["Late winner, minutes after", "City's equaliser", "1st in league phase"]),],
    tint=(70, 0, 50), label="BARCELONA 2-1 MAN CITY", seed=1)
s_bayern = match_scene("BAYERN", 3, "SLAVIA PRAGUE", 5,
    [],
    [(48, 330, 290, 620, 230, "WHAT FANS SAID", ['"Is this real??"', '"Where was the defence?"', '"Slavia legends forever"']),],
    stamps=[("SHOCK", 2.5)], tint=(90, 0, 10), label="BAYERN 3-5 SLAVIA PRAGUE", seed=2)
s_madrid = match_scene("ARSENAL", 2, "REAL MADRID", 4,
    [],
    [(30, 330, 290, 620, 230, "MBAPPÉ  x2", ["Two goals", "1st UCL win ever", "over Arsenal for Madrid"]),],
    tint=(60, 50, 0), label="ARSENAL 2-4 REAL MADRID", seed=3)
s_liv = match_scene("LIVERPOOL", 1, "PORTO", 2,
    [],
    [(20, 330, 290, 620, 210, "ANFIELD STUNNED", ["Porto compact, clinical", "Huge boost for January"]),],
    tint=(80, 0, 20), label="LIVERPOOL 1-2 PORTO", seed=4)
s_bvb = match_scene("DORTMUND", 2, "INTER", 1,
    [],
    [(12, 330, 290, 620, 210, "LATE WINNER", ["Inter broken down", "at the death", "Big for top-8 race"]),],
    tint=(70, 60, 0), label="DORTMUND 2-1 INTER", seed=5)

REST = [("ASTON VILLA", 1, "PSG", 1), ("MAN UNITED", 1, "RB LEIPZIG", 1), ("NAPOLI", 2, "CLUB BRUGGE", 1),
        ("VILLARREAL", 4, "SABAH", 2), ("ROMA", 0, "SPORTING", 0), ("AEK ATHENS", 3, "GALATASARAY", 3),
        ("LENS", 4, "BODØ/GLIMT", 0), ("SHAKHTAR", 3, "SLOVAN BRAT.", 0), ("PSV", 1, "ATLÉTICO", 1),
        ("LILLE", 1, "STUTTGART", 0), ("LASK", 2, "FENERBAHÇE", 2), ("REAL BETIS", 0, "COMO", 0)]
def s_rest(t):
    im = background(t); d = ImageDraw.Draw(im)
    text_c(d, (W // 2, 60), "REST OF THE ROUND", F(46), GOLD)
    per = 50 / len(REST)
    for i, (h, hs, a, as_) in enumerate(REST):
        p = prog(t, 1 + i * per, 0.4)
        if p <= 0: continue
        col, row = i % 2, i // 2
        x = 60 + col * 600 + int((1 - p) * (-700 if col == 0 else 700)); y = 130 + row * 95
        hl = (t - (1 + i * per)) < per
        d.rounded_rectangle([x, y, x + 560, y + 78], 12, fill=GOLD if hl else (0, 0, 0))
        fc = NAVY if hl else WHITE
        d.text((x + 20, y + 39), h, font=F(24), fill=fc, anchor="lm")
        d.text((x + 280, y + 39), f"{hs}-{as_}", font=F(32), fill=fc, anchor="mm")
        d.text((x + 540, y + 39), a, font=F(24), fill=fc, anchor="rm")
    chapter_flash(d, t, "REST OF THE ROUND")
    return im

def s_table(t):
    im = background(t); d = ImageDraw.Draw(im)
    text_c(d, (W // 2, 60), "HOW THE FORMAT WORKS", F(46), GOLD)
    zones = [("1st - 8th", "STRAIGHT TO LAST 16", (20, 150, 70)), ("9th - 24th", "KNOCKOUT PLAYOFF", (230, 140, 0)), ("25th - 36th", "ELIMINATED", RED)]
    for i, (pos, lab, col) in enumerate(zones):
        p = prog(t, 2 + i * 4, 0.5)
        if p <= 0: continue
        w = int(1000 * p); y = 140 + i * 120
        d.rounded_rectangle([140, y, 140 + w, y + 95], 14, fill=col)
        if p > 0.9:
            d.text((170, y + 47), pos, font=F(36), fill=WHITE, anchor="lm")
            d.text((1110, y + 47), lab, font=F(34), fill=WHITE, anchor="rm")
    card(d, t, 16, 140, 520, 480, 170, "BREATHING ROOM", ["Barcelona (top)", "Real Madrid, Dortmund"], (20, 200, 90))
    card(d, t, 24, 660, 520, 480, 170, "UNDER PRESSURE", ["Bayern, Man City", "Liverpool, PSG"], RED)
    chapter_flash(d, t, "WHAT IT MEANS")
    return im

def s_next(t):
    im = background(t); d = ImageDraw.Draw(im)
    text_c(d, (W // 2, 80), "WHAT'S NEXT", F(50), GOLD)
    # calendar flip DEC -> JAN
    flip = prog(t, 4, 1.2)
    label, date = ("DEC", "THIS WEEK: NO UCL") if flip < 0.5 else ("JAN", "19-20")
    sq = abs(1 - 2 * flip)
    ch = int(260 * max(sq, 0.05)); cx, cy = W // 2, 330
    d.rounded_rectangle([cx - 200, cy - ch // 2, cx + 200, cy + ch // 2], 20, fill=WHITE)
    if sq > 0.3:
        d.rectangle([cx - 200, cy - ch // 2, cx + 200, cy - ch // 2 + 60], fill=RED)
        d.text((cx, cy - ch // 2 + 30), label, font=F(36), fill=WHITE, anchor="mm")
        d.text((cx, cy + 30), date, font=F(52 if flip >= .5 else 34), fill=NAVY, anchor="mm")
    card(d, t, 12, 140, 520, 480, 170, "MATCHDAY 7", ["19-20 January 2027"])
    card(d, t, 18, 660, 520, 480, 170, "MATCHDAY 8", ["All 36 teams kick off", "at the same time"])
    chapter_flash(d, t, "WHAT'S NEXT")
    return im

def s_outro(t):
    im = background(t, (40, 0, 60)); d = ImageDraw.Draw(im)
    text_c(d, (W // 2, 90), "BIGGEST SHOCK OF MD6?", F(54), GOLD)
    opts = [("A", "Slavia beat Bayern 5-3"), ("B", "Porto win at Anfield"), ("C", "Madrid beat Arsenal 4-2")]
    for i, (k, s) in enumerate(opts):
        p = prog(t, 1 + i * 1.2, 0.4)
        if p <= 0: continue
        y = 180 + i * 110; w = int(900 * p)
        d.rounded_rectangle([190, y, 190 + w, y + 85], 14, fill=(0, 0, 0), outline=WHITE, width=3)
        if p > .9:
            d.ellipse([205, y + 12, 265, y + 72], fill=GOLD); d.text((235, y + 42), k, font=F(32), fill=NAVY, anchor="mm")
            d.text((290, y + 42), s, font=F(34), fill=WHITE, anchor="lm")
    if t > 9:
        p = prog(t, 9, 0.5); pulse = 1 + 0.05 * math.sin(t * 6)
        w, h = int(360 * p * pulse), int(80 * p * pulse)
        if w > 10:
            d.rounded_rectangle([W // 2 - w // 2, 560 - h // 2, W // 2 + w // 2, 560 + h // 2], 16, fill=RED)
            if p > .9: d.text((W // 2, 560), "SUBSCRIBE", font=F(40), fill=WHITE, anchor="mm")
    text_c(d, (W // 2, 670), "SEE YOU IN JANUARY", F(28, False))
    return im

# (name, seconds, fn) — matches script chapters. Retime after voiceover.
SCENES = [
    ("intro", 35, s_intro), ("barca", 65, s_barca), ("bayern", 70, s_bayern), ("madrid", 65, s_madrid),
    ("liverpool", 50, s_liv), ("dortmund", 40, s_bvb), ("rest", 50, s_rest), ("table", 50, s_table),
    ("next", 35, s_next), ("outro", 20, s_outro),
]

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = args[0] if args else "ucl-md6.mp4"
    if "--preview" in sys.argv:
        os.makedirs("preview", exist_ok=True)
        for name, dur, fn in SCENES:
            fn(min(dur - 1, dur * 0.6)).save(f"preview/{name}.png")
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for name, dur, fn in SCENES:
        n = int(dur * FPS)
        for i in range(n):
            t = i / FPS
            im = fn(t)
            fade = min(1, t / 0.4, (dur - t) / 0.4)  # dip to black between scenes
            if fade < 1: im = Image.blend(Image.new("RGB", (W, H)), im, max(fade, 0))
            ff.stdin.write(im.tobytes())
        print(f"rendered {name} ({dur}s)", flush=True)
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    main()
