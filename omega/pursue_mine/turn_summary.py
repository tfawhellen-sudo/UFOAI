"""g-load of a tracked reversal, scaled by an officially reported speed (used for PR34: "90-degree turns" at ~80 mph).
Range and FOV are unknown, so the image scale is set by the report: metres per pixel = reported speed / image speed on the
straight legs (legs taken to lie across the line of sight). Three estimates:
  apex   - peak normal (centripetal) image acceleration at the apex x scale. For a constant-speed circular turn seen at any
           tilt, the apex acceleration lies along the unforeshortened axis, so this holds without knowing the tilt.
  mean   - v * (pi / T), T = time for the heading to swing from the inbound to the outbound leg (projection-invariant for a
           full 180-degree reversal); T bracketed by 10- and 20-degree bands around the leg headings.
  The Savitzky-Golay window is varied (0.33-0.67 s) to show smoothing sensitivity.
usage: turn_summary.py <turn_test json> <reported speed m/s> <inbound t0 t1> <outbound t0 t1> <turn search t0 t1> <out json>"""
import json, math, sys
import numpy as np
from scipy.signal import savgol_filter

d = json.load(open(sys.argv[1])); V = float(sys.argv[2])
li0, li1, lo0, lo1, ts0, ts1 = map(float, sys.argv[3:9]); outp = sys.argv[9]
T = np.array(d['path']['t']); X = np.array(d['path']['image_xy']) - np.array(d['path']['scene_shift_xy'])
fps = d['fps']
# keep frames where the detector actually updated (the source repeats positions in runs of ~3 frames)
keep = np.r_[True, np.any(np.diff(X, axis=0) != 0, axis=1)]
G = 9.80665
res = {'video': d['video'], 'reported_speed_m_s': V, 'legs': {}, 'by_window': []}
for wsec in (0.33, 0.5, 0.67):
    sel = (T >= li0 - 1) & (T <= lo1 + 1) & keep
    t, x = T[sel], X[sel]
    # resample to a uniform 30 Hz grid so the filter window is in seconds
    tg = np.arange(t[0], t[-1], 1 / fps)
    xg = np.c_[np.interp(tg, t, x[:, 0]), np.interp(tg, t, x[:, 1])]
    w = max(5, int(round(wsec * fps)) | 1)
    xs = savgol_filter(xg, w, 2, axis=0)
    v = np.gradient(xs, tg, axis=0); a = np.gradient(v, tg, axis=0)
    sp = np.hypot(*v.T); hd = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))
    an = np.abs(v[:, 0] * a[:, 1] - v[:, 1] * a[:, 0]) / np.maximum(sp, 1e-6)   # normal (centripetal) component
    def leg(t0, t1):
        m = (tg >= t0) & (tg <= t1)
        vm = v[m].mean(0)
        return float(np.hypot(*vm)), float(np.degrees(math.atan2(vm[1], vm[0]))), float(np.median(sp[m]))
    vi, hi, vi_med = leg(li0, li1); vo, ho, vo_med = leg(lo0, lo1)
    vleg = (vi_med + vo_med) / 2; scale = V / vleg                              # m per px
    rev = abs((ho - hi + 180) % 360 - 180)
    m = (tg >= ts0) & (tg <= ts1)
    k = np.argmax(np.where(m, an, -1)); apex_t = float(tg[k])
    # heading-swing time between bands around the leg headings
    hdi = hd - hd[np.argmin(abs(tg - (li0 + li1) / 2))]
    sgn = np.sign(hdi[np.argmin(abs(tg - (lo0 + lo1) / 2))])
    band = {}
    for b in (10, 20):
        st = tg[(tg >= li1 - 1) & (tg <= apex_t) & (sgn * hdi <= b)]
        en = tg[(tg >= apex_t) & (tg <= lo0 + 1) & (sgn * hdi >= rev - b)]
        if len(st) and len(en):
            Tb = float(en[0] - st[-1]); band[b] = {'t_start': float(st[-1]), 't_end': float(en[0]), 'swing_deg': rev - 2 * b,
                                                    'T_s': Tb, 'T_full_180_s': Tb * 180 / (rev - 2 * b)}
    r = {'sg_window_s': wsec, 'leg_in_px_s': round(vi_med, 1), 'leg_out_px_s': round(vo_med, 1), 'm_per_px': round(scale, 4),
         'reversal_deg': round(rev, 1), 'apex_t_s': round(apex_t, 2), 'apex_img_speed_px_s': round(float(sp[k]), 1),
         'apex_heading_rate_deg_s': round(float(np.degrees(an[k] / max(sp[k], 1e-6))), 1),
         'apex_normal_acc_px_s2': round(float(an[k]), 1),
         'apex_g': round(float(an[k]) * scale / G, 2),
         'mean_g': {b: round(V * math.pi / v_['T_full_180_s'] / G, 2) for b, v_ in band.items()},
         'bands': band, 'turn_radius_m_apex': round(float((sp[k] * scale) ** 2 / (an[k] * scale)), 1)}
    res['by_window'].append(r)
gs = [r['apex_g'] for r in res['by_window']] + [g for r in res['by_window'] for g in r['mean_g'].values()]
res['g_range'] = [round(min(gs), 2), round(max(gs), 2)]
json.dump(res, open(outp, 'w'), indent=1)
for r in res['by_window']:
    print(json.dumps({k: v for k, v in r.items() if k != 'bands'}))
    for b, v_ in r['bands'].items():
        print('   band', b, {k: round(x, 2) for k, x in v_.items()})
print('g range', res['g_range'])
