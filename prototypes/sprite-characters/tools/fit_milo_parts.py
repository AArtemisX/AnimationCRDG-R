"""Milo, step 2: place the colour-normalised raw cuts (prepare_milo_parts.py) on each sheet's full figure.

  .venv/bin/python fit_milo_parts.py [dir ...]

Writes validated_parts/<dir>/<part>.png (resized to the fitted scale, s = 1 in the rig), rigs_v2/<dir>.json,
validated_parts/_repairs.json and previews/production/fit_<dir>.png (figure | assembled | difference x3).

How each piece is placed (all measured on the figure of the same sheet, nothing drawn):
  body     torso, arms, legs: colour-class agreement (shirt / dark / skin / white) with the figure. Arms and legs are
           tried in both assignments; the better total decides which piece is which. Near/far follows the artwork:
           3/4 near side = front_right/back_left screen-left, front_left/back_right screen-right (spec section 7);
           in side views the near arm is the one that fits the visible arm, and the near leg is the one whose
           layering (on top) matches the figure better
  head     scale from the glasses (frame mask matched to the figure's black frame; spec: glasses and eyes give the same
           scale, front x1.20); head_base on the figure's eye dots (face views) or on the visible skin (back views,
           scale from hair_back, which is the top layer there)
  hair     both pieces jointly on the figure's hair silhouette; front hair_back may stretch sideways (sx_fit, spec
           1.18) - it is behind the head, only its rim shows
  glasses  on the figure's black frame; back_right: the sheet piece is only the temple, so the visible glasses are cut
           from the figure itself (spec section 21); back has none
  eyes     eyes_closed = head_base with only the eye region taken from the sheet's closed-eye head (aligned to
           head_base first); no eyes_closed in back views
  neck     none on the sheets and none in the design: a small skin filler (head skin colour) hidden behind the head;
           polish_rig.py shrinks it after the head is seated on the collar
  final    composite coordinate descent over every piece (RGB + silhouette error), small ranges
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prepare_milo_parts as PM   # noqa: E402

ROOT = PM.ROOT
PAD = 40
BG = np.array([128, 128, 128], np.float32) / 255
FAMILY = {'front': 'front', 'back': 'back', 'left': 'side', 'right': 'side', 'front_right': 'front34',
          'front_left': 'front34', 'back_right': 'back34', 'back_left': 'back34'}
NEAR_LEFT = {'front_right': True, 'back_left': True, 'front_left': False, 'back_right': False}
FACE = {'front', 'front_right', 'right', 'left', 'front_left'}
# rigs_v2 z (rig_v2 re-assigns limb z; head group / glasses follow spec section 8)
ZZ = {'front':   dict(hair_back=0.2, arm_near=0.5, arm_far=0.6, hips=0.95, leg_a=1.0, leg_b=1.1, neck=2.9, torso=3, head_base=4, hair_front=4.2, glasses=4.4),
      'front34': dict(hair_back=0.2, arm_far=0.5, arm_near=3.5, hips=0.95, leg_a=1.1, leg_b=1.0, neck=2.9, torso=3, head_base=4, hair_front=4.2, glasses=4.4),
      'back':    dict(arm_near=0.5, arm_far=0.6, hips=0.95, leg_a=1.0, leg_b=1.1, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
      'back34':  dict(arm_far=0.5, arm_near=3.5, hips=0.95, leg_a=1.1, leg_b=1.0, neck=2.9, torso=3, glasses=3.8, hair_front=3.9, head_base=4, hair_back=4.2),
      'side':    dict(arm_far=0.5, hips=0.95, leg_a=1.1, leg_b=1.0, neck=2.9, torso=3, arm_near=3.5, hair_back=3.95, head_base=4, hair_front=4.2, glasses=4.4)}
PIV = {'torso': (0.5, 1.0), 'hips': (0.5, 0.15), 'neck': (0.5, 0.5), 'head_base': (0.5, 0.95), 'hair_front': (0.5, 0.5),
       'hair_back': (0.5, 0.5), 'glasses': (0.5, 0.5)}
PAR = {'torso': None, 'hips': 'torso', 'neck': 'torso', 'head_base': 'torso', 'hair_front': 'head_base', 'hair_back': 'head_base',
       'glasses': 'head_base', 'arm_near': 'torso', 'arm_far': 'torso', 'leg_a': None, 'leg_b': None}


def rs(im, s, sx=1.0):
    return im.resize((max(2, round(im.width * s * sx)), max(2, round(im.height * s))), Image.LANCZOS)


def top_pivot(a):
    al = a[..., 3] > 128; h, w = al.shape
    row = np.where(al.any(1))[0][0]; xs = np.where(al[row:row + max(2, int(0.06 * h))].any(0))[0]
    return ((xs[0] + xs[-1]) / 2 / w, 0.0)


# ---------------------------------------------------------------- body: colour-class agreement
def class_map(part_img, fig_cls, s, cx, cy, rad):
    im = rs(part_img, s); pc = PM.classes(np.asarray(im).astype(np.float32)); h, w = pc.shape
    if h >= fig_cls.shape[0] or w >= fig_cls.shape[1]: return None
    score = np.zeros((fig_cls.shape[0] - h + 1, fig_cls.shape[1] - w + 1), np.float32)
    anyp = (pc > 0).astype(np.float32)
    for k in range(1, 7):
        pk = (pc == k).astype(np.float32)
        if pk.sum() == 0: continue
        score += cv2.matchTemplate((fig_cls == k).astype(np.float32), pk, cv2.TM_CCORR) * 1.25
    score -= cv2.matchTemplate((fig_cls > 0).astype(np.float32), anyp, cv2.TM_CCORR) * 0.25
    score -= cv2.matchTemplate((fig_cls == 0).astype(np.float32), anyp, cv2.TM_CCORR) * 1.0
    score /= max(1, anyp.sum())
    yy, xx = np.mgrid[0:score.shape[0], 0:score.shape[1]]
    score[(np.abs(xx + w / 2 - cx) > rad[0]) | (np.abs(yy + h / 2 - cy) > rad[1])] = -1e9
    return score, (w, h)


def class_fit(part_img, fig_cls, scales, cx, cy, rad):
    best = None
    for s in scales:
        r = class_map(part_img, fig_cls, s, cx, cy, rad)
        if r is None: continue
        sc, (w, h) = r; mx = float(sc.max())
        if best is None or mx > best[0]:
            yx = np.unravel_index(int(sc.argmax()), sc.shape)
            best = (mx, float(s), (yx[1] + w / 2, yx[0] + h / 2))
    return best        # (score, s, centre)


# ---------------------------------------------------------------- composite
class Comp:
    def __init__(self, R, tal, ims):
        self.R = R; self.tal = tal; self.ims = ims; self.cache = {}
        self.hh, self.ww = R.shape[:2]

    def arr(self, n, s, sx=1.0):
        k = (n, round(s, 4), round(sx, 4))
        if k not in self.cache: self.cache[k] = np.asarray(rs(self.ims[n], s, sx)).astype(np.float32) / 255
        return self.cache[k]

    def render(self, st, order, region=None):
        C = np.broadcast_to(BG, (self.hh, self.ww, 3)).copy(); acc = np.zeros((self.hh, self.ww), np.float32)
        for n in order:
            if n not in st: continue
            cx, cy, s, sx = st[n]; A = self.arr(n, s, sx); h, w = A.shape[:2]
            x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(self.ww, x0 + w), min(self.hh, y0 + h)
            if xa >= xb or ya >= yb: continue
            al = A[ya - y0:yb - y0, xa - x0:xb - x0]
            C[ya:yb, xa:xb] = C[ya:yb, xa:xb] * (1 - al[..., 3:]) + al[..., :3] * al[..., 3:]
            acc[ya:yb, xa:xb] = np.maximum(acc[ya:yb, xa:xb], al[..., 3])
        return C, acc

    def cost(self, st, order, rows=None):
        C, acc = self.render(st, order)
        sl = slice(None) if rows is None else rows
        return float(np.abs(C[sl] - self.R[sl]).mean()) + 0.5 * float((acc[sl] * (1 - self.tal[sl])).mean()) + 0.3 * float(((1 - acc[sl]) * self.tal[sl]).mean())


def descend(comp, st, order, names, schedule, scales_rel=(1.0,), rows=None, sx_names=()):
    s_ref = {}
    best = comp.cost(st, order, rows)
    for radius, step in schedule:
        for _ in range(2):
            for n in names:
                cx0, cy0, s0, sx0 = st[n]; cand = (best, cx0, cy0, s0, sx0)
                base_s = s_ref.setdefault(n, s0)
                sxs = (sx0,) if n not in sx_names else tuple(sorted({sx0, max(1.0, sx0 - 0.04), min(1.3, sx0 + 0.04)}))
                for f in scales_rel:
                    for sx in sxs:
                        for dx in range(-radius, radius + 1, step):
                            for dy in range(-radius, radius + 1, step):
                                sv = base_s * f
                                st[n] = [cx0 + dx, cy0 + dy, sv, sx]; e = comp.cost(st, order, rows)
                                if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, sv, sx)
                best = cand[0]; st[n] = list(cand[1:])
    return best


# ---------------------------------------------------------------- head helpers
def black_mask(a):
    c = PM.classes(a.astype(np.float32)); return (c == 5).astype(np.float32)


def glasses_fit(gl_img, figA, zone_rows, scales, cx=None, rad=None):
    """template match of the glasses' black-frame mask on the figure's black mask (head zone only)"""
    F = black_mask(figA); F[zone_rows:] = 0
    best = None
    for s in scales:
        im = rs(gl_img, s); T = (np.asarray(im)[..., 3] > 128).astype(np.float32) * black_mask(np.asarray(im))
        T = np.maximum(T, (np.asarray(im)[..., 3] > 128).astype(np.float32) * 0.6)
        if T.shape[0] >= F.shape[0] or T.shape[1] >= F.shape[1]: continue
        # correlation minus area outside: frame pixels landing on non-black cost
        sc = cv2.matchTemplate(F, T, cv2.TM_CCORR) * 2 - cv2.matchTemplate(np.ones_like(F), T, cv2.TM_CCORR)
        sc /= max(1.0, T.sum())
        if cx is not None:
            yy, xx = np.mgrid[0:sc.shape[0], 0:sc.shape[1]]
            sc[(np.abs(xx + im.width / 2 - cx) > rad)] = -1e9
        mx = float(sc.max())
        if best is None or mx > best[0]:
            yx = np.unravel_index(int(sc.argmax()), sc.shape); best = (mx, float(s), (yx[1] + im.width / 2, yx[0] + im.height / 2))
    return best


def masked_best(R, im, cx, cy, rx, ry):
    a = np.asarray(im).astype(np.float32) / 255; T = np.ascontiguousarray(a[..., :3])
    M = np.ascontiguousarray(np.repeat((a[..., 3] > 0.5)[..., None], 3, 2).astype(np.float32))
    if T.shape[0] >= R.shape[0] or T.shape[1] >= R.shape[1]: return None
    res = cv2.matchTemplate(R.astype(np.float32), T, cv2.TM_SQDIFF, mask=M) / M.sum()
    h, w = T.shape[:2]; yy, xx = np.mgrid[0:res.shape[0], 0:res.shape[1]]
    res[(np.abs(xx + w / 2 - cx) > rx) | (np.abs(yy + h / 2 - cy) > ry) | ~np.isfinite(res)] = np.inf
    mn, _, loc, _ = cv2.minMaxLoc(res)
    return (mn, (loc[0] + w / 2, loc[1] + h / 2)) if np.isfinite(mn) else None


def lenses_fig(figP, zone_rows):
    fm = black_mask(figP) > 0; fm[zone_rows:] = False
    fm = nd.binary_closing(fm, iterations=2); holes = nd.binary_fill_holes(fm) & ~fm
    lab, n = nd.label(holes)
    if n == 0: return []
    ar = nd.sum(holes, lab, range(1, n + 1)); idx = np.argsort(-ar)[:2]
    return sorted([(np.where(lab == i + 1)[1].mean(), np.where(lab == i + 1)[0].mean(), int(ar[i])) for i in idx])


def lenses_piece(a):
    m = a[..., 3] > 128; holes = nd.binary_fill_holes(m) & ~m
    lab, n = nd.label(holes)
    if n == 0: return []
    ar = nd.sum(holes, lab, range(1, n + 1)); idx = np.argsort(-ar)[:2]
    return sorted([(np.where(lab == i + 1)[1].mean(), np.where(lab == i + 1)[0].mean(), int(ar[i])) for i in idx])


def eye_centres(a):
    ms = PM.eye_dots(a.astype(np.float32))
    return sorted([(np.where(m)[1].mean(), np.where(m)[0].mean(), m.sum()) for m in ms])


def figure_eyes(fig, zone_rows):
    """black eye dots of the figure inside the glasses (round, not part of the frame)"""
    c = PM.classes(fig.astype(np.float32)); dark = c == 5; dark[zone_rows:] = False
    lab, n = nd.label(dark); out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        bl = lab[sl] == i; h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        fill = bl.sum() / float(h * w)
        if 100 < bl.sum() < 4000 and 0.8 * w <= h <= 2.4 * w and fill > 0.55:
            out.append((np.where(bl)[1].mean() + sl[1].start, np.where(bl)[0].mean() + sl[0].start, int(bl.sum())))
    return sorted(out)


def make_eyes_closed(hb, ec_head, log):
    """eyes_closed = head_base with only the eye region of the closed-eye head (aligned to head_base)"""
    A = (hb[..., 3] > 128).astype(np.uint8); B = (ec_head[..., 3] > 128).astype(np.uint8)
    # 1. silhouette alignment (scale + shift), then ECC on grey for sub-pixel
    best = None
    for s in np.arange(0.94, 1.061, 0.01):
        Bs = cv2.resize(B, (round(B.shape[1] * s), round(B.shape[0] * s)), interpolation=cv2.INTER_NEAREST)
        H = max(A.shape[0], Bs.shape[0]) + 40; W = max(A.shape[1], Bs.shape[1]) + 40
        Ap = np.zeros((H, W), np.float32); Ap[20:20 + A.shape[0], 20:20 + A.shape[1]] = A
        r = cv2.matchTemplate(Ap, Bs.astype(np.float32), cv2.TM_CCORR)
        r = r / (A.sum() + Bs.sum())
        mx = float(r.max())
        if best is None or mx > best[0]:
            yx = np.unravel_index(int(r.argmax()), r.shape); best = (mx, s, yx[1] - 20, yx[0] - 20)
    _, s, ox, oy = best
    M = np.float32([[s, 0, ox], [0, s, oy]])
    def grey(a):
        g = cv2.cvtColor(a[..., :3].clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        return g * (a[..., 3] > 128)
    warped = cv2.warpAffine(ec_head.astype(np.float32), M, (hb.shape[1], hb.shape[0]), flags=cv2.INTER_LINEAR)
    try:
        W2 = np.eye(2, 3, dtype=np.float32)
        _, W2 = cv2.findTransformECC(grey(hb), grey(warped), W2, cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5), (A * 255).astype(np.uint8), 5)
        warped = cv2.warpAffine(warped, W2, (hb.shape[1], hb.shape[0]), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
        ecc = 'ECC affine refine'
    except cv2.error:
        ecc = 'ECC failed, silhouette alignment only'
    # 2. eye region: open eye dots of head_base + closed strokes of the aligned head, grown and feathered
    eyes = PM.eye_dots(hb)
    em = np.zeros(A.shape, bool)
    for m in eyes:
        ys, xs = np.where(m); h = ys.max() - ys.min() + 1; w = xs.max() - xs.min() + 1
        em |= nd.binary_dilation(nd.binary_fill_holes(m), iterations=max(4, int(0.45 * max(h, w))))
    cw = PM.classes(warped); stroke = ((cw == 5) | ((cw == 2) & (warped[..., :3].max(-1) < 90)))
    stroke &= nd.binary_dilation(em, iterations=12)       # only strokes near the eyes (not brows / hair edges)
    em |= nd.binary_dilation(stroke, iterations=3)
    em &= (A > 0) & (warped[..., 3] > 200)
    w = nd.gaussian_filter(em.astype(np.float32), 1.5) * (warped[..., 3] > 200)
    out = hb.copy()
    out[..., :3] = hb[..., :3] * (1 - w[..., None]) + warped[..., :3] * w[..., None]
    left = PM.eye_dots(out)
    log.append(f'eyes_closed: closed head aligned to head_base (scale {s:.2f}, shift {ox},{oy}; {ecc}); only the eye '
               f'region ({int(em.sum())} px, feathered 1.5 px) taken from it; open eye dots left: {len(left)}')
    return out, len(left)


# ---------------------------------------------------------------- main
def run(d):
    vp = os.path.join(ROOT, 'validated_parts', d); raw = os.path.join(vp, '_raw')
    fam = FAMILY[d]; log = {}
    fig = np.asarray(Image.open(f'{vp}/reference_full.png').convert('RGBA')).astype(np.float32)
    Hf, Wf = fig.shape[:2]
    figP = np.pad(fig, ((PAD, PAD), (PAD, PAD), (0, 0)))
    tal = (figP[..., 3] > 128).astype(np.float32)
    R = (figP[..., :3] / 255) * tal[..., None] + BG * (1 - tal[..., None])
    fig_cls = PM.classes(figP)
    ims = {f[:-4]: Image.open(f'{raw}/{f}').convert('RGBA') for f in os.listdir(raw) if f.endswith('.png') and not f.startswith('_')}
    cxf = PAD + Wf / 2
    rows = np.where(tal.any(1))[0]; top = rows.min()
    st = {}                                    # name -> [cx, cy, s, sx] in padded figure coords
    BODY = np.arange(0.86, 1.101, 0.02)
    # torso
    b = class_fit(ims['torso'], fig_cls, BODY, cxf, PAD + 0.50 * Hf, (0.30 * Wf, 0.12 * Hf))
    st['torso'] = [b[2][0], b[2][1], b[1], 1.0]; tcx = b[2][0]
    tw = ims['torso'].width * b[1]
    # arms + legs: both assignments
    def pair(kind, slots):
        names = [f'limb_{kind}_1', f'limb_{kind}_2']
        res = {}
        for a1, a2 in ((names[0], names[1]), (names[1], names[0])):
            tot = 0; pl = {}
            for piece, (slot, cx, cy, rad) in zip((a1, a2), slots):
                bb = class_fit(ims[piece], fig_cls, BODY, cx, cy, rad); tot += bb[0]; pl[slot] = (piece, bb)
            res[(a1, a2)] = (tot, pl)
        (a1, a2), (tot, pl) = max(res.items(), key=lambda kv: kv[1][0])
        other = [v[0] for k, v in res.items() if k != (a1, a2)][0]
        return pl, {'chosen': [a1, a2], 'score': round(tot, 4), 'swapped_score': round(other, 4)}
    ay, ly = PAD + 0.55 * Hf, PAD + 0.82 * Hf
    if fam in ('front', 'back'):
        arms, ainfo = pair('arm', [('arm_L', tcx - 0.33 * tw, ay, (0.20 * Wf, 0.14 * Hf)), ('arm_R', tcx + 0.33 * tw, ay, (0.20 * Wf, 0.14 * Hf))])
        legs, linfo = pair('leg', [('leg_L', tcx - 0.18 * tw, ly, (0.16 * Wf, 0.12 * Hf)), ('leg_R', tcx + 0.18 * tw, ly, (0.16 * Wf, 0.12 * Hf))])
        slot_out = {'arm_L': 'arm_near', 'arm_R': 'arm_far', 'leg_L': 'leg_a', 'leg_R': 'leg_b'}
    elif fam in ('front34', 'back34'):
        sgn = -1 if NEAR_LEFT[d] else 1
        arms, ainfo = pair('arm', [('arm_near', tcx + sgn * 0.33 * tw, ay, (0.18 * Wf, 0.14 * Hf)), ('arm_far', tcx - sgn * 0.30 * tw, ay, (0.18 * Wf, 0.14 * Hf))])
        legs, linfo = pair('leg', [('leg_near', tcx + sgn * 0.15 * tw, ly, (0.18 * Wf, 0.12 * Hf)), ('leg_far', tcx - sgn * 0.15 * tw, ly, (0.18 * Wf, 0.12 * Hf))])
        slot_out = {'arm_near': 'arm_near', 'arm_far': 'arm_far', 'leg_near': 'leg_a', 'leg_far': 'leg_b'}
    else:
        arms, ainfo = pair('arm', [('arm_near', tcx, ay, (0.30 * Wf, 0.14 * Hf)), ('arm_far', tcx, ay, (0.30 * Wf, 0.14 * Hf))])
        legs, linfo = pair('leg', [('leg_1', tcx, ly, (0.25 * Wf, 0.12 * Hf)), ('leg_2', tcx, ly, (0.25 * Wf, 0.12 * Hf))])
        slot_out = {'arm_near': 'arm_near', 'arm_far': 'arm_far', 'leg_1': 'leg_a', 'leg_2': 'leg_b'}
    src = {}
    for pl in (arms, legs):
        for slot, (piece, bb) in pl.items():
            on = slot_out[slot]; ims[on] = ims[piece]; src[on] = piece
            st[on] = [bb[2][0], bb[2][1], bb[1], 1.0]
    log['pairs'] = {'arms': ainfo, 'legs': linfo}
    # ---------------- head group
    zone_rows = int(top + 0.45 * Hf)
    hl = []
    comp = Comp(R, tal, ims)
    # 1. head group scale S: eye spacing where both eyes show in the figure and the piece (same view), otherwise the
    #    scale whose independently matched head pieces rebuild the figure's head region best (composite error)
    fe = figure_eyes(figP, zone_rows) if d in FACE else []
    pe = eye_centres(np.asarray(ims['head_base']).astype(np.float32)) if d in FACE else []
    fam_head = ['head_base', 'hair_front'] + (['hair_back'] if fam in ('back', 'back34', 'side') else [])
    if 'glasses' in ims and d != 'back_right': fam_head.append('glasses')
    horder = sorted(fam_head, key=lambda n: ZZ[fam].get(n, 2))
    def place_at(S):
        q = {}
        for n in fam_head:
            b = masked_best(R, rs(ims[n], S), PAD + Wf / 2, top + 0.2 * Hf, 0.35 * Wf, 0.16 * Hf)
            if b is None: return None
            q[n] = [b[1][0], b[1][1], S, 1.0]
        return q
    grid = []
    for S in np.arange(0.88, 1.381, 0.025):
        q = place_at(S)
        if q: grid.append((comp.cost(q, horder, rows=slice(0, zone_rows)), float(S), q))
    grid.sort(key=lambda t: t[0])
    if len(fe) >= 2 and len(pe) >= 2:
        hs = (fe[-1][0] - fe[0][0]) / (pe[-1][0] - pe[0][0])
        hl.append(f'head scale from eye spacing {fe[-1][0] - fe[0][0]:.1f} / {pe[-1][0] - pe[0][0]:.1f} = {hs:.3f} (composite search {grid[0][1]:.3f})')
        q = place_at(hs) or grid[0][2]
    else:
        hs = grid[0][1]; q = grid[0][2]
        hl.append(f'head scale from the composite search: {hs:.3f} (next best {[round(g[1], 3) for g in grid[1:4]]})')
    st['head_base'] = q['head_base']
    # 2. glasses: lens spacing when both lenses show, else the frame mask around the head scale; position on the frame
    if 'glasses' in ims and d != 'back_right':
        lf, lp = lenses_fig(figP, zone_rows), lenses_piece(np.asarray(ims['glasses']).astype(np.float32))
        gs = None
        if len(lf) == 2 and len(lp) == 2 and min(v[2] for v in lf) > 600:
            gs = (lf[1][0] - lf[0][0]) / (lp[1][0] - lp[0][0])
            if not 0.85 <= gs / hs <= 1.15: gs = None
        how = f'lens spacing {gs:.3f}' if gs else 'frame mask'
        g = glasses_fit(ims['glasses'], figP, zone_rows, [gs] if gs else np.arange(hs * 0.88, hs * 1.121, 0.01), cx=q['glasses'][0], rad=0.12 * Wf)
        st['glasses'] = [g[2][0], g[2][1], g[1], 1.0]; hl.append(f'glasses on the figure frame: scale {g[1]:.3f} ({how})')
    if d == 'back_right':
        # sheet piece is the temple only; the visible glasses (temple + frame corner) are cut from the figure
        cut = json.load(open(f'{raw}/_cuts.json'))['sheet_xy']['figure']
        x0, y0, x1, y1 = 360 - cut[0], 378 - cut[1], 402 - cut[0], 448 - cut[1]      # spec section 21 (sheet coords)
        sub = fig[y0:y1, x0:x1].copy()
        # this frame is dark neutral grey (~55-75, r-b < 10); the hair beside it is warm brown (r-b ~ 15-20)
        sr, sb = sub[..., 0], sub[..., 2]
        bm = (sub[..., :3].max(-1) < 105) & (sr - sb < 11) & (sub[..., 3] > 128)
        bm = nd.binary_closing(bm, iterations=1)
        lab, n = nd.label(bm); ar = nd.sum(bm, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, v in enumerate(ar) if v >= 30])
        keep = nd.binary_dilation(keep, iterations=1) & (sub[..., 3] > 0)
        gl = np.zeros_like(sub); gl[keep] = sub[keep]
        ys, xs = np.where(gl[..., 3] > 0)
        gl = gl[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        ims['glasses'] = Image.fromarray(gl.astype(np.uint8))
        st['glasses'] = [PAD + x0 + xs.min() + gl.shape[1] / 2, PAD + y0 + ys.min() + gl.shape[0] / 2, 1.0, 1.0]
        hl.append(f'glasses cut from the figure (sheet x 360-402, y 378-448): {int((gl[..., 3] > 0).sum())} px, the sheet temple piece is not used')
        src['glasses'] = 'figure'
    # hair: jointly on the hair silhouette
    rgb = figP[..., :3]
    hair_ref = (fig_cls == 2).astype(np.float32); hair_ref[zone_rows:] = 0
    skin_ref = (fig_cls == 3).astype(np.float32); skin_ref[zone_rows:] = 0
    hx = np.where(hair_ref.any(0))[0]; hair_cx = (hx.min() + hx.max()) / 2
    hy = np.where(hair_ref.any(1))[0]
    back_view = fam in ('back', 'back34')
    hbm = np.zeros(tal.shape, np.float32)
    if not back_view:
        cx, cy, s, _ = st['head_base']; A = comp.arr('head_base', s); h, w = A.shape[:2]
        x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2)); hbm[y0:y0 + h, x0:x0 + w] = A[..., 3]
    hp = ['hair_back', 'hair_front']
    for n in hp:
        A = comp.arr(n, hs)
        st[n] = list(q[n]) if n in q else [hair_cx, PAD + top + A.shape[0] / 2, hs, 1.0]
    def hair_cost(state):
        U = np.zeros(tal.shape, np.float32); off = 0.0
        for n in hp:
            cx, cy, s, sx = state[n]; A = comp.arr(n, s, sx); h, w = A.shape[:2]
            x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(tal.shape[1], x0 + w), min(tal.shape[0], y0 + h)
            sub = A[ya - y0:yb - y0, xa - x0:xb - x0, 3]; off += float(A[..., 3].sum() - sub.sum())
            if n == 'hair_back' and not back_view: sub = sub * (1 - hbm[ya:yb, xa:xb])
            U[ya:yb, xa:xb] = np.maximum(U[ya:yb, xa:xb], sub)
        Z = slice(0, zone_rows)
        return float(np.abs(U - hair_ref)[Z].mean()) + 2.0 * float((U * skin_ref)[Z].mean()) + off / (zone_rows * tal.shape[1])
    best = hair_cost(st)
    sx_ok = d in ('front',)
    for radius, step in ((60, 6), (12, 2), (3, 1)):
        for _ in range(2):
            for n in hp:
                cx0, cy0, s0, sx0 = st[n]; cand = (best, cx0, cy0, s0, sx0)
                for f in (0.94, 0.97, 1.0, 1.03, 1.06):
                    for sx in ((1.0, 1.06, 1.12, 1.18, 1.24) if (sx_ok and n == 'hair_back') else (1.0,)):
                        for dx in range(-radius, radius + 1, step):
                            for dy in range(-radius, radius + 1, step):
                                s = hs * f
                                st[n] = [cx0 + dx, cy0 + dy, s, sx]; e = hair_cost(st)
                                if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s, sx)
                best = cand[0]; st[n] = list(cand[1:])
    hl.append(f"hair on the silhouette: hair_back x{st['hair_back'][2]:.3f} sx {st['hair_back'][3]:.2f}, hair_front x{st['hair_front'][2]:.3f}")
    if back_view:
        # back views: head_base fills the skin that shows beside / under the hair (ears, nape) and nowhere else
        U = np.zeros(tal.shape, np.float32)
        for n in hp:
            cx, cy, s, sx = st[n]; A = comp.arr(n, s, sx); h, w = A.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(tal.shape[1], x0 + w), min(tal.shape[0], y0 + h)
            U[ya:yb, xa:xb] = np.maximum(U[ya:yb, xa:xb], A[ya - y0:yb - y0, xa - x0:xb - x0, 3])
        skin = skin_ref > 0
        cx0, cy0 = st['hair_back'][0], st['hair_back'][1] + 0.1 * comp.arr('hair_back', hs).shape[0]
        bestc = None
        for f in np.arange(0.90, 1.101, 0.02):
            A = comp.arr('head_base', hs * f); h, w = A.shape[:2]
            for dx in range(-60, 61, 3):
                for dy in range(-60, 61, 3):
                    x0, y0 = int(cx0 + dx - w / 2), int(cy0 + dy - h / 2)
                    xa, ya, xb, yb = max(0, x0), max(0, y0), min(tal.shape[1], x0 + w), min(tal.shape[0], y0 + h)
                    vis = np.zeros(tal.shape, np.float32); vis[ya:yb, xa:xb] = A[ya - y0:yb - y0, xa - x0:xb - x0, 3] * (1 - U[ya:yb, xa:xb])
                    v = vis > 0.5; inside = np.zeros(tal.shape, np.float32); inside[ya:yb, xa:xb] = A[ya - y0:yb - y0, xa - x0:xb - x0, 3]
                    c = float((skin & ~v).sum()) + 1.5 * float((v & ~skin).sum()) + 2.0 * float(((inside > 0.5) & (tal < 0.5)).sum())
                    if bestc is None or c < bestc[0]: bestc = (c, x0 + w / 2, y0 + h / 2, hs * f)
        st['head_base'] = [bestc[1], bestc[2], bestc[3], 1.0]
        hl.append(f'back view: head_base on the visible skin (ears / nape), scale {bestc[3]:.3f}')
    log['head'] = hl
    # ---------------- final composite descent (small) over everything, z order of the family
    order = sorted([n for n in st], key=lambda n: ZZ[fam].get(n, 2))
    body = [n for n in ('torso', 'arm_near', 'arm_far', 'leg_a', 'leg_b') if n in st]
    if fam == 'side':
        # which leg is on top: the layering that matches the figure better
        e1 = comp.cost(st, order)
        z2 = dict(ZZ[fam]); z2['leg_a'], z2['leg_b'] = z2['leg_b'], z2['leg_a']
        order2 = sorted(st, key=lambda n: z2.get(n, 2)); e2 = comp.cost(st, order2)
        log['side_leg_order'] = {'leg_a_on_top': round(e1, 4), 'leg_b_on_top': round(e2, 4)}
        if e2 < e1:
            ims['leg_a'], ims['leg_b'] = ims['leg_b'], ims['leg_a']; st['leg_a'], st['leg_b'] = st['leg_b'], st['leg_a']
            src['leg_a'], src['leg_b'] = src['leg_b'], src['leg_a']; comp.cache = {k: v for k, v in comp.cache.items() if not k[0].startswith('leg')}
    e0 = comp.cost(st, order)
    descend(comp, st, order, body, ((8, 2), (2, 1)), scales_rel=(0.98, 1.0, 1.02))
    # head: hair stays where the silhouette fit put it; head_base only shifts (scale fixed), glasses only shift
    pre = {n: list(v) for n, v in st.items()}
    C_, _ = comp.render(st, sorted([n for n in st if n != 'eyes_closed'], key=lambda n: ZZ[fam].get(n, 2)))
    Image.fromarray(np.concatenate([(R * 255).astype(np.uint8), (C_ * 255).astype(np.uint8)], 1)).save(os.path.join(ROOT, 'previews', 'production', f'fit_{d}_before_descent.png'))
    if not back_view:
        # face views: head_base under the already-placed hair - wide composite search (scale + position) on the head
        # region, so the face, ear and skin the figure shows line up and no bald scalp shows outside the hair
        hrows = slice(0, zone_rows); s_h = st['head_base'][2]; cx0, cy0 = st['head_base'][:2]; cand = None
        eye_scaled = len(fe) >= 2 and len(pe) >= 2          # scale measured from the eye spacing: keep it, search position
        for f in ((0.98, 1.0, 1.02) if eye_scaled else (0.88, 0.92, 0.96, 1.0, 1.04, 1.08, 1.12)):
            for dx in range(-64, 65, 4):
                for dy in range(-64, 65, 4):
                    st['head_base'] = [cx0 + dx, cy0 + dy, s_h * f, 1.0]; e = comp.cost(st, order, hrows)
                    if cand is None or e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s_h * f)
        st['head_base'] = [cand[1], cand[2], cand[3], 1.0]
        descend(comp, st, order, ['head_base'], ((3, 1),), scales_rel=(1.0,) if eye_scaled else (0.98, 1.0, 1.02), rows=hrows)
        log['head'].append(f"head_base composite search under the hair: scale {st['head_base'][2]:.3f}")
    else:
        descend(comp, st, order, ['head_base'], ((6, 2), (2, 1)), scales_rel=(1.0,), rows=slice(0, zone_rows))
    # glasses stay where the frame-mask fit put them: a composite descent pushed the left view's glasses 87 px onto the
    # back of the head (the dark frame is a small part of the head-region error)
    log['head_descent_shift'] = {n: [round(st[n][0] - pre[n][0], 1), round(st[n][1] - pre[n][1], 1)] for n in ('head_base', 'glasses') if n in st}
    e1 = comp.cost(st, order)
    log['composite_error'] = [round(e0, 4), round(e1, 4)]
    # ---------------- eyes_closed
    if d in FACE and 'eyes_closed_head' in ims:
        lg = []
        ec, left = make_eyes_closed(np.asarray(ims['head_base']).astype(np.float32), np.asarray(ims['eyes_closed_head']).astype(np.float32), lg)
        ims['eyes_closed'] = Image.fromarray(ec.clip(0, 255).astype(np.uint8)); st['eyes_closed'] = list(st['head_base'])
        log['eyes_closed'] = lg
    # ---------------- neck filler (hidden behind the head; polish_rig shrinks it)
    hbA = comp.arr('head_base', st['head_base'][2]); q = hbA.reshape(-1, 4) * 255
    qq = q[q[:, 3] > 250]; skin_c = np.median(qq[(PM.classes(qq[None].astype(np.float32))[0] == 3)][:, :3], 0)
    nw, nh = max(8, int(0.30 * hbA.shape[1])), max(8, int(0.22 * hbA.shape[0]))
    m = Image.new('L', (nw * 4, nh * 4), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, nw * 4 - 1, nh * 4 - 1], radius=int(nw * 1.4), fill=255)
    m = np.asarray(m.resize((nw, nh), Image.LANCZOS)).astype(np.float32)
    shade = (1 - 0.15 * np.linspace(-1, 1, nw)[None, :] ** 2) * (0.82 + 0.18 * np.linspace(0, 1, nh)[:, None])
    neck = np.dstack([np.clip(skin_c[None, None, :] * shade[..., None], 0, 255), m]).astype(np.uint8)
    ims['neck'] = Image.fromarray(neck)
    hcx, hcy = st['head_base'][0], st['head_base'][1]
    st['neck'] = [hcx, hcy + 0.40 * hbA.shape[0], 1.0, 1.0]
    log['neck'] = [f'generated filler {nw}x{nh}, head skin colour {skin_c.round().tolist()} (design shows no neck)']
    # ---------------- save parts + rigs_v2
    out_dir = vp
    for f in os.listdir(out_dir):
        if f.endswith('.png') and f != 'reference_full.png': os.remove(os.path.join(out_dir, f))
    rig = {}
    for n, (cx, cy, s, sx) in st.items():
        im = ims[n] if n == 'neck' or (n == 'glasses' and d == 'back_right') else rs(ims[n], s, sx)
        if n in ('neck',) or (n == 'glasses' and d == 'back_right'): s = 1.0
        a = np.asarray(im); w, h = im.width, im.height
        im.save(f'{out_dir}/{n}.png')
        pv = PIV.get(n) or top_pivot(a)
        if n == 'eyes_closed': pv = PIV['head_base']
        x0, y0 = cx - w / 2 - PAD, cy - h / 2 - PAD
        rig[n] = dict(image=n + '.png', s=1.0, x=round(x0 + pv[0] * w, 2), y=round(y0 + pv[1] * h, 2), r=0.0,
                      pv=[round(float(pv[0]), 4), float(pv[1])], z=ZZ[fam].get(n, 4.01), parent=PAR.get(n, 'head_base'),
                      source_part=src.get(n, n), fit_scale=round(float(s), 3))
        if sx != 1.0: rig[n]['fit_sx'] = round(float(sx), 3)
    rig.pop('eyes_closed', None)            # rig_v2 adds it from the file (same canvas as head_base)
    # provisional hips (cut by fit_mama_legs.py)
    Image.new('RGBA', (2, 2), (0, 0, 0, 0)).save(f'{out_dir}/hips.png')
    t = rig['torso']
    rig['hips'] = dict(image='hips.png', s=1.0, x=t['x'], y=t['y'], r=0.0, pv=[0.5, 0.15], z=ZZ[fam]['hips'], parent='torso', source_part='figure')
    data = {'direction': d, 'parts_dir': 'validated_parts', 'parts': rig, 'norm': {'ref_size': [Wf, Hf]},
            'fit': {'method': 'fit_milo_parts.py: colour-class body fit, glasses/eye-dot head, hair silhouette, composite descent', 'log': log}}
    os.makedirs(os.path.join(ROOT, 'rigs_v2'), exist_ok=True)
    json.dump(data, open(os.path.join(ROOT, 'rigs_v2', f'{d}.json'), 'w'), indent=1, default=float)
    rp = os.path.join(ROOT, 'validated_parts', '_repairs.json')
    RJ = json.load(open(rp)) if os.path.exists(rp) else {'repairs': {}, 'source_names': {}, 'sheets': {}}
    RJ['repairs'][d] = {'alpha': ['< 40 -> 0, > 235 -> 255'], 'colour': ['normalised to the front sheet per group (qa/colour_normalise.json)'],
                        'scale': [f"{k}: x{v['fit_scale']}" + (f" sx {v['fit_sx']}" if 'fit_sx' in v else '') for k, v in rig.items() if abs(v.get('fit_scale', 1) - 1) > 0.001 or 'fit_sx' in v],
                        **{k: v for k, v in log.items() if k in ('eyes_closed', 'neck')}}
    if d == 'back_right': RJ['repairs'][d]['glasses'] = [h_ for h_ in log['head'] if h_.startswith('glasses')]
    RJ['source_names'][d] = src; RJ['sheets'][d] = PM.CFG['reference_sheets'][f'parts_{d}']
    json.dump(RJ, open(rp, 'w'), indent=1)
    # preview
    C, acc = comp.render({**st}, sorted([n for n in st if n != 'eyes_closed'], key=lambda n: ZZ[fam].get(n, 2)))
    a8 = (C * 255).astype(np.uint8); r8 = (R * 255).astype(np.uint8)
    diff = np.clip(np.abs(a8.astype(int) - r8.astype(int)) * 3, 0, 255).astype(np.uint8)
    o = np.concatenate([r8, a8, diff], 1)
    os.makedirs(os.path.join(ROOT, 'previews', 'production'), exist_ok=True)
    Image.fromarray(o).save(os.path.join(ROOT, 'previews', 'production', f'fit_{d}.png'))
    print(d, 'err', log['composite_error'], {n: (round(v[2], 3), round(v[3], 2)) for n, v in st.items()})
    for h_ in hl: print('   ', h_)
    print('    pairs', log['pairs'], log.get('side_leg_order', ''))


if __name__ == '__main__':
    for d in sys.argv[1:] or PM.DIRS: run(d)
