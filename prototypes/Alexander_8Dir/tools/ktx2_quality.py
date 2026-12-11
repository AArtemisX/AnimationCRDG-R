"""KTX2 vs webp quality (performance pass). Compares the frames perf-probe.html?quality=1 drew through the GPU
(integration/screenshots/q_<set>_<clip>_f<frame>_<size>.png, grey background) with the verified export frame resampled
straight to the same size on the same grey. Writes previews/perf/ktx2_quality.json and ktx2_quality.png."""
import json, glob, os, re
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from common import ROOT

BG = (200, 205, 210, 255)
m = json.load(open(f'{ROOT}atlas_v2/manifest.json'))

def ssim(a, b):
    a = a.astype(float); b = b.astype(float); C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mu1, mu2 = gaussian_filter(a, 1.5), gaussian_filter(b, 1.5)
    s1 = gaussian_filter(a * a, 1.5) - mu1 ** 2; s2 = gaussian_filter(b * b, 1.5) - mu2 ** 2; s12 = gaussian_filter(a * b, 1.5) - mu1 * mu2
    return float((((2 * mu1 * mu2 + C1) * (2 * s12 + C2)) / ((mu1 ** 2 + mu2 ** 2 + C1) * (s1 + s2 + C2))).mean())

def reference(clip, f, tier, size, bg=BG):
    c = m['tiers'][tier]['clips'][clip]; k = size / m['tiers'][tier]['figure_height_px']
    W, H = round(c['frame_width'] * k), round(c['frame_height'] * k)
    ex = Image.open(f'{ROOT}export/{clip}/{clip}_{f:04d}.png')
    # same canvas box the cell covers (crop_in_canvas), resampled once to the display size
    ref = ex.crop(tuple(c['crop_in_canvas'])).resize((W, H), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), bg); canvas.alpha_composite(ref); return canvas.convert('RGB')

rows = []; shots = {}
for p in sorted(glob.glob(f'{ROOT}integration/screenshots/q_*.png')):
    mm = re.match(r'q_(v2(sd|hd)(?:_(uastc|etc1s))?)_(\w+?)_f(\d+)_(\d+)\.png', os.path.basename(p))
    if not mm: continue
    setname, tier, fmt, clip, f, size = mm.groups(); f, size = int(f), int(size); fmt = fmt or 'webp'
    got = Image.open(p).convert('RGB')
    # the page's clear colour went through three.js colour management; take the background from the capture itself
    bgc = tuple(int(v) for v in np.median(np.asarray(got)[:3, :3].reshape(-1, 3), axis=0)) + (255,)
    ref = reference(clip, f, tier, size, bgc)
    if got.size != ref.size: got = got.resize(ref.size, Image.BILINEAR)
    g, r = np.asarray(got.convert('L')), np.asarray(ref.convert('L'))
    rgb = np.abs(np.asarray(got).astype(int) - np.asarray(ref).astype(int))
    rows.append(dict(tier=tier, fmt=fmt, clip=clip, frame=f, size=size, ssim=round(ssim(g, r), 4), mad=round(float(rgb.mean()), 2), maxdiff=int(rgb.max())))
    shots[(tier, fmt, clip, f, size)] = got
summary = {}
for tier in ('sd', 'hd'):
    for fmt in ('webp', 'uastc', 'etc1s'):
        for size in (150, 250, 437):
            r = [x for x in rows if x['tier'] == tier and x['fmt'] == fmt and x['size'] == size]
            if r: summary[f'{tier}/{fmt}/{size}'] = dict(ssim_mean=round(np.mean([x['ssim'] for x in r]), 4), ssim_min=min(x['ssim'] for x in r), mad=round(np.mean([x['mad'] for x in r]), 2), n=len(r))
json.dump({'summary': summary, 'rows': rows}, open(f'{ROOT}previews/perf/ktx2_quality.json', 'w'), indent=1)
for k, v in summary.items(): print(k, v)
# visual: walk_front_left f5 at 250 and 437, sd and hd, webp / uastc / etc1s, plus a 3x zoom of the face
tiles = []
for tier in ('sd', 'hd'):
    for size in (250, 437):
        for fmt in ('webp', 'uastc', 'etc1s'):
            im = shots.get((tier, fmt, 'walk_front_left', 5, size))
            if im: tiles.append((f'{tier} {fmt} @{size}px', im))
if tiles:
    W = sum(t[1].width for t in tiles[:6]) + 10 * 7; H = max(t[1].height for t in tiles) * 2 + 60
    o = Image.new('RGB', (max(W, 1200), H), 'white'); d = ImageDraw.Draw(o); x = 10; y = 24; rowh = 0
    for i, (lab, im) in enumerate(tiles):
        if i == 6: x = 10; y += rowh + 30; rowh = 0
        o.paste(im, (x, y)); d.text((x, y - 16), lab, fill=(0, 0, 0)); x += im.width + 10; rowh = max(rowh, im.height)
    o.save(f'{ROOT}previews/perf/ktx2_quality.png')
