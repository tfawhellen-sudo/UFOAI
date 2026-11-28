"""By-eye check of the kinematics leads. Re-traces (with the same code as video_kinematics.py)
  - every pod-locked central track whose peak |a| clears the injected 90-degree-turn level, and
  - the top free tracks (objects that cross the frame),
finds the frame of the peak acceleration (central) or the track midpoint (free), and renders it with the
track drawn, plus two zoomed crops (at that frame and 1 s earlier), so a person can say what the tracked
blob is. Also measures how close the blob sits to burned-in symbology (overlay mask).
Never fills or reconstructs redacted areas; the crops are of the unredacted image only.

usage: track_check.py <scratch dir> <video_kinematics.jsonl> <baselines.json> <out prefix> [n_free] [all|central|free]"""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from scipy.signal import savgol_filter
import video_kinematics as vk
from kin_summary import load_records, cls

FPS = 10.0


def setup(p):
    pr = vk.probe(p)
    H = int(round(pr['h'] * vk.W / pr['w'] / 2) * 2)
    wins = vk.windows(pr['dur'])
    redact, letter, overlay, _ = vk.masks(p, FPS, H, wins[0])
    nat = min(max(pr['fps'], FPS), 30.0)
    step = max(1, int(round(nat / FPS)))
    return pr, H, wins, redact, letter, overlay, nat, step, nat / step


def accel(x, fps):
    n = len(x)
    win = max(5, int(fps) | 1)
    if win > n:
        win = n if n % 2 else n - 1
    xs = savgol_filter(np.asarray(x, float), win, 2, axis=0)
    v = np.gradient(xs, axis=0) * fps
    return np.hypot(*(np.gradient(v, axis=0) * fps).T)


def central_item(p):
    pr, H, wins, redact, letter, overlay, nat, step, fe = setup(p)
    valid_c = cv2.erode(((redact == 0) & (letter == 0)).astype(np.uint8), np.ones((5, 5), np.uint8))
    valid_c[cv2.erode(overlay, np.ones((5, 5), np.uint8)) > 0] = 0
    cen, tk, i0 = {}, {}, 0
    for ws, wl in wins:
        i = -1
        for j, f in enumerate(vk.frames(p, nat, H, start=ws, length=wl)):
            if j % step:
                continue
            i = j // step; k = i0 + i; tk[k] = ws + j / nat
            cb = vk.central(f, valid_c, H)
            if cb is not None and cb[4] >= 8:
                cen[k] = cb
        i0 += i + 1 + 10
    if not cen:
        return None
    ks = sorted(cen); runs = [[ks[0]]]
    for k in ks[1:]:
        (runs[-1].append(k) if k - runs[-1][-1] <= 2 else runs.append([k]))
    segs = []
    for rn in runs:
        seg = [rn[0]]
        for a, b in zip(rn, rn[1:]):
            if math.hypot(cen[b][0] - cen[a][0], cen[b][1] - cen[a][1]) > 25:
                segs.append(seg); seg = [b]
            else:
                seg.append(b)
        segs.append(seg)
    segs = [s for s in segs if len(s) >= max(10, int(1.5 * fe))]
    seg = max(segs, key=lambda s: s[-1] - s[0])
    x = [cen[k][:2] for k in seg]
    am = accel(x, fe); ip = int(np.argmax(am))
    pos = {tk[k]: cen[k][:2] for k in seg}
    return dict(pr=pr, H=H, overlay=overlay, nat=nat, t_peak=tk[seg[ip]], xy=cen[seg[ip]][:2], path=[cen[k][:2] for k in seg],
                pos=pos, acc_max=float(am.max()), area_med=float(np.median([cen[k][2] for k in seg])),
                dur=(seg[-1] - seg[0]) / fe)


def free_item(p, t0, dur, mxy):
    pr, H, wins, redact, letter, overlay, nat, step, fe = setup(p)
    valid = ((redact == 0) & (letter == 0) & (overlay == 0)).astype(np.uint8)
    valid = cv2.erode(valid, np.ones((13, 13), np.uint8))
    valid[:10, :] = 0; valid[-10:, :] = 0; valid[:, :10] = 0; valid[:, -10:] = 0
    ws = max(0.0, t0 - 1.0)
    trk = vk.Tracker(gate=max(12.0, 120.0 / fe)); tk = {}
    for j, f in enumerate(vk.frames(p, nat, H, start=ws, length=dur + 2.0)):
        if j % step:
            continue
        i = j // step; tk[i] = ws + j / nat
        c, _ = vk.detect(f, valid)
        trk.step(i, c)
    best, bs = None, 1e9
    for tr in trk.finish():
        if len(tr['t']) < 10:
            continue
        d = (tr['t'][-1] - tr['t'][0]) / fe
        m = np.vstack(tr['x']).mean(0)
        s = abs(d - dur) + math.hypot(*(m - np.array(mxy))) / 20.0
        if s < bs:
            best, bs = tr, s
    if best is None:
        return None
    mid = len(best['t']) // 2
    pos = {tk[k]: tuple(x) for k, x in zip(best['t'], best['x'])}
    return dict(pr=pr, H=H, overlay=overlay, nat=nat, t_peak=tk[best['t'][mid]], xy=tuple(best['x'][mid]),
                path=[tuple(x) for x in best['x']], pos=pos, acc_max=float(accel(best['x'], fe).max()),
                area_med=float(np.median(best['a'])), dur=(best['t'][-1] - best['t'][0]) / fe, match_score=bs)


def grab(p, t, H, nat):
    for f in vk.frames(p, nat, H, color=True, start=round(max(t, 0.0), 3), length=3.0 / nat):
        return f.copy()
    return None


def tile(p, it, label):
    H = it['H']
    f = grab(p, it['t_peak'], H, it['nat'])
    t1 = min(it['pos'], key=lambda t: abs(t - (it['t_peak'] - 1.0)))
    f1 = grab(p, t1, H, it['nat'])
    if f is None:
        return None
    half = int(max(32, 1.5 * math.sqrt(max(it['area_med'], 1.0))))
    def crop(img, xy):
        x, y = int(round(xy[0])), int(round(xy[1]))
        pad = cv2.copyMakeBorder(img, half, half, half, half, cv2.BORDER_CONSTANT, value=(40, 40, 40))
        c = pad[y:y + 2 * half, x:x + 2 * half]
        c = cv2.resize(c, (192, 192), interpolation=cv2.INTER_NEAREST)
        cv2.drawMarker(c, (96, 96), (0, 0, 255), cv2.MARKER_CROSS, 14, 1)
        return c
    c0 = crop(f, it['xy']); c1 = crop(f1, it['pos'][t1]) if f1 is not None else np.zeros((192, 192, 3), np.uint8)
    g = f.copy()
    pts = np.array(it['path'], np.int32).reshape(-1, 1, 2)
    cv2.polylines(g, [pts], False, (0, 255, 255), 1)
    cv2.circle(g, (int(it['xy'][0]), int(it['xy'][1])), 10, (0, 0, 255), 2)
    cv2.drawMarker(g, (vk.W // 2, H // 2), (255, 255, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    s = 192.0 / H
    g = cv2.resize(g, (int(vk.W * s), 192))
    panel = np.zeros((192, 342, 3), np.uint8); panel[:, :g.shape[1]] = g[:, :342]
    cv2.putText(panel, label, (3, 186), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 255, 0), 1)
    cv2.putText(c0, 'peak', (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
    cv2.putText(c1, '-1 s', (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
    return np.hstack([panel, c0, c1, np.zeros((192, 4, 3), np.uint8)])


def run(job):
    kind, v, info, src = job
    p = os.path.join(src, v)
    try:
        it = central_item(p) if kind == 'central' else free_item(p, info['t0'], info['dur_s'], info['mean_xy'])
    except Exception as e:
        return {'kind': kind, 'video': v, 'error': repr(e)}, None
    if it is None:
        return {'kind': kind, 'video': v, 'error': 'not reproduced'}, None
    ov = it['overlay']
    dt = cv2.distanceTransform((ov == 0).astype(np.uint8), cv2.DIST_L2, 3)
    near = float(np.mean([dt[min(int(y), it['H'] - 1), min(int(x), vk.W - 1)] <= 3 for x, y in it['path']]))
    off = float(math.hypot(it['xy'][0] - vk.W / 2, it['xy'][1] - it['H'] / 2))
    short = v.split('DOD_')[-1].replace('.mp4', '')
    rec = {'kind': kind, 'video': v, 'acc_max_recorded': info['acc_max'], 'acc_max_reproduced': round(it['acc_max'], 1),
           't_peak_s': round(it['t_peak'], 2), 'xy_peak': [round(it['xy'][0], 1), round(it['xy'][1], 1)],
           'offset_from_reticle_px': round(off, 1), 'frac_within_3px_of_symbology': round(near, 2),
           'blob_area_med_px': it['area_med'], 'dur_s': round(it['dur'], 1)}
    if 'match_score' in it:
        rec['match_score'] = round(it['match_score'], 2)
    lab = f"{kind[0].upper()} {short} a={info['acc_max']:.0f} t={it['t_peak']:.1f}s A={it['area_med']:.0f} sym={near:.2f}"
    return rec, tile(p, it, lab)


def main():
    S, kin, bas, outp = sys.argv[1:5]
    n_free = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    mode = sys.argv[6] if len(sys.argv) > 6 else 'all'
    src = os.path.join(S, 'vid', 'mp4')
    R = load_records(kin)
    floor_turn = json.load(open(bas))['injection_summary']['turn90_snr25']['acc_max_p90']
    jobs = []
    for r in sorted(R, key=lambda r: -((r.get('central_target') or {}).get('longest', {}).get('acc_max', 0))):
        c = r.get('central_target')
        if mode != 'free' and cls(r) == 'isr_redacted' and c and c['longest']['acc_max'] > floor_turn and c['longest']['dur_s'] >= 2:
            jobs.append(('central', r['video'], c['longest'], src))
    free = []
    for r in R:
        for t in r.get('tracks', []):
            if not t.get('static_in_image') and t['dur_s'] >= 3 and t['pos_span_px'] > 60:
                free.append((t['dur_s'] * t['mean_snr'], r['video'], t))
    free.sort(key=lambda x: -x[0])
    seen = set()
    for _, v, t in (free if mode != 'central' else []):
        if v in seen:
            continue
        seen.add(v); jobs.append(('free', v, t, src))
        if len(seen) >= n_free:
            break
    from multiprocessing import Pool
    with Pool(4) as pool:
        res = pool.map(run, jobs)
    recs = [r for r, _ in res]; tiles = [t for _, t in res if t is not None]
    json.dump(recs, open(outp + '.json', 'w'), indent=1)
    per = 16
    for s in range(0, len(tiles), per):
        T = tiles[s:s + per]
        while len(T) % 2:
            T.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)]
        cv2.imwrite(f'{outp}_{s // per + 1}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(len(recs), 'items;', sum('error' in r for r in recs), 'not reproduced;', (len(tiles) + per - 1) // per, 'sheets')


if __name__ == '__main__':
    cv2.setNumThreads(1)
    main()
