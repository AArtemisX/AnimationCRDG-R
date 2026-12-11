"""Decide near/far from the artwork itself, not from file names.
For every 3/4 and side direction:
  (a) in reference_full: find the visible bare-arm skin blobs left and right of the shirt's centre line and measure them
      (the near arm is drawn bigger and less hidden by the torso);
  (b) in the assembled fit: which screen side the sheet's arm_near (bigger piece) / leg pieces actually landed on.
Writes previews/side_check_v2.png (reference with the measured blobs coloured) and previews/side_check_v2.json."""
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from common import ROOT

DIRS = ['front_right', 'right', 'back_right', 'back_left', 'left', 'front_left']
out = {}; tiles = []
for d in DIRS:
    ref = np.asarray(Image.open(f'{ROOT}validated_parts/{d}/reference_full.png').convert('RGBA')).astype(int)
    r, g, b, a = ref[..., 0], ref[..., 1], ref[..., 2], ref[..., 3]
    H, W = a.shape
    shirt = (r > g + 35) & (r > b + 20) & (r < 200) & (a > 200)
    sy, sx = np.where(shirt); cx = np.median(sx); y0, y1 = np.percentile(sy, 5), np.percentile(sy, 98)
    skin = (r > 170) & (g > 120) & (r - b > 40) & (a > 200)
    band = np.zeros_like(skin); band[int(y0 + (y1 - y0) * 0.35):int(y1 + (y1 - y0) * 0.45)] = True   # forearm/hand height
    lab, n = nd.label(skin & band)
    blobs = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == i; area = int(m.sum())
        if area < 40: continue
        ys, xs = np.where(m); bx = xs.mean() + sl[1].start
        blobs.append(dict(area=area, x=float(bx), side='screen_left' if bx < cx else 'screen_right'))
    left = sum(bl['area'] for bl in blobs if bl['side'] == 'screen_left'); right = sum(bl['area'] for bl in blobs if bl['side'] == 'screen_right')
    rig = json.load(open(f'{ROOT}rigs_v2/{d}.json'))['parts']
    tx = rig['torso']['x']
    near_side = 'screen_left' if rig['arm_near']['x'] < tx - 2 else ('screen_right' if rig['arm_near']['x'] > tx + 2 else 'centre')
    res = dict(skin_left=left, skin_right=right,
               bigger_visible_arm=('screen_left' if left > right * 1.15 else 'screen_right' if right > left * 1.15 else 'similar'),
               fit_arm_near_side=near_side, fit_arm_near_x=round(rig['arm_near']['x'], 1), torso_x=round(tx, 1))
    res['agree'] = res['bigger_visible_arm'] in (near_side, 'similar') or d in ('left', 'right')
    out[d] = res
    vis = Image.fromarray(ref.astype(np.uint8)).convert('RGBA'); bg = Image.new('RGBA', vis.size, (235, 235, 235, 255)); bg.alpha_composite(vis)
    ov = np.zeros((H, W, 4), np.uint8)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = np.zeros((H, W), bool); m[sl] = lab[sl] == i
        if m.sum() < 40: continue
        col = (230, 40, 40, 170) if (m.nonzero()[1].mean() < cx) else (40, 90, 230, 170)
        ov[m] = col
    bg.alpha_composite(Image.fromarray(ov))
    dr = ImageDraw.Draw(bg); dr.line([(cx, 0), (cx, H)], fill=(0, 160, 0), width=1)
    t = Image.new('RGB', (W + 10, H + 46), (255, 255, 255)); t.paste(bg, (5, 42))
    dr = ImageDraw.Draw(t); dr.text((4, 2), d, fill=(0, 0, 0)); dr.text((4, 14), f'L(red) {left}px  R(blue) {right}px', fill=(0, 0, 0)); dr.text((4, 26), f'fit arm_near: {near_side}', fill=(0, 0, 0))
    tiles.append(t)
    print(d, res)
Wt = sum(t.width for t in tiles); Ht = max(t.height for t in tiles)
o = Image.new('RGB', (Wt, Ht), (255, 255, 255)); x = 0
for t in tiles: o.paste(t, (x, 0)); x += t.width
o.save(f'{ROOT}previews/side_check_v2.png'); json.dump(out, open(f'{ROOT}previews/side_check_v2.json', 'w'), indent=1)
