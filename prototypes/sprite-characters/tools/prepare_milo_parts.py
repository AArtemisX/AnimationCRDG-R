"""Milo, step 1: the 8 accepted per-direction parts sheets -> colour-normalised raw cuts.

  .venv/bin/python prepare_milo_parts.py [dir ...]

Sheets are listed in characters/milo/character.json (reference_sheets.parts_<dir>, spec section 31).
Per direction:
  1. alpha cleaned (< 40 -> 0 dust, > 235 -> 255); every object found from the alpha
  2. objects named by their own pixels/shape, never by order on the sheet:
       figure = tallest object; glasses = mostly neutral black; heads = round + mostly skin (open vs closed by the
       round black eye dots); hair = round + mostly dark (the larger one is hair_back in every view - checked by the
       fit in step 2 and by eye); legs = tall + dark/white; torso = mostly cream shirt; arms = tall + skin + cream cuff
     arms and legs are kept as an unlabelled pair here: near/far (or screen side) is decided in step 2 by where each
     piece fits on the full figure
  3. colour normalised to the FRONT sheet per colour group (hair, shirt, trousers, skin): per-channel mean/std
     transfer measured on the full figures, applied with soft group weights to the figure and every piece of that
     sheet (same mapping), so turning the character does not make the hair jump 12-18 levels. Nothing is repainted;
     black (glasses, eyes), white shoes and everything else keep their pixels.
Writes validated_parts/<dir>/_raw/<piece>.png, validated_parts/<dir>/reference_full.png, qa/colour_normalise.json,
qa/parts_identify.json.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'milo')
DIRS = ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']
CFG = json.load(open(os.path.join(ROOT, 'character.json')))
GROUPS = ('hair', 'shirt', 'trousers', 'skin')


def sheet_path(d):
    return os.path.join(ROOT, CFG['reference_sheets'][f'parts_{d}'])


def load(d):
    a = np.asarray(Image.open(sheet_path(d)).convert('RGBA')).astype(np.float32)
    al = a[..., 3]; al[al < 40] = 0; al[al > 235] = 255
    a[al == 0, :3] = 0
    return a


def classes(a):
    """per-pixel colour class: 0 bg, 1 shirt (cream), 2 dark (hair or trousers), 3 skin, 4 white, 5 black, 6 other"""
    r, g, b, al = (a[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
    c = np.full(al.shape, 6, np.uint8)
    c[(mx < 135) & (r - b >= 6)] = 2
    c[(mx < 75) & (r - b < 6)] = 5
    c[(r > 170) & (r - g >= 38) & (r - b > 50)] = 3
    c[(r > 185) & (g > 165) & (r - g < 38) & (r - b >= 22) & (r - b < 75)] = 1
    c[(mn > 185) & (mx - mn < 28)] = 4
    c[al < 128] = 0
    return c


def objects(a):
    m = a[..., 3] > 100
    lab, n = nd.label(m); ar = nd.sum(m, lab, range(1, n + 1))
    out = []
    for k in range(n):
        if ar[k] < 1500: continue
        ys, xs = np.where(lab == k + 1)
        out.append(dict(box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], area=int(ar[k]), label=k + 1))
    return out, lab


def crop(a, lab, o, pad=3):
    x0, y0, x1, y1 = o['box']
    ya, xa = max(0, y0 - pad), max(0, x0 - pad)
    sub = a[ya:y1 + pad + 1, xa:x1 + pad + 1].copy()
    keep = nd.binary_dilation(lab[ya:y1 + pad + 1, xa:x1 + pad + 1] == o['label'], iterations=2)
    sub[~keep] = 0
    ys, xs = np.where(sub[..., 3] > 0)
    return sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1], (xa + int(xs.min()), ya + int(ys.min()))


def eye_dots(a):
    """round black eye dots (open eyes) of a head piece"""
    c = classes(a); dark = (c == 5) | ((c == 2) & (a[..., :3].max(-1) < 60))
    lab, n = nd.label(dark); out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        bl = lab[sl] == i; h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 120 < bl.sum() < 5000 and 0.8 * w <= h <= 2.2 * w:
            m = np.zeros(dark.shape, bool); m[sl] = bl; out.append(m)
    return out


def identify(d, a, objs, lab):
    fig = max(objs, key=lambda o: o['box'][3] - o['box'][1])
    names, info = {'figure': fig}, {}
    heads, hair, legs, arms, torso, glasses = [], [], [], [], [], []
    for o in objs:
        if o is fig: continue
        sub, _ = crop(a, lab, o)
        c = classes(sub); n = max(1, int((c > 0).sum()))
        fr = {k: float((c == v).sum()) / n for k, v in (('shirt', 1), ('dark', 2), ('skin', 3), ('white', 4), ('black', 5))}
        w = o['box'][2] - o['box'][0] + 1; h = o['box'][3] - o['box'][1] + 1; asp = h / w
        o['fr'] = {k: round(v, 3) for k, v in fr.items()}; o['aspect'] = round(asp, 2)
        if (fr['black'] > 0.45 or fr['dark'] + fr['black'] > 0.6) and o['area'] < 15000: glasses.append(o)   # back_right temple is dark grey
        elif asp > 1.6 and fr['dark'] + fr['white'] > 0.6: legs.append(o)
        elif asp > 1.5 and fr['skin'] > 0.3: arms.append(o)
        elif fr['shirt'] > 0.55: torso.append(o)
        elif fr['skin'] > 0.45 and asp < 1.5: heads.append(o)
        elif fr['dark'] > 0.6 and asp < 1.5: hair.append(o)
        else: info.setdefault('unclassified', []).append(o['box'])
    assert len(torso) == 1 and len(legs) == 2 and len(arms) == 2 and len(hair) == 2 and 1 <= len(heads) <= 2, \
        (d, len(torso), len(legs), len(arms), len(hair), len(heads))
    names['torso'] = torso[0]
    hair = sorted(hair, key=lambda o: -o['area'])
    names['hair_back'], names['hair_front'] = hair
    names['limb_arm_1'], names['limb_arm_2'] = sorted(arms, key=lambda o: o['box'][0])
    names['limb_leg_1'], names['limb_leg_2'] = sorted(legs, key=lambda o: o['box'][0])
    if glasses: names['glasses'] = max(glasses, key=lambda o: o['area'])
    eyes = {id(o): len(eye_dots(crop(a, lab, o)[0])) for o in heads}
    if len(heads) == 2:
        hb = max(heads, key=lambda o: eyes[id(o)]); ec = [o for o in heads if o is not hb][0]
        assert eyes[id(hb)] >= 1 and eyes[id(ec)] == 0, (d, eyes)
        names['head_base'], names['eyes_closed_head'] = hb, ec
    else:
        names['head_base'] = heads[0]
    for k, o in names.items():
        info[k] = {kk: o.get(kk) for kk in ('box', 'area', 'fr', 'aspect')}
        if k in ('head_base', 'eyes_closed_head'): info[k]['eye_dots'] = eyes[id(o)]
    return names, info


def group_masks(a, kind, shirt_top=None):
    """soft weight per colour group for a piece (kind = figure / hair / head / leg / arm / torso / glasses)"""
    c = classes(a)
    dark = c == 2
    m = {g: np.zeros(c.shape, bool) for g in GROUPS}
    m['shirt'] = c == 1; m['skin'] = c == 3
    if kind == 'figure':
        yy = np.arange(c.shape[0])[:, None]
        m['hair'] = dark & (yy < shirt_top); m['trousers'] = dark & (yy >= shirt_top)
    elif kind in ('hair', 'head'): m['hair'] = dark
    elif kind == 'leg': m['trousers'] = dark
    return m


def shirt_top_of(fig):
    c = classes(fig); rows = (c == 1).sum(1)
    return int(np.where(rows > 0.15 * rows.max())[0][0])


def stats(a, mask):
    px = a[mask][:, :3]
    return px.mean(0), px.std(0) + 1e-3, np.median(px, 0)


def apply(a, kind, tf, shirt_top=None):
    """per-group per-channel affine transfer, blended with soft (blurred) group weights"""
    m = group_masks(a, kind, shirt_top)
    out = a.copy(); rgb = a[..., :3]
    acc = np.zeros(a.shape[:2], np.float32); res = np.zeros_like(rgb)
    for g in GROUPS:
        if g not in tf or not m[g].any(): continue
        w = nd.gaussian_filter(m[g].astype(np.float32), 1.0) * (a[..., 3] > 0)
        k, mu_s, mu_d = np.array(tf[g]['k']), np.array(tf[g]['mu_src']), np.array(tf[g]['mu_dst'])
        res += w[..., None] * ((rgb - mu_s) * k + mu_d); acc += w
    acc = np.clip(acc, 0, 1)
    out[..., :3] = rgb * (1 - acc[..., None]) + res
    out[..., :3] = out[..., :3].clip(0, 255)
    return out


def front_ref():
    a = load('front'); objs, lab = objects(a); names, _ = identify('front', a, objs, lab)
    fig, _ = crop(a, lab, names['figure'], pad=2)
    st = shirt_top_of(fig); m = group_masks(fig, 'figure', st)
    return {g: stats(fig, m[g]) for g in GROUPS}


def run(d, FR, report, ident):
    a = load(d); objs, lab = objects(a)
    names, info = identify(d, a, objs, lab)
    ident[d] = info
    fig, _ = crop(a, lab, names['figure'], pad=2)
    st = shirt_top_of(fig); m = group_masks(fig, 'figure', st)
    tf, rep = {}, {}
    for g in GROUPS:
        mu, sd, med = stats(fig, m[g]); mu_d, sd_d, med_d = FR[g]
        k = np.clip(sd_d / sd, 0.85, 1.15) if d != 'front' else np.ones(3)
        mu_dst = mu_d if d != 'front' else mu
        tf[g] = {'k': k.round(4).tolist(), 'mu_src': mu.round(2).tolist(), 'mu_dst': np.asarray(mu_dst).round(2).tolist()}
        rep[g] = {'median_before': med.round(1).tolist(), 'front_median': med_d.round(1).tolist()}
    fig_n = apply(fig, 'figure', tf, st)
    m2 = group_masks(fig_n, 'figure', st)
    for g in GROUPS: rep[g]['median_after'] = np.median(fig_n[m2[g]][:, :3], 0).round(1).tolist()
    report[d] = {'shirt_top_row': st, 'transfer': tf, 'groups': rep}
    out = os.path.join(ROOT, 'validated_parts', d); raw = os.path.join(out, '_raw'); os.makedirs(raw, exist_ok=True)
    for f in os.listdir(raw): os.remove(os.path.join(raw, f))
    Image.fromarray(fig_n.astype(np.uint8)).save(f'{out}/reference_full.png')
    Image.fromarray(fig.astype(np.uint8)).save(f'{raw}/_reference_full_before_colour.png')
    kind = {'hair_back': 'hair', 'hair_front': 'hair', 'head_base': 'head', 'eyes_closed_head': 'head', 'torso': 'torso',
            'glasses': 'glasses', 'limb_arm_1': 'arm', 'limb_arm_2': 'arm', 'limb_leg_1': 'leg', 'limb_leg_2': 'leg'}
    sheet_xy = {}
    for n, o in names.items():
        if n == 'figure': continue
        p, xy = crop(a, lab, o)
        Image.fromarray(apply(p, kind[n], tf).astype(np.uint8)).save(f'{raw}/{n}.png')
        sheet_xy[n] = xy
    _, fxy = crop(a, lab, names['figure'], pad=2)
    sheet_xy['figure'] = fxy
    json.dump({'sheet': CFG['reference_sheets'][f'parts_{d}'], 'sheet_xy': sheet_xy}, open(f'{raw}/_cuts.json', 'w'), indent=1)
    print(f'{d:12s} pieces {sorted(k for k in names if k != "figure")}')
    for g in GROUPS: print(f'    {g:9s} {rep[g]["median_before"]} -> {rep[g]["median_after"]}  (front {rep[g]["front_median"]})')


if __name__ == '__main__':
    FR = front_ref()
    rp = os.path.join(ROOT, 'qa', 'colour_normalise.json'); ip = os.path.join(ROOT, 'qa', 'parts_identify.json')
    report = json.load(open(rp)) if os.path.exists(rp) else {}
    ident = json.load(open(ip)) if os.path.exists(ip) else {}
    for d in sys.argv[1:] or DIRS: run(d, FR, report, ident)
    json.dump(report, open(rp, 'w'), indent=1); json.dump(ident, open(ip, 'w'), indent=1)
