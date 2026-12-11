"""Hips + leg tops on a finished animation rig (rigs/<dir>.json), any character. Generalised from fit_mama_legs.py
without its leg move step, so feet, ground contact and stride stay exactly as they are.

  .venv/bin/python fit_leg_tops.py <alexander|mama|...> [dir ...]

Why (Alexander review 2026-11-21): the hips piece from the sheet was a short drum whose bottom faded out, and the leg
pieces started with rounded caps below that fade, so a pale band (background through the fade) and a waistband seam
showed under the shirt in every 3/4 view. Fixed from the artwork itself:
  1. hips re-cut from reference_full: the trousers from under the shirt down to the crotch (and always well below the
     leg tops); the strip hidden by the shirt is filled per column with that column's own first trouser pixel, and
     where a hand covers the trousers in the figure the row is filled with cloth (inpaint)
  1b. the bottom 2.5 x 3.5 % of the figure height of the hips fades out, so its cut edge never shows beside a leg
  1c. below the shirt, each hips row is kept only within the legs' left-right span in that row (+-3 px)
  2. leg tops: both corners curved in (radius 34 % of the width) and the top faded into the hips, so no square or
     rounded cap edge shows over the hips
The sheet's leg cut is kept once as validated_parts/<dir>/_sheet_<image>; re-runs start from it.
Writes validated_parts/<dir>/hips.png + leg images, updates rigs/<dir>.json (hips position) and rigs/_leg_tops.json.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
CH = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander'
                       else os.path.join(HERE, '..', 'characters', CH)) + '/'
# default: the 3/4 views only. Alexander 2026-11-21: in left/right the hand covers the trousers in the figure and the
# re-cut hips poked out behind it; front/back were already clean and the re-cut hips added a faded block at the side.
# Pass directions explicitly to try others.
DIRS = ['front_right', 'back_right', 'back_left', 'front_left']
FILL_GAPS = os.environ.get('LEGTOP_FILL_GAPS') == '1'      # default off: Alexander / MAMA unchanged


def box(p, im):
    """left, top of a part image in reference coords (rigs/ parts are unrotated at rest except 'r')"""
    w, h = im.shape[1] * p['s'], im.shape[0] * p['s']
    return p['x'] - p['pv'][0] * w, p['y'] - p['pv'][1] * h


def run(d, log):
    vp = f'{ROOT}validated_parts/{d}'; rp = f'{ROOT}rigs/{d}.json'
    j = json.load(open(rp)); P = j['parts']
    ref = np.asarray(Image.open(f'{vp}/reference_full.png').convert('RGBA')).astype(int)
    H, W = ref.shape[:2]; FH = j['norm']['height']
    dark = (ref[..., :3].max(-1) < 105) & (np.abs(ref[..., 2] - ref[..., 0]) < 25) & (ref[..., 3] > 200)
    # shirt hem from the torso piece (middle third), in reference coords
    t = P['torso']; T = np.asarray(Image.open(f'{vp}/{t["image"]}').convert('RGBA'))[..., 3] > 128
    ts = t['s']; t_left, t_top = box(t, T)
    rows = np.where(T[:, T.shape[1] // 3: 2 * T.shape[1] // 3].any(1))[0]
    hem = int(round(t_top + rows.max() * ts))
    trou = dark.copy(); trou[:max(0, hem - 2)] = False
    lab, n = nd.label(trou)
    if n == 0: print(d, 'no trousers found'); return
    ar = nd.sum(trou, lab, range(1, n + 1)); trou = lab == 1 + int(np.argmax(ar))
    cols = np.where(trou.any(0))[0]; cx = int((cols.min() + cols.max()) / 2)
    y = hem
    while y < hem + int(0.08 * FH) and not trou[min(H - 1, y), cx - 2:cx + 3].any(): y += 1
    cap = hem + int(0.12 * FH)
    while y < cap and trou[y, cx - 2:cx + 3].any(): y += 1
    apex = y
    legs = [k for k in P if k.startswith('leg_')]
    leg_tops, leg_fade_end = [], []
    for k in legs:
        p = P[k]; src = f'{vp}/_sheet_{p["image"]}'
        if not os.path.exists(src): Image.open(f'{vp}/{p["image"]}').save(src)
        La = np.asarray(Image.open(src))[..., 3] > 128
        lc = np.where(La.any(0))[0]
        top_ref = box(p, La)[1] + np.where(La.any(1))[0].min() * p['s']
        leg_tops.append(top_ref)
        leg_fade_end.append(top_ref + max(6.0, 0.30 * (lc.max() - lc.min())) * p['s'])
    m = int(round(0.035 * FH))
    # hips stay opaque until the leg-top fades are over (else both are see-through there and a light strip shows)
    f0 = int(max(apex - m, max(leg_fade_end) + 1))
    y1 = int(max(apex + m, min(leg_tops) + 2.2 * m, f0 + 1.5 * m))
    y1 = min(y1, H - 1)
    # torso bottom per reference column
    tor_bottom = np.full(W, -1)
    for xc in range(T.shape[1]):
        rr = np.where(T[:, xc])[0]; X = int(round(t_left + xc * ts))
        if len(rr) and 0 <= X < W: tor_bottom[X] = max(tor_bottom[X], int(round(t_top + rr.max() * ts)))
    blk = np.zeros(dark.shape, bool); blk[:y1] = trou[:y1]
    blk = nd.binary_fill_holes(nd.binary_closing(blk, iterations=2))
    hp = np.zeros(ref.shape, np.uint8); hp[blk] = ref[blk]
    lift = int(round(0.04 * FH))
    for xc in np.where(blk.any(0))[0]:
        rr = np.where(blk[:, xc])[0]; f = rr.min()
        if tor_bottom[xc] < 0: continue
        # FILL_GAPS (Milo 2026-11-23): the rig's shirt can end a few px above where the figure's trousers start (the
        # torso piece is not cut from the figure); fill that column too instead of leaving a see-through slit
        if f > tor_bottom[xc] + 2 and not (FILL_GAPS and f - tor_bottom[xc] < 0.05 * FH): continue
        top_fill = max(0, tor_bottom[xc] - lift)
        if top_fill < f: hp[top_fill:f, xc] = ref[min(H - 1, f + 2), xc]
    hm = hp[..., 3] > 0; gaps = np.zeros_like(hm)
    for yy in np.where(hm.any(1))[0]:
        xs_ = np.where(hm[yy])[0]; gaps[yy, xs_.min():xs_.max() + 1] = ~hm[yy, xs_.min():xs_.max() + 1]
    if gaps.any():
        import cv2
        hp[..., :3] = cv2.inpaint(np.ascontiguousarray(hp[..., :3]), (gaps * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA)
        hp[gaps, 3] = 255
    # below the shirt the hips may only show inside the legs' own outline (rest pose, +-3 px): where the figure's
    # trousers are wider than the leg pieces, the faded hips edge read as grey streaks beside the legs
    os.environ['SPRITE_CHAR_ROOT'] = ROOT
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
    from rig8 import Rig
    rg = Rig(d, j)
    for k in legs: rg.ims[k] = Image.open(f'{vp}/_sheet_{P[k]["image"]}').convert('RGBA')     # unfaded sheet cut
    la = np.asarray(rg.render({k: {'opacity': 0} for k in rg.parts if k not in legs}, size=(W, H), k=1, ox=0, oy=0).getchannel('A')) > 40
    rows_l = np.where(la.any(1))[0]
    if len(rows_l):
        # upper legs: the widest span over the top 35 % (the very top row is only the rounded cap)
        top_band = slice(rows_l.min(), int(rows_l.min() + 0.35 * (rows_l.max() - rows_l.min())))
        first = la[top_band].any(0)
        cut = top_band.stop
        for yy in range(hem + 2, y1):
            row = la[yy] if (yy >= cut and la[yy].any()) else first
            xs_ = np.where(row)[0]; keep = np.zeros(W, bool); keep[max(0, xs_.min() - 3):xs_.max() + 4] = True
            hp[yy, ~keep, 3] = 0
    # bottom of the hips fades out under the legs, so its cut edge never shows beside a leg (rest or swinging)
    for yy in range(f0, y1):
        hp[yy, :, 3] = (hp[yy, :, 3] * (1 - (yy - f0) / max(1, y1 - f0))).astype(np.uint8)
    ys, xs = np.where(hp[..., 3] > 0)
    hips = hp[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(hips).save(f'{vp}/hips.png')
    hw, hh = hips.shape[1], hips.shape[0]
    old = {k: P['hips'].get(k) for k in ('x', 'y', 'pv', 's')}
    P['hips'].update(image='hips.png', x=round(xs.min() + 0.5 * hw, 2), y=round(ys.min() + 0.15 * hh, 2), pv=[0.5, 0.15], s=1.0)
    P['hips'].pop('sx_fit', None); P['hips'].pop('sy_fit', None)
    # leg tops: curve the corners in, fade the top into the hips
    for k in legs:
        p = P[k]; im = np.asarray(Image.open(f'{vp}/_sheet_{p["image"]}').convert('RGBA')).astype(np.float32)
        h, w = im.shape[:2]; al = im[..., 3]
        yy, xx = np.mgrid[0:h, 0:w]
        top = np.where((al > 128).any(1))[0][0]
        cc = np.where((al > 128).any(0))[0]; l, r = cc.min(), cc.max()
        R = 0.34 * (r - l)
        for ccx, side in ((l + R, -1), (r - R, 1)):
            band = (side * (xx - ccx) > 0) & (yy < top + R)
            al[band & (np.hypot(xx - ccx, yy - (top + R)) > R)] = 0
        fade_px = max(6.0, 0.30 * (r - l))
        al *= np.clip((yy - top) / fade_px, 0, 1)
        im[..., 3] = al
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f'{vp}/{p["image"]}')
    j.setdefault('fit', {})['leg_tops'] = 'fit_leg_tops.py 2026-11-21: hips re-cut from the figure, leg tops curved + faded'
    json.dump(j, open(rp, 'w'), indent=1)
    log[d] = {'hem': hem, 'crotch_apex': apex, 'hips_rows': [int(ys.min()), int(ys.max())], 'hips_px': [hw, hh],
              'hand_cover_filled_px': int(gaps.sum()), 'hips_before': old}
    print(f'{d:12s} hem {hem} apex {apex} hips rows {ys.min()}-{ys.max()} ({hw}x{hh}) filled {int(gaps.sum())} px')


if __name__ == '__main__':
    log_p = f'{ROOT}rigs/_leg_tops.json'
    log = json.load(open(log_p)) if os.path.exists(log_p) else {}
    for d in sys.argv[2:] or DIRS: run(d, log)
    json.dump(log, open(log_p, 'w'), indent=1)
