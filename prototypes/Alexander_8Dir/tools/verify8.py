"""Check every exported sequence: frame count/size/alpha, edge margin, foot contact, idle foot lock, loop seam."""
import os, json, sys
import numpy as np
from PIL import Image
from common import ROOT, DIRS

def check(name, folder=None):
    d = folder or f'{ROOT}export/{name}'
    fs = sorted(f for f in os.listdir(d) if f.endswith('.png'))
    arr, sizes, modes, bb = [], set(), set(), []
    for f in fs:
        im = Image.open(f'{d}/{f}'); sizes.add(im.size); modes.add(im.mode)
        a = np.asarray(im.convert('RGBA')).astype(np.int16); arr.append(a)
        ys, xs = np.where(a[..., 3] > 8); bb.append((xs.min(), ys.min(), xs.max(), ys.max()))
    bb = np.array(bb); W, H = next(iter(sizes))
    deltas = [float(np.abs(arr[i + 1] - arr[i]).mean()) for i in range(len(arr) - 1)]
    seam = float(np.abs(arr[0] - arr[-1]).mean())
    feet = arr[0][900:, :, 3]
    lock = max(float(np.abs(x[900:, :, 3] - feet).max()) for x in arr)       # alpha change in the shoe band
    r = dict(frames=len(fs), size=[W, H], modes=sorted(modes), unique_sizes=len(sizes),
             transparent_corners=bool(all(x[:4, :4, 3].max() == 0 for x in arr)),
             min_edge_margin_px=int(min(bb[:, 0].min(), bb[:, 1].min(), W - 1 - bb[:, 2].max(), H - 1 - bb[:, 3].max())),
             foot_contact_y=[int(bb[:, 3].min()), int(bb[:, 3].max())],
             top_y=[int(bb[:, 1].min()), int(bb[:, 1].max())],
             shoe_band_max_alpha_change=lock,
             identical_neighbour_frames=int(sum(1 for v in deltas if v < 1e-6)),
             mean_frame_delta=round(float(np.mean(deltas)), 3), loop_seam_delta=round(seam, 3))
    r['loop_ok'] = bool(seam <= max(deltas) * 1.25)   # wrap-around step is no bigger than a normal step
    return r

if __name__ == '__main__':
    out = {}
    for kind in ('idle', 'walk'):
        for d in DIRS:
            n = f'{kind}_{d}'; out[n] = check(n)
            print(n, json.dumps({k: out[n][k] for k in ('frames', 'min_edge_margin_px', 'foot_contact_y', 'shoe_band_max_alpha_change', 'identical_neighbour_frames', 'mean_frame_delta', 'loop_seam_delta', 'loop_ok')}))
    json.dump(out, open(f'{ROOT}export/_verification.json', 'w'), indent=1)
