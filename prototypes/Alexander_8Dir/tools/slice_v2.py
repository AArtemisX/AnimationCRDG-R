"""Cut the v2 sheets (source_v2/) into validated_parts/<direction>/ using the README_NEW_ART names.

Classification inside each panel (no fixed pixel boxes, so a regenerated sheet with the same layout still works):
  reference_full = largest piece
  head_base / hair_front / hair_back = the three big pieces in the top row, left to right
  neck = small (< 800 px) roughly square piece
  arms = tall narrow pieces (h/w > 1.5, area < 3500); in 3/4 panels the bigger one is arm_near
  legs = tall pieces (h > 30% of panel); a single very wide tall piece is two touching legs and is split
  hips = wide piece below the torso; torso = the largest remaining piece; eyes_closed_face = round leftover (3/4 sheet)
  eyelid marks = tiny dark strokes next to the head (cardinal sheet)
Panel facing was checked by eye (see QA_Report_v2.md): the cardinal sheet's RIGHT panel parts are drawn facing
LEFT, so they are mirrored here (that torso carries no emblem, so nothing one-sided flips)."""
import json, os
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
from common import ROOT

SRC = ROOT + 'source_v2/'
OUT = ROOT + 'validated_parts_raw/'      # untouched cuts; repair_v2.py writes validated_parts/
PANELS = {
    'front':       ('parts_sheet_cardinal', 0, 0, False),
    'left':        ('parts_sheet_cardinal', 1, 0, False),
    'back':        ('parts_sheet_cardinal', 0, 1, False),
    'right':       ('parts_sheet_cardinal', 1, 1, True),     # parts face left -> mirror (full figure already faces right)
    'front_right': ('parts_sheet_diagonal', 0, 0, False),
    'back_right':  ('parts_sheet_diagonal', 1, 0, False),
    'back_left':   ('parts_sheet_diagonal', 0, 1, False),
    'front_left':  ('parts_sheet_diagonal', 1, 1, False),
}

def matte(a, full):
    core = nd.binary_erosion(full, iterations=1)
    band = nd.binary_dilation(full, iterations=2) & ~core
    d = (255 - a[..., :3]).max(-1).astype(np.float32)
    alpha = np.zeros(d.shape, np.float32); alpha[core] = 1
    alpha[band] = np.clip((d[band] - 4) / 26.0, 0, 1)
    alpha *= a[..., 3] / 255.0
    rgb = a[..., :3].astype(np.float32)
    inner = nd.binary_erosion(full, iterations=2)
    if inner.any():
        _, (iy, ix) = nd.distance_transform_edt(~inner, return_indices=True)
        edge = ~inner & (alpha > 0); rgb[edge] = rgb[iy[edge], ix[edge]]
    alpha = alpha ** 1.6
    ys, xs = np.where(alpha > 0.01)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return Image.fromarray(np.dstack([rgb, alpha * 255])[y0:y1, x0:x1].round().astype(np.uint8)), (int(x0), int(y0))

def split_legs(mask):
    """two touching legs -> two masks, cut at the column with the least coverage in the middle half"""
    cols = mask.sum(0); xs = np.where(cols > 0)[0]; x0, x1 = xs[0], xs[-1]
    mid = slice(x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4)
    cut = mid.start + int(np.argmin(cols[mid]))
    l = mask.copy(); l[:, cut:] = False; r = mask.copy(); r[:, :cut] = False
    return l, r

def main():
    report = {}
    cache = {}
    for d, (sheet, col, row, mirror) in PANELS.items():
        if sheet not in cache:
            a = np.asarray(Image.open(f'{SRC}{sheet}.webp').convert('RGBA')).astype(int)
            dd = (255 - a[..., :3]).max(-1)
            big = nd.binary_opening((dd > 18) & (a[..., 3] > 200), iterations=1)
            tiny = (dd > 60) & (a[..., 3] > 200)          # thin eyelid strokes vanish under the opening
            cache[sheet] = (a, nd.label(big), nd.label(tiny))
        a, (lab, n), (tlab, tn) = cache[sheet]
        H, W = lab.shape; PH, PW = H // 2, W // 2; px0, py0 = col * PW, row * PH
        comps = []
        for i, sl in enumerate(nd.find_objects(lab), 1):
            ys, xs = sl; cx, cy = (xs.start + xs.stop) / 2, (ys.start + ys.stop) / 2
            if not (px0 <= cx < px0 + PW and py0 <= cy < py0 + PH): continue
            m = lab == i; area = int(m[sl].sum())
            if area < 150: continue
            comps.append(dict(mask=m, area=area, x=xs.start - px0, y=ys.start - py0, w=xs.stop - xs.start, h=ys.stop - ys.start,
                              cx=cx - px0, cy=cy - py0))
        comps.sort(key=lambda c: -c['area'])
        named = {'reference_full': comps.pop(0)}
        legs = [c for c in comps if c['h'] > 0.30 * PH and c['cy'] > 0.5 * PH]
        drop = lambda items: [c for c in comps if all(c is not x for x in items)]
        comps = drop(legs)
        if len(legs) == 1:
            l, r = split_legs(legs[0]['mask'])
            legs = [dict(mask=l, area=int(l.sum())), dict(mask=r, area=int(r.sum()))]
        legs = sorted(legs, key=lambda c: np.where(c['mask'])[1].mean())
        top = sorted([c for c in comps if c['cy'] < 0.40 * PH and c['area'] > 3000], key=lambda c: c['x'])
        comps = drop(top)
        named['head_base'], named['hair_front'], named['hair_back'] = top[:3]
        frag = [c for c in comps if c['cy'] < 0.2 * PH and c['area'] < 800]          # detached ahoge tips
        comps = drop(frag)
        for c in frag:
            host = min(top[1:3], key=lambda h: abs(h['cx'] - c['cx']) + abs(h['cy'] - c['cy']))
            host['mask'] = host['mask'] | c['mask']
        neck = [c for c in comps if c['area'] < 800]
        named['neck'] = max(neck, key=lambda c: c['area']); comps = drop([named['neck']])
        arms = sorted([c for c in comps if c['h'] / c['w'] > 1.5 and c['area'] < 3500], key=lambda c: -c['area'])
        comps = drop(arms)
        named['torso'] = max(comps, key=lambda c: c['area']); comps = drop([named['torso']])
        hips = max([c for c in comps if c['w'] / c['h'] > 1.05 and c['cy'] > 0.45 * PH], key=lambda c: c['area'])
        comps = drop([hips]); named['hips'] = hips
        rest = [c for c in comps if c['area'] > 2500]
        if rest: named['eyes_closed_face'] = rest[0]
        if len(arms) == 2:
            named['arm_near'], named['arm_far'] = arms            # bigger = near (outside)
        else:
            named['arm_near'] = arms[0]                           # side views: second arm is drawn into the torso
        named['leg_a'], named['leg_b'] = legs                     # near/far decided after assembly (screen side)
        # eyelid strokes (cardinal sheet): tiny pieces just right of the head, in the top row
        hd = named['head_base']; marks = np.zeros_like(lab, bool)
        for i, sl in enumerate(nd.find_objects(tlab), 1):
            ys, xs = sl; cx, cy = (xs.start + xs.stop) / 2 - px0, (ys.start + ys.stop) / 2 - py0
            ar = int((tlab[sl] == i).sum())
            if 20 <= ar <= 400 and hd['x'] + hd['w'] - 5 < cx < hd['x'] + hd['w'] + 80 and hd['y'] < cy < hd['y'] + hd['h'] \
                    and not named['hair_front']['mask'][int(cy + py0), int(cx + px0)]:
                marks |= tlab == i
        os.makedirs(f'{OUT}{d}', exist_ok=True)
        info = {'sheet': sheet, 'panel': [col, row], 'mirrored': mirror, 'parts': {}}
        for name, c in named.items():
            m = c['mask']; ys, xs = np.where(m)
            sl = (slice(max(0, ys.min() - 4), ys.max() + 5), slice(max(0, xs.min() - 4), xs.max() + 5))
            im, _ = matte(a[sl], nd.binary_fill_holes(m[sl]))
            if mirror and name != 'reference_full': im = ImageOps.mirror(im)
            im.save(f'{OUT}{d}/{name}.png'); info['parts'][name] = list(im.size)
        if marks.any():
            ys, xs = np.where(marks); sl = (slice(ys.min() - 2, ys.max() + 3), slice(xs.min() - 2, xs.max() + 3))
            sub = a[sl]; m = marks[sl]
            im = Image.fromarray(np.dstack([sub[..., :3], (m * 255)]).astype(np.uint8))
            if mirror: im = ImageOps.mirror(im)
            im.save(f'{OUT}{d}/eyelid_marks.png'); info['parts']['eyelid_marks'] = list(im.size)
        report[d] = info
        print(f'{d:12s}', ' '.join(f'{k}:{v[0]}x{v[1]}' for k, v in info['parts'].items()))
    json.dump(report, open(f'{OUT}_slices.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
