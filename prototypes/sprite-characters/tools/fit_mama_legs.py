"""Fit MAMA's leg pieces to the full figure's trouser silhouette (one direction at a time).

  .venv/bin/python fit_mama_legs.py front

Why: the sheet's leg pieces are straight blocks; on the full figure the trousers taper and the legs sit a little
closer together, so the rig showed extra cloth outside the legs, a gap at the crotch and square leg tops over the hips.
All three are fixed from the artwork itself (nothing invented):
  1. each leg is moved (dx, dy) and tilted (+-4 deg about its top pivot) to best cover the figure's trousers
  2. hips are re-cut from the full figure, now down to the crotch apex + 12 px (where the two legs separate)
  3. leg tops are curved in at the inner and outer corners and their top 18 px fade into the hips (same cloth),
     so no square edge shows over the hips
Writes validated_parts/<dir>/leg_a.png, leg_b.png, hips.png, updates rigs_v2/<dir>.json and _repairs.json,
and previews/<dir>_legs_fit.png (before | after | after with differences: magenta = missing, cyan = extra).
"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'mama')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
os.environ.setdefault('SPRITE_CHAR_ROOT', ROOT + '/')
from rig8 import Rig   # noqa: E402

PAD = 40


def render_alpha(j, d, names=None):
    rig = Rig(d, j)
    ref = j['norm']['ref_size']
    pose = {n: {'opacity': 0} for n in rig.parts if names is not None and n not in names}
    im = rig.render(pose, size=(ref[0] + 2 * PAD, ref[1] + 2 * PAD), k=1, ox=PAD, oy=PAD)
    return im


def main(d):
    vp = os.path.join(ROOT, 'validated_parts', d)
    rp = os.path.join(ROOT, 'rigs_v2', f'{d}.json')
    j = json.load(open(rp)); P = j['parts']
    before = json.loads(json.dumps(j))
    ref = np.asarray(Image.open(f'{vp}/reference_full.png').convert('RGBA')).astype(int)
    H, W = ref.shape[:2]
    fig_a = np.pad(ref[..., 3] > 128, PAD)
    dark = (ref[..., :3].max(-1) < 95) & (np.abs(ref[..., 2] - ref[..., 0]) < 20) & (ref[..., 3] > 200)
    # shirt hem = bottom of the torso piece (middle third) in reference coords
    T = np.asarray(Image.open(f'{vp}/torso.png'))[..., 3] > 128
    t = P['torso']; tw, th = T.shape[1], T.shape[0]
    t_left, t_top = t['x'] - t['pv'][0] * tw, t['y'] - t['pv'][1] * th
    hem = int(round(t_top + np.where(T[:, tw // 3: 2 * tw // 3].any(1))[0].max()))
    # trousers below the hem; crotch apex = last row where the trousers are joined at the centre column
    trou = dark.copy(); trou[:hem - 2] = False
    lab, n = nd.label(trou); ar = nd.sum(trou, lab, range(1, n + 1)); trou = lab == 1 + int(np.argmax(ar))
    cols = np.where(trou.any(0))[0]; cx = int((cols.min() + cols.max()) / 2)
    y = hem
    while y < hem + 30 and not trou[y, cx - 2:cx + 3].any(): y += 1     # the hem / buttons may sit on the centre column
    cap = hem + int(0.12 * H)              # side views: the legs overlap all the way down, so cap the crotch depth
    while y < cap and trou[y, cx - 2:cx + 3].any(): y += 1
    apex = y
    print(f'{d}: hem {hem}, crotch apex {apex}, centre x {cx}')
    # 2. hips from the figure: from under the shirt down to apex + 34 (behind the legs, so it never shows as shorts).
    #    The shirt hem curves up at the sides, so the hidden strip is filled PER COLUMN: each column repeats its own
    #    first visible trouser pixel upward to 14 px above the torso's bottom in that column (vertical, under the shirt)
    leg_tops = []
    for leg in ('leg_a', 'leg_b'):
        p = P[leg]; src = f'{vp}/_sheet_{p["image"]}'
        La = np.asarray(Image.open(src if os.path.exists(src) else f'{vp}/{p["image"]}'))[..., 3] > 128
        leg_tops.append(p['y'] - p['pv'][1] * La.shape[0] + np.where(La.any(1))[0].min())
    y1 = int(max(apex + 34, min(leg_tops) + 34))          # always reach well under the leg tops
    tor_bottom = np.full(W, -1)
    for xcol in range(T.shape[1]):
        rr = np.where(T[:, xcol])[0]
        X = int(round(t_left + xcol))
        if len(rr) and 0 <= X < W: tor_bottom[X] = int(round(t_top + rr.max()))
    blk = np.zeros(dark.shape, bool); blk[:y1] = trou[:y1]
    blk = nd.binary_fill_holes(nd.binary_closing(blk, iterations=2))
    hp = np.zeros(ref.shape, np.uint8); hp[blk] = ref[blk]
    y0 = hem
    for xcol in np.where(blk.any(0))[0]:
        rr = np.where(blk[:, xcol])[0]; f = rr.min()
        if tor_bottom[xcol] < 0 or f > tor_bottom[xcol] + 2: continue      # this column is not under the shirt
        top_fill = max(0, tor_bottom[xcol] - 14)
        if top_fill < f:
            hp[top_fill:f, xcol] = ref[min(H - 1, f + 2), xcol]
            y0 = min(y0, top_fill)
    # holes where a hand / arm covers the trousers in the full figure: fill each row's span with plain cloth
    hm = hp[..., 3] > 0; gaps = np.zeros_like(hm)
    for yy in np.where(hm.any(1))[0]:
        xs_ = np.where(hm[yy])[0]; gaps[yy, xs_.min():xs_.max() + 1] = ~hm[yy, xs_.min():xs_.max() + 1]
    if gaps.any():
        import cv2
        rgb = np.ascontiguousarray(hp[..., :3]); fill = gaps | ~hm
        hp[..., :3] = cv2.inpaint(rgb, (gaps * 255).astype(np.uint8), 7, cv2.INPAINT_TELEA)
        hp[gaps, 3] = 255
        print(f'  hips: {int(gaps.sum())} px covered by a hand/arm in the figure filled with cloth')
    ys, xs = np.where(hp[..., 3] > 0)
    hips = hp[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(hips).save(f'{vp}/hips.png')
    hw, hh = hips.shape[1], hips.shape[0]
    P['hips'].update(x=round(xs.min() + 0.5 * hw, 2), y=round(ys.min() + 0.15 * hh, 2), pv=[0.5, 0.15], s=1.0)
    # 3. leg tops: curve the corners in and fade the top into the hips
    for leg in ('leg_a', 'leg_b'):
        p = P[leg]
        src = f'{vp}/_sheet_{p["image"]}'
        if not os.path.exists(src): Image.open(f'{vp}/{p["image"]}').save(src)      # keep the sheet cut once
        im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
        h, w = im.shape[:2]
        al = im[..., 3]
        yy, xx = np.mgrid[0:h, 0:w]
        top = np.where((al > 128).any(1))[0][0]
        cols_ = np.where((al > 128).any(0))[0]; l, r = cols_.min(), cols_.max()
        R_ = 0.34 * (r - l)                                 # corner radius
        for (ccx, side) in ((l + R_, -1), (r - R_, 1)):
            inside_band = (side * (xx - ccx) > 0) & (yy < top + R_)
            dist = np.hypot(xx - ccx, yy - (top + R_))
            al[inside_band & (dist > R_)] = 0
        fade = np.clip((yy - top) / 28.0, 0, 1)
        al *= fade
        im[..., 3] = al
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f'{vp}/{p["image"]}')
    # 1. fit each leg (dx, dy, tilt) to the figure trousers below the apex - 10
    arms = np.asarray(render_alpha(j, d, ['arm_near', 'arm_far']).getchannel('A')) > 64
    target = fig_a & ~nd.binary_dilation(arms, iterations=3)
    zone = np.zeros_like(target); zone[PAD + apex - 10:] = True
    zone &= ~nd.binary_dilation(arms, iterations=3)
    def cost(jj):
        a = np.asarray(render_alpha(jj, d, ['leg_a', 'leg_b']).getchannel('A')) > 128
        return int(((a ^ target) & zone).sum())
    best = cost(j)
    for leg in ('leg_a', 'leg_b'):
        p = P[leg]; x0, y0_, r0 = p['x'], p['y'], p.get('r', 0)
        for step in (4, 2, 1):
            improved = True
            while improved:
                improved = False
                for dx, dy, dr in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (0, 0, 1), (0, 0, -1)):
                    ny = y0_ + dy
                    if abs(ny - before['parts'][leg]['y']) > 10: continue      # feet stay on the ground line
                    p['x'], p['y'], p['r'] = x0 + dx, ny, max(-4, min(4, r0 + dr))
                    c = cost(j)
                    if c < best:
                        best, x0, y0_, r0 = c, p['x'], p['y'], p['r']; improved = True
                p['x'], p['y'], p['r'] = x0, y0_, r0
        print(f'  {leg}: x {round(x0 - before["parts"][leg]["x"], 1):+} y {round(y0_ - before["parts"][leg]["y"], 1):+} tilt {r0}')
    j['fit']['legs'] = 'fit_mama_legs.py: legs moved/tilted onto the figure trousers, hips re-cut to the crotch apex, leg tops curved + faded'
    json.dump(j, open(rp, 'w'), indent=1)
    # report + preview
    def diff_img(jj):
        im = render_alpha(jj, d)
        a = np.asarray(im.getchannel('A')) > 64
        hole, extra = fig_a & ~a, a & ~fig_a
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
        v = np.asarray(bg.convert('RGB')).copy(); v[hole] = [255, 0, 255]; v[extra & ~hole] = [0, 255, 255]
        band = slice(PAD + hem - 20, PAD + H)
        return bg.convert('RGB'), Image.fromarray(v), int(hole[band].sum()), int(extra[band].sum())
    _, vb, hb_, eb_ = diff_img(before)
    ia, va, ha_, ea_ = diff_img(j)
    print(f'  lower body: missing {hb_} -> {ha_} px, extra {eb_} -> {ea_} px')
    crop = (0, PAD + hem - 120, ia.width, ia.height)
    o = Image.new('RGB', ((crop[2] - crop[0]) * 3, crop[3] - crop[1]))
    for i, im in enumerate((vb, ia, va)): o.paste(im.crop(crop), (i * (crop[2] - crop[0]), 0))
    o.save(os.path.join(ROOT, 'previews', f'{d}_legs_fit.png'))
    import fcntl
    rpj = os.path.join(ROOT, 'validated_parts', '_repairs.json')
    lockf = open(rpj + '.lock', 'w'); fcntl.flock(lockf, fcntl.LOCK_EX)
    R = json.load(open(rpj))
    R['repairs'][d]['legs_fit'] = [f'hips re-cut from the figure rows {y0}-{y1} (hem {hem}, crotch apex {apex})',
                                   'leg tops curved in at both corners (radius 34% of width) and faded over 28 px into the hips',
                                   f'legs moved/tilted onto the figure trousers: lower-body missing {hb_}->{ha_} px, extra {eb_}->{ea_} px']
    json.dump(R, open(rpj, 'w'), indent=1)
    fcntl.flock(lockf, fcntl.LOCK_UN)


if __name__ == '__main__':
    for d in sys.argv[1:] or ['front']: main(d)
