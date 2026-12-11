"""MAMA art repairs: validated_parts_raw/ -> validated_parts/ (+ _repairs.json, previews/repairs_before_after.png).

Every repair here was found in qa/MAMA_REFERENCE_QA.md and checked by eye on the zoomed cuts. Nothing is drawn
from imagination: decals, faces and eyelids are moved from other places on the same sheets, never invented.
Asymmetric details are never mirrored (the patch decal is copied as is; only plain trouser legs may be flipped).

Decisions (user, 2026-11-18): sleeve patch on the CHARACTER'S RIGHT sleeve (brief + technical rig sheet).

Output names follow Alexander's validated_parts so its rig/animation tools run unchanged:
  reference_full, head_base, hair_front, hair_back, neck, torso, hips, arm_near, arm_far, leg_a, leg_b, eyes_closed
  front/back: arm_near/arm_far/leg_a/leg_b are just the two screen pieces (rig_v2 re-sorts them by screen x);
  the sheet name of every file is kept in _repairs.json -> source.
"""
import json, os, shutil, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'mama')
RAW = os.path.join(ROOT, 'validated_parts_raw')
OUT = os.path.join(ROOT, 'validated_parts')
DIRS = ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']
LOG = {}


def load(d, n):
    return np.asarray(Image.open(f'{RAW}/{d}/{n}.png').convert('RGBA')).copy()


def save(arr, d, n):
    Image.fromarray(arr.astype(np.uint8)).save(f'{OUT}/{d}/{n}.png')


def note(d, n, what):
    LOG.setdefault(d, {}).setdefault(n, []).append(what)


def colour_mask(a, box, test):
    x0, y0, x1, y1 = box
    m = np.zeros(a.shape[:2], bool)
    s = a[y0:y1, x0:x1].astype(int)
    m[y0:y1, x0:x1] = test(s[..., 0], s[..., 1], s[..., 2]) & (s[..., 3] > 200)
    return m


DECAL_TEST = lambda r, g, b: (np.maximum(np.maximum(r, g), b) > 110) | ((r - b > 25) & (r > 90))     # light blue / gold / silver rim


def inpaint(a, mask, radius=4):
    """fill mask with the surrounding fabric (alpha untouched)"""
    solid = a[..., 3] > 200
    if (~solid).any() and solid.any():                       # transparent pixels take the nearest opaque colour first
        _, (iy, ix) = nd.distance_transform_edt(~solid, return_indices=True)
        a[~solid, :3] = a[iy[~solid], ix[~solid], :3]
    rgb = np.ascontiguousarray(a[..., :3].astype(np.uint8))
    m = (nd.binary_dilation(mask, iterations=1) & (a[..., 3] > 0)).astype(np.uint8) * 255
    a[..., :3] = cv2.inpaint(rgb, m, radius, cv2.INPAINT_TELEA)
    return a


def paste(a, decal, cx, cy, sx=1.0, sy=1.0):
    """alpha-composite decal (RGBA) centred at (cx, cy), only where the target is opaque"""
    im = Image.fromarray(decal.astype(np.uint8))
    im = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.LANCZOS)
    dd = np.asarray(im).astype(np.float32)
    h, w = dd.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    for yy in range(h):
        for xx in range(w):
            Y, X = y0 + yy, x0 + xx
            if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1] and a[Y, X, 3] > 200:
                al = dd[yy, xx, 3] / 255
                a[Y, X, :3] = a[Y, X, :3] * (1 - al) + dd[yy, xx, :3] * al
    return a


def patch_decal():
    """the sleeve patch as drawn face-on on the cardinal LEFT torso sleeve (character's right sleeve)"""
    a = load('left', 'torso')
    m = colour_mask(a, (28, 20, 48, 45), DECAL_TEST)
    lab, n = nd.label(nd.binary_closing(m, iterations=1))
    k = 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
    m = nd.binary_fill_holes(lab == k)
    m = nd.binary_dilation(m, iterations=1)
    ys, xs = np.where(m)
    d = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    d[..., 3] = (m[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255)
    Image.fromarray(d.astype(np.uint8)).save(f'{OUT}/_patch_decal.png')
    return d, m


def side_sleeve_mask(a, box):
    """the short sleeve drawn onto a side-view torso: the rounded block inside box (whole box, opaque pixels)"""
    x0, y0, x1, y1 = box
    m = np.zeros(a.shape[:2], bool)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    m = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 4 <= 1) & (a[..., 3] > 0)    # super-ellipse ~ the sleeve block
    return m


# ---------------- face transfer for the 3/4 front views (head_base has no face on the sheet) ----------------

def features(fig, box):
    """dark eye/brow blobs and the mouth inside box of the sheet figure -> mask"""
    x0, y0, x1, y1 = box
    s = fig[y0:y1, x0:x1].astype(int)
    r, g, b, al = s[..., 0], s[..., 1], s[..., 2], s[..., 3]
    skin = (r > 180) & (r - b > 30)
    dark = (np.maximum(np.maximum(r, g), b) < 110) & (al > 200)
    mouth = (r - g > 45) & (r < 215) & (al > 200) & ~skin
    lab, n = nd.label(dark)
    keep = np.zeros_like(dark)
    big = nd.sum(dark, lab, range(1, n + 1))
    for i, ar in enumerate(big, 1):
        if 6 <= ar <= 260:                       # eyes and brows; the hair mass is far bigger
            keep |= lab == i
    lab2, n2 = nd.label(mouth)
    if n2:
        ar2 = nd.sum(mouth, lab2, range(1, n2 + 1))
        k = 1 + int(np.argmax(ar2))
        if ar2[k - 1] >= 4: keep |= lab2 == k
    m = np.zeros(fig.shape[:2], bool)
    m[y0:y1, x0:x1] = keep
    return nd.binary_dilation(m, iterations=1)


def eye_blobs(img, y_lo=0.30, y_hi=0.80, box=None):
    """tall dark ovals (this style's eyes); brows (wide), hair strands (long/diagonal) and the hair mass are rejected"""
    x0, y0, x1, y1 = box or (0, 0, img.shape[1], img.shape[0])
    s = img[y0:y1, x0:x1].astype(int)
    dark = (s[..., :3].max(-1) < 110) & (s[..., 3] > 200)
    lab, n = nd.label(dark)
    m = np.zeros(img.shape[:2], bool)
    H = y1 - y0
    for i, sl in enumerate(nd.find_objects(lab), 1):
        bl = lab[sl] == i; ar = int(bl.sum()); h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        cy = (sl[0].start + sl[0].stop) / 2
        if 25 <= ar <= 300 and h >= 0.85 * w and bl.mean() > 0.45 and y_lo * H <= cy <= y_hi * H:
            mm = np.zeros(dark.shape, bool); mm[sl] = bl; m[y0:y1, x0:x1] |= mm
    return m


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    for d in DIRS: os.makedirs(f'{OUT}/{d}', exist_ok=True)
    val = json.load(open(os.path.join(ROOT, 'qa', 'reference_validation.json')))
    decal, _ = patch_decal()
    names = {}
    for d in DIRS:
        src = sorted(f[:-4] for f in os.listdir(f'{RAW}/{d}') if f.endswith('.png'))
        parts = {n: load(d, n) for n in src}
        # ---- reference_full: the figure the parts were cut from (left: the sheet figure faces the wrong way)
        parts['reference_full'] = parts['turnaround_scaled'] if False else parts['sheet_figure']
        if d == 'left':
            t = Image.open(f'{RAW}/left/turnaround.png'); h = Image.open(f'{RAW}/left/sheet_figure.png').height
            parts['reference_full'] = np.asarray(t.resize((round(t.width * h / t.height), h), Image.LANCZOS)).copy()
            note(d, 'reference_full', 'cardinal LEFT sheet figure faces right; replaced by the turnaround LEFT figure scaled to the sheet height')
        names[d] = {}
        # ---- per-direction repairs
        if d == 'front':
            t = parts['torso']
            m = colour_mask(t, (78, 9, 98, 36), DECAL_TEST)
            m = nd.binary_dilation(nd.binary_closing(m, iterations=2), iterations=2)
            # fill with the plain fabric of the other sleeve at the mirrored spot (inpainting left a grey smear)
            W_ = t.shape[1]; ys0, xs0 = np.where(m)
            src = t.copy()
            for Y, X in zip(ys0, xs0):
                if t[Y, X, 3] > 0 and src[Y, W_ - 1 - X, 3] > 200:
                    t[Y, X, :3] = src[Y, W_ - 1 - X, :3]
            edge = nd.binary_dilation(m, iterations=1) & ~nd.binary_erosion(m, iterations=1)
            t[..., :3] = np.where(edge[..., None], cv2.GaussianBlur(t[..., :3].astype(np.uint8), (3, 3), 0), t[..., :3])
            # same place on the other sleeve: outer edge of the screen-left sleeve, decal squeezed to the sliver width
            ys, xs = np.where(m)
            cx = t.shape[1] - 1 - xs.mean(); cy = ys.mean()
            sl = decal.shape
            paste(t, decal, cx, cy, sx=(xs.max() - xs.min() + 1) / sl[1] * 0.9, sy=(ys.max() - ys.min() + 1) / sl[0] * 0.9)
            note(d, 'torso', 'sleeve patch moved from the screen-right sleeve (character LEFT) to the screen-left sleeve (character RIGHT); old patch inpainted with fabric, new one = patch decal squeezed to the same sliver size, not mirrored')
        if d == 'front_right':
            a = parts['arm_near']
            # near arm = character's right arm (screen-left): patch on the outer face of the sleeve cap, as in the rig sheet's big drawing
            paste(a, decal, cx=a.shape[1] * 0.42, cy=a.shape[0] * 0.16, sx=0.75, sy=0.80)
            note(d, 'arm_near', 'added the sleeve patch (character RIGHT sleeve) on the sleeve cap, decal scaled 0.75x0.80 for the 3/4 turn')
        if d in ('left', 'right'):
            t = parts['torso']
            box = (19, 22, 51, 58) if d == 'left' else (11, 21, 41, 58)
            m = side_sleeve_mask(t, box)
            inpaint(t, m, radius=6)
            note(d, 'torso', f'removed the near short sleeve drawn onto the torso (box {box}); arm_near carries the sleeve, so it no longer doubles when the arm swings')
        # side views (rig_v2 convention): facing screen-right shows the character's RIGHT side, facing left the LEFT side.
        # left view: the emblem at the chest edge is correct (left chest) and stays; the patch sat on the removed torso
        # sleeve (= character LEFT sleeve, wrong) and is not carried over. right view: near arm = character RIGHT arm.
        if d == 'right':
            a = parts['arm_near']
            paste(a, decal, cx=a.shape[1] * 0.50, cy=a.shape[0] * 0.17, sx=0.85, sy=0.85)
            note(d, 'arm_near', 'added the sleeve patch: the right view shows the character RIGHT arm (the sheet figure has it there, the cut pieces did not)')
        if d == 'left':
            note(d, 'torso', 'the patch on the removed torso sleeve was on the character LEFT sleeve (wrong side) and is gone with it; arm_near (character LEFT arm) gets no patch; the chest-edge emblem is the LEFT chest and stays')
            lf = parts['leg_far']
            parts['leg_far'] = lf[:, ::-1].copy()
            note(d, 'leg_far', 'shoe pointed right while the character faces left -> flipped horizontally (plain trouser leg + shoe, no one-sided detail)')
        # ---- 3/4 front: face from the sheet figure onto the blank head_base
        if d in ('front_right', 'front_left'):
            fig = parts['sheet_figure']
            hb = parts['head_base']
            p = val[d]['parts']['head_base']
            PAD = 30
            x0, y0 = p['xy'][0] - PAD, p['xy'][1] - PAD
            w, h = p['wh']
            box = (max(0, x0), max(0, y0), min(fig.shape[1], x0 + w), min(fig.shape[0], y0 + h))
            em = eye_blobs(fig, 0.30, 0.80, box)        # the face patch is a soft ellipse from the brows to the mouth
            ys, xs = np.where(em)
            ex0, ex1, ey0, ey1 = xs.min(), xs.max(), ys.min(), ys.max()
            eh, ew = ey1 - ey0 + 1, ex1 - ex0 + 1
            fx0, fx1 = ex0 - 0.15 * ew, ex1 + 0.15 * ew
            fy0, fy1 = ey0 - 0.9 * eh, ey1 + 1.6 * eh
            fcx, fcy, frx, fry = (fx0 + fx1) / 2, (fy0 + fy1) / 2, (fx1 - fx0) / 2, (fy1 - fy0) / 2
            s = p['s']
            add = np.zeros(hb.shape[:2] + (3,), np.float32); wgt = np.zeros(hb.shape[:2], np.float32)
            Fi = Image.fromarray(fig[..., :3].astype(np.uint8)).resize((round(fig.shape[1] / s), round(fig.shape[0] / s)), Image.LANCZOS)
            F = np.asarray(Fi).astype(np.float32)
            ox_, oy_ = x0 / s, y0 / s                      # figure (resized) -> head_base offset
            for hy in range(hb.shape[0]):
                for hx in range(hb.shape[1]):
                    if hb[hy, hx, 3] < 200: continue
                    X, Y = hx * s + x0, hy * s + y0       # figure coordinates
                    rr = ((X - fcx) / frx) ** 2 + ((Y - fcy) / fry) ** 2
                    if rr >= 1: continue
                    fyy, fxx = int(round(hy + oy_)), int(round(hx + ox_))
                    if not (0 <= fyy < F.shape[0] and 0 <= fxx < F.shape[1]): continue
                    if fig[min(fig.shape[0] - 1, int(Y)), min(fig.shape[1] - 1, int(X)), 3] < 200: continue
                    add[hy, hx] = F[fyy, fxx]; wgt[hy, hx] = min(1.0, (1 - rr) / 0.35)    # feathered rim
            # match the figure's skin tone to head_base inside the patch so the rim does not show
            sk_f = add[(wgt > 0.9)]; sk_h = hb[(wgt > 0.9)][:, :3].astype(np.float32)
            if len(sk_f):
                med_f = np.median(sk_f[sk_f.min(1) > 150], 0) if (sk_f.min(1) > 150).any() else np.median(sk_f, 0)
                med_h = np.median(sk_h, 0)
                add += (med_h - med_f)
            am = wgt > 0
            hb[..., :3] = np.clip(hb[..., :3] * (1 - wgt[..., None]) + add * wgt[..., None], 0, 255)
            am = am & (np.abs(add - np.median(hb[am][:, :3], 0)).max(-1) > 40)
            note(d, 'head_base', f'face (eyes, brows, mouth: {int(am.sum())} px) copied from this panel\'s own full figure at the fitted head position; the sheet head_base was blank')
            # eyes_closed: head_base with the eyes painted over and the sheet's eyelid strokes on top
            ec = hb.copy()
            closed_src = parts.get('eyes_closed')
            eye_mask = nd.binary_dilation(eye_blobs(hb, 0.30, 0.85), iterations=2)
            skin = np.median(hb[(hb[..., 3] > 200) & ~am][:, :3], 0)
            ec[eye_mask, :3] = skin
            ec = inpaint(ec, eye_mask, radius=3)
            if closed_src is not None and eye_mask.any():
                # the sheet strokes are two arcs; each goes on its own eye, scaled to that eye's width
                cd = closed_src[..., 3] > 60
                l2, n2 = nd.label(cd)
                strokes = sorted([l2 == i for i in range(1, n2 + 1) if (l2 == i).sum() >= 6], key=lambda m_: np.where(m_)[1].mean())
                le, ne = nd.label(eye_mask)
                eyes_ = sorted([le == i for i in range(1, ne + 1)], key=lambda m_: np.where(m_)[1].mean())
                for em_, sm in zip(eyes_, strokes):
                    yy, xx = np.where(em_); ey_, ex_, ew_ = yy.mean(), xx.mean(), xx.max() - xx.min() + 1
                    sy2, sx2 = np.where(sm); dcl = closed_src[sy2.min():sy2.max() + 1, sx2.min():sx2.max() + 1].copy()
                    dcl[..., 3] = (sm[sy2.min():sy2.max() + 1, sx2.min():sx2.max() + 1] * closed_src[sy2.min():sy2.max() + 1, sx2.min():sx2.max() + 1, 3])
                    sc = ew_ / dcl.shape[1] * 1.25
                    paste(ec, dcl, ex_, ey_ + 1, sx=sc, sy=sc)
            parts['eyes_closed'] = ec
            note(d, 'eyes_closed', 'built on the repaired head_base: open eyes painted with skin, the sheet eyelid strokes scaled onto the eye positions')
        # front / left / right: sheet eyes_closed is a separate full head of another size -> rebuild on head_base
        if d in ('front', 'left', 'right'):
            hb = parts['head_base']; cl = parts['eyes_closed']
            dark = (hb[..., :3].max(-1) < 110) & (hb[..., 3] > 200)
            dark[: int(hb.shape[0] * 0.35)] = False
            lab, n = nd.label(dark)
            eye_mask = np.zeros(dark.shape, bool)
            for i in range(1, n + 1):
                bl = lab == i; ar = bl.sum()
                yy, xx = np.where(bl)
                if ar < 15 or ar > 300: continue
                if (xx.max() - xx.min()) > 2.2 * (yy.max() - yy.min() + 1): continue     # brow
                eye_mask |= bl
            eye_mask = nd.binary_dilation(eye_mask, iterations=1)
            ec = hb.copy()
            skin = np.median(hb[(hb[..., 3] > 200) & ~dark][:, :3], 0)
            ec[eye_mask, :3] = skin
            ec = inpaint(ec, eye_mask, radius=3)
            # eyelid strokes from the sheet's closed-eye head: its dark blobs in the eye band
            cd = (cl[..., :3].max(-1) < 120) & (cl[..., 3] > 200)
            cd[: int(cl.shape[0] * 0.35)] = False; cd[int(cl.shape[0] * 0.75):] = False
            lab2, n2 = nd.label(cd)
            strokes = [lab2 == i for i in range(1, n2 + 1) if (lab2 == i).sum() >= 8]
            lab_e, ne = nd.label(eye_mask)
            eye_c = sorted([nd.center_of_mass(eye_mask, lab_e, i) for i in range(1, ne + 1)], key=lambda c: c[1])
            str_c = sorted([(np.where(s)[0].mean(), np.where(s)[1].mean(), s) for s in strokes], key=lambda c: c[1])
            sc = hb.shape[1] / cl.shape[1] if d == 'front' else 1.0
            sc = 1.0
            for (ey, ex), (sy_, sx_, sm) in zip(eye_c, str_c):
                yy, xx = np.where(sm)
                y0_, y1_, x0_, x1_ = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
                dcl = cl[y0_:y1_, x0_:x1_].copy(); dcl[..., 3] = sm[y0_:y1_, x0_:x1_] * 255
                paste(ec, dcl, ex, ey + 1, sx=sc, sy=sc)
            parts['eyes_closed'] = ec
            note(d, 'eyes_closed', f'rebuilt on head_base ({len(eye_c)} eyes painted with skin, {min(len(eye_c), len(str_c))} eyelid strokes from the sheet eyes_closed head); the sheet version is a separate head of another size')
        # ---- rename to the names the rig tools use
        fam = {'front': 'fb', 'back': 'fb'}.get(d, 'nf')
        if fam == 'fb':
            ren = {'arm_screen_left': 'arm_near', 'arm_screen_right': 'arm_far', 'leg_screen_left': 'leg_a', 'leg_screen_right': 'leg_b'}
        else:
            ren = {'arm_near': 'arm_near', 'arm_far': 'arm_far', 'leg_near': 'leg_a', 'leg_far': 'leg_b'}
        for n in ('reference_full', 'head_base', 'hair_front', 'hair_back', 'neck', 'torso', 'hips', 'eyes_closed') + tuple(ren):
            if n not in parts: continue
            out = ren.get(n, n)
            save(parts[n], d, out)
            names[d][out] = n
    # before/after sheet of every repaired part
    tiles = []
    for d, items in LOG.items():
        for n in items:
            src = names[d].get(n, n) if n in names[d] else n
            outn = {v: k for k, v in names[d].items()}.get(n, n)
            try:
                b = Image.open(f'{RAW}/{d}/{n}.png').convert('RGBA') if n != 'reference_full' else Image.open(f'{RAW}/{d}/sheet_figure.png').convert('RGBA')
                if n == 'eyes_closed': b = Image.open(f'{RAW}/{d}/head_base.png').convert('RGBA')
                a = Image.open(f'{OUT}/{d}/{outn}.png').convert('RGBA')
            except FileNotFoundError:
                continue
            S = 3 if max(a.size) < 150 else 1
            tiles.append((f'{d}/{n}', b.resize((b.width * S, b.height * S), Image.NEAREST), a.resize((a.width * S, a.height * S), Image.NEAREST)))
    W = sum(max(b.width, a.width) + 16 for _, b, a in tiles)
    H = max(b.height + a.height for _, b, a in tiles) + 40
    o = Image.new('RGB', (W, H), (255, 0, 255)); dr = ImageDraw.Draw(o); x = 0
    for t, b, a in tiles:
        dr.text((x, 2), t, fill=(0, 0, 0)); o.paste(b, (x, 16), b); o.paste(a, (x, 24 + b.height), a)
        x += max(b.width, a.width) + 16
    os.makedirs(os.path.join(ROOT, 'previews'), exist_ok=True)
    o.save(os.path.join(ROOT, 'previews', 'repairs_before_after.png'))
    json.dump({'decisions': {'sleeve_patch': 'character RIGHT sleeve (user, 2026-11-18)'}, 'repairs': LOG, 'source_names': names},
              open(f'{OUT}/_repairs.json', 'w'), indent=1)
    for d, items in LOG.items():
        for n, w in items.items():
            for x in w: print(f'{d:12s} {n:14s} {x[:110]}')


if __name__ == '__main__':
    main()
