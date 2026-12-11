"""Close the gap between the shirt hem and the one-piece legs.
1) leg_*_ext.png: each leg gets its top extended upward (pants colour, same width) so it tucks under the shirt.
2) hips.png: a pants-coloured hip block behind the legs, parented to the torso, fills the crotch between the leg tops.
Both are generated from the leg art itself; the original sliced legs stay untouched in parts/<dir>/."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import ROOT, DIRS

EXT_FRAC = 0.14

def extend(im):
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]
    alpha = a[..., 3] > 128; rows = np.where(alpha.any(1))[0]; top = rows[0]
    src_y = top + int((rows[-1] - top) * 0.16)      # a plain row well below the (lighter) rim
    E = int(round(h * EXT_FRAC))
    out = np.zeros((h + E, w, 4), np.float32)
    out[E:] = a
    band = np.repeat(a[src_y:src_y + 1], E + (src_y - top), 0)     # replace rim + extension with plain pants
    out[:E + (src_y - top)] = band
    # taper: the extension narrows to 78% at the top so it stays inside the shirt hem in 3/4 views
    cols0 = np.where(out[E + 2, :, 3] > 128)[0]
    if len(cols0):
        cx0, half0 = (cols0[0] + cols0[-1]) / 2, (cols0[-1] - cols0[0]) / 2
        for y in range(E):
            half = half0 * (0.78 + 0.22 * y / max(1, E))
            xs_ = np.arange(w); out[y, (xs_ < cx0 - half) | (xs_ > cx0 + half), 3] = 0
    # opaque, but with rounded top corners so a corner that peeks past the hem never reads as a cut edge
    cols = np.where(out[2, :, 3] > 128)[0]
    if len(cols):
        c0, c1 = cols[0], cols[-1]; rad = max(3, int(E * 0.6))
        yy, xx = np.mgrid[0:E, 0:w]
        for cx in (c0 + rad, c1 - rad):
            side = (xx < cx) if cx == c0 + rad else (xx > cx)
            dist = np.hypot(xx - cx, yy - rad)
            cut = side & (yy < rad) & (dist > rad)
            out[:E][cut, 3] = 0
    return Image.fromarray(out.round().astype(np.uint8)), E

def run(d):
    j = json.load(open(f'{ROOT}rigs/{d}.json')); P = j['parts']
    tops = []
    for n in ('leg_left', 'leg_right'):
        p = P[n]; src = p.get('orig_image', p['image'])
        im = Image.open(f'{ROOT}parts/{d}/{src}').convert('RGBA')
        ext, E = extend(im)
        ext.save(f'{ROOT}parts/{d}/{n}_ext.png')
        h = im.height
        pv_y = p.get('orig_pv_y', p['pv'][1])
        p['orig_image'] = src; p['orig_pv_y'] = pv_y
        p['image'] = f'{n}_ext.png'; p['pv'] = [p['pv'][0], round((pv_y * h + E) / (h + E), 4)]
        a = np.asarray(im)[..., 3] > 128; xs = np.where(a[int(h * 0.05):int(h * 0.15)].any(0))[0]
        tops.append((p['x'] + (xs[0] - p['pv'][0] * im.width) * p['s'], p['x'] + (xs[-1] - p['pv'][0] * im.width) * p['s'], p['y'], h * p['s']))
        q = np.asarray(im)[int(h * 0.2):int(h * 0.6)].reshape(-1, 4); col = np.median(q[q[:, 3] > 250][:, :3].astype(np.float32), 0)
    x0 = min(t[0] for t in tops); x1 = max(t[1] for t in tops); ytop = min(t[2] for t in tops); lh = np.mean([t[3] for t in tops])
    W = int((x1 - x0) * 0.86); H = int(lh * 0.30); SS = 4
    m = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W * SS - 1, H * SS - 1], radius=int(W * 0.18 * SS), fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    shade = np.linspace(1.04, 0.90, H)[:, None]               # soft vertical shading like the clay pants
    rgb = np.clip(col[None, None, :] * shade[..., None], 0, 255) * np.ones((H, W, 1))
    al = np.asarray(m).astype(np.float32)
    hips = np.dstack([rgb, al]).astype(np.uint8)
    Image.fromarray(hips).save(f'{ROOT}parts/{d}/hips.png')
    P['hips'] = dict(image='hips.png', s=1.0, x=round((x0 + x1) / 2, 2), y=round(ytop - lh * EXT_FRAC * 0.9, 2), r=0, pv=[0.5, 0.0],
                     z=0.9, parent='torso', generated=True)
    P.pop('hips_front', None)
    json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    print(d, 'leg ext', E, 'hips', W, H)

if __name__ == '__main__':
    for d in DIRS: run(d)
