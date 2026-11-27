"""Known-object check: run a stock COCO detector (YOLOv8n) over PURSUE video frames (0.5 fps inside the
same windows video_kinematics.py analyses). COCO has airplane, bird, kite, boat, car, truck, person...
but no balloon, drone or lantern class, and it was trained on daylight colour photos, not IR pod
video. A detection is a lead to look at, not an identification; an absence means nothing.
usage: yolo_scan.py <mp4 dir> <weights> <out jsonl> [procs]"""
import os, sys, json, glob, subprocess
import numpy as np

def run(args):
    p, weights = args
    import torch, cv2
    torch.set_num_threads(1)
    from ultralytics import YOLO
    sys.path.insert(0, os.path.dirname(__file__))
    from video_kinematics import probe, windows
    m = YOLO(weights)
    pr = probe(p)
    if not pr:
        return {'video': os.path.basename(p), 'error': 'probe'}
    H = int(round(pr['h'] * 960 / pr['w'] / 2) * 2)
    dets = []; n = 0
    for ws, wl in windows(pr['dur']):
        cmd = ['ffmpeg', '-v', 'error', '-threads', '1'] + (['-ss', str(ws)] if ws else []) + ['-t', str(wl), '-i', p,
               '-vf', f'fps=0.5,scale=960:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        k = 0
        while True:
            b = proc.stdout.read(960 * H * 3)
            if len(b) < 960 * H * 3:
                break
            f = np.frombuffer(b, np.uint8).reshape(H, 960, 3)
            r = m.predict(f, imgsz=640, conf=0.35, verbose=False)[0]
            for c, s, xy in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xywh.tolist()):
                dets.append({'t': round(ws + k * 2.0, 1), 'cls': r.names[int(c)], 'conf': round(s, 3),
                             'wh': [round(xy[2]), round(xy[3])]})
            k += 1; n += 1
        proc.wait()
    by = {}
    for d in dets:
        e = by.setdefault(d['cls'], {'n': 0, 'max_conf': 0})
        e['n'] += 1; e['max_conf'] = max(e['max_conf'], d['conf'])
    return {'video': os.path.basename(p), 'frames': n, 'by_class': by, 'dets': dets[:200]}

if __name__ == '__main__':
    src, w, out = sys.argv[1:4]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    done = {json.loads(l)['video'] for l in open(out)} if os.path.exists(out) else set()
    vids = [v for v in sorted(glob.glob(os.path.join(src, '*.mp4')), key=os.path.getsize) if os.path.basename(v) not in done]
    from multiprocessing import Pool
    with Pool(procs) as pool, open(out, 'a') as fo:
        for r in pool.imap_unordered(run, [(v, w) for v in vids]):
            fo.write(json.dumps(r) + '\n'); fo.flush()
            print(r['video'], r.get('frames'), r.get('by_class'), flush=True)
