"""Assembled preview + reference validation for one character (before any rig work).

  .venv/bin/python assemble_preview.py <character_id>

For every direction, each raw cut (validated_parts_raw/<dir>/) is template-matched (colour, masked, no rotation,
scale 0.85-1.15) onto the fit target, then layered in the direction family's z order and compared:
  fit target = the full figure printed above the parts on the same sheet (same scale as the parts);
               a direction can override it in slice_map.json ("fit_target": "turnaround") when that figure is wrong.
Pairs (arms, legs) are placed as a pair: both assignments (as labelled / swapped) are scored, so the preview
reports where each piece actually fits instead of trusting its label.

Writes previews/assembled_<dir>.png  (fit target | assembled | difference x3 | turnaround at the same height)
       previews/assembled_all.png    (the 8 rows)
       qa/reference_validation.json  (scales, positions, pair checks, holes, mean difference)
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
PAD = 30
BG = (128, 128, 128)
RIG = bool(os.environ.get('RIG'))        # RIG=1: assemble the REPAIRED validated_parts and write rigs_v2/<dir>.json
SCALES = np.arange(0.96, 1.041, 0.02) if RIG else np.arange(0.85, 1.151, 0.025)
NEAR_SIDE = {'front_right': -1, 'back_left': -1, 'front_left': 1, 'back_right': 1}   # geometric near side (rig_v2 rule)

# bottom -> top. Front-right rig sheet: hair_back behind head, neck between head and torso, arm_far behind torso,
# arm_near in front of torso, leg_far behind leg_near.
Z = {
    'front':   ['hair_back', 'arm_screen_left', 'arm_screen_right', 'leg_screen_left', 'leg_screen_right', 'hips', 'neck', 'torso', 'head_base', 'hair_front'],
    'back':    ['arm_screen_left', 'arm_screen_right', 'leg_screen_left', 'leg_screen_right', 'hips', 'neck', 'torso', 'hair_front', 'head_base', 'hair_back'],
    'front34': ['hair_back', 'arm_far', 'leg_far', 'leg_near', 'hips', 'neck', 'torso', 'arm_near', 'head_base', 'hair_front'],
    'back34':  ['arm_far', 'leg_far', 'leg_near', 'hips', 'neck', 'torso', 'arm_near', 'hair_front', 'head_base', 'hair_back'],
    'side':    ['arm_far', 'leg_far', 'leg_near', 'hips', 'neck', 'torso', 'arm_near', 'hair_back', 'head_base', 'hair_front'],
}
# search window per part: (centre y as a fraction of figure height, radius fraction)
WIN = {'hair_back': (0.18, 0.16), 'hair_front': (0.16, 0.16), 'head_base': (0.22, 0.14), 'neck': (0.40, 0.08),
       'torso': (0.52, 0.12), 'hips': (0.66, 0.12), 'arm': (0.55, 0.16), 'leg': (0.82, 0.14)}
PAIRS = {'front': [('arm_screen_left', 'arm_screen_right'), ('leg_screen_left', 'leg_screen_right')],
         'back': [('arm_screen_left', 'arm_screen_right'), ('leg_screen_left', 'leg_screen_right')]}
for f in ('front34', 'back34', 'side'):
    PAIRS[f] = [('arm_near', 'arm_far'), ('leg_near', 'leg_far')]


def on_bg(im, size, off):
    c = Image.new('RGBA', size, BG + (255,))
    c.alpha_composite(im, off)
    return c


def match_map(R, part, s, cx, cy, rad):
    im = part.resize((max(2, round(part.width * s)), max(2, round(part.height * s))), Image.LANCZOS)
    a = np.asarray(im.getchannel('A')).astype(np.float32) / 255
    if im.width >= R.shape[1] or im.height >= R.shape[0]:
        return None
    T = np.asarray(im.convert('RGB')).astype(np.float32)
    M = np.repeat((a > 0.5).astype(np.float32)[..., None], 3, 2)
    res = cv2.matchTemplate(R, T, cv2.TM_SQDIFF, mask=M) / max(1, M.sum())
    yy, xx = np.mgrid[0:res.shape[0], 0:res.shape[1]]
    far = (np.abs(xx + im.width / 2 - cx) > rad[0]) | (np.abs(yy + im.height / 2 - cy) > rad[1])
    res = np.where(far | ~np.isfinite(res), np.inf, res).astype(np.float32)
    return res, im.size


def best(R, part, cx, cy, rad, exclude=None):
    """-> (cost, scale, (x, y) top-left, (w, h)). exclude = (x_centre, min_dx): keep away from the partner piece"""
    out = None
    for s in SCALES:
        mm = match_map(R, part, s, cx, cy, rad)
        if mm is None: continue
        res, (w, h) = mm
        if exclude is not None:
            xx = np.arange(res.shape[1])[None, :] + w / 2
            res = np.where(np.abs(xx - exclude[0]) < exclude[1], np.inf, res).astype(np.float32)
        mn, _, loc, _ = cv2.minMaxLoc(res)
        if np.isfinite(mn) and (out is None or mn < out[0]):
            out = (float(mn), float(s), loc, (w, h))
    return out


def composite(parts, ims, order, size):
    C = Image.new('RGBA', size, (0, 0, 0, 0))
    for n in order:
        if n not in parts: continue
        p = parts[n]
        im = ims[n].resize(tuple(p['wh']), Image.LANCZOS)
        C.alpha_composite(im, tuple(p['xy']))
    return C


def refine(parts, ims, order, R, target, H, W, cxf, d=''):
    """composite-level coordinate descent (like Alexander fit_v2): every piece moves/scales while the others stay,
    scored on the whole assembly. Head pieces start centred on the top of the figure (hair hides most of head_base,
    so matching them one by one is unreliable)."""
    Rn = R / 255.0
    hh, ww = R.shape[:2]
    tal = np.pad(np.asarray(target.getchannel('A')) > 128, PAD).astype(np.float32)
    SC = [round(float(s), 3) for s in SCALES]
    pre = {}
    def arr(n, s):
        k = (n, s)
        if k not in pre:
            im = ims[n]; pre[k] = np.asarray(im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS)).astype(np.float32) / 255
        return pre[k]
    st = {n: [p['xy'][0] + p['wh'][0] / 2, p['xy'][1] + p['wh'][1] / 2, min(SC, key=lambda s: abs(s - p['s']))] for n, p in parts.items()}
    a_ = np.asarray(target.getchannel('A')) > 128
    top = np.where(a_.any(1))[0][0]
    head_rows = a_[top:top + int(0.38 * H)]; hx = np.where(head_rows.any(0))[0]
    hcx = PAD + (hx[0] + hx[-1]) / 2
    for n in ('head_base', 'hair_back', 'hair_front'):
        if n in st:
            ih = ims[n].height
            st[n] = [hcx, PAD + top + ih * (0.62 if n == 'head_base' else 0.5), 1.0]
    names = [n for n in order if n in st]
    locked = set()
    HEAD_SKIN = {'left', 'right'}                       # head_base placed on visible skin (side views only)
    HAIR_SHAPE = {'left', 'right', 'back_right'}        # hair placed on the hair silhouette
    if 'head_base' in st and d in (HEAD_SKIN | HAIR_SHAPE):
        # head_base is mostly hidden by hair: place it on the SKIN the figure shows (face / ear / nape), then lock it
        rgb = R.astype(int)
        skin = (rgb[..., 0] > 170) & (rgb[..., 0] - rgb[..., 2] > 35) & (tal > 0)
        skin[PAD + top + int(0.45 * H):] = False
        ys_, xs_ = np.where(skin)
        if len(ys_) > 30 and d in HEAD_SKIN:
            bestc = None
            cx0, cy0, _ = st['head_base']
            for s in SC:
                A = arr('head_base', s); h, w = A.shape[:2]
                for dx in range(-36, 37, 2):
                    for dy in range(-36, 37, 2):
                        x0, y0 = int(round(cx0 + dx - w / 2)), int(round(cy0 + dy - h / 2))
                        hx, hy = xs_ - x0, ys_ - y0
                        inside = (hx >= 0) & (hy >= 0) & (hx < w) & (hy < h)
                        al = np.zeros(len(xs_), np.float32); col = np.zeros((len(xs_), 3), np.float32)
                        al[inside] = A[hy[inside], hx[inside], 3]; col[inside] = A[hy[inside], hx[inside], :3]
                        cover = al > 0.5
                        c = float(np.abs(col[cover] - Rn[ys_[cover], xs_[cover]]).mean()) if cover.any() else 1.0
                        c += 1.0 * float((~cover).mean())          # skin the head does not cover
                        if bestc is None or c < bestc[0]: bestc = (c, cx0 + dx, cy0 + dy, s)
            st['head_base'] = list(bestc[1:]); locked.add('head_base')
        # hair pieces are near-uniform dark masses: place them on the reference's HAIR SILHOUETTE (shape, not colour)
        hair_ref = (rgb.max(-1) < 115) & (tal > 0)
        zone = np.zeros_like(hair_ref); zone[:PAD + top + int(0.45 * H)] = True
        hair_ref &= zone
        hp = [n for n in ('hair_back', 'hair_front') if n in st]
        def hair_cost(state):
            U = np.zeros((hh, ww), np.float32); off = 0.0
            for n in hp:
                cx, cy, s = state[n]; A = arr(n, s); h, w = A.shape[:2]
                x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
                xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + w), min(hh, y0 + h)
                tot = float(A[..., 3].sum())
                if xa < xb and ya < yb:
                    sub = A[ya - y0:yb - y0, xa - x0:xb - x0, 3]
                    U[ya:yb, xa:xb] = np.maximum(U[ya:yb, xa:xb], sub); tot -= float(sub.sum())
                off += tot                                    # alpha pushed off the canvas still counts as error
            # hair over the reference's visible face skin is the worst error (it would hide the face)
            return float(np.abs(U - hair_ref)[zone].mean()) + 2.0 * float((U * skin)[zone].mean()) + off / max(1, zone.sum())
        if hp and hair_ref.sum() > 50:
            hb_ = hair_cost(st)
            for radius, step in ((40, 4), (8, 1)):
                for _ in range(2):
                    for n in hp:
                        cx0, cy0, s0 = st[n]; cand = (hb_, cx0, cy0, s0)
                        for s in SC:
                            for dx in range(-radius, radius + 1, step):
                                for dy in range(-radius, radius + 1, step):
                                    st[n] = [cx0 + dx, cy0 + dy, s]; e = hair_cost(st)
                                    if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s)
                        hb_ = cand[0]; st[n] = list(cand[1:])
            locked.update(hp)
    bg = np.full((hh, ww, 3), np.array(BG) / 255.0, np.float32)
    def comp(state):
        C = bg.copy(); acc = np.zeros((hh, ww), np.float32)
        for n in names:
            cx, cy, s = state[n]; A = arr(n, s); h, w = A.shape[:2]
            x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + w), min(hh, y0 + h)
            if xa >= xb or ya >= yb: continue
            al = A[ya - y0:yb - y0, xa - x0:xb - x0]
            C[ya:yb, xa:xb] = C[ya:yb, xa:xb] * (1 - al[..., 3:]) + al[..., :3] * al[..., 3:]
            acc[ya:yb, xa:xb] = np.maximum(acc[ya:yb, xa:xb], al[..., 3])
        return float(np.abs(C - Rn).mean()) + 0.5 * float((acc * (1 - tal)).mean())
    best = comp(st)
    head = ('hair_back', 'head_base', 'hair_front')
    for radius, step, srange in ((24, 4, 4), (6, 1, 1)):
        for _ in range(2):
            for n in names:
                if n in locked: continue
                cx0, cy0, s0 = st[n]; cand = (best, cx0, cy0, s0)
                r = radius + (12 if n in head and radius > 10 else 0)
                i0 = SC.index(s0)
                for s in SC[max(0, i0 - srange): i0 + srange + 1]:
                    for dx in range(-r, r + 1, step):
                        for dy in range(-r, r + 1, step):
                            st[n] = [cx0 + dx, cy0 + dy, s]; e = comp(st)
                            if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s)
                best = cand[0]; st[n] = list(cand[1:])
    for n in names:
        cx, cy, s = st[n]; A = arr(n, s); h, w = A.shape[:2]
        parts[n].update(xy=[int(round(cx - w / 2)), int(round(cy - h / 2))], wh=[w, h], s=s)
    return best


def write_rig(root, d, fam, parts, ims, sheet_to_out, target):
    """rigs_v2/<dir>.json in Alexander's Rig format: x, y = pivot in reference_full pixels, pv = pivot fraction"""
    import sys as _s
    os.environ.setdefault('SPRITE_CHAR_ROOT', root + '/')
    _s.path.insert(0, os.path.join(PIPE, '..', 'Alexander_8Dir', 'tools'))
    from fit8 import top_pivot
    PIV = {'torso': (0.5, 1.0), 'hips': (0.5, 0.15), 'neck': (0.5, 0.5), 'head_base': (0.5, 0.95), 'hair_front': (0.5, 0.5), 'hair_back': (0.5, 0.5)}
    PAR = {'torso': None, 'hips': 'torso', 'neck': 'torso', 'head_base': 'torso', 'hair_front': 'head_base', 'hair_back': 'head_base',
           'arm_near': 'torso', 'arm_far': 'torso', 'leg_a': None, 'leg_b': None}
    ZZ = {'front': dict(hair_back=0.2, arm_near=0.5, arm_far=0.6, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, head_base=4, hair_front=4.2),
          'front34': dict(hair_back=0.2, arm_far=0.5, arm_near=3.5, leg_a=1.1, leg_b=1.0, hips=0.95, neck=2.9, torso=3, head_base=4, hair_front=4.2),
          'back': dict(arm_near=0.5, arm_far=0.6, leg_a=1, leg_b=1.1, hips=0.95, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
          'back34': dict(arm_far=0.5, arm_near=3.5, leg_a=1.1, leg_b=1.0, hips=0.95, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
          'side': dict(arm_far=0.5, leg_a=1.1, leg_b=1.0, hips=0.95, neck=2.9, torso=3, arm_near=3.5, hair_back=3.95, head_base=4, hair_front=4.2)}[fam]
    out = {}
    for n, p in parts.items():
        on = sheet_to_out[n]; im = ims[n]
        pv = PIV.get(on) or top_pivot(im)
        out[on] = dict(image=on + '.png', s=float(p['s']), x=round(p['xy'][0] - PAD + pv[0] * p['wh'][0], 2),
                       y=round(p['xy'][1] - PAD + pv[1] * p['wh'][1], 2), r=0.0, pv=[round(float(pv[0]), 4), float(pv[1])],
                       z=ZZ[on], parent=PAR[on], source_part=n)
    data = {'direction': d, 'parts_dir': 'validated_parts', 'parts': out, 'norm': {'ref_size': list(target.size)},
            'fit': {'method': 'assemble_preview.py RIG=1 (masked template match + composite coordinate descent, scale 0.96-1.04)'}}
    os.makedirs(f'{root}/rigs_v2', exist_ok=True)
    json.dump(data, open(f'{root}/rigs_v2/{d}.json', 'w'), indent=1)


def main(cid):
    root = os.path.join(PIPE, 'characters', cid)
    raw = os.path.join(root, 'validated_parts_raw')
    sm = json.load(open(os.path.join(root, 'reference', 'slice_map.json')))
    prev = os.path.join(root, 'previews'); qa = os.path.join(root, 'qa')
    os.makedirs(prev, exist_ok=True); os.makedirs(qa, exist_ok=True)
    report = {}
    rows = []
    for d, panel in sm['panels'].items():
        fam = panel['family']
        if RIG:
            src_names = json.load(open(f'{root}/validated_parts/_repairs.json'))['source_names'][d]   # out -> sheet name
            sheet_to_out = {v: k for k, v in src_names.items()}
        sheet_fig = Image.open(f'{raw}/{d}/sheet_figure.png').convert('RGBA')
        turn = Image.open(f'{raw}/{d}/turnaround.png').convert('RGBA')
        turn_s = turn.resize((round(turn.width * sheet_fig.height / turn.height), sheet_fig.height), Image.LANCZOS)
        target_kind = panel.get('fit_target', 'sheet_figure')
        target = turn_s if target_kind == 'turnaround' else sheet_fig
        if RIG:
            target = Image.open(f'{root}/validated_parts/{d}/reference_full.png').convert('RGBA'); target_kind = "reference_full"
        size = (target.width + 2 * PAD, target.height + 2 * PAD)
        tbg = on_bg(target, size, (PAD, PAD))
        R = np.asarray(tbg.convert('RGB')).astype(np.float32)
        H, W = target.height, target.width
        cxf = PAD + W / 2
        if RIG:
            ims = {n: Image.open(f'{root}/validated_parts/{d}/{sheet_to_out[n]}.png').convert('RGBA') for n in Z[fam] if n in sheet_to_out}
        else:
            ims = {n: Image.open(f'{raw}/{d}/{n}.png').convert('RGBA') for n in Z[fam] if os.path.exists(f'{raw}/{d}/{n}.png')}
        parts, info = {}, {'family': fam, 'fit_target': target_kind, 'parts': {}, 'pairs': {}}
        def put(n, b):
            parts[n] = {'xy': [int(b[2][0]), int(b[2][1])], 'wh': [int(b[3][0]), int(b[3][1])], 's': round(b[1], 3), 'cost': round(b[0], 1)}
        for n in ('torso', 'hips', 'neck', 'head_base', 'hair_back', 'hair_front'):
            if n not in ims: continue
            fy, fr = WIN[n]
            b = best(R, ims[n], cxf, PAD + fy * H, (0.35 * W, fr * H))
            if b: put(n, b)
        for a_, b_ in PAIRS[fam]:
            if a_ not in ims or b_ not in ims: continue
            fy, fr = WIN['arm' if a_.startswith('arm') else 'leg']
            rad = (0.55 * W, fr * H)
            opts = []
            # option "as labelled" and "swapped": the first piece searched on its labelled half of the screen
            for tag, first, second in (('labelled', a_, b_), ('swapped', b_, a_)):
                cands = []
                sides = (-1, 1)
                if RIG and d in NEAR_SIDE and a_ == 'arm_near':
                    if tag == 'swapped': continue
                    sides = (NEAR_SIDE[d],)               # the near arm goes on its geometric side
                for side in sides:
                    b1 = best(R, ims[first], cxf + side * 0.25 * W, PAD + fy * H, (0.25 * W, fr * H))
                    if not b1: continue
                    c1 = b1[2][0] + b1[3][0] / 2
                    b2 = best(R, ims[second], cxf - side * 0.25 * W, PAD + fy * H, (0.30 * W, fr * H), exclude=(c1, 0.12 * W))
                    if b2: cands.append((b1[0] + b2[0], side, b1, b2))
                if cands: opts.append((tag, first, second, min(cands, key=lambda c: c[0])))
            # pairs are judged on screen position, near/far is judged later from the z test
            bestopt = min(opts, key=lambda o: o[3][0])
            tag, first, second, (cost, side, b1, b2) = bestopt
            put(first, b1); put(second, b2)
            pos = {}
            for n in (a_, b_):
                p = parts[n]; pos[n] = 'screen_left' if p['xy'][0] + p['wh'][0] / 2 < cxf else 'screen_right'
            info['pairs'][f'{a_}+{b_}'] = {'screen_position': pos, 'costs': {o[0]: round(o[3][0], 1) for o in opts}}
        refine(parts, ims, Z[fam], R, target, H, W, cxf, d)
        # near/far by layering: with the near piece on top the assembly must match better than with them swapped
        for a_, b_ in PAIRS[fam]:
            if a_ not in parts or b_ not in parts or fam in ('front', 'back'): continue
            errs = {}
            for tag, order in (('near_on_top', Z[fam]), ('far_on_top', [b_ if n == a_ else a_ if n == b_ else n for n in Z[fam]])):
                C = composite(parts, ims, order, size)
                A = np.asarray(on_bg(C, size, (0, 0)).convert('RGB')).astype(np.float32)
                errs[tag] = round(float(np.abs(A - R).mean()), 3)
            info['pairs'][f'{a_}+{b_}']['layer_test'] = errs
        if RIG:
            write_rig(root, d, fam, parts, ims, sheet_to_out, target)
        C = composite(parts, ims, Z[fam], size)
        A = on_bg(C, size, (0, 0))
        An = np.asarray(A.convert('RGB')).astype(np.float32)
        tal = np.pad(np.asarray(target.getchannel('A')) > 128, PAD)
        cal = np.asarray(C.getchannel('A')) > 64
        union = tal | cal
        info['mean_diff'] = round(float(np.abs(An - R)[union].mean()), 2)
        bands = {'head': (0.0, 0.38), 'neck': (0.36, 0.44), 'torso_arms': (0.42, 0.66), 'hips': (0.60, 0.72), 'legs': (0.70, 1.0)}
        hole = tal & ~cal; extra = cal & ~tal
        info['holes_px'] = {k: int(hole[PAD + int(H * a):PAD + int(H * b)].sum()) for k, (a, b) in bands.items()}
        info['extra_px'] = {k: int(extra[PAD + int(H * a):PAD + int(H * b)].sum()) for k, (a, b) in bands.items()}
        info['parts'] = parts
        report[d] = info
        diff = Image.fromarray(np.clip(np.abs(An - R) * 3, 0, 255).astype(np.uint8))
        tb = on_bg(turn_s, (turn_s.width + 2 * PAD, size[1]), (PAD, PAD))
        row = Image.new('RGB', (size[0] * 3 + tb.width, size[1] + 18), (40, 40, 48))
        row.paste(tbg.convert('RGB'), (0, 18)); row.paste(A.convert('RGB'), (size[0], 18)); row.paste(diff, (size[0] * 2, 18)); row.paste(tb.convert('RGB'), (size[0] * 3, 18))
        dr = ImageDraw.Draw(row)
        dr.text((4, 3), f'{d} target={target_kind}', fill=(255, 255, 0)); dr.text((size[0] + 4, 3), 'assembled', fill=(255, 255, 0))
        dr.text((size[0] * 2 + 4, 3), f'diff x3 ({info["mean_diff"]})', fill=(255, 255, 0)); dr.text((size[0] * 3 + 4, 3), 'turnaround', fill=(255, 255, 0))
        row.save(f'{prev}/{"rigfit" if RIG else "assembled"}_{d}.png'); rows.append(row)
        print(f'{d:12s} diff {info["mean_diff"]:6.2f} holes {info["holes_px"]} pairs ' +
              ' | '.join(f"{k}: {v['screen_position']} {v['costs']} {v.get('layer_test', '')}" for k, v in info['pairs'].items()))
    W = max(r.width for r in rows)
    o = Image.new('RGB', (W * 2, max(r.height for r in rows) * 4), (40, 40, 48))
    for k, r in enumerate(rows):
        o.paste(r, ((k % 2) * W, (k // 2) * r.height))
    o.save(f'{prev}/{"rigfit" if RIG else "assembled"}_all.png')
    json.dump(report, open(f'{qa}/{"rig_fit" if RIG else "reference_validation"}.json', 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'mama')
