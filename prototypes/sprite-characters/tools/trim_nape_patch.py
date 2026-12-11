"""MAMA: keep Alexander rigfix_v2's nape_patch only around the neck.

rigfix_v2 cuts the see-through area between head and collar from reference_full. For MAMA that area also caught the
ears / cheek outline beside the neck, which stayed fixed on the torso while the head moved (a ghost ear in idle/walk).
Here the patch keeps only columns within the neck piece's width +-35 % (Alexander's files are not touched).
  .venv/bin/python trim_nape_patch.py
"""
import json, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'mama')
for d in ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']:
    rp = f'{ROOT}/rigs/{d}.json'; j = json.load(open(rp)); P = j['parts']
    if 'nape_patch' not in P: continue
    vp = f'{ROOT}/validated_parts/{d}'
    src = f'{vp}/_rigfix_nape_patch.png'
    Image.open(f'{vp}/nape_patch.png').save(src)          # run right after rigfix_v2: keep its fresh patch as the source
    patch = np.asarray(Image.open(src).convert('RGBA')).copy()
    n = P['neck']; nim = Image.open(f'{vp}/{n["image"]}'); nw = nim.width * n['s']
    nx0 = n['x'] - n['pv'][0] * nw; nx1 = nx0 + nw
    p = P['nape_patch']; px0 = p['x'] - p['pv'][0] * patch.shape[1]
    keep0, keep1 = nx0 - 0.35 * nw, nx1 + 0.35 * nw
    xs = px0 + np.arange(patch.shape[1])
    cut = (xs < keep0) | (xs > keep1)
    before = int((patch[..., 3] > 0).sum())
    patch[:, cut, 3] = 0
    Image.fromarray(patch).save(f'{vp}/nape_patch.png')
    print(f'{d:12s} nape patch {before} -> {int((patch[..., 3] > 0).sum())} px (kept x {keep0:.0f}..{keep1:.0f})')
