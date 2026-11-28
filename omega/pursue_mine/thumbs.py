"""Contact sheet of the pod-locked ISR clips, grouped by what the scene behind the target does
(kin_summary.py 'locked_scene'), so the background type (ground, sea, sky, cloud) can be called by eye.
One frame per clip, from the middle of its longest central-target track; the reticle centre is marked.
usage: thumbs.py <mp4 dir> <video_kinematics.jsonl> <kin_summary.json> <out prefix>"""
import json, os, subprocess, sys
import numpy as np, cv2

src, kin, summ, outp = sys.argv[1:5]
R = {}
for l in open(kin):
    r = json.loads(l); R.setdefault(r['video'].split('DOD_')[-1].replace('.mp4', ''), r)
groups = json.load(open(summ))['locked_scene']
TW, TH = 240, 135
for g, d in groups.items():
    tiles = []
    for v in d['videos']:
        r = R[v]; L = r['central_target']['longest']
        win = r['windows'][0]
        t = L['t0'] + L['dur_s'] / 2 if len(r['windows']) == 1 else win[0] + win[1] / 2
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', os.path.join(src, r['video']), '-frames:v', '1',
                            '-vf', f'scale={TW}:{TH}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        f = cv2.imdecode(np.frombuffer(b, np.uint8), 1) if b else None
        if f is None:
            f = np.zeros((TH, TW, 3), np.uint8)
        cv2.drawMarker(f, (TW // 2, TH // 2), (255, 255, 0), cv2.MARKER_TILTED_CROSS, 8, 1)
        cv2.putText(f, v[:9], (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        tiles.append(f)
    while len(tiles) % 6:
        tiles.append(np.zeros((TH, TW, 3), np.uint8))
    for s in range(0, len(tiles), 36):
        T = tiles[s:s + 36]
        cv2.imwrite(f'{outp}_{g}_{s // 36 + 1}.jpg', np.vstack([np.hstack(T[i:i + 6]) for i in range(0, len(T), 6)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(g, len(d['videos']))
