"""Frame strips for by-eye description of a lead: 7 crops, 1 s apart, centred on a fixed image point.
Crops are of the released image only (nothing under a redaction box is touched).
usage: lead_strips.py <mp4 dir> <out.jpg> <half px> <video:t_centre:x:y> ..."""
import os, subprocess, sys
import numpy as np, cv2

src, outp, half = sys.argv[1], sys.argv[2], int(sys.argv[3])
W, S = 640, 150
rows = []
for spec in sys.argv[4:]:
    v, tc, x, y = spec.rsplit(':', 3)
    tc, x, y = float(tc), int(float(x)), int(float(y))
    tiles = []
    for dt in range(-3, 4):
        t = max(0.0, tc + dt)
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', os.path.join(src, v), '-frames:v', '1',
                            '-vf', f'scale={W}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        f = cv2.imdecode(np.frombuffer(b, np.uint8), 1) if b else None
        if f is None:
            tiles.append(np.zeros((S, S, 3), np.uint8)); continue
        pad = cv2.copyMakeBorder(f, half, half, half, half, cv2.BORDER_CONSTANT, value=(40, 40, 40))
        c = cv2.resize(pad[y:y + 2 * half, x:x + 2 * half], (S, S), interpolation=cv2.INTER_NEAREST)
        cv2.putText(c, f'{t:.0f}s', (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        tiles.append(c)
    lab = np.zeros((S, 110, 3), np.uint8)
    cv2.putText(lab, v.split('DOD_')[-1][:9], (3, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
    rows.append(np.hstack([lab] + tiles))
cv2.imwrite(outp, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(len(rows), 'strips')
