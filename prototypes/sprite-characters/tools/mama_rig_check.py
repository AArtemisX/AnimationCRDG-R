"""Render every MAMA rigs_v2/<dir>.json with Alexander's Rig next to its reference_full.

  .venv/bin/python mama_rig_check.py [out.png]

Writes previews/rigs_v2_check.png (per direction: reference | rig | differences: magenta = missing, cyan = extra)
and prints missing/extra pixels per direction.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'mama')
os.environ.setdefault('SPRITE_CHAR_ROOT', ROOT + '/')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
from rig8 import Rig  # noqa: E402

DIRS = ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']
PAD = 30


def main(out):
    rows = []
    for d in DIRS:
        j = json.load(open(f'{ROOT}/rigs_v2/{d}.json'))
        ref = Image.open(f'{ROOT}/validated_parts/{d}/reference_full.png').convert('RGBA')
        size = (ref.width + 2 * PAD, ref.height + 2 * PAD)
        im = Rig(d, j).render({}, size=size, k=1, ox=PAD, oy=PAD)
        bg = Image.new('RGBA', size, (128, 128, 128, 255)); rb = bg.copy(); rb.alpha_composite(ref, (PAD, PAD)); bg.alpha_composite(im)
        ra = np.pad(np.asarray(ref.getchannel('A')) > 128, PAD); oa = np.asarray(im.getchannel('A')) > 64
        hole, extra = ra & ~oa, oa & ~ra
        v = np.asarray(bg.convert('RGB')).copy(); v[hole] = [255, 0, 255]; v[extra & ~hole] = [0, 255, 255]
        print(f'{d:12s} missing {int(hole.sum()):6d}  extra {int(extra.sum()):6d}  ({100 * (hole.sum() + extra.sum()) / ra.sum():.1f}% of figure)')
        r = Image.new('RGB', (size[0] * 3, size[1]), (40, 40, 40))
        for i, x in enumerate((rb.convert('RGB'), bg.convert('RGB'), Image.fromarray(v))): r.paste(x, (i * size[0], 0))
        ImageDraw.Draw(r).text((6, 6), d, fill=(255, 255, 0))
        rows.append(r.resize((r.width // 3, r.height // 3)))
    W = max(r.width for r in rows); H = max(r.height for r in rows)
    o = Image.new('RGB', (W * 2, H * 4), (40, 40, 40))
    for k, r in enumerate(rows): o.paste(r, ((k % 2) * W, (k // 2) * H))
    o.save(out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'previews', 'rigs_v2_check.png'))
