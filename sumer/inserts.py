"""Museum-style photo inserts: a real artefact floats on a dark walnut ground, lit by a lamp,
with a slow push-in and a small gold caption at the top. Each insert is rendered as an RGBA .mov
and laid over the silent cut at its timestamp (crossfade in and out). Total length is unchanged,
so RECORDING-SHEET.md timings still hold.

  python3 inserts.py          render the insert clips to cache/inserts/
  python3 inserts.py --sheet  keyframe check, written to kf/inserts_sheet.jpg
  python3 inserts.py --final  overlay them onto out/sumer_video.mp4 to make out/sumer_final_1080p.mp4
"""
import os, sys, json, subprocess, numpy as np, cv2
import engine as E, assets as A

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'cache', 'inserts'); os.makedirs(OUT, exist_ok=True)
W, H, FPS = E.W, E.H, E.FPS
DUR, FADE = 4.6, 0.6

# (start seconds in the cut, manifest id, caption, credit)  rights: Met Open Access CC0 / NASA public domain
INSERTS = [
    (63.5,  'met-324572', 'Banquet seal  ·  Sumer  ·  c. 2600 BCE'),
    (111.0, 'met-321878', 'Student exercise tablet  ·  c. 2000–1600 BCE'),
    (229.0, 'nasa-PIA11021', 'Tigris–Euphrates delta from orbit'),
    (246.5, 'met-329072', 'Gudea, a later ruler of Lagash  ·  c. 2090 BCE'),
    (307.0, 'met-327592', 'Foundation cone of Enmetena of Lagash  ·  c. 2450 BCE'),
    (350.0, 'met-322903', 'Headdress  ·  Royal Cemetery of Ur  ·  c. 2600 BCE'),
    (358.5, 'met-322907', 'Gold earring  ·  Ur  ·  c. 2600 BCE'),
    (376.0, 'met-324023', "Bull's head from a lyre  ·  Ur  ·  c. 2500 BCE"),
    (386.0, 'met-326897', 'Shell inlay  ·  Ur  ·  c. 2600 BCE'),
    (416.5, 'met-329067', 'Ur-Namma, king of Ur  ·  c. 2100 BCE'),
]

PLATE = {'met-322903', 'met-324572', 'nasa-PIA11021', 'met-329072', 'met-329067'}
# B-roll (Pixabay Content License): (start in cut, pixabay id, source in-point, length)
BROLL = [
    (30.2, '143419', 6.0, 3.8),   # match lights a candle: the school day begins
    (171.3, '151940', 8.0, 3.8),  # reeds: Shuruppak's world
    (225.2, '168742', 6.0, 3.6),  # river mist, then the delta insert
    (237.3, '128273', 4.0, 3.6),  # generic desert ruin (no caption: not a Sumerian site)
    (407.4, '38270', 10.0, 3.8),  # sandstorm: the next victim
    (475.3, '389949', 6.0, 3.8),  # dunes in wind: copying a dead city's poem
    (484.3, '134252', 8.0, 3.8, 'eq=brightness=0.05:gamma=1.7,'),  # star trails: 28,800 years
    (516.2, '43370', 6.0, 3.8),   # river in flood
    (557.0, '175213', 2.0, 4.0),  # candle goes out
]
GRADE = ('scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,'
         'eq=saturation=0.55:contrast=1.06:brightness=-0.05:gamma=0.92,'
         'colorbalance=rs=0.07:bs=-0.09:rm=0.07:bm=-0.07:rh=0.05:bh=-0.10,vignette=PI/4.2,noise=alls=5:allf=t')
WALNUT = A.hexc('#17110c'); LAMP = A.hexc('#ffd98a')

def manifest():
    return {e['id']: e for e in json.load(open(os.path.join(HERE, 'stock', 'manifest.json')))}

def cutout(img):
    """Key out a plain studio background connected to the border. Returns (rgb float, alpha) or alpha=None."""
    h, w = img.shape[:2]; s = 600 / max(h, w)
    sm = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (5, 5), 0)
    m = np.zeros((sm.shape[0] + 2, sm.shape[1] + 2), np.uint8)
    for (x, y) in [(0, 0), (sm.shape[1] - 1, 0), (0, sm.shape[0] - 1), (sm.shape[1] - 1, sm.shape[0] - 1),
                   (sm.shape[1] // 2, 0), (sm.shape[1] // 2, sm.shape[0] - 1)]:
        if m[y + 1, x + 1]: continue
        cv2.floodFill(sm.copy(), m, (x, y), 0, (14, 14, 14), (14, 14, 14), 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    bg = m[1:-1, 1:-1].astype(np.float32) / 255
    frac = bg.mean()
    if frac < 0.12 or frac > 0.985: return None
    bg = cv2.morphologyEx(bg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = 1 - cv2.resize(bg, (w, h), interpolation=cv2.INTER_LINEAR)
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 1.6)
    return np.clip(a, 0, 1)

def prep(path, plate=False):
    img = cv2.imread(path)[..., ::-1].astype(np.float32) / 255
    a = None if plate else cutout((img * 255).astype(np.uint8))
    framed = a is None
    if framed:                                          # photo with its own scene: show it as a framed plate
        a = np.ones(img.shape[:2], np.float32)
        gray = img.mean(2, keepdims=True); img = gray + (img - gray) * 0.6      # tame saturated colours
        hh, ww = img.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        v = 1 - 0.45 * (((xx / ww - 0.5) * 2) ** 2 + ((yy / hh - 0.5) * 2) ** 2) / 2
        img = img * 0.78 * v[..., None]                                          # dim the bright studio card
    else:                                               # crop to the object
        ys, xs = np.where(a > 0.5); p = 20
        y0, y1, x0, x1 = max(0, ys.min() - p), min(a.shape[0], ys.max() + p), max(0, xs.min() - p), min(a.shape[1], xs.max() + p)
        img, a = img[y0:y1, x0:x1], a[y0:y1, x0:x1]
    # lamp grade: warm, slightly lower contrast in the highlights, cool shadows lifted out
    g = img ** 1.08
    g = g * np.array([1.06, 0.98, 0.86], np.float32)
    return np.clip(g, 0, 1), a, framed

def ground():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.5) / (W * 0.55)) ** 2 + ((yy - H * 0.47) / (H * 0.6)) ** 2)
    pool = np.exp(-d ** 2 * 1.6)
    bg = WALNUT[None, None] * (0.55 + 0.9 * pool[..., None]) + LAMP * 0.10 * (pool ** 3)[..., None]
    rng = np.random.default_rng(3)
    tex = cv2.GaussianBlur(rng.standard_normal((H // 4, W // 4)).astype(np.float32), (0, 0), 2)
    bg *= (1 + 0.05 * cv2.resize(tex, (W, H)))[..., None]
    return bg.astype(np.float32)

_G = None
def frame(obj, t, cap, fid):
    global _G
    if _G is None: _G = ground()
    img, a, framed = obj
    fr = _G.copy()
    push = 1.0 + 0.07 * E.ease(t / DUR)
    maxw, maxh = (1180, 700) if framed else (1080, 740)
    s = min(maxw / img.shape[1], maxh / img.shape[0]) * push
    cx, cy = W / 2 + 14 * (t / DUR - 0.5), H * 0.53
    M = np.float32([[s, 0, cx - img.shape[1] * s / 2], [0, s, cy - img.shape[0] * s / 2]])
    im = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    al = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    # soft drop shadow (object) or gold hairline frame (plate)
    sh = cv2.GaussianBlur(al, (0, 0), 26)
    sh = np.roll(np.roll(sh, 24, 0), 10, 1)
    fr *= (1 - 0.6 * sh)[..., None]
    # lamp falloff across the object: brighter top-left
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = 0.78 + 0.32 * np.exp(-(((xx - W * 0.42) / 900) ** 2 + ((yy - H * 0.32) / 700) ** 2))
    fr = fr * (1 - al[..., None]) + im * lamp[..., None] * al[..., None]
    if framed:
        x0, y0 = int(M[0, 2]), int(M[1, 2]); x1, y1 = int(x0 + img.shape[1] * s), int(y0 + img.shape[0] * s)
        cv2.rectangle(fr, (x0 - 14, y0 - 14), (x1 + 13, y1 + 13), tuple(float(c) for c in E.GOLD_B * 0.9), 2, cv2.LINE_AA)
    E.put_text(fr, cap, W / 2, 112, t, 0.45, DUR - 0.9, stagger=0.012, dur=0.6, track_in=0.15, glow=0.25, backing=0.0)
    return E.post(fr, t, fid=fid)

def render(i):
    start, mid, text = INSERTS[i]
    path = os.path.join(OUT, f'ins{i:02d}.mov')
    if os.path.exists(path): return path
    obj = prep(os.path.join(HERE, manifest()[mid]['file']), mid in PLATE)
    cap = E.Text(text, 34, font=E.FONT_I, track=0.02)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', path + '.tmp.mov'], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        t = f / FPS
        rgb = frame(obj, t, cap, f)
        env = min(E.ease(t / FADE), E.ease((DUR - t) / FADE))
        al = np.full((H, W, 1), int(round(env * 255)), np.uint8)
        p.stdin.write(np.concatenate([rgb, al], 2).tobytes())
    p.stdin.close(); p.wait(); os.replace(path + '.tmp.mov', path)
    return path

def sheet():
    tiles = []
    for i, (start, mid, text) in enumerate(INSERTS):
        obj = prep(os.path.join(HERE, manifest()[mid]['file']), mid in PLATE)
        cap = E.Text(text, 34, font=E.FONT_I, track=0.02)
        tiles.append(cv2.resize(frame(obj, 2.2, cap, 0), (640, 360)))
    while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[k:k + 3]) for k in range(0, len(tiles), 3)]
    os.makedirs(os.path.join(HERE, 'kf'), exist_ok=True)
    cv2.imwrite(os.path.join(HERE, 'kf', 'inserts_sheet.jpg'), np.vstack(rows)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])

def final():
    src = os.path.join(HERE, 'out', 'sumer_video.mp4')
    dst = os.path.join(HERE, 'out', 'sumer_final_1080p.mp4')
    args = ['ffmpeg', '-y', '-loglevel', 'error', '-stats', '-i', src]
    for i in range(len(INSERTS)): args += ['-i', os.path.join(OUT, f'ins{i:02d}.mov')]
    fc, last = [], '0:v'
    m = manifest()
    for j, (start, pid, ss, d, *pre) in enumerate(BROLL):
        args += ['-ss', str(ss), '-t', str(d), '-i', os.path.join(HERE, m['pixabay-' + pid]['file'])]
        k = len(INSERTS) + 1 + j
        fc.append(f'[{k}:v]{GRADE},{pre[0] if pre else ""}format=yuva420p,fade=t=in:d=0.7:alpha=1,fade=t=out:st={d - 0.7}:d=0.7:alpha=1,'
                  f'setpts=PTS-STARTPTS+{start}/TB[b{j}]')
        fc.append(f"[{last}][b{j}]overlay=eof_action=pass:enable='between(t,{start},{start + d})'[w{j}]")
        last = f'w{j}'
    for i, (start, _, _) in enumerate(INSERTS):
        fc.append(f'[{i + 1}:v]setpts=PTS-STARTPTS+{start}/TB[s{i}]')
        fc.append(f'[{last}][s{i}]overlay=eof_action=pass:enable=\'between(t,{start},{start + DUR})\'[v{i}]')
        last = f'v{i}'
    fc.append(f'[{last}]hqdn3d=1.5:1.5:6:6,format=yuv420p[out]')
    args += ['-filter_complex', ';'.join(fc), '-map', '[out]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '27',
             '-movflags', '+faststart', dst]
    subprocess.run(args, check=True)
    return dst

if __name__ == '__main__':
    if '--sheet' in sys.argv: sheet()
    elif '--final' in sys.argv: print(final())
    else:
        from multiprocessing import Pool
        with Pool(min(8, os.cpu_count())) as p: print(p.map(render, range(len(INSERTS))))
