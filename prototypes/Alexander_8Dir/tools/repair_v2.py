"""Repairs on the v2 parts (validated_parts_raw/ -> validated_parts/). Every repaired or new file is listed in
validated_parts/_repairs.json; untouched parts are copied as they are.

1. left/right torso: the near arm is drawn into the torso piece. Find it by matching the separate arm piece inside
   the torso, cut it out, rebuild the shirt row by row (only between the shirt's own edges, so the hand that hung
   below the hem becomes transparent) and inpaint the hidden shirt from the surrounding fabric.
   arm_far (new): the near arm, 92% size, 12% darker (it is on the shadow side, behind the body).
2. back legs: the two legs were drawn touching and were split on a straight line. Round the cut corners and shade
   the inner edge so each reads as a full round trouser leg.
3. eyes_closed: one overlay per face-visible direction, exactly the size of head_base.
   front / left / right: skin patch over each detected eye + the sheet's own eyelid strokes on top.
   front_right / front_left: the sheet's closed-eye head is scaled/aligned onto head_base and only the eye areas kept."""
import json, os, shutil
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from common import ROOT, DIRS
from eyelids8 import find_eyes
from toe_check import toe_sign

RAW, OUT = ROOT + 'validated_parts_raw/', ROOT + 'validated_parts/'
LOG = {}

def load(d, n): return Image.open(f'{RAW}{d}/{n}.png').convert('RGBA')
def note(d, n, what): LOG.setdefault(d, {})[n] = what

# ---------------------------------------------------------------- 1. side torso + far arm
def fix_side_torso(d):
    torso = np.asarray(load(d, 'torso')).astype(np.float32); arm = load(d, 'arm_near')
    ta = torso[..., 3] > 128
    best = None
    for s in np.arange(0.85, 1.16, 0.03):
        im = arm.resize((max(2, round(arm.width * s)), max(2, round(arm.height * s))), Image.LANCZOS)
        if im.width >= torso.shape[1] or im.height >= torso.shape[0]: continue
        T = np.asarray(im.convert('RGB')).astype(np.float32); M = (np.asarray(im.getchannel('A')) > 128).astype(np.float32)
        res = cv2.matchTemplate(torso[..., :3].copy(), T, cv2.TM_SQDIFF, mask=np.repeat(M[..., None], 3, 2)) / max(1, M.sum())
        mn, _, loc, _ = cv2.minMaxLoc(res)
        if best is None or mn < best[0]: best = (mn, s, loc, M)
    mn, s, (x0, y0), M = best
    arm_mask = np.zeros(ta.shape, bool); h, w = M.shape
    arm_mask[y0:y0 + h, x0:x0 + w] = M > 0
    rgbf = torso[..., :3]; r, g, b = rgbf[..., 0], rgbf[..., 1], rgbf[..., 2]
    skin = (r > 170) & (g > 120) & (r - b > 40) & ta                    # forearm / hand
    cuff = (rgbf.min(-1) > 140) & ((rgbf.max(-1) - rgbf.min(-1)) < 45) & ta   # white/grey sleeve cuff incl. its shading
    maroon = (r > g + 35) & (r > b + 20) & (r < 200) & ta                # shirt fabric
    near = nd.binary_dilation(arm_mask, iterations=6)
    arm_mask = (nd.binary_dilation(arm_mask, iterations=3) | ((skin | cuff) & near)) & ta
    arm_mask = (nd.binary_dilation(arm_mask, iterations=1) | nd.binary_dilation(cuff & near, iterations=3)) & ta
    if d == 'right':
        # mirror check: an emblem fragment sits at the collar of this sheet's (left-facing) torso; mirrored it lands on
        # the character's RIGHT chest, so it is painted out with the surrounding fabric
        gold = (r > 150) & (g > 95) & (b < 110) & (r - b > 70) & (g - b > 25) & ta
        arm_mask |= nd.binary_dilation(gold, iterations=2) & ta
        note(d, 'torso.png (emblem)', f'repaired: emblem fragment painted out ({int(gold.sum())} px) - it would be on the wrong chest after mirroring')
    shirt = maroon & ~arm_mask
    sil = np.zeros_like(ta)
    rows = np.where(shirt.sum(1) >= 3)[0]
    for y in range(rows.min(), rows.max() + 1):
        xs = np.where(shirt[y])[0]
        if len(xs) >= 3: sil[y, xs.min():xs.max() + 1] = True
    sil = nd.binary_closing(sil, iterations=3)
    keep = ta & ~arm_mask & sil                                          # original pixels that stay
    hole = (sil & ~keep).astype(np.uint8) * 255
    src = np.where(keep[..., None], rgbf, 0).astype(np.uint8)
    inpaint_mask = ((~keep) | (hole > 0)).astype(np.uint8) * 255         # fill only from kept fabric
    filled = cv2.inpaint(cv2.cvtColor(src, cv2.COLOR_RGB2BGR), inpaint_mask, 7, cv2.INPAINT_TELEA)
    filled = cv2.cvtColor(filled, cv2.COLOR_BGR2RGB).astype(np.float32)
    out = np.zeros_like(torso)
    out[..., :3] = np.where(keep[..., None], rgbf, filled)
    alpha = np.where(keep, torso[..., 3], np.where(hole > 0, 255, 0)).astype(np.float32)
    out[..., 3] = cv2.GaussianBlur(alpha, (3, 3), 0.6) * sil
    Image.fromarray(out.round().astype(np.uint8)).save(f'{OUT}{d}/torso.png')
    Image.fromarray((np.dstack([torso[..., :3], arm_mask * 255])).astype(np.uint8)).save(f'{OUT}{d}/_removed_arm_from_torso.png')
    note(d, 'torso.png', f'repaired: drawn-in arm removed ({int(arm_mask.sum())} px), hidden shirt inpainted ({int((hole > 0).sum())} px)')
    # far arm: near arm, slightly smaller and darker
    a = np.asarray(arm).astype(np.float32); a[..., :3] *= 0.88
    far = Image.fromarray(a.round().astype(np.uint8)); far = far.resize((round(far.width * 0.92), round(far.height * 0.92)), Image.LANCZOS)
    far.save(f'{OUT}{d}/arm_far.png')
    note(d, 'arm_far.png', 'new: generated from arm_near (92% size, 12% darker), sits behind the torso')

# ---------------------------------------------------------------- 2. back legs
def round_inner_edge(im, inner_side):
    a = np.asarray(im).astype(np.float32); al = a[..., 3] > 128
    H, W = al.shape
    xs_edge = np.array([ (np.where(al[y])[0].max() if inner_side == 'right' else np.where(al[y])[0].min()) if al[y].any() else -1 for y in range(H)])
    rows = np.where(xs_edge >= 0)[0]; y0, y1 = rows.min(), rows.max()
    rad = max(4, int(W * 0.18))
    out = a.copy()
    for y in rows:
        e = xs_edge[y]
        # round the two corners on the cut side
        dy = min(y - y0, y1 - y)
        inset = 0 if dy >= rad else int(round(rad - np.sqrt(max(0, rad ** 2 - (rad - dy) ** 2))))
        if inner_side == 'right':
            out[y, max(0, e - inset + 1):, 3] = 0
            span = range(max(0, e - inset - 7), e - inset + 1)
            for i, x in enumerate(span):                        # shade toward the inner edge, soft last pixel
                k = (i + 1) / len(span); out[y, x, :3] *= 1 - 0.22 * k
            out[y, max(0, e - inset), 3] *= 0.5
        else:
            out[y, :min(W, e + inset), 3] = 0
            span = range(e + inset, min(W, e + inset + 8))
            for i, x in enumerate(span):
                k = 1 - i / len(span); out[y, x, :3] *= 1 - 0.22 * k
            out[y, min(W - 1, e + inset), 3] *= 0.5
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))

def fix_back_legs():
    d = 'back'
    round_inner_edge(load(d, 'leg_a'), 'right').save(f'{OUT}{d}/leg_a.png')
    round_inner_edge(load(d, 'leg_b'), 'left').save(f'{OUT}{d}/leg_b.png')
    for n in ('leg_a.png', 'leg_b.png'):
        note(d, n, 'repaired: straight split edge rounded at both ends and shaded so the leg reads round')

# ---------------------------------------------------------------- 3. closed eyes
def skin_of(h):
    q = h.reshape(-1, 4).astype(np.float64); q = q[q[:, 3] > 250]
    lum = (q[:, :3] * [0.299, 0.587, 0.114]).sum(1)
    return np.median(q[(lum > 150) & (q[:, 0] > q[:, 2] + 25)][:, :3], 0)

def eye_ellipses(eyes, W, H, SS=4):
    m = Image.new('L', (W * SS, H * SS), 0); dr = ImageDraw.Draw(m)
    for x0, y0, x1, y1, _ in eyes:
        ew, eh = x1 - x0, y1 - y0
        dr.ellipse([(x0 - ew * 0.35) * SS, (y0 - eh * 0.22) * SS, (x1 + ew * 0.35) * SS, (y1 + eh * 0.15) * SS], fill=255)
    return np.asarray(m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255

def eyes_from_marks(d):
    head = load(d, 'head_base'); h = np.asarray(head).astype(np.float32); W, H = head.size
    eyes = find_eyes(h.astype(int)); skin = skin_of(h)
    m = eye_ellipses(eyes, W, H)
    out = np.zeros((H, W, 4), np.float32); out[..., :3] = skin; out[..., 3] = m * 255
    marks = load(d, 'eyelid_marks'); ma = np.asarray(marks).astype(np.float32)
    lab, n = nd.label(nd.binary_dilation(ma[..., 3] > 60, iterations=3))
    groups = sorted([sl for sl in nd.find_objects(lab)], key=lambda sl: sl[1].start)
    used = []
    for (x0, y0, x1, y1, _), sl in zip(sorted(eyes), groups if len(groups) == len(eyes) else [None] * len(eyes)):
        sl = sl or (slice(0, ma.shape[0]), slice(0, ma.shape[1]))
        piece = Image.fromarray(ma[sl].astype(np.uint8))
        tw = (x1 - x0) * 1.25; k = tw / piece.width
        piece = piece.resize((max(2, round(piece.width * k)), max(2, round(piece.height * k))), Image.LANCZOS)
        cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.60
        layer = Image.new('RGBA', (W, H)); layer.alpha_composite(piece, (int(round(cx - piece.width / 2)), int(round(cy - piece.height / 2))))
        L = np.asarray(layer).astype(np.float32); la = L[..., 3:] / 255
        out[..., :3] = out[..., :3] * (1 - la) + L[..., :3] * la; out[..., 3] = np.maximum(out[..., 3], L[..., 3])
        used.append([int(x0), int(y0), int(x1), int(y1)])
    Image.fromarray(out.round().astype(np.uint8)).save(f'{OUT}{d}/eyes_closed.png')
    note(d, 'eyes_closed.png', f'new: skin patch over {len(eyes)} eye(s) + the sheet\'s eyelid strokes, same canvas as head_base')

def eyes_from_face(d):
    head = load(d, 'head_base'); face = load(d, 'eyes_closed_face')
    h = np.asarray(head).astype(np.float32); W, H = head.size
    # scale the closed-eye head to the bald head by silhouette width, then align by masked matching on skin
    best = None
    for k in np.arange(0.9, 1.5, 0.02) * (W / face.width):
        f = face.resize((max(2, round(face.width * k)), max(2, round(face.height * k))), Image.LANCZOS)
        pad = 12; canvas = np.zeros((H + 2 * pad, W + 2 * pad, 3), np.float32); canvas[pad:pad + H, pad:pad + W] = h[..., :3]
        if f.width >= canvas.shape[1] or f.height >= canvas.shape[0]: continue
        T = np.asarray(f.convert('RGB')).astype(np.float32); M = (np.asarray(f.getchannel('A')) > 200).astype(np.float32)
        res = cv2.matchTemplate(canvas, T, cv2.TM_SQDIFF, mask=np.repeat(M[..., None], 3, 2)) / max(1, M.sum())
        mn, _, loc, _ = cv2.minMaxLoc(res)
        if best is None or mn < best[0]: best = (mn, k, (loc[0] - pad, loc[1] - pad), f)
    mn, k, (ox, oy), f = best
    layer = Image.new('RGBA', (W, H)); layer.alpha_composite(f, (ox, oy)) if ox >= 0 and oy >= 0 else layer.paste(f, (ox, oy), f)
    L = np.asarray(layer).astype(np.float32)
    eyes = find_eyes(h.astype(int))
    m = eye_ellipses(eyes, W, H) * (L[..., 3] / 255) * (h[..., 3] / 255)
    out = np.dstack([L[..., :3], m * 255])
    Image.fromarray(out.round().astype(np.uint8)).save(f'{OUT}{d}/eyes_closed.png')
    note(d, 'eyes_closed.png', f'repaired: sheet closed-eye head scaled x{k:.2f} and aligned onto head_base, only the {len(eyes)} eye areas kept')

def eyes_drawn(d):
    """skin lid over each eye found on head_base + a soft downward lash arc (the curve of the sheet's closed-eye head).
    The sheet's own strokes (front/side) are 2-4 px thin at this resolution and its closed-eye heads (3/4) use different
    face proportions, so neither lines up with head_base reliably; this keeps size and position exact."""
    head = load(d, 'head_base'); h = np.asarray(head).astype(np.float32); W, H = head.size; SS = 4
    eyes = find_eyes(h.astype(int)); skin = skin_of(h)
    out = np.zeros((H, W, 4), np.float32)
    m = eye_ellipses(eyes, W, H)
    out[..., :3] = skin; out[..., 3] = m * 255
    lash = Image.new('L', (W * SS, H * SS), 0); dr = ImageDraw.Draw(lash)
    for x0, y0, x1, y1, _ in eyes:
        ew, eh = x1 - x0, y1 - y0; cy = y0 + eh * 0.55
        cx = (x0 + x1) / 2; ew = max(ew, eh * 0.75)                   # profile eyes are narrow: keep the lash readable
        x0, x1 = cx - ew / 2, cx + ew / 2
        dr.arc([(x0 - ew * 0.15) * SS, (cy - eh * 0.30) * SS, (x1 + ew * 0.15) * SS, (cy + eh * 0.30) * SS],
               start=20, end=160, fill=255, width=max(2, int(eh * 0.16 * SS)))
    l = np.asarray(lash.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    out[..., :3] = out[..., :3] * (1 - l[..., None]) + np.array([62, 40, 36], np.float32) * l[..., None]
    out[..., 3] = np.maximum(out[..., 3], l * 255)
    Image.fromarray(out.round().astype(np.uint8)).save(f'{OUT}{d}/eyes_closed.png')
    note(d, 'eyes_closed.png', f'new: lid + lash drawn over the {len(eyes)} eye(s) detected on head_base (same canvas, exact position)')

def trim_hips(d):
    """hips only has to fill the crotch at the top; its leg-hole edges showed between the legs, so the lower part
    fades out (same canvas size, so the rig position does not change)"""
    im = np.asarray(load(d, 'hips')).astype(np.float32); al = im[..., 3] > 128
    ys = np.where(al.any(1))[0]; y0, y1 = ys.min(), ys.max()
    cut0, cut1 = y0 + (y1 - y0) * 0.40, y0 + (y1 - y0) * 0.62
    ramp = np.clip((cut1 - np.arange(im.shape[0])) / (cut1 - cut0), 0, 1)
    im[..., 3] *= ramp[:, None]
    Image.fromarray(im.round().astype(np.uint8)).save(f'{OUT}{d}/hips.png')
    note(d, 'hips.png', 'repaired: lower 40% faded out so the shorts\' leg-hole edges never show between the legs')

FACING = {'right': 1, 'front_right': 1, 'back_right': 1, 'left': -1, 'front_left': -1, 'back_left': -1}

def fix_toe_direction(d):
    """side / 3/4 legs: the shoe must point the way the character faces. The side panels drew one leg as the mirror of
    the other (front-view habit), so in profile one shoe pointed backward and that leg read as reversed while walking.
    Flip any leg whose toe points against the facing direction (trousers + shoe only, nothing one-sided on them)."""
    from PIL import ImageOps
    for n in ('leg_a', 'leg_b'):
        sign, reach = toe_sign(f'{OUT}{d}/{n}.png')
        if sign and sign != FACING[d] and abs(reach) > 8:
            ImageOps.mirror(Image.open(f'{OUT}{d}/{n}.png')).save(f'{OUT}{d}/{n}.png')
            after, reach2 = toe_sign(f'{OUT}{d}/{n}.png')
            note(d, f'{n}.png', f'repaired: shoe pointed {"right" if sign > 0 else "left"} against the facing direction (reach {reach:+.0f} px); flipped -> toe {after:+d} ({reach2:+.0f} px)')

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(RAW, OUT)
    for d in ('left', 'right'): fix_side_torso(d)
    fix_back_legs()
    for d in ('front', 'left', 'right', 'front_right', 'front_left'): eyes_drawn(d)
    for d in DIRS: trim_hips(d)
    for d in FACING: fix_toe_direction(d)
    json.dump(LOG, open(f'{OUT}_repairs.json', 'w'), indent=1)
    for d, v in LOG.items():
        for n, w in v.items(): print(f'{d:12s} {n:18s} {w}')

if __name__ == '__main__':
    main()
