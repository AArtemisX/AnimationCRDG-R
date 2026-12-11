"""Compressed copies of the 16 atlases for the game (atlas_webp/). Lossy WebP for colour, alpha kept lossless.
Prints size and quality (PSNR on visible pixels, max alpha error) for each, plus the GPU memory each atlas costs
once decoded (WebP only shrinks download/disk; on the GPU every format here becomes RGBA8)."""
import os, json
import numpy as np
from PIL import Image
from common import ROOT
Q = 92
rows = []
for f in sorted(os.listdir(f'{ROOT}atlas')):
    if not f.endswith('.png'): continue
    src = f'{ROOT}atlas/{f}'; dst = f'{ROOT}atlas_webp/{f[:-4]}.webp'
    im = Image.open(src).convert('RGBA')
    im.save(dst, 'WEBP', quality=Q, method=6, exact=True)
    a = np.asarray(im).astype(np.float32); b = np.asarray(Image.open(dst).convert('RGBA')).astype(np.float32)
    vis = a[..., 3] > 128
    mse = ((a[..., :3][vis] - b[..., :3][vis]) ** 2).mean()
    psnr = 10 * np.log10(255 ** 2 / max(mse, 1e-9))
    rows.append(dict(atlas=f[:-4], png_kb=round(os.path.getsize(src) / 1024), webp_kb=round(os.path.getsize(dst) / 1024),
                     psnr_db=round(float(psnr), 1), alpha_max_err=int(np.abs(a[..., 3] - b[..., 3]).max()),
                     size=list(im.size), gpu_mb=round(im.width * im.height * 4 * 4 / 3 / 2 ** 20, 1)))
json.dump(rows, open(f'{ROOT}atlas_webp/_compression.json', 'w'), indent=1)
for r in rows: print(r)
print('total png KB', sum(r['png_kb'] for r in rows), 'webp KB', sum(r['webp_kb'] for r in rows))
