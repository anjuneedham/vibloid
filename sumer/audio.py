"""Temp sound bed for the full video: low drone + air + lamp crackle, fading at the end. Writes out/bed.wav (48 kHz stereo).
Swap in the real voiceover + music when recorded: ffmpeg -i out/sumer_video.mp4 -i vo.mp3 -c:v copy -c:a aac -b:a 192k -shortest final.mp4"""
import os, numpy as np, scipy.io.wavfile as wf, scipy.signal as ss
from shots import TOTAL
SR = 48000; N = int(SR * TOTAL); t = np.arange(N) / SR
rng = np.random.default_rng(2)
drone = sum(g * np.sin(2 * np.pi * f * t + ph) for f, g, ph in [(55, .35, 0), (82.4, .22, 1), (110.3, .12, 2), (54.7, .3, .5)])
drone *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 9.0) ** 2
air = ss.sosfilt(ss.butter(2, [180, 900], 'bandpass', fs=SR, output='sos'), rng.normal(0, 1, N)) * 0.08
cr = np.zeros(N); k = int(TOTAL * 30); idx = rng.choice(N, k, replace=False); cr[idx] = rng.uniform(-1, 1, k) ** 3
cr = ss.sosfilt(ss.butter(2, 1500, 'highpass', fs=SR, output='sos'), np.convolve(cr, np.exp(-np.arange(400) / 60), 'same')) * 0.3
mix = (drone * 0.22 + air) * np.clip(t / 1.5, 0, 1) + cr
mix *= np.clip((TOTAL - t) / 3.0, 0, 1)
st = np.stack([mix + 0.02 * np.roll(mix, 300), mix + 0.02 * np.roll(mix, -300)], 1); st *= 0.35 / np.abs(st).max()
os.makedirs('out', exist_ok=True); wf.write('out/bed.wav', SR, (st * 32767).astype(np.int16))
