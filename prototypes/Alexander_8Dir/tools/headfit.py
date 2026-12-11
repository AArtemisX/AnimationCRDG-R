"""Exhaustive local search for the head group (head_base, hair_back, hair_front) on top of the fitted body.
Greedy descent drifts here because the three pieces hide each other; a grid search per piece does not."""
import sys, json, itertools
import numpy as np
from PIL import Image
from common import ROOT, DIRS
from rig8 import Rig
from fit8 import ref_image, on_bg, PAD, BG
from fit_init import INIT, HEAD_TIGHT

HEADG = ['hair_back', 'head_base', 'hair_front']
SCALES = [0.86, 0.90, 0.94, 0.98, 1.02, 1.06, 1.10]
SIL_W = {'front_right': 0.6, 'front_left': 0.1}

def arr(im): return np.asarray(im).astype(np.float32) / 255.0

def fit_head(d):
    data = json.load(open(f'{ROOT}rigs/{d}.json')); P = data['parts']
    ref = ref_image(d)
    ref_bg = on_bg(ref, (ref.width + 2 * PAD, ref.height + 2 * PAD), (PAD, PAD))
    # body-only render as the base layer
    rig = Rig(d, data)
    body_pose = {n: {'opacity': 0} for n in HEADG}
    base_lo = rig.render({**body_pose, **{n: {'opacity': 0} for n in P if n not in HEADG and P[n]['z'] >= 4}}, size=ref_bg.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,))
    base_hi = rig.render({**{n: {'opacity': 0} for n in P}, **{n: {} for n in P if n not in HEADG and P[n]['z'] >= 4}}, size=ref_bg.size, k=1, ox=PAD, oy=PAD)
    t = P['torso']; neck = int(PAD + t['y'] - rig.ims['torso'].height * t['s'] * 0.80)
    R = arr(ref_bg.convert('RGB'))[:neck]
    B = arr(base_lo.convert('RGB'))[:neck]
    pieces = {n: {s: arr(rig.ims[n].resize((round(rig.ims[n].width * s), round(rig.ims[n].height * s)), Image.LANCZOS)) for s in SCALES} for n in HEADG}
    init = INIT.get(d)
    state = {}
    for n in HEADG:
        im = rig.ims[n]; p = P[n]
        if init: cx, cy = init[n][0] + PAD, init[n][1] + PAD
        else: cx = PAD + p['x'] + (0.5 - p['pv'][0]) * im.width * p['s']; cy = PAD + p['y'] + (0.5 - p['pv'][1]) * im.height * p['s']
        state[n] = [cx, cy, min(SCALES, key=lambda s: abs(s - p['s']))]
    H, W = R.shape[:2]
    REF_A = np.pad(np.asarray(ref.getchannel('A')), PAD)[:neck] > 40          # reference outline (bool)
    OUT_W = SIL_W.get(d, 0.0)
    def comp(order):
        C = B.copy(); Aacc = np.zeros(C.shape[:2], np.float32)
        for n in order:
            cx, cy, s = state[n]; A = pieces[n][s]; h, w = A.shape[:2]
            x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
            if xa >= xb or ya >= yb: continue
            a = A[ya - y0:yb - y0, xa - x0:xb - x0]
            C[ya:yb, xa:xb] = C[ya:yb, xa:xb] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
            Aacc[ya:yb, xa:xb] = np.maximum(Aacc[ya:yb, xa:xb], a[..., 3])
        e = float(np.abs(C - R).mean())
        if OUT_W: e += OUT_W * float((Aacc * (~REF_A)).mean())     # hair sticking out past the reference outline
        return e
    orders = list(itertools.permutations(HEADG))
    order = ['hair_back', 'head_base', 'hair_front']
    if d in ('back', 'back_right', 'back_left'):
        # seen from behind the fringe piece sits under the head and the back-hair mass covers both
        orders = [('hair_front', 'head_base', 'hair_back')]; order = list(orders[0])
    else:
        orders = [o for o in orders if o[0] != 'head_base' or d in ('left', 'right')]
    best = comp(order)
    for radius, step in (((8, 2), (3, 1)) if d in HEAD_TIGHT else ((24, 3), (8, 1), (3, 1))):
        for _ in range(2):
            for n in HEADG:
                cx0, cy0, s0 = state[n]; cand = (best, cx0, cy0, s0)
                for s in SCALES:
                    for dx in range(-radius, radius + 1, step):
                        for dy in range(-radius, radius + 1, step):
                            state[n] = [cx0 + dx, cy0 + dy, s]
                            e = comp(order)
                            if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s)
                best, state[n] = cand[0], list(cand[1:])
            scored = sorted((comp(list(o)), o) for o in orders)
            best, order = scored[0][0], list(scored[0][1])
    # write back as rig parameters (pivot coordinates, ref space)
    zmap = dict(zip(order, (3.9, 4.0, 4.1)))
    # head group goes above the torso; a piece that should sit behind the head/body goes below the torso only if it is first
    for n in HEADG:
        cx, cy, s = state[n]; im = rig.ims[n]; p = P[n]
        p['s'] = s; p['r'] = 0
        p['x'] = round(cx - PAD + (p['pv'][0] - 0.5) * im.width * s, 2)
        p['y'] = round(cy - PAD + (p['pv'][1] - 0.5) * im.height * s, 2)
        p['z'] = zmap[n]
    if order[0] == 'hair_back' and d in ('front', 'front_right', 'front_left'):
        P['hair_back']['z'] = 0.2       # back hair sits behind the shoulders in front views
    data['fit']['head_error'] = round(best, 3); data['fit']['head_order'] = order
    json.dump(data, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    rig = Rig(d, data)
    out = rig.render({}, size=ref_bg.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,))
    cmp = Image.new('RGBA', (ref_bg.width * 3, ref_bg.height)); cmp.paste(ref_bg, (0, 0)); cmp.paste(out, (ref_bg.width, 0))
    diff = Image.fromarray(np.clip(np.abs(np.asarray(out.convert('RGB')).astype(int) - np.asarray(ref_bg.convert('RGB')).astype(int)) * 3, 0, 255).astype(np.uint8))
    cmp.paste(diff, (ref_bg.width * 2, 0)); cmp.save(f'{ROOT}rigs/_fit/{d}.png')
    print(d, 'head err', round(best, 3), order)

if __name__ == '__main__':
    for d in (sys.argv[1:] or DIRS): fit_head(d)
