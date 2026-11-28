"""Test of a reported manoeuvre against the image (PR34, DoW-UAP-D33: "multiple 90-degree turns").
Per native frame: the object = strongest small residual blob near its predicted position (nearest-neighbour,
gate in px/frame), and the scene's shift = robust LK flow (video_kinematics.bg_flow). The object's path is
then expressed in scene coordinates (object minus cumulative scene shift), so camera slews cancel. Output:
the image path, the scene path, the scene-relative path, heading changes and peak |a| per 1 s.
usage: turn_test.py <mp4> <t_start> <t_end> <x0> <y0> <out prefix> [gate px/frame]"""
import json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from scipy.signal import savgol_filter
import video_kinematics as vk

p, a, b, x0, y0, outp = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
gate = float(sys.argv[7]) if len(sys.argv) > 7 else 25.0
pr = vk.probe(p); H = int(round(pr['h'] * vk.W / pr['w'] / 2) * 2); fps = pr['fps']
redact, letter, overlay, _ = vk.masks(p, 10.0, H, (max(a - 2, 0), b - a + 4))
valid = ((redact == 0) & (letter == 0) & (overlay == 0)).astype(np.uint8)
valid = cv2.erode(valid, np.ones((7, 7), np.uint8))
feat = (cv2.erode(valid, np.ones((13, 13), np.uint8)) * 255).astype(np.uint8)
pos, scene, ts, last, prev, cum, vel = [], [], [], np.array([x0, y0]), None, np.zeros(2), np.zeros(2)
for i, f in enumerate(vk.frames(p, fps, H, start=a, length=b - a)):
    t = a + i / fps
    if prev is not None:
        d, _ = vk.bg_flow(prev, f, feat)
        # a contrast/zoom step gives one-frame flow spikes; a real slew is smooth. Drop single-frame jumps > 15 px
        if d is not None and math.hypot(*d) <= 15:
            cum = cum + d
    prev = f
    r = np.abs(f.astype(np.float32) - cv2.medianBlur(f, 15).astype(np.float32)); r[valid == 0] = 0
    mad = max(float(np.median(r[valid > 0])) * 1.4826, 1.0)
    m = (r > 5 * mad).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    pred = last + vel
    best = None
    for j in range(1, n):
        if 2 <= st[j, 4] <= 400:
            dd = math.hypot(*(cen[j] - pred))
            if dd <= gate:
                sc = float(r[lab == j].max()) / mad - dd / gate * 3
                if best is None or sc > best[0]:
                    best = (sc, cen[j].copy())
    if best is not None:
        vel = 0.7 * vel + 0.3 * (best[1] - last); last = best[1]
        pos.append(last.tolist()); scene.append(cum.tolist()); ts.append(t)
P, C, T = np.array(pos), np.array(scene), np.array(ts)
rel = P - C                                     # object position in scene coordinates (camera slew removed)
def kin(X, T):
    w = max(5, int(fps / 2) | 1)
    Xs = savgol_filter(X, w, 2, axis=0) if len(X) > w else X
    v = np.gradient(Xs, T, axis=0); acc = np.gradient(v, T, axis=0)
    return Xs, v, acc
out = {'video': os.path.basename(p), 't': [a, b], 'n_frames_found': len(T), 'fps': fps, 'gate_px_frame': gate}
for name, X in (('image', P), ('scene_relative', rel), ('scene_shift', C)):
    Xs, v, acc = kin(X, T)
    sp = np.hypot(*v.T); hd = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
    # heading change over 1 s windows where the object moves at least 5 px/s
    turns = []
    k = int(round(fps))
    for i in range(0, len(T) - k, k // 2):
        if sp[i] > 5 and sp[i + k] > 5:
            dh = (hd[i + k] - hd[i] + 180) % 360 - 180
            turns.append((round(float(T[i]), 1), round(float(dh), 0)))
    out[name] = {'speed_px_s_median': float(np.median(sp)), 'speed_px_s_p95': float(np.percentile(sp, 95)),
                 'acc_px_s2_p95': float(np.percentile(np.hypot(*acc.T), 95)), 'acc_px_s2_max': float(np.hypot(*acc.T).max()),
                 'path_span_px': float(np.hypot(*(X.max(0) - X.min(0)))), 'heading_change_1s': turns}
out['path'] = {'t': [round(float(x), 3) for x in T], 'image_xy': np.round(P, 1).tolist(), 'scene_shift_xy': np.round(C, 1).tolist()}
json.dump(out, open(outp + '.json', 'w'), indent=1)
# plot: image path (yellow), scene-relative path (magenta) on the median frame
fr = None
for fr in vk.frames(p, fps, H, color=True, start=(a + b) / 2, length=1 / fps):
    break
img = (fr // 2).copy() if fr is not None else np.zeros((H, vk.W, 3), np.uint8)
for X, col in ((P, (0, 255, 255)), (rel - rel[0] + P[0], (255, 0, 255))):
    pts = X.astype(np.int32).reshape(-1, 1, 2); cv2.polylines(img, [pts], False, col, 1)
    for s in range(0, len(X), int(fps)):
        cv2.circle(img, tuple(int(v) for v in X[s]), 2, col, -1)
cv2.putText(img, 'yellow: image path, magenta: relative to scene (dots 1 s apart)', (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
cv2.imwrite(outp + '.jpg', cv2.resize(img, (960, int(960 * H / vk.W))))
print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != 'heading_change_1s'} if isinstance(v, dict) else v) for k, v in out.items() if k != 'path'}, indent=1))
