"""Summarise video_kinematics.jsonl into the numbers section 4.5 of the report uses.
usage: kin_summary.py <video_kinematics.jsonl> <baselines.json> [yolo_scan.jsonl]"""
import json, sys, collections
import numpy as np

R = {}
for l in open(sys.argv[1]):
    r = json.loads(l)
    R.setdefault(r['video'], r)          # two workers may overlap: keep the first record
R = [r for r in R.values() if 'error' not in r]
B = json.load(open(sys.argv[2]))
inj = B['injection_summary']
floor_straight = inj['straight_snr25']['acc_max_p90']     # px/s^2, 90th pct of the max |a| on straight paths
floor_turn = inj['turn90_snr25']['acc_max_p90']

def cls(r):
    if r['frac_white'] > 0.35 and (r['frame_diff_median'] or 0) < 2:
        return 'audio_graphic'
    if r['redaction_area_frac'] > 0.005:
        return 'isr_redacted'
    if (r['mean_saturation'] or 0) > 40:
        return 'color_visible'
    if r['mean_brightness'] < 40:
        return 'dark_night'
    return 'other'

out = {'n': len(R), 'classes': collections.Counter(cls(r) for r in R),
       'floor_straight_px_s2': floor_straight, 'floor_turn_px_s2': floor_turn}
isr = [r for r in R if cls(r) == 'isr_redacted']
bg = np.array([r['bg_speed_med_px_s'] for r in isr if r['bg_speed_med_px_s'] is not None])
out['isr_bg_fw_s'] = {'n': len(bg), 'p10': float(np.percentile(bg, 10) / 640), 'median': float(np.median(bg) / 640),
                      'p90': float(np.percentile(bg, 90) / 640), 'frac_over_0.05': float((bg / 640 > 0.05).mean())}
lock = []
for r in isr:
    c = r.get('central_target')
    if not c:
        continue
    L = c['longest']
    lock.append({'video': r['video'], 'present': c['present_frac'], 'img_fw_s': L['img_speed_med'] / 640,
                 'rel_fw_s': (L['rel_speed_med'] or 0) / 640, 'bg_fw_s': (r['bg_speed_med_px_s'] or 0) / 640,
                 'acc_max': L['acc_max'], 'dur': L['dur_s']})
out['isr_with_central_target'] = len(lock)
locked = [x for x in lock if x['present'] >= 0.5 and x['img_fw_s'] < 0.02]
out['isr_pod_locked'] = len(locked)
out['locked_rel_fw_s_median'] = float(np.median([x['rel_fw_s'] for x in locked])) if locked else None
out['locked_rel_dominated_by_bg'] = int(sum(abs(x['rel_fw_s'] - x['bg_fw_s']) < 0.25 * max(x['bg_fw_s'], 1e-6) for x in locked))
over = sorted([x for x in lock if x['acc_max'] > floor_turn and x['dur'] >= 2], key=lambda x: -x['acc_max'])
out['central_tracks_over_turn_floor'] = over[:20]
out['central_tracks_over_straight_floor'] = int(sum(x['acc_max'] > floor_straight for x in lock))
# free tracks that cross the frame (not pod-locked), longest first
free = []
for r in R:
    for t in r.get('tracks', []):
        if not t.get('static_in_image') and t['dur_s'] >= 3 and t['pos_span_px'] > 60:
            free.append({'video': r['video'], 'class': cls(r), 'dur': t['dur_s'], 'span_px': t['pos_span_px'],
                         'img_fw_s': t['img_speed_med'] / 640, 'rel_fw_s': (t['rel_speed_med'] or 0) / 640,
                         'acc_max': t['acc_max'], 'snr': t['mean_snr']})
free.sort(key=lambda x: -x['dur'] * x['snr'])
out['free_tracks_n'] = len(free)
out['free_tracks_top'] = free[:15]
print(json.dumps(out, indent=1, default=float))
