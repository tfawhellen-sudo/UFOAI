"""Known-object baselines for the video kinematics.

A. Synthetic injection: a point target with a KNOWN trajectory is added to real PURSUE frames (real
   noise, clutter, compression, redaction boxes). The same detector + tracker runs on it. Gives the
   pipeline's velocity error and its false-acceleration floor: the |a| it reports for a target that
   never accelerates. Any "instant acceleration" in a real track has to clear that floor first.
B. GoFast (Navy, 2015) as a solved case: its HUD is NOT redacted (range, depression angle, own
   altitude, FOV) and AARO published a resolution (object at ~13,000 ft, 2-41 m/s intrinsic speed).
   We read the HUD values off three frames by eye, redo the altitude, and run our pipeline on the
   clip to measure how fast the ocean streams behind a slow object.
C. Range degeneracy: an image-plane rate only fixes angular rate (given FOV), and v = omega * R.
usage: baselines.py <scratch dir>"""
import json, os, sys, math, glob, random
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_kinematics as vk

S = sys.argv[1]
OUT = {}
random.seed(0); np.random.seed(0)
FPS = 10.0

# ---------- A. synthetic injection
R = [json.loads(l) for l in open(f'{S}/vk_out/video_kinematics.jsonl')]
isr = [r for r in R if 'error' not in r and r['redaction_area_frac'] > 0.005 and r['dur'] >= 12]
other = [r for r in R if 'error' not in r and r['redaction_area_frac'] <= 0.005 and r['dur'] >= 12 and r['frac_white'] < 0.35]
pick = random.sample(isr, min(12, len(isr))) + random.sample(other, min(4, len(other)))

def gauss(H, x, y, amp, sig=1.5):
    yy, xx = np.mgrid[0:H, 0:vk.W]
    return amp * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig ** 2))

trials = []
_prev = f'{S}/baselines.json'
if os.path.exists(_prev) and json.load(open(_prev)).get('injection_trials'):
    trials = json.load(open(_prev))['injection_trials']; pick = []
for r in pick:
    p = f'{S}/vid/mp4/{r["video"]}'
    H = int(round(r['h'] * vk.W / r['w'] / 2) * 2)
    st = max(0.0, r['dur'] * 0.5 - 4)
    fr = [f.astype(np.float32) for f in vk.frames(p, FPS, H, start=st, length=6.0)]
    if len(fr) < 40:
        continue
    redact, letter, overlay, _ = vk.masks(p, FPS, H, (st, 6.0), max_frames=120)
    valid = ((redact == 0) & (letter == 0) & (overlay == 0)).astype(np.uint8)
    valid = cv2.erode(valid, np.ones((13, 13), np.uint8))
    valid[:10, :] = 0; valid[-10:, :] = 0; valid[:, :10] = 0; valid[:, -10:] = 0
    noise = float(np.median([np.median(np.abs(f - cv2.medianBlur(f.astype(np.uint8), 15))) * 1.4826 for f in fr[:5]])) + 0.5
    for speed in (0.0, 8.0, 30.0, 80.0):
        for kind in ('straight', 'turn90'):
            if kind == 'turn90' and speed == 0:
                continue
            for snr in (10, 25):
                ang = random.uniform(0, 2 * math.pi)
                n = len(fr)
                # start so the path stays inside the frame
                for _ in range(50):
                    x0, y0 = random.uniform(60, vk.W - 60), random.uniform(50, H - 50)
                    ok = True; pts = []
                    for i in range(n):
                        t = i / FPS
                        if kind == 'turn90' and i >= n // 2:
                            t1 = (n // 2) / FPS; dt = t - t1
                            xa = x0 + speed * t1 * math.cos(ang); ya = y0 + speed * t1 * math.sin(ang)
                            x = xa + speed * dt * math.cos(ang + math.pi / 2); y = ya + speed * dt * math.sin(ang + math.pi / 2)
                        else:
                            x = x0 + speed * t * math.cos(ang); y = y0 + speed * t * math.sin(ang)
                        if not (15 < x < vk.W - 15 and 15 < y < H - 15) or valid[int(y), int(x)] == 0:
                            ok = False; break
                        pts.append((x, y))
                    if ok:
                        break
                if not ok:
                    continue
                sign = random.choice((1, -1))
                trk = vk.Tracker(gate=max(12.0, 120.0 / FPS))
                for i, f in enumerate(fr):
                    g = np.clip(f + sign * gauss(H, *pts[i], snr * noise), 0, 255).astype(np.uint8)
                    c, _ = vk.detect(g, valid)
                    trk.step(i, c)
                best = None
                for tr in trk.finish():
                    if len(tr['t']) < 15:
                        continue
                    d = np.mean([np.hypot(*(tr['x'][j] - np.array(pts[tr['t'][j]]))) for j in range(len(tr['t']))])
                    if d < 3 and (best is None or len(tr['t']) > len(best[0]['t'])):
                        best = (tr, d)
                rec = {'video': r['video'], 'speed_px_s': speed, 'kind': kind, 'snr': snr, 'noise_grey': round(noise, 2)}
                if best:
                    tr = best[0]
                    m = vk.track_metrics(tr, FPS, {})
                    rec.update({'found': True, 'coverage': len(tr['t']) / len(fr), 'pos_err_px': round(best[1], 2),
                                'speed_est': round(m['img_speed_med'], 2) if m else None,
                                'acc_p95': round(m['acc_p95'], 1) if m else None,
                                'acc_max': round(m['acc_max'], 1) if m else None})
                else:
                    rec['found'] = False
                trials.append(rec)
OUT['injection_trials'] = trials
def summ(sel):
    f = [t for t in sel if t.get('found') and t.get('acc_p95') is not None]
    return {'n': len(sel), 'found': len(f), 'speed_err_med': float(np.median([abs(t['speed_est'] - t['speed_px_s']) for t in f])) if f else None,
            'acc_p95_med': float(np.median([t['acc_p95'] for t in f])) if f else None,
            'acc_max_p90': float(np.percentile([t['acc_max'] for t in f], 90)) if f else None}
OUT['injection_summary'] = {f'{k}_snr{s}': summ([t for t in trials if t['kind'] == k and t['snr'] == s])
                            for k in ('straight', 'turn90') for s in (10, 25)}
# expected acc for an instantaneous 90-deg turn at v, seen through a 1-s smoothing window: ~ |dv| / 1 s
OUT['injection_turn_expected_note'] = 'instant 90-degree turn: |dv| = v*sqrt(2); after 1-s Savitzky-Golay smoothing the peak |a| is of order v*sqrt(2)/1 s'

# ---------- B. GoFast
gf = glob.glob(f'{S}/known/*GOFAST.mp4')[0]
hud = [  # read by eye from frames at t = 15 s and 26 s (t = 3 s shows no range yet)
    {'t': 15, 'rng_nmi': 4.3, 'el_deg': -27, 'az_deg_left': 46, 'alt_ft': 25000, 'mach': 0.61, 'fov': 'NAR Z1.0'},
    {'t': 26, 'rng_nmi': 3.7, 'el_deg': -32, 'az_deg_left': 52, 'alt_ft': 25010, 'mach': 0.61, 'fov': 'NAR Z1.0'}]
for h in hud:
    h['object_alt_ft'] = round(h['alt_ft'] - h['rng_nmi'] * 6076.12 * math.sin(math.radians(-h['el_deg'])))
    h['ocean_slant_range_km'] = round(h['alt_ft'] * 0.3048 / math.sin(math.radians(-h['el_deg'])) / 1000, 2)
    h['object_slant_range_km'] = round(h['rng_nmi'] * 1.852, 2)
res = vk.analyse(gf, FPS, None)
OUT['gofast'] = {'hud_read': hud, 'aaro_published': {'object_alt_ft': 13000, 'intrinsic_speed_m_s': [1.9, 41.3],
                 'ground_speed_m_s': [32, 72], 'source': 'AARO GoFast Case Resolution Methodology, 2025-02-06 (curiositiescat-aaro-v1)'},
                 'pipeline': {k: res[k] for k in ('bg_speed_med_px_s', 'bg_speed_p95_px_s', 'bg_flow_coverage', 'redaction_area_frac')},
                 'central_target': res.get('central_target')}
# predicted ocean streaming rate in the image from HUD geometry (aircraft frame), with a wind band
def los(az_left, el):
    a, e = math.radians(az_left), math.radians(el)
    return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
h1, h2 = hud
dt = h2['t'] - h1['t']
u1, u2 = los(h1['az_deg_left'], h1['el_deg']), los(h2['az_deg_left'], h2['el_deg'])
w_cam = np.cross(u1, u2) / dt          # rad/s, camera (object LOS) rotation, aircraft frame
um = (u1 + u2) / np.linalg.norm(u1 + u2)
Rbg = (h1['alt_ft'] * 0.3048) / math.sin(math.radians(-(h1['el_deg'] + h2['el_deg']) / 2))
pred = []
for Vg in (189 - 52, 189, 189 + 52):  # TAS at M0.61/25 kft ~ 189 m/s; +-52 m/s wind at 25 kft (AARO)
    v_rel = np.array([-Vg, 0.0, 0.0])
    w_bg = np.cross(um, v_rel) / Rbg   # angular velocity of the LOS to the ocean point
    d = w_bg - w_cam
    d_img = d - np.dot(d, um) * um     # rotation about the LOS does not translate the image centre
    pred.append({'ground_speed_m_s': Vg, 'ocean_rate_deg_s': round(math.degrees(np.linalg.norm(d_img)), 3)})
OUT['gofast']['camera_rate_deg_s'] = round(math.degrees(np.linalg.norm(w_cam)), 3)
OUT['gofast']['predicted_ocean_image_rate'] = pred
OUT['gofast']['note'] = ('ATFLIR NAR field of view taken as 0.7 deg (public spec, Z1.0); the sensor image occupies '
                         '~425 of the 640 px video width. Measured px/s / 425 * 0.7 = deg/s.')
# ocean rate over the locked stretch the HUD values come from (t = 14-26 s), native 29.97 fps pairs,
# frame area outside the 425-px sensor picture masked
fm = np.full((480, 640), 255, np.uint8); fm[:, :110] = 0; fm[:, 530:] = 0
fr = list(vk.frames(gf, 29.97, 480, start=14, length=12))
per = [vk.bg_flow(a, b, fm)[0] for a, b in zip(fr, fr[1:])]
mag = np.array([np.hypot(*d) for d in per if d is not None])
mag = mag[mag > 0.5]   # drop the pairs where the moving cluster was not found
pxs = float(np.median(mag)) * 29.97
OUT['gofast']['measured_ocean_px_s_t14_26'] = round(pxs, 1)
OUT['gofast']['measured_ocean_rate_deg_s'] = round(pxs / 425 * 0.7, 3)
OUT['gofast']['measured_ocean_fov_per_s'] = round(pxs / 425, 2)
OUT['gofast']['pairs_used'] = int(len(mag)); OUT['gofast']['pairs_total'] = len(per)

# ---------- C. range degeneracy table: what speed does a given angular rate imply at each range?
classes = {'balloon drifting with wind': (2, 35), 'bird': (8, 25), 'small drone': (5, 40),
           'light aircraft / helicopter': (40, 90), 'airliner': (200, 260), 'fighter / missile': (250, 1000)}
OUT['classes_m_s'] = classes
rows = []
for omega in (0.05, 0.2, 1.0, 5.0):       # deg/s
    for Rkm in (0.5, 2, 8, 30):
        v = math.radians(omega) * Rkm * 1000
        rows.append({'omega_deg_s': omega, 'range_km': Rkm, 'implied_speed_m_s': round(v, 1),
                     'fits': [c for c, (a, b) in classes.items() if a <= v <= b]})
OUT['degeneracy'] = rows
json.dump(OUT, open(f'{S}/baselines.json', 'w'), indent=1, default=float)
print(json.dumps(OUT['injection_summary'], indent=1))
print(json.dumps({k: v for k, v in OUT['gofast'].items() if k != 'central_target'}, indent=1))
