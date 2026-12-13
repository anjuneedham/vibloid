"""Synthesize background music + SFX for Speed Is a Secret Genius (all generated here: rights = own).

Usage: python3 audio.py OUTDIR
Writes music.wav, sfx.wav, bed.wav (music+sfx), voiceover.srt, script_timed.md
"""
import os, sys, wave
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from scenes import timeline  # noqa

SR = 44100
SC, _ = timeline()
TOTAL = SC[-1]["t0"] + SC[-1]["dur"]
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(11)


def tarr(sec):
    return np.arange(int(sec * SR)) / SR


def add(buf, t, sig, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def norm(x, peak):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


# ---------------- SFX ----------------
def tick():
    t = tarr(0.03)
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300) + 0.5 * band(rng.standard_normal(len(t)), 3000, 9000) * np.exp(-t * 400)


def click():
    t = tarr(0.06)
    return np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 120)


def flap(dur=0.9):
    out = np.zeros(int(dur * SR) + SR // 10)
    t = 0.0
    while t < dur:
        c = band(rng.standard_normal(int(0.02 * SR)), 800, 5000) * np.exp(-tarr(0.02) * 250)
        add(out, t, c, 0.7 + 0.3 * rng.random())
        t += 0.035 + 0.02 * rng.random() + 0.06 * (t / dur) ** 3
    add(out, dur, band(rng.standard_normal(int(0.05 * SR)), 300, 3000) * np.exp(-tarr(0.05) * 90), 1.4)
    return out


def whoosh(dur=0.7):
    t = tarr(dur)
    n = rng.standard_normal(len(t))
    env = np.sin(np.pi * (t / dur) ** 0.7) ** 2
    lo = band(n, 200, 1500)
    hi = band(n, 1500, 6000)
    mixf = t / dur
    return (lo * (1 - mixf) + hi * mixf * 0.6) * env


def boom():
    t = tarr(1.8)
    f = 38 + 80 * np.exp(-t * 8)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 2.2) + 0.3 * band(rng.standard_normal(len(t)), 40, 400) * np.exp(-t * 5)


def riser(dur=2.0):
    t = tarr(dur)
    f = 200 * (8 ** (t / dur))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (0.4 * np.sin(ph) + band(rng.standard_normal(len(t)), 1000, 8000) * 0.6) * (t / dur) ** 2


def chime():
    t = tarr(2.5)
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(1318.5, 1, 2.5), (1975.5, 0.5, 3.5), (2637, 0.25, 5)])
    return s * np.minimum(1, t * 400)


def scratch(dur):
    t = tarr(dur)
    n = band(rng.standard_normal(len(t)), 2500, 7000)
    wob = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.3 * t + np.sin(2 * np.pi * 0.7 * t)))
    return n * wob * np.minimum(1, t * 8) * np.minimum(1, (dur - t) * 8)


def keys(dur):
    out = np.zeros(int(dur * SR) + SR)
    t = 0.0
    while t < dur:
        c = band(rng.standard_normal(int(0.03 * SR)), 1500, 6000) * np.exp(-tarr(0.03) * 180)
        add(out, t, c, 0.5 + 0.5 * rng.random())
        t += 0.07 + 0.12 * rng.random()
    return out


def wind(dur):
    t = tarr(dur)
    n = band(rng.standard_normal(len(t)), 150, 900)
    return n * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t)) * np.minimum(1, t) * np.minimum(1, dur - t)


def rumble(dur):
    t = tarr(dur)
    return band(rng.standard_normal(len(t)), 25, 180) * (t / dur) ** 1.5 * np.minimum(1, (dur - t) * 3)


def clank():
    t = tarr(0.4)
    return sum(np.sin(2 * np.pi * f * t) for f in (523, 1371, 2210)) / 3 * np.exp(-t * 14)


def jet():
    t = tarr(2.2)
    n = rng.standard_normal(len(t))
    env = np.exp(-((t - 1.0) ** 2) / 0.25)
    return (band(n, 300, 4000) * 0.8 + band(n, 60, 300)) * env


def door():
    t = tarr(1.0)
    f = 300 + 250 * np.sin(np.pi * t)
    return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2) * (rng.random(len(t)) > 0.6)


def build_sfx():
    buf = np.zeros(N)
    hook_end = max(s["t0"] + s["dur"] - s.get("pause", 0) for s in SC if s.get("hook"))
    t = 1.0
    while t < hook_end:
        add(buf, t, tick(), 0.35 if int(t) % 2 else 0.5)
        t += 1.0
    for s in SC:
        t0, dur = s["t0"], s["dur"]
        draw = min(3.0, dur * 0.6)
        for e in s.get("sfx", []):
            name, _, at = e.partition("@")
            when = t0 + (dur - 1.0 if at == "end" else float(at) * dur if at else 0.0)
            if name == "slam":
                add(buf, 0.0, boom(), 1.0)
                add(buf, 0.0, band(rng.standard_normal(int(0.25 * SR)), 1500, 9000) * np.exp(-tarr(0.25) * 18), 0.8)
                add(buf, 0.3, flap(0.35), 0.5)
            elif name == "flap": add(buf, when, flap(), 0.55)
            elif name == "whoosh": add(buf, max(0, t0 - 0.2), whoosh(), 0.7)
            elif name == "boom": add(buf, when, boom(), 0.9)
            elif name == "riser": add(buf, when - 1.6, riser(2.0), 0.35)
            elif name == "chime": add(buf, when, chime(), 0.35)
            elif name == "scratch": add(buf, t0 + 0.1, scratch(draw), 0.12)
            elif name == "keys": add(buf, t0 + 0.3, keys(dur * 0.8), 0.25)
            elif name == "wind": add(buf, t0, wind(dur), 0.18)
            elif name == "rumble": add(buf, t0 + 0.5, rumble(dur - 0.5), 0.5)
            elif name == "click": add(buf, when, click(), 0.4)
            elif name == "jet": add(buf, when - 1.0, jet(), 0.45)
            elif name == "door": add(buf, when, door(), 0.4)
            elif name == "clank":
                k = t0 + 0.5
                while k < t0 + dur * 0.9:
                    add(buf, k, clank(), 0.22)
                    k += 0.625
        if s["vis"]["k"] in ("card",) and "whoosh" not in s.get("sfx", []):
            add(buf, max(0, t0 - 0.2), whoosh(), 0.5)
    return buf


# ---------------- MUSIC ----------------
BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [  # Am F C G (root Hz, chord tones Hz)
    (55.0, [220.0, 261.63, 329.63]),
    (43.65, [174.61, 220.0, 261.63]),
    (65.41, [196.0, 261.63, 329.63]),
    (49.0, [196.0, 246.94, 293.66]),
]


def section_gains():
    """Per-sample gains for pad, bass, kick, hat based on scene flags."""
    keys = ["pad", "bass", "kick", "hat"]
    pts = {k: [] for k in keys}
    for s in SC:
        if s.get("hook"):
            g = dict(pad=0.55, bass=0.0, kick=0.0, hat=0.0)
        elif s.get("calm"):
            g = dict(pad=0.7, bass=0.25, kick=0.0, hat=0.0)
        elif s.get("outro"):
            g = dict(pad=1.0, bass=0.6, kick=0.0, hat=0.25)
        else:
            g = dict(pad=0.8, bass=0.7, kick=0.7, hat=0.4)
        for k in keys:
            pts[k].append((s["t0"], g[k]))
    tt = np.arange(N) / SR
    out = {}
    for k in keys:
        xs = []
        ys = []
        for i, (t0, g) in enumerate(pts[k]):
            prev = pts[k][i - 1][1] if i else g
            xs += [t0 - 0.6, t0 + 0.2] if i else [0]
            ys += [prev, g] if i else [g]
        out[k] = np.interp(tt, xs, ys)
    fade = np.clip((TOTAL - tt) / 4.0, 0, 1) * np.clip(tt / 1.5, 0, 1)
    for k in keys:
        out[k] *= fade
    return out


def build_music():
    L = np.zeros(N)
    R = np.zeros(N)
    seg = 2 * BAR
    nseg = int(TOTAL / seg) + 2
    for i in range(nseg):
        root, tones = CHORDS[i % 4]
        t = tarr(seg + 1.2)
        env = np.minimum(1, t / 0.9) * np.minimum(1, np.maximum(0, (seg + 1.2 - t) / 1.2))
        sl = np.zeros(len(t))
        sr = np.zeros(len(t))
        for f in tones:
            for det, ch in ((1.003, 0), (0.997, 1)):
                v = (np.sin(2 * np.pi * f * det * t) + 0.25 * np.sin(4 * np.pi * f * det * t) + 0.08 * np.sin(6 * np.pi * f * det * t))
                v *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t + f)
                if ch == 0: sl += v
                else: sr += v
        sl += 0.6 * np.sin(2 * np.pi * root * 2 * t)
        sr += 0.6 * np.sin(2 * np.pi * root * 2 * t)
        add(L, i * seg, sl * env, 1.0)
        add(R, i * seg, sr * env, 1.0)
    pad = np.stack([L, R])
    bass = np.zeros(N)
    kick = np.zeros(N)
    hat = np.zeros(N)
    tb = tarr(BEAT / 2)
    tk = tarr(0.5)
    kf = 45 + 90 * np.exp(-tk * 30)
    ksig = np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-tk * 7)
    th = tarr(0.08)
    t = 0.0
    k = 0
    while t < TOTAL:
        root = CHORDS[int(t / seg) % 4][0]
        b = (np.sin(2 * np.pi * root * tb) + 0.35 * np.sin(4 * np.pi * root * tb)) * np.exp(-tb * 7) * np.minimum(1, tb * 200)
        add(bass, t, b)
        if k % 2 == 0:
            add(kick, t, ksig)
        else:
            add(hat, t, np.diff(rng.standard_normal(len(th) + 1)) * np.exp(-th * 60))
        t += BEAT / 2
        k += 1
    g = section_gains()
    m = pad * (0.12 * g["pad"]) + (bass * 0.35 * g["bass"] + kick * 0.5 * g["kick"] + hat * 0.06 * g["hat"])
    return m


def write_wav(path, x):
    if x.ndim == 1:
        x = np.stack([x, x])
    x = np.clip(x, -1, 1)
    data = (x.T * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data)


def fmt(t, srt=True):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    if srt:
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    return f"{int(m)}:{int(s):02d}"


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    music = norm(build_music(), 0.22)  # quiet bed: leaves room for the voice
    sfx = norm(build_sfx(), 0.5)
    write_wav(os.path.join(out, "music.wav"), music)
    write_wav(os.path.join(out, "sfx.wav"), sfx)
    write_wav(os.path.join(out, "bed.wav"), np.clip(music + sfx[None, :], -1, 1))
    with open(os.path.join(out, "voiceover.srt"), "w") as f:
        for i, s in enumerate(SC):
            a = s["vo"]
            b = s["t0"] + s["dur"] - 0.25 - s.get("pause", 0)
            f.write(f"{i + 1}\n{fmt(a)} --> {fmt(b)}\n{s['text']}\n\n")
    with open(os.path.join(out, "script_timed.md"), "w") as f:
        f.write(f"# Speed Is a Secret Genius: timed voiceover script ({fmt(TOTAL, False)})\n\n")
        f.write("Read each line starting at its timestamp. Pace is ~130 words per minute.\n\n")
        sec = None
        for s in SC:
            if s["sec"] != sec:
                sec = s["sec"]
                f.write(f"\n## {sec}\n\n")
            f.write(f"**[{fmt(s['vo'], False)}]** {s['text']}\n\n")
    print("total", round(TOTAL, 1))


if __name__ == "__main__":
    main()
