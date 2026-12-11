"""Cut the 8 direction part sets out of the two parts sheets (white background -> soft alpha)."""
import json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from common import ROOT, PANELS, PART_NAMES

def matte(a, comp):
    """a: HxWx4 int sheet, comp: bool mask of one object. Returns RGBA crop with soft edges against white."""
    full = nd.binary_fill_holes(comp)
    core = nd.binary_erosion(full, iterations=1)
    band = nd.binary_dilation(full, iterations=2) & ~core
    d = (255 - a[..., :3]).max(-1).astype(np.float32)
    alpha = np.zeros(d.shape, np.float32)
    alpha[core] = 1
    alpha[band] = np.clip((d[band] - 4) / 26.0, 0, 1)
    alpha *= a[..., 3] / 255.0
    rgb = a[..., :3].astype(np.float32)
    # edge pixels carry white from the sheet background: give them the colour of the nearest solid pixel
    inner = nd.binary_erosion(full, iterations=2)
    _, (iy, ix) = nd.distance_transform_edt(~inner, return_indices=True)
    edge = ~inner & (alpha > 0)
    rgb[edge] = rgb[iy[edge], ix[edge]]
    alpha = alpha ** 1.6          # tighten the soft edge a little (bbox unchanged)
    ys, xs = np.where(alpha > 0.01)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = np.dstack([rgb, alpha * 255])[y0:y1, x0:x1]
    return Image.fromarray(out.round().astype(np.uint8)), (int(x0), int(y0), int(x1), int(y1))

def main():
    sheets = {}
    report = {}
    for d, (sheet, col, row) in PANELS.items():
        if sheet not in sheets:
            a = np.asarray(Image.open(f'{ROOT}source/{sheet}.webp').convert('RGBA')).astype(int)
            m = ((255 - a[..., :3]).max(-1) > 18) & (a[..., 3] > 200)
            m = nd.binary_opening(m, iterations=1)
            lab, n = nd.label(m)
            sheets[sheet] = (a, lab, n)
        a, lab, n = sheets[sheet]
        H, W = lab.shape
        px0, py0 = col * W // 2, row * H // 2
        comps = []
        for i, sl in enumerate(nd.find_objects(lab), 1):
            ys, xs = sl
            cy, cx = (ys.start + ys.stop) / 2, (xs.start + xs.stop) / 2
            if not (px0 <= cx < px0 + W // 2 and py0 <= cy < py0 + H // 2):
                continue
            size = int((lab[sl] == i).sum())
            if size < 3000:
                continue
            comps.append(dict(i=i, size=size, cx=cx, cy=cy, sl=sl))
        assert len(comps) == 9, (d, len(comps))
        comps.sort(key=lambda c: -c['size'])
        full, rest = comps[0], comps[1:]
        rest.sort(key=lambda c: c['size'])
        arms, rest = sorted(rest[:2], key=lambda c: c['cx']), rest[2:]
        rest.sort(key=lambda c: -c['cy'])
        legs, rest = sorted(rest[:2], key=lambda c: c['cx']), rest[2:]
        torso, rest = rest[0], rest[1:]
        head, hf, hb = sorted(rest, key=lambda c: c['cx'])
        named = {'reference_full': full, 'head_base': head, 'hair_front': hf, 'hair_back': hb, 'torso': torso,
                 'arm_left': arms[0], 'arm_right': arms[1], 'leg_left': legs[0], 'leg_right': legs[1]}
        import os
        os.makedirs(f'{ROOT}parts/{d}', exist_ok=True)
        report[d] = {'sheet': sheet, 'panel': [col, row]}
        for name, c in named.items():
            ys, xs = c['sl']
            sy = slice(max(0, ys.start - 4), ys.stop + 4); sx = slice(max(0, xs.start - 4), xs.stop + 4)
            sub = a[sy, sx]; comp = lab[sy, sx] == c['i']
            im, bb = matte(sub, comp)
            im.save(f'{ROOT}parts/{d}/{name}.png')
            report[d][name] = {'size': list(im.size), 'sheet_bbox': [bb[0] + sx.start, bb[1] + sy.start, bb[2] + sx.start, bb[3] + sy.start]}
    json.dump(report, open(f'{ROOT}parts/_slices.json', 'w'), indent=1)
    print('sliced', len(report), 'directions')

if __name__ == '__main__':
    main()
