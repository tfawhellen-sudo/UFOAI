"""Render the highest-confidence YOLO hit per clip (one frame each, boxes drawn) for a by-eye check.
usage: yolo_leads.py <scratch dir> <out.jpg> [n]"""
import json, subprocess, sys
import numpy as np, cv2
from ultralytics import YOLO

S, OUTP = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 24
m = YOLO(f'{S}/yolo/yolov8n.pt')
Y = {}
for l in open(f'{S}/yolo/yolo_scan.jsonl'):
    y = json.loads(l); Y.setdefault(y['video'], y)
leads = sorted(((d['conf'], v, d['t'], d['cls']) for v, y in Y.items() for d in y.get('dets', [])
                if d['cls'] in ('airplane', 'boat', 'sports ball', 'kite', 'bird') and d['conf'] >= 0.55), reverse=True)
seen, tiles, rows = set(), [], []
for c, v, t, cl in leads:
    if v in seen:
        continue
    seen.add(v)
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f'{S}/vid/mp4/{v}', '-frames:v', '1', '-vf',
                        'scale=960:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    f = cv2.imdecode(np.frombuffer(b, np.uint8), 1)
    if f is None:
        continue
    r = m.predict(f, imgsz=640, conf=0.35, verbose=False)[0]
    H, W = f.shape[:2]
    for (x1, y1, x2, y2), cc, s in zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist(), r.boxes.conf.tolist()):
        cx, cy = (x1 + x2) / 2 / W, (y1 + y2) / 2 / H
        rows.append({'video': v, 't': t, 'cls': r.names[int(cc)], 'conf': round(s, 3),
                     'at_reticle': abs(cx - 0.5) < 0.04 and abs(cy - 0.5) < 0.05})
        cv2.rectangle(f, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 255), 2)
        cv2.putText(f, f'{r.names[int(cc)]} {s:.2f}', (int(x1), max(12, int(y1) - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    cv2.putText(f, v[:40], (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    tiles.append(cv2.resize(f, (480, 270)))
    if len(tiles) >= N:
        break
while len(tiles) % 3:
    tiles.append(np.zeros((270, 480, 3), np.uint8))
cv2.imwrite(OUTP, np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]))
json.dump(rows, open(OUTP.rsplit('.', 1)[0] + '.json', 'w'), indent=1)
print(len(tiles), 'tiles;', sum(r['at_reticle'] for r in rows), 'of', len(rows), 'boxes sit on the reticle')
