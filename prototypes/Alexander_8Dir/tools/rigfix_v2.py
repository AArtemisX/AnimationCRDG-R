"""Post-rig fixes found by the acceptance checks (debug_rig_v2.py):
1. 3/4 near arm in front of the torso: the 3/4 torso pieces carry their own short sleeves, and the fitted arm's cuff sat
   below the torso's cuff (two cuffs stacked in back_right / back_left / front_left). Move the near arm so its white
   cuff lands exactly on the torso's cuff on that side; the arm's sleeve then covers the torso's sleeve (one cuff).
2. neck: the sheet neck is a small plug under the chin, so the nape (between the hair and the collar) showed through in
   side / 3/4 / back views. Fit the neck to the actual see-through area at rest: centred on it, sized to cover it with a
   small overlap (it stays behind the head and the shirt, so only the gap shows skin)."""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from common import ROOT, DIRS
from rig8 import Rig

PAD = 60

def render(rig, names, size, P):
    pose = {n: {'opacity': 0} for n in rig.parts if n not in names}
    return np.asarray(rig.render(pose, size=size, k=1, ox=PAD, oy=PAD))

def white(a):
    rgb = a[..., :3].astype(int)
    return (rgb.min(-1) > 175) & ((rgb.max(-1) - rgb.min(-1)) < 40) & (a[..., 3] > 200)

def cuff_align(d, j, arm='arm_near'):
    P = j['parts']
    if d in ('front', 'back', 'left', 'right') or arm not in P: return None
    rig = Rig(d, j); ref = j['norm']['ref_size']; size = (ref[0] + 2 * PAD, ref[1] + 2 * PAD)
    T = render(rig, ['torso'], size, P); A = render(rig, [arm], size, P)
    tw = white(T); aw = white(A)
    lab, n = nd.label(tw)
    if not n or not aw.any(): return None
    side = P[arm]['screen_side']; tcx = np.where(T[..., 3] > 128)[1].mean()
    comps = [(lab == i) for i in range(1, n + 1)]
    comps = [c for c in comps if c.sum() > 15 and ((np.where(c)[1].mean() < tcx) == (side == 'screen_left'))]
    if not comps: return None
    tc = max(comps, key=lambda c: c.sum())
    al, an = nd.label(aw); ac = max((al == i for i in range(1, an + 1)), key=lambda c: c.sum())
    ty, tx = [v.mean() for v in np.where(tc)]; ay, ax = [v.mean() for v in np.where(ac)]
    dx, dy = tx - ax, ty - ay
    if abs(dx) + abs(dy) < 2: return {'moved': [0, 0]}
    P[arm]['x'] = round(P[arm]['x'] + dx, 2); P[arm]['y'] = round(P[arm]['y'] + dy, 2)
    P[arm]['cuff_aligned'] = [round(dx, 1), round(dy, 1)]
    return {'moved': [round(dx, 1), round(dy, 1)]}

def nape_patch(d, j):
    """Fill the see-through area between head/hair, neck and collar with the reference artwork itself (hair or nape skin,
    exactly as drawn), as a generated part behind the head and the shirt. Gap = transparent in the rig at rest but solid
    in reference_full, between the bottom of the head group and the top of the shirt."""
    P = j['parts']; P['neck'].pop('sx_fit', None); P['neck'].pop('sy_fit', None); P['neck'].pop('neck_fit', None)
    P.pop('nape_patch', None)
    rig = Rig(d, j); ref = j['norm']['ref_size']; size = (ref[0] + 2 * PAD, ref[1] + 2 * PAD)
    head = [n for n in ('head_base', 'hair_front', 'hair_back') if n in P]
    H = render(rig, head, size, P)[..., 3] > 128; T = render(rig, ['torso'], size, P)[..., 3] > 128
    others = [n for n in P if n not in ('eyes_closed',)]
    full = render(rig, others, size, P)[..., 3] > 64
    refim = np.asarray(Image.open(f'{ROOT}validated_parts/{d}/reference_full.png').convert('RGBA'))
    refA = np.zeros(full.shape, bool); refA[PAD:PAD + refim.shape[0], PAD:PAD + refim.shape[1]] = refim[..., 3] > 128
    gap = np.zeros_like(H)
    for x in range(size[0]):
        hy = np.where(H[:, x])[0]; ty = np.where(T[:, x])[0]
        if not len(hy) or not len(ty): continue
        y0, y1 = hy.max(), ty.min()
        if y1 > y0: gap[y0:y1 + 3, x] = True          # down to just under the collar edge
    gap &= ~full | T                                  # see-through, or the collar rim itself (covered by the shirt anyway)
    gap &= refA
    gap = nd.binary_opening(gap & ~T, iterations=1)
    if gap.sum() < 6: return {'gap_px': int(gap.sum())}
    m = nd.binary_dilation(gap, iterations=3) & refA      # a little overlap under the hair / shirt edges
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    patch = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    sub = refim[y0 - PAD:y1 - PAD, x0 - PAD:x1 - PAD]
    patch[..., :3] = sub[..., :3]; patch[..., 3] = (m[y0:y1, x0:x1] * 255).astype(np.uint8)
    Image.fromarray(patch).save(f'{ROOT}validated_parts/{d}/nape_patch.png')
    P['nape_patch'] = dict(image='nape_patch.png', s=1.0, x=round(x0 - PAD + (x1 - x0) / 2, 2), y=round(y0 - PAD + (y1 - y0) / 2, 2),
                           r=0, pv=[0.5, 0.5], z=round(P['neck']['z'] - 0.02, 2), parent='torso', generated=True,
                           note='cut from reference_full where the assembled rig was see-through between head and collar')
    return {'gap_px': int(gap.sum()), 'patch': [int(x1 - x0), int(y1 - y0)]}

if __name__ == '__main__':
    for d in DIRS:
        j = json.load(open(f'{ROOT}rigs/{d}.json'))
        c = (cuff_align(d, j, 'arm_near'), cuff_align(d, j, 'arm_far')); n = nape_patch(d, j)
        json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
        print(f'{d:12s} cuff {c}  nape {n}')
