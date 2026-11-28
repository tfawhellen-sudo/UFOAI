"""Motion-trail image for a described interval: frames at 10 fps, per-pixel median as the still scene,
then the time of the strongest positive or negative departure from it (colour = time, hue blue->red),
shown where the departure exceeds 6x the robust noise. A moving object leaves a coloured trail; a still
scene stays grey. Only the released image is used (redaction boxes are static and drop out).
usage: motion_trail.py <mp4 dir> <video_kinematics.jsonl> <out.jpg> <dod:t_start:t_end> ..."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import video_kinematics as vk

src, kin, outp = sys.argv[1:4]
R = {}
for l in open(kin):
    r = json.loads(l); R.setdefault(r['video'].split('DOD_')[-1].replace('.mp4', ''), r)
tiles = []
for spec in sys.argv[4:]:
    k, a, b = spec.split(':'); a, b = float(a), float(b)
    r = R[k]; H = int(round(r['h'] * vk.W / r['w'] / 2) * 2)
    F = np.stack([f.astype(np.float32) for f in vk.frames(os.path.join(src, r['video']), 10.0, H, start=max(a, 0.0), length=b - a)])
    med = np.median(F, 0)
    D = np.abs(F - med)
    noise = max(float(np.median(D)) * 1.4826, 1.0)
    best = D.argmax(0); peak = D.max(0)
    mask = peak > 6 * noise
    hue = (best / max(len(F) - 1, 1) * 120).astype(np.uint8)          # 0 (red) .. 120 (blue) in OpenCV hue
    hsv = np.dstack([120 - hue, np.full_like(hue, 255), np.full_like(hue, 255)])
    col = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    base = cv2.cvtColor(med.astype(np.uint8), cv2.COLOR_GRAY2BGR) // 2
    base[mask] = col[mask]
    cv2.putText(base, f'{k} {a:.1f}-{b:.1f}s  blue=early red=late', (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    tiles.append(cv2.resize(base, (640, 360)))
while len(tiles) % 2:
    tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(outp, np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(len(tiles), 'tiles')
