"""Recall check against the government's own descriptions (Release 01 manifest): for clips where the
description says an object crosses the field of view, show full frames across the described interval with
every stored non-static track that is active at that time drawn at its mean position (circle).
usage: recall_strips.py <mp4 dir> <video_kinematics.jsonl> <out.jpg> <dod:t_start:t_end> ..."""
import json, os, subprocess, sys
import numpy as np, cv2

src, kin, outp = sys.argv[1:4]
R = {}
for l in open(kin):
    r = json.loads(l); R.setdefault(r['video'].split('DOD_')[-1].replace('.mp4', ''), r)
TW, TH, N = 320, 180, 5
rows = []
for spec in sys.argv[4:]:
    k, a, b = spec.split(':'); a, b = float(a), float(b)
    r = R[k]; sx = TW / 640.0
    H = int(round(r['h'] * 640 / r['w'] / 2) * 2); sy = TH / H
    tiles = []
    for t in np.linspace(a, b, N):
        out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', os.path.join(src, r['video']), '-frames:v', '1',
                              '-vf', f'scale={TW}:{TH}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        f = cv2.imdecode(np.frombuffer(out, np.uint8), 1) if out else np.zeros((TH, TW, 3), np.uint8)
        for tr in r['tracks']:
            if not tr['static_in_image'] and tr['t0'] <= t <= tr['t0'] + tr['dur_s']:
                cv2.circle(f, (int(tr['mean_xy'][0] * sx), int(tr['mean_xy'][1] * sy)), max(6, int(tr['pos_span_px'] * sx / 2)), (0, 255, 255), 1)
        cv2.putText(f, f'{k} {t:.1f}s', (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        tiles.append(f)
    rows.append(np.hstack(tiles))
cv2.imwrite(outp, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(len(rows), 'rows')
