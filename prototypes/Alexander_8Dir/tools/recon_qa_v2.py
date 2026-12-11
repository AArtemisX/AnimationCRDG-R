"""Reconstruction QA: before (raw cuts) vs after (repaired) assemblies against each direction's reference_full.
Writes previews/before_after_v2.png and previews/reconstruction_v2.json (mean difference, coverage holes per band)."""
import json
import numpy as np
from PIL import Image, ImageDraw
from common import ROOT, DIRS
from rig8 import Rig
from fit8 import on_bg, PAD, BG

def render(d, tag):
    j = json.load(open(f'{ROOT}rigs_v2{tag}/{d}.json')); r = Rig(d, j)
    ref = Image.open(f'{ROOT}validated_parts_raw/{d}/reference_full.png').convert('RGBA')
    size = (ref.width + 2 * PAD, ref.height + 2 * PAD)
    return ref, on_bg(ref, size, (PAD, PAD)), r.render({}, size=size, k=1, ox=PAD, oy=PAD), j['fit']['final_error']

out = {}; tiles = []
for d in DIRS:
    ref, rb, before, eb = render(d, '_before')
    _, _, after, ea = render(d, '')
    ra = np.pad(np.asarray(ref.getchannel('A')) > 128, PAD)
    H = ref.height; bands = {'neck': (0.25, 0.36), 'shoulders': (0.30, 0.45), 'hips': (0.50, 0.62), 'legs': (0.62, 0.95)}
    res = {'mean_diff_before': eb, 'mean_diff_after': ea, 'holes_px': {}}
    for tag, im in (('before', before), ('after', after)):
        aa = np.asarray(im.getchannel('A')) > 64
        hole = ra & ~aa
        res['holes_px'][tag] = {k: int(hole[PAD + int(H * a):PAD + int(H * b)].sum()) for k, (a, b) in bands.items()}
        res['holes_px'][tag]['total'] = int(hole.sum())
    out[d] = res
    row = Image.new('RGBA', (rb.width * 3, rb.height + 16), (128, 128, 128, 255))
    row.paste(rb, (0, 16))
    for i, im in enumerate((before, after)):
        t = on_bg(im); row.paste(t, (rb.width * (i + 1), 16))
    dr = ImageDraw.Draw(row); dr.text((4, 2), f'{d}: reference', fill=(255, 255, 0)); dr.text((rb.width + 4, 2), f'before {eb:.2f}', fill=(255, 255, 0)); dr.text((rb.width * 2 + 4, 2), f'after {ea:.2f}', fill=(255, 255, 0))
    tiles.append(row)
w = max(t.width for t in tiles); h = max(t.height for t in tiles)
o = Image.new('RGB', (w * 2, h * 4), BG)
for k, t in enumerate(tiles): o.paste(t, ((k % 2) * w, (k // 2) * h))
o.save(f'{ROOT}previews/before_after_v2.png')
json.dump(out, open(f'{ROOT}previews/reconstruction_v2.json', 'w'), indent=1)
for d, r in out.items():
    print(f"{d:12s} diff {r['mean_diff_before']:.2f} -> {r['mean_diff_after']:.2f} | holes before {r['holes_px']['before']} | after {r['holes_px']['after']}")
