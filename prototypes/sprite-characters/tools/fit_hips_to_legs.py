"""Hips piece kept inside the legs' own outline, on a finished rig (rigs/<dir>.json), any character.

  .venv/bin/python fit_hips_to_legs.py <alexander|mama|milo|...> [dir ...]

Why (review 2026-11-24): in the 3/4 views the hips piece (cut from the turnaround figure) did not line up with the
leg pieces: where it was wider it showed as a square trouser block beside a leg (MAMA also with a hard bottom edge,
it never went through fit_leg_tops), where it was narrower the faded top of a leg showed as a rounded shoulder.
Fixed from the existing hips pixels only:
  1. the hips piece is rendered into reference coords as the rig shows it now (no new art)
  2. below the shirt hem, each row is kept only within the legs' outline at rest: per leg, the column span of its
     upper (opaque) part, carried straight up to the hem; the gap between the legs stays filled above the crotch
  3. where the legs' outline is wider than the hips, the row is extended with that row's own outermost hips pixel
     (edge colour, never a new colour), so a leg's faded top always has trouser cloth behind it
  4. the hips fade out over 3 % of the figure height just below where both legs are opaque: no cut edge anywhere
  5. above the hem, the hips stay only where the shirt is opaque (hidden under it)
Writes validated_parts/<dir>/hips.png, updates rigs/<dir>.json (hips image/position) and rigs/_hips_to_legs.json.
"""
import json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CH = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander'
                       else os.path.join(HERE, '..', 'characters', CH)) + '/'
os.environ['SPRITE_CHAR_ROOT'] = ROOT
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
from rig8 import Rig          # noqa: E402

DIRS = ['front_right', 'back_right', 'back_left', 'front_left']
PAD = 200


def run(d, log):
    rp = f'{ROOT}rigs/{d}.json'; j = json.load(open(rp)); P = j['parts']
    rig = Rig(d, j); ref = j['norm']['ref_size']; W, H = ref[0] + 2 * PAD, ref[1] + 2 * PAD
    FH = j['norm']['height']

    def only(names):
        return np.asarray(rig.render({n: {'opacity': 0} for n in rig.parts if n not in names}, size=(W, H), k=1, ox=PAD, oy=PAD))

    hp = only({'hips'}).copy()
    tor = only({'torso'})[..., 3] > 128
    legs = [n for n in P if n.startswith('leg_')]
    # torso span + hem (lowest torso row in the middle third)
    tcols = np.where(tor.any(0))[0]; mid = tor[:, tcols.min() + (tcols.max() - tcols.min()) // 3: tcols.max() - (tcols.max() - tcols.min()) // 3]
    hem = int(np.where(mid.any(1))[0].max())
    # per leg: opaque top row, and its column span over the upper 15 % of the opaque part
    keep = np.zeros((H, W), bool); opaque_top = []; spans = []
    for n in legs:
        la = only({n})[..., 3]; op = la > 200
        rows = np.where(op.any(1))[0]; t0 = rows.min(); t1 = int(t0 + 0.15 * (rows.max() - t0))
        xs = np.where(op[t0:t1].any(0))[0]; l, r = xs.min(), xs.max()
        keep[t0:t1, l:r + 1] = True
        keep[t1:] |= la[t1:] > 40
        opaque_top.append(t0); spans.append((l, r))
    lo = max(opaque_top); m = int(round(0.03 * FH))
    # hem .. crotch: the waist tapers straight from the shirt hem's width to the legs' outer width (a trouser
    # outline, no square shoulders sticking out under the hem); the gap between the legs stays filled here
    hm = tor[max(0, hem - int(0.02 * FH)):hem + 1].any(0); hc = np.where(hm)[0]
    hl, hr = hc.min(), hc.max(); L = min(s[0] for s in spans); R = max(s[1] for s in spans)
    # outer edge per row: straight lines from the hem corner to every leg outline point below (upper envelope), so a
    # leg's square top corner sticking out past the hem gets a sloped trouser edge instead of a notch
    legm = keep.copy()
    lx = np.full(H, W, float); rx = np.full(H, -1.0)
    for y in range(hem, lo + m + 1):
        xs = np.where(legm[y])[0]
        if len(xs): lx[y], rx[y] = xs.min(), xs.max()
    for y in range(hem, lo + m + 1):
        t = (y - hem) / max(1, lo - hem)
        a0 = hl + (L - hl) * min(1, t); b0 = hr + (R - hr) * min(1, t)
        for y2 in range(max(y, hem + 1), lo + m + 1):
            f = (y - hem) / (y2 - hem)
            if rx[y2] >= 0: b0 = max(b0, hr + (rx[y2] - hr) * f)
            if lx[y2] < W: a0 = min(a0, hl + (lx[y2] - hl) * f)
        keep[y, int(round(a0)):int(round(b0)) + 1] = True     # gap between the legs filled down to lo+m (fading)
    keep[:hem + 1] = tor[:hem + 1]          # above the hem only where the shirt is opaque (never a sliver past it)
    a = hp[..., 3].astype(float)
    before_px = int((a > 0).sum())
    # extend rows (hem .. lo+m) to the leg outline with the row's own outermost hips pixel
    ext = 0
    for y in range(hem - 2, min(H, lo + m)):
        xs = np.where(hp[y, :, 3] > 200)[0]
        if not len(xs): continue
        need = np.where(keep[y] & (hp[y, :, 3] < 200))[0]
        for x in need:
            # a few px in from the hips edge: the outermost pixel is often the dark outline shading
            src = min(xs.min() + 3, xs.max()) if x < xs.min() else max(xs.max() - 3, xs.min()) if x > xs.max() else None
            if src is None: continue
            hp[y, x, :3] = hp[y, src, :3]; hp[y, x, 3] = 255; ext += 1
    a = hp[..., 3].astype(float)
    a[~keep] = 0
    f0, f1 = lo, lo + m
    for y in range(f0, H):
        a[y] *= max(0.0, 1 - (y - f0) / max(1, f1 - f0))
    hp[..., 3] = a.clip(0, 255).astype(np.uint8)
    ys, xs = np.where(hp[..., 3] > 0)
    hips = hp[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(hips).save(f'{ROOT}{j.get("parts_dir", "parts")}/{d}/hips.png')
    hw, hh = hips.shape[1], hips.shape[0]
    old = {k: P['hips'].get(k) for k in ('x', 'y', 'pv', 's', 'sx_fit', 'sy_fit')}
    P['hips'].update(image='hips.png', x=round(xs.min() - PAD + 0.5 * hw, 2), y=round(ys.min() - PAD + 0.15 * hh, 2),
                     pv=[0.5, 0.15], s=1.0, r=0)
    P['hips'].pop('sx_fit', None); P['hips'].pop('sy_fit', None)
    j.setdefault('fit', {})['hips_to_legs'] = 'fit_hips_to_legs.py 2026-11-24: hips kept inside the legs outline, edge-extended, faded below the crotch'
    json.dump(j, open(rp, 'w'), indent=1)
    log[d] = {'hem': hem, 'legs_opaque_top': [int(v) for v in opaque_top], 'px_before': before_px,
              'px_after': int((hp[..., 3] > 0).sum()), 'edge_extended_px': ext, 'hips_before': old}
    print(f'{d:12s} hem {hem} legs opaque from {lo} hips px {before_px} -> {log[d]["px_after"]} (extended {ext})')


if __name__ == '__main__':
    log_p = f'{ROOT}rigs/_hips_to_legs.json'
    log = json.load(open(log_p)) if os.path.exists(log_p) else {}
    for d in sys.argv[2:] or DIRS: run(d, log)
    json.dump(log, open(log_p, 'w'), indent=1)
