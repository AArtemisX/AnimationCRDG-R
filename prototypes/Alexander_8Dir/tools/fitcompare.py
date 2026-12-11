"""qa/rig_fit_vs_reference.png: each direction's reference figure (left) next to the final assembled rig (right)."""
import numpy as np
from PIL import Image, ImageDraw
from common import ROOT, DIRS
from rig8 import Rig
from fit8 import ref_image, on_bg, PAD, BG
tiles = []
for d in DIRS:
    ref = ref_image(d); rb = on_bg(ref, (ref.width + 2 * PAD, ref.height + 2 * PAD), (PAD, PAD))
    out = Rig(d).render({}, size=rb.size, k=1, ox=PAD, oy=PAD, bg=BG + (255,))
    t = Image.new('RGBA', (rb.width * 2, rb.height)); t.paste(rb, (0, 0)); t.paste(out, (rb.width, 0))
    ImageDraw.Draw(t).text((6, 4), f'{d}: reference | rig', fill=(255, 240, 120)); tiles.append(t)
h = max(t.height for t in tiles); W = max(sum(t.width for t in tiles[:4]), sum(t.width for t in tiles[4:]))
o = Image.new('RGB', (W, h * 2), BG)
for r in (0, 1):
    x = 0
    for t in tiles[r * 4:r * 4 + 4]: o.paste(t, (x, r * h)); x += t.width
o.save(f'{ROOT}qa/rig_fit_vs_reference.png')
