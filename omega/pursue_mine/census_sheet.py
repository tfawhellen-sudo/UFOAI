"""One thumbnail per clip for a content class (kin_summary.cls), to check the automatic census by eye.
usage: census_sheet.py <mp4 dir> <video_kinematics.jsonl> <class> <out.jpg>"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from kin_summary import load_records, cls, short

src, kin, want, outp = sys.argv[1:5]
TW, TH, tiles = 240, 135, []
for r in sorted(load_records(kin), key=lambda r: r['video']):
    if cls(r) != want:
        continue
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{r['dur'] / 2:.2f}", '-i', os.path.join(src, r['video']), '-frames:v', '1',
                        '-vf', f'scale={TW}:{TH}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    f = cv2.imdecode(np.frombuffer(b, np.uint8), 1) if b else None
    f = f if f is not None else np.zeros((TH, TW, 3), np.uint8)
    cv2.putText(f, f"{short(r['video'])[:9]} {r['dur']:.0f}s", (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    tiles.append(f)
while len(tiles) % 6:
    tiles.append(np.zeros((TH, TW, 3), np.uint8))
cv2.imwrite(outp, np.vstack([np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
print(len(tiles), 'tiles')
