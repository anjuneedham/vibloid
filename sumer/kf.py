"""Keyframe check: python3 kf.py TAG t1 t2 ... (global times, seconds) -> kf/TAG_sheet.jpg"""
import sys, time, cv2, numpy as np
from shots import frame_at
ts = [float(x) for x in sys.argv[2:]]; tag = sys.argv[1]
ims = []
for t in ts:
    t0 = time.time(); f = frame_at(t); print(t, '%.2fs' % (time.time() - t0), flush=True); ims.append(f)
sm = [cv2.resize(i, (960, 540), interpolation=cv2.INTER_AREA) for i in ims]
for i, t in zip(sm, ts): cv2.putText(i, '%.1f' % t, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
while len(sm) % 2: sm.append(np.zeros_like(sm[0]))
sheet = np.vstack([np.hstack(sm[i:i + 2]) for i in range(0, len(sm), 2)])
cv2.imwrite('kf/%s_sheet.jpg' % tag, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
