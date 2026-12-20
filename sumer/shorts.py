"""Vertical 9:16 Short (60 s) cut from the final 16:9 video: the hook (0:00-0:30),
the dinner bribe (1:00-1:18) and the clip line (1:36-1:48). The frame sits in the middle
over a blurred, darkened copy of itself. Script: SHORTS-SCRIPT.md.
  python3 shorts.py  ->  out/sumer_short_vertical.mp4
"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SEGS = [(0.0, 30.0), (60.0, 78.0), (96.0, 108.0)]
src = os.path.join(HERE, 'out', 'sumer_final_1080p.mp4')
dst = os.path.join(HERE, 'out', 'sumer_short_vertical.mp4')
fc = [f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS[c{i}]' for i, (a, b) in enumerate(SEGS)]
fc.append(''.join(f'[c{i}]' for i in range(len(SEGS))) + f'concat=n={len(SEGS)}:v=1:a=0[cat]')
fc.append('[cat]split[bg0][fg0]')
fc.append('[bg0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.12:saturation=0.8[bg]')
fc.append('[fg0]scale=-2:704,crop=1080:704[fg]')        # 1.15x zoom: trims the outer edges only
fc.append('[bg][fg]overlay=0:(H-h)/2,format=yuv420p[out]')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[out]',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-movflags', '+faststart', dst], check=True)
print(dst)
