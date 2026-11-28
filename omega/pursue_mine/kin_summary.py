"""Summarise video_kinematics.jsonl into the numbers section 4.5 of the report uses.
usage: kin_summary.py <video_kinematics.jsonl> <baselines.json>"""
import json, sys, collections
import numpy as np

FW = 640.0                      # frame width in px; image rates are reported in frame-widths per second (FW/s)
STILL_FW_S = 0.005              # background slower than this over the track = "scene still"


def load_records(path):
    R = {}
    for l in open(path):
        r = json.loads(l)
        R.setdefault(r['video'], r)          # two workers may overlap: keep the first record
    return [r for r in R.values() if 'error' not in r]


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


def short(v):
    return v.split('DOD_')[-1].replace('.mp4', '')


def summarise(R, B):
    inj = B['injection_summary']
    floor_straight = inj['straight_snr25']['acc_max_p90']     # px/s^2: 90th pct of the peak |a| on straight paths
    floor_turn = inj['turn90_snr25']['acc_max_p90']           # same for an instant 90-degree turn
    found = [t for t in B['injection_trials'] if t.get('found') and t['snr'] == 25]
    p95_straight = float(np.percentile([t['acc_p95'] for t in found if t['kind'] == 'straight'], 90))
    p95_turn = float(np.percentile([t['acc_p95'] for t in found if t['kind'] == 'turn90'], 90))
    out = {'n': len(R), 'classes': collections.Counter(cls(r) for r in R),
           'floor_straight_px_s2': floor_straight, 'floor_turn_px_s2': floor_turn,
           'p95_floor_straight_px_s2': p95_straight, 'p95_floor_turn_px_s2': p95_turn}
    isr = [r for r in R if cls(r) == 'isr_redacted']
    bg = np.array([r['bg_speed_med_px_s'] for r in isr if r['bg_speed_med_px_s'] is not None]) / FW
    out['isr_bg_fw_s'] = {'n': len(bg), 'p10': float(np.percentile(bg, 10)), 'median': float(np.median(bg)),
                          'p90': float(np.percentile(bg, 90)), 'frac_over_0.05': float((bg > 0.05).mean())}
    lock = []
    for r in isr:
        c = r.get('central_target')
        if not c:
            continue
        L = c['longest']
        lock.append({'video': r['video'], 'present': c['present_frac'], 'img_fw_s': L['img_speed_med'] / FW,
                     'rel_fw_s': (L['rel_speed_med'] or 0) / FW, 'bg_track_fw_s': (L['bg_speed_med'] or 0) / FW,
                     'bg_cov': r['bg_flow_coverage'], 'acc_max': L['acc_max'], 'acc_p95': L['acc_p95'],
                     'dur': L['dur_s'], 'area': L['mean_area_px'], 'area_cv': L['area_cv']})
    out['isr_with_central_target'] = len(lock)
    locked = [x for x in lock if x['present'] >= 0.5 and x['img_fw_s'] < 0.02]
    out['isr_pod_locked'] = len(locked)
    # what the scene behind a pod-locked target does, over the target's own track
    tax = collections.defaultdict(list)
    for x in locked:
        if x['bg_cov'] < 0.5:
            k = 'no_reference'            # too few background features on most steps
        elif x['bg_track_fw_s'] < STILL_FW_S:
            k = 'scene_still'
        else:
            k = 'scene_streams_past'      # GoFast geometry: target held, scene moves behind it
        tax[k].append(short(x['video']))
    out['locked_scene'] = {k: {'n': len(v), 'videos': sorted(v)} for k, v in tax.items()}
    out['locked_rel_fw_s_median'] = float(np.median([x['rel_fw_s'] for x in locked])) if locked else None
    a = np.array([x['acc_max'] for x in lock]); d = np.array([x['dur'] for x in lock])
    over = sorted([x for x in lock if x['acc_max'] > floor_turn and x['dur'] >= 2], key=lambda x: -x['acc_max'])
    out['central_tracks_over_turn_floor_n'] = len(over)
    out['central_tracks_over_turn_floor'] = [{k: (short(v) if k == 'video' else v) for k, v in x.items()} for x in over]
    out['central_tracks_over_straight_floor_n'] = int((a > floor_straight).sum())
    out['central_p95_over_straight_p95_floor_n'] = int(sum(x['acc_p95'] > p95_straight for x in lock))
    out['central_p95_over_turn_p95_floor_n'] = int(sum(x['acc_p95'] > p95_turn for x in lock))
    out['corr_log_dur_log_accmax'] = float(np.corrcoef(np.log(d + 0.1), np.log(a))[0, 1])
    out['central_area_px_median'] = float(np.median([x['area'] for x in lock]))
    out['central_area_cv_median'] = float(np.median([x['area_cv'] for x in lock]))
    # free tracks that cross the frame (not pod-locked), longest x brightest first
    free = []
    for r in R:
        for t in r.get('tracks', []):
            if not t.get('static_in_image') and t['dur_s'] >= 3 and t['pos_span_px'] > 60:
                free.append({'video': short(r['video']), 'class': cls(r), 't0': t['t0'], 'dur': t['dur_s'],
                             'span_px': t['pos_span_px'], 'img_fw_s': t['img_speed_med'] / FW,
                             'rel_fw_s': (t['rel_speed_med'] or 0) / FW, 'acc_max': t['acc_max'], 'snr': t['mean_snr']})
    free.sort(key=lambda x: -x['dur'] * x['snr'])
    out['free_tracks_n'] = len(free)
    out['free_tracks_clips_n'] = len({x['video'] for x in free})
    out['free_tracks_top'] = free[:15]
    return out


if __name__ == '__main__':
    print(json.dumps(summarise(load_records(sys.argv[1]), json.load(open(sys.argv[2]))), indent=1, default=float))
