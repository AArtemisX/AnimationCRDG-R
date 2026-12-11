"""Cut a character's reference sheets into validated_parts_raw/<direction>/ from its own reference/slice_map.json.

  .venv/bin/python slice_map.py <character_id>

Unlike Alexander's slice_v2.py (fixed 2x2 standard_v2 panels), the boxes come from the character's slice map,
so a sheet with another layout only needs a new map, not new code. Nothing is mirrored and nothing is renamed:
every cut keeps the sheet label it was drawn under (near/far and screen_left/right are checked later on the
assembled preview, never from the label alone).

Writes
  validated_parts_raw/<dir>/<part>.png        RGBA cut, background removed
  validated_parts_raw/<dir>/sheet_figure.png  the full figure printed above the parts (same scale as the parts)
  validated_parts_raw/<dir>/turnaround.png    the turnaround figure of that direction (its own scale)
  validated_parts_raw/_slices.json            sizes, boxes, background colour, warnings
  previews/slice_boxes_<sheet>.png            the boxes drawn on each sheet (to check the map by eye)
  previews/parts_contact.png                  every cut on a checkerboard, labelled
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)


def bg_colour(a, box):
    """median colour of the box border (sheets have a flat, slightly tinted background)"""
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1]
    border = np.concatenate([sub[:3].reshape(-1, 3), sub[-3:].reshape(-1, 3), sub[:, :3].reshape(-1, 3), sub[:, -3:].reshape(-1, 3)])
    return np.median(border, 0)


def cut(a, box, kind='part', thr=9.0):
    """-> RGBA image of the object inside box, its offset, warnings"""
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1].astype(np.float32)
    bg = bg_colour(a, box)
    d = np.abs(sub - bg).max(-1)
    warn = []
    if kind == 'strokes':                       # eyelid strokes: thin and dark, no opening
        fg = d > 40
        keep = fg
    else:
        fg = d > thr
        core = nd.binary_opening(fg, iterations=2)              # drops dotted leader lines and stray text pixels
        lab, n = nd.label(core)
        if n == 0:
            return None, (x0, y0), ['empty box']
        areas = nd.sum(core, lab, range(1, n + 1))
        big = areas.max()
        ids = [i + 1 for i, ar in enumerate(areas) if ar >= 0.04 * big]   # main piece + detached tufts
        keep = np.isin(lab, ids)
        keep = nd.binary_propagation(keep, mask=fg)              # restore thin edges (no growth past the object)
        keep = nd.binary_fill_holes(keep)
        # a piece touching the box edge was probably clipped by the map
        if keep[0].any() or keep[-1].any() or keep[:, 0].any() or keep[:, -1].any():
            warn.append('touches box edge')
        if len(ids) > 1:
            warn.append(f'{len(ids)} pieces')
    # soft alpha on the 1 px rim INSIDE the object only (growing outward picked up light background speckles),
    # colours of the rim pulled from the interior (no background fringe)
    inner = nd.binary_erosion(keep, iterations=1)
    band = keep & ~inner
    alpha = np.zeros(d.shape, np.float32)
    alpha[inner] = 1
    alpha[band] = np.clip((d[band] - 6) / 16.0, 0, 1)
    if kind == 'strokes':
        alpha = np.clip((d - 25) / 60.0, 0, 1) * nd.binary_dilation(keep, iterations=1)
    rgb = sub.copy()
    deep = nd.binary_erosion(keep, iterations=2)
    if deep.any():
        _, (iy, ix) = nd.distance_transform_edt(~deep, return_indices=True)
        edge = ~deep & (alpha > 0)
        rgb[edge] = rgb[iy[edge], ix[edge]]
    ys, xs = np.where(alpha > 0.02)
    if len(ys) == 0:
        return None, (x0, y0), ['empty box']
    ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = np.dstack([rgb, alpha * 255])[ya:yb, xa:xb].round().clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA'), (int(x0 + xa), int(y0 + ya)), warn


def checker(w, h, s=8):
    yy, xx = np.mgrid[0:h, 0:w]
    c = (((yy // s) + (xx // s)) % 2) * 40 + 180
    return Image.fromarray(np.dstack([c, c, c]).astype(np.uint8), 'RGB')


def main(cid):
    root = os.path.join(PIPE, 'characters', cid)
    sm = json.load(open(os.path.join(root, 'reference', 'slice_map.json')))
    sheets = {k: np.asarray(Image.open(os.path.join(root, v)).convert('RGB')) for k, v in sm['sheets'].items()}
    out_dir = os.path.join(root, 'validated_parts_raw')
    prev = os.path.join(root, 'previews')
    os.makedirs(prev, exist_ok=True)
    boxes_img = {k: Image.fromarray(v.copy()) for k, v in sheets.items()}
    report = {'source': 'reference/slice_map.json', 'directions': {}}
    tiles = []
    for d, p in sm['panels'].items():
        a = sheets[p['sheet']]
        os.makedirs(os.path.join(out_dir, d), exist_ok=True)
        info = {'sheet': p['sheet'], 'family': p['family'], 'parts': {}}
        jobs = [('sheet_figure', p['sheet'], p['sheet_figure'])] + [(n, p['sheet'], b) for n, b in p['parts'].items()] + \
               [('turnaround', 'turnaround_8dir', sm['turnaround'][d])]
        row = []
        for name, sheet, box in jobs:
            kind = 'strokes' if (name == 'eyes_closed' and p['family'] == 'front34') else 'part'
            im, off, warn = cut(sheets[sheet], box, kind)
            dr = ImageDraw.Draw(boxes_img[sheet])
            dr.rectangle(box, outline=(255, 0, 0) if warn else (0, 160, 0), width=1)
            dr.text((box[0] + 2, box[1] + 1), name[:10], fill=(200, 0, 0))
            if im is None:
                info['parts'][name] = {'error': warn}; continue
            im.save(os.path.join(out_dir, d, f'{name}.png'))
            info['parts'][name] = {'size': list(im.size), 'offset_in_sheet': list(off), 'box': box, 'warnings': warn}
            row.append((name, im))
        report['directions'][d] = info
        tiles.append((d, row))
        print(f'{d:12s}', ' '.join(f"{n}:{v['size'][0]}x{v['size'][1]}{'!' if v.get('warnings') else ''}" for n, v in info['parts'].items() if 'size' in v))
    json.dump(report, open(os.path.join(out_dir, '_slices.json'), 'w'), indent=1)
    for k, im in boxes_img.items():
        im.save(os.path.join(prev, f'slice_boxes_{k}.png'))
    # contact sheet: one row per direction, every cut on a checkerboard at 1:1 (turnaround scaled to the sheet figure height)
    rows = []
    for d, row in tiles:
        fig_h = next((im.height for n, im in row if n == 'sheet_figure'), 300)
        ims = []
        for n, im in row:
            if n == 'turnaround':
                im = im.resize((round(im.width * fig_h / im.height), fig_h), Image.LANCZOS)
            ims.append((n, im))
        H = max(im.height for _, im in ims) + 30
        W = sum(im.width + 12 for _, im in ims) + 110
        canvas = Image.new('RGB', (W, H), (60, 60, 70))
        dr = ImageDraw.Draw(canvas)
        dr.text((6, 6), d, fill=(255, 255, 0))
        x = 110
        for n, im in ims:
            c = checker(im.width, im.height)
            c.paste(im, (0, 0), im)
            canvas.paste(c, (x, 22))
            dr.text((x, 6), n.replace('arm_screen_', 'arm_s').replace('leg_screen_', 'leg_s'), fill=(255, 255, 255))
            x += im.width + 12
        rows.append(canvas)
    W = max(r.width for r in rows)
    sheet = Image.new('RGB', (W, sum(r.height for r in rows)), (60, 60, 70))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(os.path.join(prev, 'parts_contact.png'))
    print('->', os.path.join(prev, 'parts_contact.png'))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'mama')
