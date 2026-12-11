"""Fit each direction's parts onto that direction's reference figure (template match + joint refinement).
Writes rigs/<dir>.json. Usage: fit8.py [dir ...]"""
import sys, json, os, itertools, math
import numpy as np, cv2
from PIL import Image, ImageOps
from common import ROOT, DIRS, FACE_VISIBLE
from rig8 import Rig
from fit_init import INIT

PAD = 40
BG = (128, 128, 128)

def ref_image(d):
    if d == 'right':      # its own full figure is a duplicate left view -> use the mirrored left figure as layout guide
        return ImageOps.mirror(Image.open(f'{ROOT}parts/left/reference_full.png').convert('RGBA'))
    return Image.open(f'{ROOT}parts/{d}/reference_full.png').convert('RGBA')

def on_bg(im, size=None, off=(0, 0)):
    c = Image.new('RGBA', size or im.size, BG + (255,)); c.alpha_composite(im, off); return c

def top_pivot(im, frac=0.06):
    a = np.asarray(im.getchannel('A')) > 128
    ys = np.where(a.any(1))[0]; band = a[ys[0]:ys[0] + max(3, int(len(ys) * 0.10))]
    xs = np.where(band.any(0))[0]
    return ((xs[0] + xs[-1]) / 2 / im.width, frac)

def match(ref_bg, part, scales, rots, center=None, radius=None):
    best = None
    R = np.asarray(ref_bg.convert('RGB')).astype(np.float32)
    for s in scales:
        for r in rots:
            im = part.resize((max(2, round(part.width * s)), max(2, round(part.height * s))), Image.LANCZOS)
            if r: im = im.rotate(-r, resample=Image.BICUBIC, expand=True)
            a = np.asarray(im.getchannel('A')).astype(np.float32) / 255
            if im.width >= R.shape[1] or im.height >= R.shape[0]: continue
            T = np.asarray(im.convert('RGB')).astype(np.float32)
            M = np.repeat((a > 0.5).astype(np.float32)[..., None], 3, 2)
            res = cv2.matchTemplate(R, T, cv2.TM_SQDIFF, mask=M) / max(1, M.sum())
            if center is not None:
                yy, xx = np.mgrid[0:res.shape[0], 0:res.shape[1]]
                far = (np.abs(xx + im.width / 2 - center[0]) > radius) | (np.abs(yy + im.height / 2 - center[1]) > radius)
                res = np.where(far, np.inf, res).astype(np.float32)
            mn, _, loc, _ = cv2.minMaxLoc(res)
            if best is None or mn < best[0]:
                best = (mn, s, r, loc, im.size)
    return best

def err(rig, ref_bg, R, y0=0, y1=None):
    out = rig.render({}, size=ref_bg.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,))
    A = np.asarray(out.convert('RGB')).astype(np.float32)
    return float(np.abs(A[y0:y1] - R[y0:y1]).mean())

BODY = ['leg_left', 'leg_right', 'torso', 'arm_left', 'arm_right']
HEADG = ['head_base', 'hair_back', 'hair_front']

def descend(rig, parts, names, ref_bg, R, steps, rounds=3, y0=0, y1=None, keys_skip_r=()):
    cur = err(rig, ref_bg, R, y0, y1)
    for _ in range(rounds):
        before = cur
        for key, st in steps:
            for n in names:
                if key == 'r' and n in keys_skip_r: continue
                for sgn in (1, -1):
                    moved = 0
                    while moved < 40:
                        parts[n][key] += sgn * st
                        e = err(rig, ref_bg, R, y0, y1)
                        if e < cur - 1e-4: cur = e; moved += 1
                        else: parts[n][key] -= sgn * st; break
        if before - cur < 0.01: break
    return cur

def fit(d):
    ref = ref_image(d)
    ref_bg = on_bg(ref, (ref.width + 2 * PAD, ref.height + 2 * PAD), (PAD, PAD))
    R = np.asarray(ref_bg.convert('RGB')).astype(np.float32)
    names = BODY + HEADG
    ims = {n: Image.open(f'{ROOT}parts/{d}/{n}.png').convert('RGBA') for n in names}
    a_ = np.asarray(ref.getchannel('A')) > 128; ys_, xs_ = np.where(a_)
    Hf = ys_.max() - ys_.min(); bot = ys_.max(); fr_ = a_[bot - 12:bot + 1]; fxs = np.where(fr_.any(0))[0]; fx0 = (fxs[0] + fxs[-1]) / 2
    prior = None
    if d != 'front' and os.path.exists(f'{ROOT}rigs/front.json'):
        fj = json.load(open(f'{ROOT}rigs/front.json')); fn = fj['norm']
        prior = {}
        for n, p in fj['parts'].items():
            if n not in names: continue
            im0 = Image.open(f'{ROOT}parts/front/{n}.png')
            cxn = (p['x'] + (0.5 - p['pv'][0]) * im0.width * p['s'] - fn['foot_x']) / fn['height']
            cyn = (p['y'] + (0.5 - p['pv'][1]) * im0.height * p['s'] - fn['foot_y']) / fn['height']
            if d in ('left', 'right') and (n.startswith('arm') or n.startswith('leg')): cxn *= 0.15
            elif d != 'back' and (n.startswith('arm') or n.startswith('leg')): cxn *= 0.75
            prior[n] = (PAD + fx0 + cxn * Hf, PAD + bot + cyn * Hf)
    parts = {}
    rots = [-6, -3, 0, 3, 6]
    for n in names:
        scales = np.arange(0.80, 1.42, 0.04) if n == 'torso' else np.arange(0.84, 1.24, 0.04)
        kw = {} if prior is None else dict(center=prior[n], radius=0.10 * Hf)
        if d in INIT:
            # local search (small radius) around the hand-placed centre
            c0 = INIT[d][n]
            mn, s, r, loc, (tw, th) = match(ref_bg, ims[n], scales, [0] if n in HEADG or n == 'torso' else rots,
                                            center=(c0[0] + PAD, c0[1] + PAD), radius=0.05 * Hf)
        else:
            mn, s, r, loc, (tw, th) = match(ref_bg, ims[n], scales, [0] if n in HEADG or n == 'torso' else rots, **kw)
        pv = top_pivot(ims[n]) if n.startswith(('leg', 'arm')) else {'torso': (0.5, 1.0), 'head_base': (0.5, 0.95), 'hair_back': (0.5, 0.5), 'hair_front': (0.5, 0.5)}[n]
        w, h = ims[n].width * s, ims[n].height * s
        cx, cy = loc[0] + tw / 2 - PAD, loc[1] + th / 2 - PAD
        a = math.radians(r); dxp, dyp = (pv[0] - 0.5) * w, (pv[1] - 0.5) * h
        x = cx + dxp * math.cos(a) - dyp * math.sin(a); y = cy + dxp * math.sin(a) + dyp * math.cos(a)
        parts[n] = dict(image=n + '.png', s=float(s), x=float(x), y=float(y), r=float(r), pv=[round(float(pv[0]), 4), pv[1]])
    par = {'torso': None, 'leg_left': None, 'leg_right': None, 'head_base': 'torso', 'hair_front': 'head_base',
           'hair_back': 'head_base', 'arm_left': 'torso', 'arm_right': 'torso'}
    for n in parts: parts[n]['parent'] = par[n]
    data = {'direction': d, 'parts': parts, 'norm': {}}
    rig = Rig(d, data)
    zopts = {'arm_left': (0.5, 3.5), 'arm_right': (0.6, 3.6), 'hair_back': (0.2, 5.0), 'hair_front': (0.1, 6.0)}
    def set_z(combo):
        al, ar, hb, hf, lg = combo
        parts['arm_left']['z'] = al; parts['arm_right']['z'] = ar; parts['hair_back']['z'] = hb; parts['hair_front']['z'] = hf
        parts['torso']['z'] = 3; parts['head_base']['z'] = 4
        parts['leg_left']['z'], parts['leg_right']['z'] = (1, 2) if lg == 'LR' else (2, 1)
    combos = list(itertools.product(zopts['arm_left'], zopts['arm_right'], zopts['hair_back'], zopts['hair_front'], ('LR', 'RL')))
    def best_z():
        scored = []
        for c in combos:
            set_z(c); scored.append((err(rig, ref_bg, R), c))
        scored.sort(); set_z(scored[0][1]); return scored[0][0]
    e0 = best_z()
    coarse = [('x', 6), ('y', 6), ('s', 0.04), ('x', 2), ('y', 2), ('s', 0.015), ('r', 2)]
    fine = [('x', 1), ('y', 1), ('s', 0.006), ('r', 0.7)]
    # stage 1: body only, head group hidden, error below the shoulders
    for n in HEADG: parts[n]['op'] = 0
    t = parts['torso']; neck = int(PAD + t['y'] - ims['torso'].height * t['s'] * 0.92)
    descend(rig, parts, BODY, ref_bg, R, coarse, y0=neck)
    for n in HEADG: parts[n].pop('op')
    best_z()
    # stage 2: head group on top of the fixed body
    descend(rig, parts, HEADG, ref_bg, R, coarse, keys_skip_r=HEADG)
    best_z()
    # stage 3: everything, fine steps
    cur = descend(rig, parts, names, ref_bg, R, coarse + fine, keys_skip_r=('torso',) + tuple(HEADG))
    cur = min(cur, best_z())
    a = np.asarray(ref.getchannel('A')) > 128
    ys, xs = np.where(a)
    bottom = ys.max(); fx = np.where(a[bottom - 12:bottom + 1].any(0))[0]
    data['norm'] = {'height': int(ys.max() - ys.min()), 'foot_x': float((fx[0] + fx[-1]) / 2), 'foot_y': float(bottom), 'ref_size': list(ref.size)}
    data['fit'] = {'initial_error': round(e0, 3), 'final_error': round(cur, 3)}
    for n in parts:
        for k_ in ('x', 'y'): parts[n][k_] = round(parts[n][k_], 2)
        parts[n]['s'] = round(parts[n]['s'], 4); parts[n]['r'] = round(parts[n]['r'], 2)
    os.makedirs(f'{ROOT}rigs/_fit', exist_ok=True)
    json.dump(data, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    out = rig.render({}, size=ref_bg.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,))
    cmp = Image.new('RGBA', (ref_bg.width * 3, ref_bg.height)); cmp.paste(ref_bg, (0, 0)); cmp.paste(out, (ref_bg.width, 0))
    diff = Image.fromarray(np.clip(np.abs(np.asarray(out.convert('RGB')).astype(int) - R.astype(int)) * 3, 0, 255).astype(np.uint8))
    cmp.paste(diff, (ref_bg.width * 2, 0)); cmp.save(f'{ROOT}rigs/_fit/{d}.png')
    print(d, data['fit'], {n: parts[n]['z'] for n in parts})

if __name__ == '__main__':
    for d in (sys.argv[1:] or DIRS): fit(d)
