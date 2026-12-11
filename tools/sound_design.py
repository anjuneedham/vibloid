#!/usr/bin/env python3
"""Add a generated music bed + sound effects to a rendered Short.

Everything is synthesized here (numpy), so it is our own audio (CC0) and needs no license lookup.

  python3 tools/sound_design.py VIDEO.mp4 OUT.mp4 --timeline timeline.json [--reveal-seg -2]
  python3 tools/sound_design.py VIDEO.mp4 OUT.mp4 --srt CAPTIONS.srt --reveal "regex"   (no timeline: cuts by scene detection)

- Music: dark minor beat (~92 BPM): sub bass, kick, clap, hats, pad. Ducked under the voice.
- Hook: impact on frame 1. Every scene cut: soft whoosh.
- Reveal: music drops out, riser builds for ~2 s, then impact + full beat comes back on the reveal line.
- Outro: music fades over the last 2 s.
"""
import argparse, json, re, subprocess, sys, wave, os, tempfile
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def probe_duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())


def scene_cuts(p, thresh=0.25):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vf", f"select='gt(scene,{thresh})',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", out)]
    cuts = []
    for t in ts:
        if not cuts or t - cuts[-1] > 1.0:
            cuts.append(t)
    return cuts


def srt_time(s):
    h, m, rest = s.split(":"); sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def find_reveal(srt_path, pattern):
    txt = open(srt_path, encoding="utf8").read()
    blocks = re.split(r"\n\s*\n", txt.strip())
    rx = re.compile(pattern, re.I)
    # Captions are a few words each; join neighbours so a phrase split across cues still matches.
    cues = []
    for b in blocks:
        lines = b.strip().splitlines()
        if len(lines) >= 3 and "-->" in lines[1]:
            cues.append((srt_time(lines[1].split("-->")[0].strip()), " ".join(lines[2:])))
    for i in range(len(cues)):
        window = " ".join(c[1] for c in cues[i:i + 3])
        if rx.search(window):
            # pick the first cue in the window that contains part of the match start
            return cues[i][0]
    return None


# ---------- synthesis helpers ----------

def env_ad(n, a, d):
    """attack/decay envelope in samples."""
    a = max(1, int(a * SR)); e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    if n > a:
        e[a:] = np.exp(-np.arange(n - a) / (d * SR))
    return e


def lowpass(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def highpass(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (cutoff / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X, len(x))


def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_ad(n, 0.002, 0.18) * 1.0


def clap():
    n = int(0.25 * SR)
    x = highpass(rng.standard_normal(n), 900)
    e = env_ad(n, 0.001, 0.06)
    return x * e * 0.35


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    x = highpass(rng.standard_normal(n), 7000)
    return x * env_ad(n, 0.001, 0.05 if open_ else 0.012) * 0.18


def sub(freq, length):
    n = int(length * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
    return np.tanh(1.5 * x) * env_ad(n, 0.005, length * 0.8) * 0.45


def pad(freqs, length):
    n = int(length * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0, 0.11):
            ff = f * 2 ** (det / 12)
            x += 2 * ((t * ff) % 1) - 1  # saw
    x = lowpass(x / (len(freqs) * 3), 900)
    fade = min(int(0.25 * SR), n // 2)
    x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    return x * 0.22


def place(buf, clip, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(clip) <= 0:
        return
    j = min(len(buf), i + len(clip))
    buf[max(i, 0):j] += clip[max(0, -i):j - i] * gain


def whoosh(length=0.45):
    n = int(length * SR); x = rng.standard_normal(n)
    # sweep a band upward by blending progressively brighter lowpassed copies
    lo, hi = lowpass(x, 600), lowpass(x, 5000)
    w = np.linspace(0, 1, n) ** 1.5
    y = lo * (1 - w) + hi * w
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return y * e * 0.5


def impact():
    n = int(1.6 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-t * 9)) / SR) * env_ad(n, 0.002, 0.55)
    crack = highpass(rng.standard_normal(n), 2500) * env_ad(n, 0.001, 0.04) * 0.6
    tail = lowpass(rng.standard_normal(n), 400) * env_ad(n, 0.01, 0.5) * 0.5
    return np.tanh(1.8 * (boom + crack + tail)) * 0.9


def riser(length=2.0):
    n = int(length * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    y = lowpass(noise, 800) * (1 - t / length) + highpass(noise, 3000) * (t / length)
    tone = np.sin(2 * np.pi * np.cumsum(180 + 700 * (t / length) ** 2) / SR) * 0.3
    return (y * 0.6 + tone) * (t / length) ** 2 * 0.7


# ---------- arrangement ----------

def build_music(dur, reveal, bpm=92):
    buf = np.zeros(int((dur + 2) * SR))
    beat = 60 / bpm; bar = beat * 4
    # A minor: Am - F - Dm - E  (root freqs for sub, triads for pad)
    prog = [(55.0, [220.0, 261.63, 329.63]), (43.65, [174.61, 220.0, 261.63]),
            (36.71, [146.83, 174.61, 220.0]), (41.20, [164.81, 207.65, 246.94])]
    drop_start = reveal - 2.0 if reveal else None
    t, k = 0.0, 0
    while t < dur:
        root, chord = prog[k % 4]
        place(buf, pad(chord, bar), t)
        in_drop = drop_start is not None and drop_start <= t < reveal
        full = t >= 1.5 and not in_drop  # sparse intro for the hook's first bar half
        for b in range(4):
            bt = t + b * beat
            if drop_start is not None and drop_start <= bt < reveal:
                continue
            if full or b == 0:
                place(buf, sub(root, beat * (2 if b in (0, 2) else 1)), bt)
            if full:
                if b in (0, 2): place(buf, kick(), bt)
                if b == 2 and k % 2 == 1: place(buf, kick(), bt + beat * 0.75, 0.7)
                if b in (1, 3): place(buf, clap(), bt)
                for h in range(2):
                    place(buf, hat(open_=(h == 1 and b == 3)), bt + h * beat / 2)
        t += bar; k += 1
    buf = buf[:int(dur * SR)]
    # duck the pad during the drop so the riser owns that space
    if drop_start is not None:
        a, b = int(max(drop_start, 0) * SR), int(min(reveal, dur) * SR)
        if b > a:
            buf[a:b] *= np.linspace(1, 0.15, b - a)
    fo = int(2 * SR)
    buf[-fo:] *= np.linspace(1, 0, fo)
    return buf


def build_sfx(dur, cuts, reveal):
    buf = np.zeros(int((dur + 2) * SR))
    place(buf, impact(), 0.0, 0.9)
    for c in cuts:
        if c < 0.8 or c > dur - 0.5:
            continue
        if reveal and abs(c - reveal) < 0.6:
            continue
        place(buf, whoosh(), c - 0.25, 0.55)
    if reveal:
        place(buf, riser(2.0), reveal - 2.0, 0.9)
        place(buf, impact(), reveal, 1.0)
    return buf[:int(dur * SR)]


def write_wav(path, x):
    x = x / max(1e-9, np.max(np.abs(x))) * 0.9
    st = np.stack([x, x], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--timeline", help="timeline.json from the render: scene starts become cuts")
    ap.add_argument("--reveal-seg", type=int, default=-2, help="timeline segment index of the reveal (default: second to last)")
    ap.add_argument("--srt"); ap.add_argument("--reveal", help="regex for the reveal line in the captions")
    ap.add_argument("--music-db", type=float, default=-7.0, help="music level under the voice before ducking")
    ap.add_argument("--sfx-db", type=float, default=-9.0)
    a = ap.parse_args()

    dur = probe_duration(a.video)
    if a.timeline:
        starts = [s["start"] for s in json.load(open(a.timeline))["segments"]]
        cuts, reveal = starts[1:], starts[a.reveal_seg]
    else:
        cuts = scene_cuts(a.video)
        reveal = find_reveal(a.srt, a.reveal) if a.srt and a.reveal else None
        if reveal is None:
            print("warning: no reveal found; no drop/riser", file=sys.stderr)

    tmp = tempfile.mkdtemp()
    mpath, spath = os.path.join(tmp, "music.wav"), os.path.join(tmp, "sfx.wav")
    write_wav(mpath, build_music(dur, reveal))
    write_wav(spath, build_sfx(dur, cuts, reveal))

    flt = (f"[0:a]aresample={SR},asplit=2[v][vk];"
           f"[1:a]volume={a.music_db}dB[m];[m][vk]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[md];"
           f"[2:a]volume={a.sfx_db}dB[s];"
           f"[v][md][s]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", mpath, "-i", spath, "-filter_complex", flt,
                    "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                    "-movflags", "+faststart", "-t", f"{dur:.3f}", a.out], check=True)
    print(json.dumps({"out": a.out, "duration": round(dur, 2), "cuts": len(cuts), "reveal": reveal,
                      "license": "CC0 (music and SFX generated by tools/sound_design.py)"}))


if __name__ == "__main__":
    main()
