"""Render shots to shots/<name>.mp4 via raw RGB pipe (temp name + rename). Skips shots that already exist.
   python3 render.py            -> every shot, in parallel (one process per core)
   python3 render.py A B ...    -> only these shots
   python3 render.py --join     -> concat all shots to out/sumer_full_novo.mp4"""
import sys, os, subprocess, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))

def render(name):
    from shots import SHOTS, FPS
    for n, s, e, fn in SHOTS:
        if n != name: continue
        out = f'{HERE}/shots/{n}.mp4'
        if os.path.exists(out): return n, 'skip'
        nf = int(round((e - s) * FPS)); tmp = f'{HERE}/shots/{n}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '1', tmp], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(nf):
            p.stdin.write(fn(i / FPS, int(round(s * FPS)) + i, e - s).tobytes())
        p.stdin.close(); assert p.wait() == 0
        os.replace(tmp, out)
        return n, '%.0fs' % (time.time() - t0)

def join():
    from shots import SHOTS
    os.makedirs(f'{HERE}/out', exist_ok=True)
    with open(f'{HERE}/shots/list.txt', 'w') as f:
        for n, *_ in SHOTS: f.write(f"file '{n}.mp4'\n")
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{HERE}/shots/list.txt', '-c', 'copy', f'{HERE}/out/sumer_video.mp4'])

if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['--join']: join(); sys.exit()
    if not args:
        from shots import SHOTS
        args = sorted([n for n, *_ in SHOTS], key=lambda n: -[e - s for m, s, e, _ in SHOTS if m == n][0])
    with Pool(int(os.environ.get('JOBS', os.cpu_count()))) as pool:
        for n, msg in pool.imap_unordered(render, args):
            print(n, msg, flush=True)
