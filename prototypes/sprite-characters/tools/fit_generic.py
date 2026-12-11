"""Generic copy of Alexander_8Dir/tools/fit_v2.py for the nine-character pipeline (Alexander's file is untouched).
Run with SPRITE_CHAR_ROOT=<characters/<id>/> SPRITE_CHAR_ID=<id>. Changes from fit_v2:
  * the torso search centre comes from the torso piece's own colour (fit_v2 looked for Alexander's maroon shirt);
  * in 3/4 views arm_near is searched only on its geometric side of the torso
    (front_right / back_left -> screen-left, front_left / back_right -> screen-right; same rule rig_v2 documents),
    and the piece is tried as drawn and flipped (plain arm pieces only) - the lower error wins and is logged;
  * the comparison image is previews/fit_<dir>.png (assemble_preview.py owns assembled_<dir>.png)."""
import sys as _sys, os as _os0
_sys.path.insert(0, _os0.path.join(_os0.path.dirname(_os0.path.abspath(__file__)), '..', '..', 'Alexander_8Dir', 'tools'))

import sys, json, os, itertools
import os as _os
import numpy as np
from PIL import Image
from common import ROOT, DIRS
from rig8 import Rig
from fit8 import match, on_bg, err, descend, top_pivot, PAD, BG

P_DIR = _os.environ.get('PARTS', 'validated_parts')
TAG = _os.environ.get('TAG', '')            # '_before' -> rigs_v2_before/, previews/assembled_before_<dir>.png
# README_NEW_ART rule 1: parts are cut from the full figure, so they must fit at ~1:1. Searching only 0.9-1.1
# tests that rule directly: if a part only fits far outside this range it was not drawn at the figure's scale.
SCALES = np.arange(0.96, 1.041, 0.02)   # parts are drawn ~1:1 with the sheet figure (head group fits at 1.0); limbs are partly hidden in the figure, so a free scale always shrinks them
FAMILY = {'front': 'front', 'back': 'back', 'left': 'side', 'right': 'side',
          'front_right': 'front34', 'front_left': 'front34', 'back_right': 'back34', 'back_left': 'back34'}
Z = {   # bottom -> top
    'front':   dict(hair_back=0.2, arm_near=0.5, arm_far=0.6, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, head_base=4, hair_front=4.2),
    'front34': dict(hair_back=0.2, arm_far=0.5, arm_near=0.6, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, head_base=4, hair_front=4.2),
    'back':    dict(arm_near=0.5, arm_far=0.6, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
    'back34':  dict(arm_far=0.5, arm_near=0.6, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
    'side':    dict(arm_far=0.5, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, arm_near=3.5, hair_back=3.95, head_base=4, hair_front=4.2),
}
FLIP_OK = {'front_left', 'back_left'}   # arm pieces without the sleeve patch (never flip a one-sided detail)
NEAR_SIDE = {'front_right': -1, 'back_left': -1, 'front_left': 1, 'back_right': 1}
PIVOT = {'torso': (0.5, 1.0), 'hips': (0.5, 0.15), 'neck': (0.5, 0.5), 'head_base': (0.5, 0.95),
         'hair_front': (0.5, 0.5), 'hair_back': (0.5, 0.5)}
PARENT = {'torso': None, 'hips': 'torso', 'neck': 'torso', 'head_base': 'torso', 'hair_front': 'head_base',
          'hair_back': 'head_base', 'arm_near': 'torso', 'arm_far': 'torso', 'leg_a': None, 'leg_b': None}

def fit(d):
    ref = Image.open(f'{ROOT}{P_DIR}/{d}/reference_full.png').convert('RGBA')
    ref_bg = on_bg(ref, (ref.width + 2 * PAD, ref.height + 2 * PAD), (PAD, PAD))
    R = np.asarray(ref_bg.convert('RGB')).astype(np.float32)
    fam = FAMILY[d]
    names = [n for n in Z[fam] if os.path.exists(f'{ROOT}{P_DIR}/{d}/{n}.png')]
    parts = {}
    ims = {n: Image.open(f'{ROOT}{P_DIR}/{d}/{n}.png').convert('RGBA') for n in names}
    ims_orig = dict(ims); flips = {}
    def place(n, s, r, loc, tw, th):
        im = ims[n]; pv = top_pivot(im) if n not in PIVOT else PIVOT[n]
        w, h = im.width * s, im.height * s
        cx, cy = loc[0] + tw / 2 - PAD, loc[1] + th / 2 - PAD
        a = np.radians(r); dx, dy = (pv[0] - 0.5) * w, (pv[1] - 0.5) * h
        return dict(image=n + '.png', s=float(s), x=float(cx + dx * np.cos(a) - dy * np.sin(a)),
                    y=float(cy + dx * np.sin(a) + dy * np.cos(a)), r=float(r), pv=[round(float(pv[0]), 4), pv[1]],
                    z=Z[fam][n], parent=PARENT[n])
    def bbox(n):
        p = parts[n]; im = ims[n]; w, h = im.width * p['s'], im.height * p['s']
        x0 = p['x'] - p['pv'][0] * w; y0 = p['y'] - p['pv'][1] * h
        return x0 + PAD, y0 + PAD, w, h
    # 1. torso anywhere, 2. everything else in a window that makes anatomical sense
    # torso: search only around the shirt of the full figure (maroon fabric), so a plain repaired shirt cannot drift
    rf = np.asarray(ref.convert('RGBA')).astype(int); r0, g0, b0 = rf[..., 0], rf[..., 1], rf[..., 2]
    tq = np.asarray(ims['torso']).astype(int); tc = np.median(tq[tq[..., 3] > 200][:, :3], 0)
    shirt = (np.abs(rf[..., :3] - tc).max(-1) < 22) & (rf[..., 3] > 200)
    sy, sx = np.where(shirt)
    mn, s_, r_, loc, (tw, th) = match(ref_bg, ims['torso'], SCALES, [0], center=(sx.mean() + PAD, sy.mean() + PAD), radius=0.08 * ref.height)
    parts['torso'] = place('torso', s_, r_, loc, tw, th)
    tx, ty, tw_, th_ = bbox('torso')
    Hf = ref.height
    win = {'neck': ((tx + tw_ / 2, ty), 0.35 * tw_), 'hips': ((tx + tw_ / 2, ty + th_), 0.45 * th_),
           'arm_near': ((tx + tw_ / 2, ty + th_ * 0.6), 0.75 * tw_), 'arm_far': ((tx + tw_ / 2, ty + th_ * 0.6), 0.75 * tw_),
           'leg_a': ((tx + tw_ / 2, PAD + Hf * 0.78), 0.30 * Hf), 'leg_b': ((tx + tw_ / 2, PAD + Hf * 0.78), 0.30 * Hf)}
    # hips sit just under the shirt hem; in side views the torso piece has an arm drawn in, so use the shirt's
    # own lowest row near its centre rather than the bbox bottom
    ta = np.asarray(ims['torso'].getchannel('A')) > 128
    mid = ta[:, ta.shape[1] // 3: 2 * ta.shape[1] // 3]
    hem = ty + (np.where(mid.any(1))[0][-1] if fam != 'side' else int(ta.shape[0] * 0.62)) * parts['torso']['s']
    win['hips'] = ((tx + tw_ / 2, hem), 0.18 * th_)
    order_fit = [n for n in names if n not in ('torso', 'head_base', 'hair_front', 'hair_back', 'arm_far')] + (['arm_far'] if 'arm_far' in names else [])
    for n in order_fit:
        if n == 'arm_far' and fam == 'side':
            # generated far arm: same shoulder as the near arm, a little toward the back, hidden behind the torso
            nx_, ny_, nw_, nh_ = bbox('arm_near'); facing = 1 if d == 'right' else -1
            im = ims['arm_far']; p = dict(place('arm_far', 1.0, 0, (0, 0), im.width, im.height))
            pn = parts['arm_near']
            p.update(x=pn['x'] - facing * 0.12 * tw_, y=pn['y'] + 2, s=pn['s'], r=pn['r'], match=0.0)
            parts['arm_far'] = p; continue
        if n == 'arm_far' and fam in ('front34', 'back34'):
            # far arm in 3/4: mostly hidden, on the opposite side of the torso from the near arm
            nx_, ny_, nw_, nh_ = bbox('arm_near'); tcx = tx + tw_ / 2
            win['arm_far'] = ((tcx - (nx_ + nw_ / 2 - tcx) * 0.8, ny_ + nh_ / 2), 0.22 * tw_)
        rots = [0] if n in PIVOT else [-6, -3, 0, 3, 6]
        c, rad = win[n]
        if n == 'arm_near' and d in NEAR_SIDE:
            c = (tx + tw_ / 2 + NEAR_SIDE[d] * 0.45 * tw_, c[1]); rad = 0.35 * tw_
            tries = []
            for flip in ((False, True) if d in FLIP_OK else (False,)):
                im_ = ims_orig['arm_near'].transpose(Image.FLIP_LEFT_RIGHT) if flip else ims_orig['arm_near']
                tries.append((match(ref_bg, im_, SCALES, rots, center=c, radius=rad), flip, im_))
            (mn, s_, r_, loc, (tw2, th2)), flip, ims['arm_near'] = min(tries, key=lambda t: t[0][0])
            flips['arm_near'] = {'flipped': flip, 'cost_as_drawn': round(float(tries[0][0][0]), 1), 'cost_flipped': round(float(tries[1][0][0]), 1) if len(tries) > 1 else None}
        else:
            mn, s_, r_, loc, (tw2, th2) = match(ref_bg, ims[n], SCALES, rots, center=c, radius=rad)
        parts[n] = place(n, s_, r_, loc, tw2, th2); parts[n]['match'] = round(float(mn), 1)
    # 3. head group: start on the neck / top of the figure, then exhaustive local search per piece
    nx, ny, nw, nh = bbox('neck')
    a_ = np.asarray(ref.getchannel('A')) > 128; top_y = np.where(a_.any(1))[0][0]
    head_rows = a_[top_y:int(ny - PAD)]; hx = np.where(head_rows.any(0))[0]; hcx = (hx[0] + hx[-1]) / 2 + PAD
    starts = {'head_base': (nx + nw / 2, ny + nh * 0.3 - ims['head_base'].height * 0.5),
              'hair_back': (hcx, PAD + top_y + ims['hair_back'].height * 0.5),
              'hair_front': (hcx, PAD + top_y + ims['hair_front'].height * 0.5)}
    HG = [n for n in ('hair_back', 'head_base', 'hair_front') if n in names]
    st = {n: [starts[n][0], starts[n][1], 1.0] for n in HG}
    for n in HG: parts[n] = dict(image=n + '.png', s=1.0, x=0, y=0, r=0, pv=list(PIVOT[n]), z=Z[fam][n], parent=PARENT[n])
    base = Rig(d, {'direction': d, 'parts_dir': P_DIR, 'parts': {k: v for k, v in parts.items() if k not in HG}, 'norm': {}})
    B = np.asarray(base.render({}, size=ref_bg.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,)).convert('RGB')).astype(np.float32) / 255
    neck_y = int(ny + nh)
    Rn = R[:neck_y] / 255; Bn = B[:neck_y]
    A_ref = np.pad(a_, PAD)[:neck_y]
    HS = [0.92, 0.96, 1.0, 1.04, 1.08]
    pre = {n: {s: np.asarray(ims[n].resize((round(ims[n].width * s), round(ims[n].height * s)), Image.LANCZOS)).astype(np.float32) / 255 for s in HS} for n in HG}
    order = sorted(HG, key=lambda n: Z[fam][n])
    Hh, Ww = Rn.shape[:2]
    def comp():
        C = Bn.copy(); acc = np.zeros((Hh, Ww), np.float32)
        for n in order:
            cx, cy, s = st[n]; A = pre[n][s]; h, w = A.shape[:2]
            x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(Ww, x0 + w), min(Hh, y0 + h)
            if xa >= xb or ya >= yb: continue
            al = A[ya - y0:yb - y0, xa - x0:xb - x0]
            C[ya:yb, xa:xb] = C[ya:yb, xa:xb] * (1 - al[..., 3:]) + al[..., :3] * al[..., 3:]
            acc[ya:yb, xa:xb] = np.maximum(acc[ya:yb, xa:xb], al[..., 3])
        return float(np.abs(C - Rn).mean()) + 0.5 * float((acc * ~A_ref).mean())
    best = comp()
    for radius, step in ((30, 3), (8, 1)):
        for _ in range(2):
            for n in HG:
                cx0, cy0, s0 = st[n]; cand = (best, cx0, cy0, s0)
                for s in HS:
                    for dx in range(-radius, radius + 1, step):
                        for dy in range(-radius, radius + 1, step):
                            st[n] = [cx0 + dx, cy0 + dy, s]; e = comp()
                            if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s)
                best = cand[0]; st[n] = list(cand[1:])
    for n in HG:
        cx, cy, s = st[n]; im = ims[n]; p = parts[n]; p['s'] = s
        p['x'] = cx - PAD + (p['pv'][0] - 0.5) * im.width * s; p['y'] = cy - PAD + (p['pv'][1] - 0.5) * im.height * s
    data = {'direction': d, 'parts_dir': P_DIR, 'parts': parts, 'norm': {'ref_size': list(ref.size)}}
    rig = Rig(d, data)
    e0 = err(rig, ref_bg, R)
    # legs: which one is in front decides itself
    for za, zb in ((1, 1.1), (1.1, 1)):
        pass
    best = None
    for za, zb in ((1, 1.1), (1.1, 1)):
        parts['leg_a']['z'], parts['leg_b']['z'] = za, zb; e = err(rig, ref_bg, R)
        if best is None or e < best[0]: best = (e, za, zb)
    parts['leg_a']['z'], parts['leg_b']['z'] = best[1], best[2]
    steps = [('x', 3), ('y', 3), ('x', 1), ('y', 1), ('s', 0.01), ('r', 1)]
    e1 = descend(rig, parts, names, ref_bg, R, steps, rounds=2, keys_skip_r=tuple(PIVOT))
    for n in parts:
        for k in ('x', 'y', 's', 'r'): parts[n][k] = round(parts[n][k], 3)
    data['fit'] = {'initial_error': round(e0, 3), 'final_error': round(e1, 3), 'arm_near_flip_test': flips}
    if flips.get('arm_near', {}).get('flipped'):
        ims['arm_near'].save(f'{ROOT}{P_DIR}/{d}/arm_near.png')     # the rig reads the file: store the orientation that fits
        rp = f'{ROOT}{P_DIR}/_repairs.json'
        if _os.path.exists(rp):
            R_ = json.load(open(rp)); R_['repairs'].setdefault(d, {}).setdefault('arm_near', []).append(
                f"flipped horizontally by fit: drawn like the opposite-side arm (cost {flips['arm_near']['cost_as_drawn']} as drawn vs {flips['arm_near']['cost_flipped']} flipped on its near side)")
            json.dump(R_, open(rp, 'w'), indent=1)
    os.makedirs(f'{ROOT}rigs_v2{TAG}', exist_ok=True); os.makedirs(f'{ROOT}previews', exist_ok=True)
    json.dump(data, open(f'{ROOT}rigs_v2{TAG}/{d}.json', 'w'), indent=1)
    out = rig.render({}, size=ref_bg.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,))
    diff = Image.fromarray(np.clip(np.abs(np.asarray(out.convert('RGB')).astype(int) - R.astype(int)) * 3, 0, 255).astype(np.uint8))
    cmp = Image.new('RGBA', (ref_bg.width * 3, ref_bg.height)); cmp.paste(ref_bg, (0, 0)); cmp.paste(out, (ref_bg.width, 0)); cmp.paste(diff, (ref_bg.width * 2, 0))
    cmp.save(f'{ROOT}previews/fit{TAG}_{d}.png')
    print(d, data['fit'], {n: (round(parts[n]['s'], 2), parts[n].get('match', 0)) for n in names})

if __name__ == '__main__':
    for d in (sys.argv[1:] or DIRS): fit(d)
