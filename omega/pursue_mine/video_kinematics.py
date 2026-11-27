"""PURSUE video kinematics. Per video: probe, content class, redaction coverage (area of static black
boxes; measured only, never filled in or reconstructed), background image flow (LK on corner
features), and small-target tracks (residual blobs, constant-velocity gating, Hungarian linking).
Everything is in IMAGE units (px at 640-px width, and frame-widths per second, FW/s). Turning these
into angles needs the field of view, and turning angles into speeds needs range; both are absent or
redacted in this release, so the script does not pretend to output m/s.

usage: video_kinematics.py <mp4 dir> <out dir> [n_procs] [fps]
"""
import json, os, subprocess, sys, glob, math
import numpy as np, cv2
from scipy.optimize import linear_sum_assignment
from scipy.signal import savgol_filter

W = 640

def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p],
                                  capture_output=True, text=True).stdout or '{}')
    v = [s for s in j.get('streams', []) if s.get('codec_type') == 'video']
    a = [s for s in j.get('streams', []) if s.get('codec_type') == 'audio']
    if not v:
        return None
    v = v[0]; n, d = (v.get('r_frame_rate') or '0/1').split('/')
    return {'w': int(v['width']), 'h': int(v['height']), 'fps': float(n) / max(float(d), 1),
            'dur': float(j['format'].get('duration', 0)), 'audio': bool(a), 'codec': v.get('codec_name')}

def windows(dur):
    """whole clip if <=150 s, else three 40 s windows at 5%, 45%, 85% (bounds compute; stated in the write-up)"""
    if dur <= 150:
        return [(0.0, dur)]
    return [(round(dur * q, 2), 40.0) for q in (0.05, 0.45, 0.85)]

def frames(p, fps, H, color=False, start=0.0, length=None):
    pix = 'bgr24' if color else 'gray'
    cmd = ['ffmpeg', '-v', 'error', '-threads', '1'] + (['-ss', str(start)] if start else []) + \
          (['-t', str(length)] if length else []) + ['-i', p, '-vf', f'fps={fps},scale={W}:{H}', '-f', 'rawvideo',
           '-pix_fmt', pix, '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * (3 if color else 1)
    while True:
        b = pr.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8)
        yield f.reshape(H, W, 3) if color else f.reshape(H, W)
    pr.wait()

def masks(p, fps, H, win, max_frames=900):
    """static black rectangles (redaction), letterbox bars, static overlay symbology."""
    acc = []
    for i, f in enumerate(frames(p, fps, H, start=win[0], length=win[1])):
        if i % 2 == 0:
            acc.append(f)
        if len(acc) >= max_frames // 2:
            break
    A = np.stack(acc).astype(np.float32)
    mx, sd, mean = A.max(0), A.std(0), A.mean(0)
    black = ((mx <= 12) & (sd <= 1.5)).astype(np.uint8)
    redact = np.zeros_like(black); letter = np.zeros_like(black)
    n, lab, st, _ = cv2.connectedComponentsWithStats(black, 8)
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < 0.0008 * W * H:
            continue
        fill = a / float(w * h)
        full_h = h >= 0.95 * H and (x == 0 or x + w >= W)
        full_w = w >= 0.95 * W and (y == 0 or y + h >= H)
        if full_h or full_w:
            letter[lab == k] = 1
        elif fill >= 0.85:
            redact[lab == k] = 1
    gx = cv2.Sobel(mean, cv2.CV_32F, 1, 0); gy = cv2.Sobel(mean, cv2.CV_32F, 0, 1)
    # symbology: far steadier than the scene around it (analogue video makes static text flicker, so an
    # absolute threshold alone misses it) and edge-like
    sd_ref = float(np.median(sd[black == 0])) if (black == 0).any() else 0.0
    overlay = ((sd < max(1.2, 0.3 * sd_ref)) & (np.hypot(gx, gy) > 40) & (black == 0)).astype(np.uint8)
    overlay = cv2.dilate(overlay, np.ones((5, 5), np.uint8))
    sat = None
    return redact, letter, overlay, {'frames_used': len(acc), 'mean_brightness': float(mean.mean()),
                                     'frac_white': float((mean > 225).mean()), 'temporal_sd_median': float(np.median(sd))}

def detect(f, valid, k=7.0):
    g = f.astype(np.float32)
    r = g - cv2.medianBlur(f, 15).astype(np.float32)
    r[valid == 0] = 0
    v = r[valid > 0]
    if v.size < 1000:
        return [], 0.0
    mad = max(float(np.median(np.abs(v - np.median(v)))) * 1.4826, 1.0)  # floor: 1 grey level (flat, compressed areas)
    m = (np.abs(r) > k * mad).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    c = []
    for i in range(1, n):
        a = st[i, 4]
        if 2 <= a <= 600:
            pk = float(np.abs(r[lab == i]).max())
            c.append((float(cen[i, 0]), float(cen[i, 1]), int(a), pk / mad))
    c.sort(key=lambda t: -t[3] * math.sqrt(t[2]))
    return c[:6], mad

def central(f, valid, H):
    """the object the pod is pointed at: dominant residual blob inside the central box (operators keep the
    target on the reticle). Larger kernel and area limit than detect(), so resolved objects are caught."""
    x0, x1, y0, y1 = int(0.3 * W), int(0.7 * W), int(0.25 * H), int(0.75 * H)
    roi = f[y0:y1, x0:x1]; vm = valid[y0:y1, x0:x1]
    if vm.mean() < 0.3:
        return None
    r = np.abs(roi.astype(np.float32) - cv2.medianBlur(roi, 31).astype(np.float32))
    r[vm == 0] = 0
    v = r[vm > 0]
    mad = max(float(np.median(v)) * 1.4826, 1.0)
    thr = max(6 * mad, 8.0)
    m = (r > thr).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    best = None
    for i in range(1, n):
        a = st[i, 4]
        if 3 <= a <= 0.05 * roi.size:
            pk = float(r[lab == i].max()) / mad
            sc = pk * math.sqrt(a)
            if best is None or sc > best[3]:
                best = (float(cen[i, 0] + x0), float(cen[i, 1] + y0), int(a), sc, pk)
    return best

def bg_flow(prev, cur, feat_mask):
    pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 8, mask=feat_mask)
    if pts is None or len(pts) < 12:
        return None, 0
    nxt, ok, _ = cv2.calcOpticalFlowPyrLK(prev, cur, pts, None, winSize=(31, 31), maxLevel=4)
    ok = ok.ravel() == 1
    if ok.sum() < 12:
        return None, int(ok.sum())
    d = (nxt[ok] - pts[ok]).reshape(-1, 2)
    # Symbology that the static-overlay mask misses (analogue HUD text, changing numerals) gives a cluster of
    # zero-motion features. If at least a quarter of the tracked features move by >=1 px, the background is
    # the moving cluster; otherwise the scene is taken as still.
    mov = np.hypot(d[:, 0], d[:, 1]) >= 1.0
    if mov.sum() >= max(10, 0.15 * len(d)):
        return np.median(d[mov], 0), int(ok.sum())
    return np.median(d, 0), int(ok.sum())

class Tracker:
    def __init__(self, gate):
        self.gate = gate; self.active = []; self.done = []
    def step(self, t, cands):
        P = [tr['x'][-1] + (tr['x'][-1] - tr['x'][-2] if len(tr['x']) > 1 else np.zeros(2)) for tr in self.active]
        used = set(); keep = []
        if P and cands:
            C = np.array([[np.hypot(*(p - np.array(c[:2]))) for c in cands] for p in P])
            r, cc = linear_sum_assignment(C)
            for i, j in zip(r, cc):
                if C[i, j] <= self.gate:
                    tr = self.active[i]; tr['t'].append(t); tr['x'].append(np.array(cands[j][:2]))
                    tr['a'].append(cands[j][2]); tr['snr'].append(cands[j][3]); tr['miss'] = 0
                    used.add(j); keep.append(i)
        for i, tr in enumerate(self.active):
            if i not in keep:
                tr['miss'] += 1
        still = []
        for tr in self.active:
            (still if tr['miss'] <= 3 else self.done).append(tr)
        self.active = still
        for j, c in enumerate(cands):
            if j not in used:
                self.active.append({'t': [t], 'x': [np.array(c[:2])], 'a': [c[2]], 'snr': [c[3]], 'miss': 0})
    def finish(self):
        return self.done + self.active

def track_metrics(tr, fps, bg):
    t = np.array(tr['t']); x = np.vstack(tr['x'])
    n = len(t)
    if n < max(10, int(1.5 * fps)):
        return None
    win = max(5, int(fps) | 1)
    if win > n:
        win = n if n % 2 else n - 1
    xs = savgol_filter(x, win, 2, axis=0)
    v = np.gradient(xs, axis=0) * fps                       # px/s in image
    a = np.gradient(v, axis=0) * fps                        # px/s^2
    b = np.array([bg.get(int(k), (np.nan, np.nan)) for k in t]) * fps
    rel = v - b                                             # motion relative to the scene behind it
    span = float(np.hypot(*(x.max(0) - x.min(0))))
    return {'t0': float(t[0] / fps), 'dur_s': float((t[-1] - t[0]) / fps), 'n': int(n),
            'mean_snr': float(np.mean(tr['snr'])), 'mean_area_px': float(np.mean(tr['a'])),
            'area_cv': float(np.std(tr['a']) / (np.mean(tr['a']) + 1e-9)),
            'pos_span_px': span, 'img_speed_med': float(np.median(np.hypot(*v.T))),
            'img_speed_p95': float(np.percentile(np.hypot(*v.T), 95)),
            'rel_speed_med': float(np.nanmedian(np.hypot(*rel.T))) if np.isfinite(rel).any() else None,
            'bg_speed_med': float(np.nanmedian(np.hypot(*b.T))) if np.isfinite(b).any() else None,
            'acc_p95': float(np.percentile(np.hypot(*a.T), 95)), 'acc_max': float(np.hypot(*a.T).max()),
            'mean_xy': x.mean(0).round(1).tolist()}

def analyse(p, fps=10.0, out=None):
    pr = probe(p)
    name = os.path.basename(p)
    if pr is None:
        return {'video': name, 'error': 'no video stream'}
    H = int(round(pr['h'] * W / pr['w'] / 2) * 2)
    wins = windows(pr['dur'])
    redact, letter, overlay, ms = masks(p, fps, H, wins[0])
    valid = ((redact == 0) & (letter == 0) & (overlay == 0)).astype(np.uint8)
    valid = cv2.erode(valid, np.ones((13, 13), np.uint8))
    valid[:10, :] = 0; valid[-10:, :] = 0; valid[:, :10] = 0; valid[:, -10:] = 0
    feat_mask = (valid * 255).astype(np.uint8)
    # the central detector must see a target sitting on the reticle: mask redaction/letterbox, and only the
    # symbol pixels themselves (not the dilated band around them)
    valid_c = cv2.erode(((redact == 0) & (letter == 0)).astype(np.uint8), np.ones((5, 5), np.uint8))
    valid_c[cv2.erode(overlay, np.ones((5, 5), np.uint8)) > 0] = 0
    bg = {}; nfeat = []; diffs = []; sats = []; tracks = []; nfr = 0; i0 = 0; cen = {}
    # background flow is measured between CONSECUTIVE native frames (up to 30 fps): a fast-streaming
    # background (GoFast's ocean moves ~14 px per frame) aliases if you only compare frames 0.1 s apart.
    # Detection/tracking runs on every `step`-th frame (~10 fps) and gets the summed displacement.
    nat = min(max(pr['fps'], fps), 30.0)
    step = max(1, int(round(nat / fps)))
    fps_eff = nat / step
    for (ws, wl) in wins:
        trk = Tracker(gate=max(12.0, 120.0 / fps_eff)); prev = None; i = -1; acc = []
        j = -1; prevd = None
        for j, f in enumerate(frames(p, nat, H, start=ws, length=wl)):
            if prevd is not None:
                d, nf = bg_flow(prevd, f, feat_mask)
                nfeat.append(nf)
                if d is not None:
                    acc.append(d)
            prevd = f
            if j % step:
                continue
            i = j // step
            k = i0 + i
            if prev is not None:
                if len(acc) >= max(1, step - 1):
                    # per-step displacement = median per-frame displacement x frames in the step (one failed
                    # pair out of three does not drag the step to zero)
                    dm = np.median(np.array(acc), 0) * step
                    bg[k] = (float(dm[0]), float(dm[1]))
                diffs.append(float(np.abs(f.astype(np.int16) - prev).mean()))
            acc = []
            c, _ = detect(f, valid)
            trk.step(k, c)
            cb = central(f, valid_c, H)
            if cb is not None and cb[4] >= 8:
                cen[k] = cb
            prev = f
        for tr in trk.finish():
            m = track_metrics(tr, fps_eff, bg)
            if m:
                m['window_start_s'] = ws; m['t0'] = round(ws + (tr['t'][0] - i0) / fps_eff, 2)
                tracks.append(m)
        nfr += i + 1; i0 += i + 1 + 10
    # a "symbol" track: static in the image, same size, and the scene behind it moves -> keep but flag
    for m in tracks:
        m['static_in_image'] = m['pos_span_px'] < 3
    tracks.sort(key=lambda m: -(m['dur_s'] * m['mean_snr']))
    bgv = np.array(list(bg.values())) * fps_eff if bg else np.zeros((0, 2))
    # central target series: split into runs of consecutive frames, score each run like a track
    ct = None
    if cen:
        ks = sorted(cen); runs = [[ks[0]]]
        for k in ks[1:]:
            (runs[-1].append(k) if k - runs[-1][-1] <= 2 else runs.append([k]))
        ms_ = []
        for rn in runs:
            jumps = [np.hypot(cen[b][0] - cen[a][0], cen[b][1] - cen[a][1]) for a, b in zip(rn, rn[1:])]
            # break a run where the "target" jumps >25 px between samples (a different blob won)
            seg = [rn[0]]
            for (a, b), j in zip(zip(rn, rn[1:]), jumps):
                if j > 25:
                    ms_.append(seg); seg = [b]
                else:
                    seg.append(b)
            ms_.append(seg)
        trs = [{'t': s, 'x': [np.array(cen[k][:2]) for k in s], 'a': [cen[k][2] for k in s],
                'snr': [cen[k][4] for k in s]} for s in ms_]
        mets = [m for m in (track_metrics(tr, fps_eff, bg) for tr in trs) if m]
        if mets:
            tot = sum(m['dur_s'] for m in mets)
            best = max(mets, key=lambda m: m['dur_s'])
            ct = {'present_frac': len(cen) / max(nfr, 1), 'n_segments': len(mets), 'seg_dur_total_s': tot,
                  'longest': best,
                  'img_speed_med_w': float(np.median([m['img_speed_med'] for m in mets])),
                  'rel_speed_med_w': float(np.nanmedian([m['rel_speed_med'] for m in mets if m['rel_speed_med'] is not None]))
                  if any(m['rel_speed_med'] is not None for m in mets) else None,
                  'acc_p95_max': float(max(m['acc_p95'] for m in mets))}
    # colour saturation from a few frames
    for q in (0.2, 0.5, 0.8):
        for f in frames(p, 1, H, color=True, start=round(pr['dur'] * q, 2), length=1.0):
            sats.append(float(cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[..., 1].mean())); break
    res = {'video': name, **pr, 'frames_sampled': nfr, 'fps_sampled': fps_eff, 'bg_fps': nat, 'windows': wins,
           'redaction_area_frac': float(redact.mean()), 'n_redaction_boxes': int(cv2.connectedComponents(redact)[0] - 1),
           'letterbox_frac': float(letter.mean()), 'overlay_frac': float(overlay.mean()), **ms,
           'mean_saturation': float(np.mean(sats)) if sats else None,
           'frame_diff_median': float(np.median(diffs)) if diffs else None,
           'bg_flow_coverage': len(bg) / max(nfr - 1, 1), 'bg_speed_med_px_s': float(np.median(np.hypot(*bgv.T))) if len(bgv) else None,
           'bg_speed_p95_px_s': float(np.percentile(np.hypot(*bgv.T), 95)) if len(bgv) else None,
           'n_tracks': len(tracks), 'tracks': tracks[:12], 'central_target': ct}
    if out:
        cv2.imwrite(os.path.join(out, 'masks', name + '.png'), np.dstack([redact * 255, overlay * 255, letter * 255]))
    return res

def main():
    src, out = sys.argv[1], sys.argv[2]
    nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    fps = float(sys.argv[4]) if len(sys.argv) > 4 else 10.0
    os.makedirs(os.path.join(out, 'masks'), exist_ok=True)
    done = set()
    resf = os.path.join(out, 'video_kinematics.jsonl')
    if os.path.exists(resf):
        done = {json.loads(l)['video'] for l in open(resf)}
    vids = sorted(glob.glob(os.path.join(src, '*.mp4')), key=os.path.getsize, reverse=os.environ.get('REVERSE') == '1')
    vids = [v for v in vids if os.path.basename(v) not in done]
    from multiprocessing import Pool
    with Pool(nproc) as pool, open(resf, 'a') as fo:
        for r in pool.imap_unordered(_job, [(v, fps, out) for v in vids]):
            fo.write(json.dumps(r) + '\n'); fo.flush()
            print(r['video'], r.get('n_tracks'), round(r.get('redaction_area_frac', 0), 3), flush=True)

def _job(a):
    v, fps, out = a
    try:
        return analyse(v, fps, out)
    except Exception as e:
        return {'video': os.path.basename(v), 'error': repr(e)}

if __name__ == '__main__':
    cv2.setNumThreads(1)
    main()
