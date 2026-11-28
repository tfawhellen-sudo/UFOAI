"""Independent check of scene motion (used for PR34, 5-19 s): phase correlation of high-passed, masked frames
DT seconds apart. A held view gives near-zero shifts. To tell scene texture from the sensor's fixed pattern,
run at several DT: fixed pattern keeps its correlation at any DT, sea or ground texture decorrelates.
A synthetic +5 px shift of one frame is the control that the method sees the texture at all.
usage: scene_check.py <mp4> <t_start> <t_end> [DT seconds, default 0.5]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import video_kinematics as vk

p = sys.argv[1]; a, b = float(sys.argv[2]), float(sys.argv[3]); DT = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
pr = vk.probe(p); H = int(round(pr['h'] * vk.W / pr['w'] / 2) * 2); fps = pr['fps']
redact, letter, overlay, _ = vk.masks(p, 10.0, H, (max(a - 2, 0), b - a + 4))
valid = ((redact == 0) & (letter == 0) & (overlay == 0)).astype(np.uint8)
valid = cv2.erode(valid, np.ones((15, 15), np.uint8)).astype(np.float32)
F = {}
for i, f in enumerate(vk.frames(p, fps, H, start=a, length=b - a)):
    t = a + i / fps
    if abs(t * 2 - round(t * 2)) < 1e-3:                       # one frame every 0.5 s
        g = f.astype(np.float32)
        F[round(t * 2) / 2] = g - cv2.GaussianBlur(g, (0, 0), 6)
win = cv2.createHanningWindow((vk.W, H), cv2.CV_32F) * valid
for t0 in sorted(F):
    if t0 + DT in F:
        (dx, dy), resp = cv2.phaseCorrelate(F[t0] * win, F[t0 + DT] * win)
        print(f't {t0:5.1f} -> +{DT} s  shift {dx:7.2f} {dy:7.2f} px  response {resp:.3f}')
g = F[sorted(F)[len(F) // 2]]
(cx, cy), cr = cv2.phaseCorrelate(g * win, cv2.warpAffine(g, np.float32([[1, 0, 5], [0, 1, 0]]), (vk.W, H)) * win)
print(f'control (+5 px synthetic shift): {cx:.2f} {cy:.2f} response {cr:.3f}')
