"""Hair pieces re-fitted to the turnaround figure's hair, relative to the face, on a finished rig. Any character.

  .venv/bin/python fit_hair_to_reference.py <ch> <dir> [--match-face <other_dir>] [--dry]

Why (Milo left, review 2026-11-26): the left parts sheet drew the hair taller and fuller than the turnaround figure
(sheet hair 0.905-0.959 vs head 0.780 when fitted). normalize_heads.py matches the whole head height, so in the left
view the tall hair made the face small and the head looked swollen at the back - only in that view.
  1. face = skin pixels of the head in the figure vs the head_base piece: the figure is mapped onto the rig so the two
     faces have the same height and centre (scale + offset only)
  2. hair = hair-coloured pixels above the collar in the figure; the rig's hair pieces (hair_front, hair_back and their
     children) are scaled about the face centre and moved, searching scale 0.70-1.15 and +-12 % of the face height,
     for the best overlap (IoU) with the figure's hair. head_base, glasses, eyelids stay as they are.
  3. --match-face: the whole head group is then scaled about its bottom centre so face height / body height equals
     that of <other_dir> (the mirror view), so the face reads the same size when the character turns.
Nothing is drawn. Run calib8 afterwards. Writes rigs/<dir>.json and rigs/_hair_fit.json.
"""
import json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CH, D = sys.argv[1], sys.argv[2]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander'
                       else os.path.join(HERE, '..', 'characters', CH)) + '/'
os.environ['SPRITE_CHAR_ROOT'] = ROOT
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
sys.path.insert(0, HERE)
from rig8 import Rig                                   # noqa: E402
from scipy import ndimage as nd                        # noqa: E402
from normalize_heads import subtree, measure           # noqa: E402

DRY = '--dry' in sys.argv
MATCH = sys.argv[sys.argv.index('--match-face') + 1] if '--match-face' in sys.argv else None
PAD = 300


def render_alpha(rig, names, size):
    return np.asarray(rig.render({n: {'opacity': 0} for n in rig.parts if n not in names}, size=size, k=1, ox=PAD, oy=PAD))


def bbox(m):
    ys, xs = np.where(m); return xs.min(), ys.min(), xs.max(), ys.max()


def face_ratio(d, j):
    rig = Rig(d, j); ref = j['norm']['ref_size']; size = (ref[0] + 2 * PAD, ref[1] + 2 * PAD)
    f = render_alpha(rig, {'head_base'}, size)[..., 3] > 128; a = render_alpha(rig, set(rig.parts), size)[..., 3] > 128
    return (bbox(f)[3] - bbox(f)[1]) / (bbox(a)[3] - bbox(a)[1])


def main():
    rp = f'{ROOT}rigs/{D}.json'; j = json.load(open(rp)); P = j['parts']
    rig = Rig(D, j); ref = j['norm']['ref_size']; size = (ref[0] + 2 * PAD, ref[1] + 2 * PAD)
    hair_names = set()
    for n in ('hair_front', 'hair_back'):
        if n in P: hair_names |= subtree(P, n)
    face_rgba = render_alpha(rig, {'head_base'}, size); face_piece = face_rgba[..., 3] > 128
    hair_rgba = render_alpha(rig, hair_names, size); hair_piece = hair_rgba[..., 3] > 128
    skin = np.median(face_rgba[face_piece][:, :3], 0); hcol = np.median(hair_rgba[hair_piece][:, :3], 0)
    gl = render_alpha(rig, subtree(P, 'glasses') if 'glasses' in P else set(), size)[..., 3] > 128
    # the SAME colour rules on the rig's own rest render and on the figure: visible skin of the head, visible hair
    def masks(img):
        a = img[..., 3] > 128; ys, _ = np.where(a); top, bot = ys.min(), ys.max()
        up = np.zeros_like(a); up[: int(top + 0.50 * (bot - top))] = True
        c = img[..., :3].astype(float)
        sk = (np.abs(c - skin).max(-1) < 30) & ((c[..., 0] - c[..., 2]) > 0.75 * (skin[0] - skin[2])) & a & up; lab, n = nd.label(sk)   # R-B: skin, not the cream shirt
        sz = nd.sum(sk, lab, range(1, n + 1)); big = 1 + int(np.argmax(sz))
        # face = biggest skin blob up top + the skin pieces the glasses / hair split off it (ear, cheek) above its chin
        y0, x0, y1, x1 = *bbox(lab == big)[1::-1], *bbox(lab == big)[3:1:-1]
        cm = nd.center_of_mass(sk, lab, range(1, n + 1))
        sk = np.isin(lab, [i + 1 for i, (cy, cx) in enumerate(cm) if sz[i] > 0.01 * sz[big - 1] and y0 <= cy <= y1])
        hr = (np.abs(c - hcol).max(-1) < 30) & (c.max(-1) > 38) & a & up    # not the black glasses frame
        return sk, nd.binary_opening(hr, iterations=1)
    full = render_alpha(rig, set(rig.parts) - {'eyes_closed'}, size)
    face, _ = masks(full)
    hair = hair_piece & ~gl                                                # pieces as they move (minus glasses)
    R = np.asarray(Image.open(f'{ROOT}{j.get("parts_dir", "parts")}/{D}/reference_full.png').convert('RGBA'))
    rskin, rhair = masks(R)
    fx0, fy0, fx1, fy1 = bbox(face); rx0, ry0, rx1, ry1 = bbox(rskin)
    sc = (fy1 - fy0) / (ry1 - ry0)
    cfx, cfy = (fx0 + fx1) / 2, (fy0 + fy1) / 2; crx, cry = (rx0 + rx1) / 2, (ry0 + ry1) / 2
    # figure hair mapped into rig coords (visible face on visible face)
    yy, xx = np.where(rhair); X = np.round(cfx + (xx - crx) * sc).astype(int); Y = np.round(cfy + (yy - cry) * sc).astype(int)
    ok = (X >= 0) & (X < size[0]) & (Y >= 0) & (Y < size[1]); target = np.zeros_like(hair); target[Y[ok], X[ok]] = True
    target = nd.binary_closing(target, iterations=2)
    vis_hair = masks(full)[1]
    iou_vis = (vis_hair & target).sum() / max(1, (vis_hair | target).sum())
    print(f'{D}: visible face scale figure->rig {sc:.3f}, visible hair IoU now {iou_vis:.3f}')
    if os.environ.get('HAIRDBG'):
        v = np.zeros(hair.shape + (3,), np.uint8); v[vis_hair] = (200, 60, 60); v[target] += np.array((0, 120, 200), np.uint8)
        v[face] = (255, 210, 160); m = np.zeros_like(face); yy, xx = np.where(rskin); X = np.round(cfx + (xx - crx) * sc).astype(int); Y = np.round(cfy + (yy - cry) * sc).astype(int)
        ok = (X >= 0) & (X < size[0]) & (Y >= 0) & (Y < size[1]); m[Y[ok], X[ok]] = True; v[m & ~face] = (120, 255, 120)
        Image.fromarray(v).save(os.environ['HAIRDBG'])
    # search: scale hair about the face centre + offset
    hy, hx = np.where(hair); fh = fy1 - fy0
    best = (-1, 1, 0, 0)
    for k in np.arange(0.60, 1.151, 0.01):
        X0 = np.round(cfx + (hx - cfx) * k).astype(int); Y0 = np.round(cfy + (hy - cfy) * k).astype(int)
        for dy in range(-int(0.12 * fh), int(0.12 * fh) + 1, 3):
            for dx in range(-int(0.12 * fh), int(0.12 * fh) + 1, 3):
                Xs, Ys = X0 + dx, Y0 + dy; v = (Xs >= 0) & (Xs < size[0]) & (Ys >= 0) & (Ys < size[1])
                m = np.zeros_like(hair); m[Ys[v], Xs[v]] = True
                iou = (m & target).sum() / max(1, (m | target).sum())
                if iou > best[0]: best = (iou, k, dx, dy)
    iou0 = (hair & target).sum() / max(1, (hair | target).sum())
    iou, k, dx, dy = best
    print(f'{D}: hair IoU with the figure {iou0:.3f} -> {iou:.3f}  (hair x{k:.2f}, move {dx:+d},{dy:+d} px)')
    ax, ay = cfx - PAD, cfy - PAD
    for n in hair_names:
        p = P[n]; p['x'] = round(ax + (p['x'] - ax) * k + dx, 2); p['y'] = round(ay + (p['y'] - ay) * k + dy, 2); p['s'] = round(p['s'] * k, 4)
    rec = {'hair_iou_before': round(float(iou0), 4), 'hair_iou_after': round(float(iou), 4), 'hair_scale': round(float(k), 3), 'hair_move_px': [dx, dy]}
    if MATCH:
        want = face_ratio(MATCH, json.load(open(f'{ROOT}rigs/{MATCH}.json')))
        for _ in range(3):
            have = face_ratio(D, j)
            if abs(have - want) < 0.002: break
            r, hh, tot, anchor = measure(D, j); f = want / have
            # head group height scales with f; total = tot - hh + f*hh  -> solve for the head scale that gives `want`
            kk = f * (tot - hh) / (tot - f * hh) if tot - f * hh > 0 else f
            for n in subtree(P, 'head_base'):
                p = P[n]; p['x'] = round(anchor[0] + (p['x'] - anchor[0]) * kk, 2); p['y'] = round(anchor[1] + (p['y'] - anchor[1]) * kk, 2); p['s'] = round(p['s'] * kk, 4)
        rec['face_ratio_target'] = round(want, 4); rec['face_ratio_after'] = round(face_ratio(D, j), 4)
        print(f'{D}: face / body {rec["face_ratio_after"]:.3f} (target {want:.3f} from {MATCH})')
    j.setdefault('fit', {})['hair_fit'] = f'fit_hair_to_reference.py 2026-11-26: hair x{k:.2f} on the figure hair (IoU {iou0:.3f}->{iou:.3f})' + (f', face matched to {MATCH}' if MATCH else '')
    if not DRY:
        json.dump(j, open(rp, 'w'), indent=1)
        lp = f'{ROOT}rigs/_hair_fit.json'; log = json.load(open(lp)) if os.path.exists(lp) else {}; log[D] = rec; json.dump(log, open(lp, 'w'), indent=1)


if __name__ == '__main__':
    main()
