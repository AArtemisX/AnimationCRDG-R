"""Legs reach up under the shirt, hips stay behind the legs: no seam at the waist while walking. Any character.

  .venv/bin/python fit_leg_extend.py <alexander|mama|...> [dir ...]      (default: all 8 directions)

Why (review 2026-11-24): the hips piece is static while the legs swing about their hip pivot, and the leg tops were
rounded caps or faded into the hips. So in the walk the hips' side edges showed beside a swinging leg (square steps),
the faded leg top showed as a band, and in MAMA's side views the hips piece carried the figure's black shadow under
the shirt into the gap between the legs.
  1. each leg: its rounded / faded top is cut off at the first row where the leg is (almost) full width, and that
     row (3 px lower, so no edge shading) is repeated straight up until the leg top is 4 % of the figure height above
     the shirt hem - the top is hidden under the shirt (torso is drawn above the legs) even mid-stride. The leg's
     pivot stays at exactly the same place; nothing else of the leg changes. Source = the unfaded sheet cut
     (_sheet_<image>) when it exists.
  2. hips: below the hem only the middle of the legs' span is kept (inset 22 % of the narrower leg's width from each
     outer side), so its edges stay behind the legs in every frame; it only fills the crotch between the legs.
Writes validated_parts/<dir>/<leg images> + hips.png, rigs/<dir>.json (leg pivots) and rigs/_leg_extend.json.
"""
import json, math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CH = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander'
                       else os.path.join(HERE, '..', 'characters', CH)) + '/'
os.environ['SPRITE_CHAR_ROOT'] = ROOT
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
from rig8 import Rig          # noqa: E402
from common import DIRS       # noqa: E402

PAD = 200
ABOVE_HEM = 0.04
INSET = 0.22


def run(d, log):
    rp = f'{ROOT}rigs/{d}.json'; j = json.load(open(rp)); P = j['parts']
    vp = f'{ROOT}{j.get("parts_dir", "parts")}/{d}'
    FH = j['norm']['height']; ref = j['norm']['ref_size']; W, H = ref[0] + 2 * PAD, ref[1] + 2 * PAD
    rig = Rig(d, j)
    only = lambda names: np.asarray(rig.render({n: {'opacity': 0} for n in rig.parts if n not in names}, size=(W, H), k=1, ox=PAD, oy=PAD))
    tor = only({'torso'})[..., 3] > 128
    tc = np.where(tor.any(0))[0]; third = (tc.max() - tc.min()) // 3
    hem = int(np.where(tor[:, tc.min() + third: tc.max() - third].any(1))[0].max()) - PAD   # ref coords
    target = hem - ABOVE_HEM * FH
    from scipy import ndimage as nd
    tor_in = nd.binary_erosion(tor, iterations=max(1, int(round(0.015 * FH))))
    hrow = np.where(tor[max(0, hem + PAD - int(0.02 * FH)):hem + PAD + 1].any(0))[0]
    hem_l, hem_r = hrow.min(), hrow.max()
    legs = [n for n in P if n.startswith('leg_')]
    rec = {'hem': hem}
    for n in legs:
        p = P[n]; src = f'{vp}/_sheet_{p["image"]}'
        if not os.path.exists(src):
            src = f'{vp}/_sheet_{p["image"]}'; Image.open(f'{vp}/{p["image"]}').save(src)   # keep the original once
        im = np.asarray(Image.open(src).convert('RGBA')).copy(); h, w = im.shape[:2]
        op = im[..., 3] > 200; rows = np.where(op.any(1))[0]; t0, t1 = rows.min(), rows.max()
        widths = np.array([np.ptp(np.where(op[y])[0]) + 1 if op[y].any() else 0 for y in range(h)])
        band = slice(t0, int(t0 + 0.3 * (t1 - t0)))
        maxw = widths[band].max(); yf = t0 + int(np.argmax(widths[band] >= 0.92 * maxw))
        s = p['s'] * p.get('sy_fit', 1); c = math.cos(math.radians(p.get('r', 0)))
        piv = p['pv'][1] * h
        top_ref = p['y'] + (yf - piv) * s * c                       # where row yf sits now (rest pose)
        add = max(int(math.ceil((top_ref - target) / (s * c))), 0)
        add = max(add, int(math.ceil(yf - piv)) + 1)                # the new top always above the pivot
        # average of 12 rows below yf+3 (colour per column), so the repeated part has no vertical pinstripes from noise;
        # alpha from the single row yf+3 (keeps its anti-aliased side edges)
        r0 = min(h - 1, yf + 3); blk = im[r0:min(h, r0 + 12)].astype(float)
        wgt = blk[..., 3:4] / 255.0
        row = im[r0].copy()
        row[:, :3] = (np.where(wgt.sum(0) > 0, (blk[..., :3] * wgt).sum(0) / np.maximum(wgt.sum(0), 1e-6), blk[0, :, :3])).clip(0, 255).astype(np.uint8)
        new = np.concatenate([np.repeat(row[None], add, 0), im[yf:]], 0)
        h2 = new.shape[0]
        # the added rows may only exist where they end up hidden: inside the shirt (eroded by the swing margin) or
        # below the hem within the shirt's width - never beside the shirt or over the far arm
        piv2 = piv - yf + add; ang = math.radians(p.get('r', 0)); ca, sa = math.cos(ang), math.sin(ang)
        sx = p['s'] * p.get('sx_fit', 1)
        vv, uu = np.mgrid[0:add, 0:w]
        dx = (uu - p['pv'][0] * w) * sx; dy = (vv - piv2) * s
        X = np.round(p['x'] + dx * ca - dy * sa + PAD).astype(int); Y = np.round(p['y'] + dx * sa + dy * ca + PAD).astype(int)
        X = X.clip(0, W - 1); Y = Y.clip(0, H - 1)
        # below the hem: the leg's own width, except where the leg is wider than the shirt there the outer edge slopes
        # from the hem corner down to the leg's edge at row yf (a trouser outline, no square shoulder)
        lc = np.where(row[:, 3] > 128)[0]; l, r = lc.min(), lc.max()
        Yf = p['y'] + (yf - piv) * s * c + PAD
        Lx = p['x'] + (l - p['pv'][0] * w) * sx + PAD; Rx = p['x'] + (r - p['pv'][0] * w) * sx + PAD
        t = ((Y - (hem + PAD)) / max(1.0, Yf - (hem + PAD))).clip(0, 1)
        lb = np.where(Lx < hem_l, hem_l + (Lx - hem_l) * t, Lx); rb = np.where(Rx > hem_r, hem_r + (Rx - hem_r) * t, Rx)
        # outer top corner around the hem is chamfered (radius 3 % of the figure height), so a swinging leg never shows a
        # square corner under the shirt's edge
        rad = 0.03 * FH; Hm = hem + PAD
        dch = ((Hm + rad - Y) / (2 * rad)).clip(0, 1) * rad
        outer_right = (Lx + Rx) / 2 > (hem_l + hem_r) / 2
        if outer_right: rb = rb - dch
        else: lb = lb + dch
        ok = tor_in[Y, X] | ((Y >= Hm - rad) & (X >= lb - 0.5) & (X <= rb + 0.5) & ((Y >= Hm) | tor[Y, X]))
        new[:add, :, 3] = np.where(ok, new[:add, :, 3], 0)
        Image.fromarray(new).save(f'{vp}/{p["image"]}')
        p['pv'] = [p['pv'][0], round((piv - yf + add) / h2, 5)]
        rec[n] = {'cut_rows': int(yf), 'added_rows': int(add), 'height': [h, h2], 'source': os.path.basename(src)}
    # hips: middle of the legs only, below the hem
    j2 = json.loads(json.dumps(j)); rig = Rig(d, j2)
    only = lambda names: np.asarray(rig.render({n: {'opacity': 0} for n in rig.parts if n not in names}, size=(W, H), k=1, ox=PAD, oy=PAD))
    spans = []
    for n in legs:
        la = only({n})[..., 3] > 200; ys = np.where(la.any(1))[0]
        yy = int(hem + PAD + 0.12 * FH); yy = min(max(yy, ys.min()), ys.max())
        xs = np.where(la[yy])[0]; spans.append((xs.min(), xs.max()))
    L = min(a for a, _ in spans); R = max(b for _, b in spans); ins = INSET * min(b - a for a, b in spans)
    hp = only({'hips'}).copy()
    hp[hem + PAD + 1:, :int(L + ins), 3] = 0; hp[hem + PAD + 1:, int(R - ins) + 1:, 3] = 0
    hp[:hem + PAD + 1][~tor[:hem + PAD + 1]] = 0
    ys, xs = np.where(hp[..., 3] > 0)
    if len(ys):
        hips = hp[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; hw, hh = hips.shape[1], hips.shape[0]
        Image.fromarray(hips).save(f'{vp}/hips.png')
        P['hips'].update(image='hips.png', x=round(xs.min() - PAD + 0.5 * hw, 2), y=round(ys.min() - PAD + 0.15 * hh, 2),
                         pv=[0.5, 0.15], s=1.0, r=0)
        P['hips'].pop('sx_fit', None); P['hips'].pop('sy_fit', None)
        rec['hips_px'] = [hw, hh]
    j.setdefault('fit', {})['leg_extend'] = 'fit_leg_extend.py 2026-11-24: leg tops extended under the shirt, hips kept behind the legs'
    json.dump(j, open(rp, 'w'), indent=1)
    log[d] = rec
    print(d, {k: (v['added_rows'] if isinstance(v, dict) else v) for k, v in rec.items()})


if __name__ == '__main__':
    log_p = f'{ROOT}rigs/_leg_extend.json'
    log = json.load(open(log_p)) if os.path.exists(log_p) else {}
    for d in sys.argv[2:] or DIRS: run(d, log)
    json.dump(log, open(log_p, 'w'), indent=1)
