"""Optimised atlases (performance pass, 2026-11-12). Reads the verified export/ frames, never the rig, so the animation
pixels are exactly the approved ones. Writes atlas_v2/<tier>/ and atlas_v2/manifest.json; atlas/ and
Animation_Manifest.json stay as they are.

Per clip:
  crop    - the union of the opaque area over that clip's frames (+ gutter), instead of one box shared by all 16 clips
  layout  - walk 20 frames as 5x4 (was 8x3 with 4 empty cells), idle 48 as 8x6
  size    - cell sides rounded up to a multiple of 4 (block-compressed formats: ASTC 4x4 / BC7 / ETC2)
  anchor  - feet point (FOOT in the 1024 frame) expressed in that clip's cell, so the controller keeps feet on the origin
Tiers: hd = 0.5 of the 1024 frame (same texel density as atlas/), sd = 0.3125 (figure 273 px, about 1.3x what the
Crystal Palace camera shows on a 1200-px-wide window)."""
import json, os, sys, math
import numpy as np
from PIL import Image
from common import ROOT, DIRS, CHAR_ID
from rig8 import FOOT, TARGET_H

TIERS = {'hd': 0.5, 'sd': 0.3125}
LAYOUT = {'walk': (5, 4), 'idle': (8, 6)}
GUTTER = 4          # transparent px around each frame inside its cell (mip bleed)

def up4(v): return int(math.ceil(v / 4) * 4)

def frames(name):
    d = f'{ROOT}export/{name}/'
    return [Image.open(d + f) for f in sorted(os.listdir(d)) if f.endswith('.png')]

def run():
    old = json.load(open(f'{ROOT}Animation_Manifest.json'))
    out = {'version': 1, 'source': 'export/ (verified frames)', 'canvas': old['canvas'], 'fps': old['fps'], 'tiers': {}}
    cache = {}
    for name in old['animations']: cache[name] = frames(name)
    for tier, s in TIERS.items():
        os.makedirs(f'{ROOT}atlas_v2/{tier}', exist_ok=True)
        clips = {}
        for name, c in old['animations'].items():
            fr = cache[name]
            A = np.zeros(fr[0].size[::-1], bool)
            for im in fr: A |= np.asarray(im)[..., 3] > 0
            ys, xs = np.where(A)
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            cw, ch = up4((x1 - x0) * s + 2 * GUTTER), up4((y1 - y0) * s + 2 * GUTTER)
            # crop box in canvas px that maps onto the whole cell (centred on the opaque union)
            bw, bh = cw / s, ch / s
            cx0 = (x0 + x1) / 2 - bw / 2; cy0 = (y0 + y1) / 2 - bh / 2
            cols, rows = LAYOUT[c['state']]
            atlas = Image.new('RGBA', (cols * cw, rows * ch), (0, 0, 0, 0))
            for i, im in enumerate(fr):
                cell = im.transform((cw, ch), Image.AFFINE, (1 / s, 0, cx0, 0, 1 / s, cy0), resample=Image.BICUBIC) if False else \
                       im.crop((int(round(cx0)), int(round(cy0)), int(round(cx0)) + int(round(bw)), int(round(cy0)) + int(round(bh)))).resize((cw, ch), Image.LANCZOS)
                atlas.alpha_composite(cell, ((i % cols) * cw, (i // cols) * ch))
            cx0, cy0 = int(round(cx0)), int(round(cy0))
            base = f'atlas_v2/{tier}/{CHAR_ID}_{name}'
            atlas.save(f'{ROOT}{base}.png', optimize=False, compress_level=6)
            atlas.save(f'{ROOT}{base}.webp', quality=92, method=6, exact=True)
            clips[name] = {
                'state': c['state'], 'direction': c['direction'], 'frame_count': c['frame_count'], 'fps': c['fps'], 'loop': True,
                'frame_width': cw, 'frame_height': ch, 'columns': cols, 'rows': rows, 'atlas_size': list(atlas.size),
                'crop_in_canvas': [cx0, cy0, cx0 + int(round(bw)), cy0 + int(round(bh))],
                'feet_anchor': [round((FOOT[0] - cx0) / bw, 5), round((FOOT[1] - cy0) / bh, 5)],
                'png': base + '.png', 'webp': base + '.webp',
                'ground_stride_px_per_cycle': c.get('ground_stride_px_per_cycle', 0),   # in the 0.5 frame (old atlas) px
                'bytes': {'png': os.path.getsize(f'{ROOT}{base}.png'), 'webp': os.path.getsize(f'{ROOT}{base}.webp')},
            }
            print(tier, name, atlas.size, (cw, ch), clips[name]['feet_anchor'], clips[name]['bytes'])
        out['tiers'][tier] = {'scale_from_canvas': s, 'figure_height_px': TARGET_H * s, 'clips': clips,
                              'gpu_bytes_rgba_mips': int(sum(v['atlas_size'][0] * v['atlas_size'][1] for v in clips.values()) * 4 * 4 / 3)}
    out['stride_note'] = 'ground_stride_px_per_cycle is in px of a 0.5-scale frame (figure 437.5 px), as in Animation_Manifest.json'
    json.dump(out, open(f'{ROOT}atlas_v2/manifest.json', 'w'), indent=1)

if __name__ == '__main__':
    run()
