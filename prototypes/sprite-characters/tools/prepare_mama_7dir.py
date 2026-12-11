"""MAMA: the 7 per-direction parts sheets (2026-11-19) -> validated_parts/<dir>/ + rigs_v2/<dir>.json.

  .venv/bin/python prepare_mama_7dir.py [dir ...]

Each sheet: full figure on the left, parts on a transparent background laid out by SCREEN side
(left piece = screen-left limb). Steps per direction:
  1. alpha cleaned (< 40 -> 0, > 235 -> 255); every object found from the alpha (qa/parts_7dir_components.json)
  2. objects named by layout: top row left->right = head_base, hair_front, hair_back; ~58 px square = neck;
     thin strokes = eyes_closed strokes (lower row) / brows (upper row, unused); middle row = arm (screen-left),
     torso (widest), arm (screen-right); bottom row = legs (screen-left, screen-right)
  3. near/far from geometry (rig_v2 rule): front_right/back_left near = screen-left, front_left/back_right near =
     screen-right; side views: the sheet's first (left) piece is the near one (right sheet: it carries the emblem)
  4. placed on the full figure: masked template match + composite descent (assemble_preview.refine), head on the
     visible skin in side views, hair on the hair silhouette
Hips, leg fit and eyes_closed are done afterwards by fit_mama_legs.py / make_eyes_closed (below).
Output names = Alexander validated_parts names (arm_near, arm_far, leg_a = near/screen-left, leg_b).
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'mama')
SRC = os.path.join(ROOT, 'source', 'candidates', 'parts_7dir_2026-11-19')
sys.path.insert(0, HERE)
import assemble_preview as AP   # noqa: E402

FAMILY = {'front_right': 'front34', 'front_left': 'front34', 'back_right': 'back34', 'back_left': 'back34',
          'right': 'side', 'left': 'side', 'back': 'back'}
NEAR_LEFT = {'front_right': True, 'back_left': True, 'front_left': False, 'back_right': False, 'right': True, 'left': True}
FACE = {'front_right', 'front_left', 'right', 'left'}


def clean_sheet(d):
    a = np.asarray(Image.open(f'{SRC}/{d}.png').convert('RGBA')).astype(np.float32)
    al = a[..., 3]; al[al < 40] = 0; al[al > 235] = 255
    return a


def objects(a):
    m = a[..., 3] > 128
    lab, n = nd.label(m); ar = nd.sum(m, lab, range(1, n + 1))
    out = []
    for k in range(n):
        if ar[k] < 300: continue
        ys, xs = np.where(lab == k + 1)
        out.append(dict(box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], area=int(ar[k]), label=k + 1))
    return out, lab


def name_objects(d, objs):
    fig = max(objs, key=lambda o: o['box'][3] - o['box'][1])
    rest = [o for o in objs if o is not fig]
    W = lambda o: o['box'][2] - o['box'][0] + 1
    H = lambda o: o['box'][3] - o['box'][1] + 1
    top = sorted([o for o in rest if o['box'][1] < 200 and H(o) > 200], key=lambda o: o['box'][0])
    neck = [o for o in rest if 40 < W(o) < 80 and 40 < H(o) < 80]
    strokes = [o for o in rest if H(o) < 30 and W(o) < 90]
    mid = [o for o in rest if 380 < o['box'][1] < 520 and H(o) > 150]
    torso = max(mid, key=W); arms = sorted([o for o in mid if o is not torso], key=lambda o: o['box'][0])
    legs = sorted([o for o in rest if o['box'][1] > 680 and H(o) > 250], key=lambda o: o['box'][0])
    names = {'figure': fig, 'head_base': top[0], 'hair_front': top[1], 'hair_back': top[2], 'neck': neck[0], 'torso': torso}
    fam = FAMILY[d]
    if fam == 'back':
        names.update(arm_screen_left=arms[0], arm_screen_right=arms[1], leg_screen_left=legs[0], leg_screen_right=legs[1])
    else:
        nl = NEAR_LEFT[d]
        names.update(arm_near=arms[0] if nl else arms[1], arm_far=arms[1] if nl else arms[0],
                     leg_near=legs[0] if nl else legs[1], leg_far=legs[1] if nl else legs[0])
    ys = sorted(set(o['box'][1] // 15 for o in strokes))
    lower = [o for o in strokes if o['box'][1] // 15 == ys[-1]] if strokes else []
    return names, sorted(lower, key=lambda o: o['box'][0])


def crop(a, lab, o, pad=3):
    x0, y0, x1, y1 = o['box']
    sub = a[y0 - pad:y1 + pad + 1, x0 - pad:x1 + pad + 1].copy()
    keep = lab[y0 - pad:y1 + pad + 1, x0 - pad:x1 + pad + 1] == o['label']
    keep = nd.binary_dilation(keep, iterations=2)
    sub[~keep] = 0
    ys, xs = np.where(sub[..., 3] > 0)
    return sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


OUT_NAME = {'arm_screen_left': 'arm_near', 'arm_screen_right': 'arm_far', 'leg_screen_left': 'leg_a', 'leg_screen_right': 'leg_b',
            'arm_near': 'arm_near', 'arm_far': 'arm_far', 'leg_near': 'leg_a', 'leg_far': 'leg_b'}
PIV = {'torso': (0.5, 1.0), 'hips': (0.5, 0.15), 'neck': (0.5, 0.5), 'head_base': (0.5, 0.95), 'hair_front': (0.5, 0.5), 'hair_back': (0.5, 0.5)}
PAR = {'torso': None, 'hips': 'torso', 'neck': 'torso', 'head_base': 'torso', 'hair_front': 'head_base', 'hair_back': 'head_base',
       'arm_near': 'torso', 'arm_far': 'torso', 'leg_a': None, 'leg_b': None}
ZZ = {'front34': dict(hair_back=0.2, arm_far=0.5, arm_near=3.5, hips=0.95, leg_a=1.1, leg_b=1.0, neck=2.9, torso=3, head_base=4, hair_front=4.2),
      'back': dict(arm_near=0.5, arm_far=0.6, hips=0.95, leg_a=1.0, leg_b=1.1, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
      'back34': dict(arm_far=0.5, arm_near=3.5, hips=0.95, leg_a=1.1, leg_b=1.0, neck=2.9, torso=3, hair_front=3.9, head_base=4, hair_back=4.2),
      'side': dict(arm_far=0.5, hips=0.95, leg_a=1.1, leg_b=1.0, neck=2.9, torso=3, arm_near=3.5, hair_back=3.95, head_base=4, hair_front=4.2)}


def top_pivot(a):
    al = a[..., 3] > 128; h, w = al.shape
    row = np.where(al.any(1))[0][0]; xs = np.where(al[row:row + max(2, int(0.06 * h))].any(0))[0]
    return ((xs[0] + xs[-1]) / 2 / w, 0.0)


def classes(rgba, zone_split=None):
    """per-pixel class: 0 background, 1 navy shirt, 2 dark trousers/hair, 3 skin, 4 white, 5 other (emblem, inner shirt)"""
    a = rgba.astype(int); r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    c = np.full(al.shape, 5, np.uint8)
    c[(b > r + 12) & (b < 160)] = 1
    c[(np.maximum(np.maximum(r, g), b) < 95) & (np.abs(b - r) < 20)] = 2
    c[(r > 165) & (r - b > 35)] = 3
    c[np.minimum(np.minimum(r, g), b) > 195] = 4
    c[al < 128] = 0
    return c


def class_fit(part_img, fig_cls, scales, cx, cy, rad):
    """best (score, s, (x, y), (w, h)) placing part on the figure by class agreement; part pixels outside the
    figure cost 1, on a different class 0.25 (it may be legitimately covered by another piece), same class +1"""
    best = None
    F = [(fig_cls == k).astype(np.float32) for k in range(6)]
    for s in scales:
        im = part_img.resize((max(2, round(part_img.width * s)), max(2, round(part_img.height * s))), Image.LANCZOS)
        pc = classes(np.asarray(im))
        h, w = pc.shape
        if h >= fig_cls.shape[0] or w >= fig_cls.shape[1]: continue
        score = np.zeros((fig_cls.shape[0] - h + 1, fig_cls.shape[1] - w + 1), np.float32)
        anyp = (pc > 0).astype(np.float32)
        for k in range(1, 6):
            pk = (pc == k).astype(np.float32)
            if pk.sum() == 0: continue
            agree = cv2.matchTemplate(F[k], pk, cv2.TM_CCORR)
            score += agree * 1.25          # +1 for agreement (and cancel the 0.25 below)
        score -= cv2.matchTemplate(1 - F[0], anyp, cv2.TM_CCORR) * 0.25
        score -= cv2.matchTemplate(F[0], anyp, cv2.TM_CCORR) * 1.0
        score /= max(1, anyp.sum())
        yy, xx = np.mgrid[0:score.shape[0], 0:score.shape[1]]
        far = (np.abs(xx + w / 2 - cx) > rad[0]) | (np.abs(yy + h / 2 - cy) > rad[1])
        score[far] = -1e9
        mx = float(score.max())
        if best is None or mx > best[0]:
            yx = np.unravel_index(int(score.argmax()), score.shape)
            best = (mx, float(s), (int(yx[1]), int(yx[0])), (w, h))
    return best


SIFT = cv2.SIFT_create(nfeatures=4000, contrastThreshold=0.01)


def _gray(img):
    a = np.asarray(img.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3] * (a[..., 3:] / 255) + 128 * (1 - a[..., 3:] / 255)
    return cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY), (a[..., 3] > 128).astype(np.uint8) * 255


def sift_place(part, target):
    """similarity transform part -> target from SIFT matches; None unless it is a clean, near-upright fit"""
    P, PM = _gray(part); F, FM = _gray(target)
    kp, dp = SIFT.detectAndCompute(P, PM); kf, df = SIFT.detectAndCompute(F, FM)
    if dp is None or df is None or len(kp) < 4: return None
    m = cv2.BFMatcher().knnMatch(dp, df, k=2)
    good = [a for a, b in (x for x in m if len(x) == 2) if a.distance < 0.8 * b.distance]
    if len(good) < 5: return None
    src = np.float32([kp[g.queryIdx].pt for g in good]); dst = np.float32([kf[g.trainIdx].pt for g in good])
    A, inl = cv2.estimateAffinePartial2D(src, dst, ransacReprojThreshold=4)
    if A is None or inl.sum() < 6: return None
    s = float(np.hypot(A[0, 0], A[1, 0])); r = float(np.degrees(np.arctan2(A[1, 0], A[0, 0])))
    if not (0.85 <= s <= 1.2 and abs(r) < 8): return None
    return s, float(A[0, 2]), float(A[1, 2]), int(inl.sum())


def head_fit(d, parts, ims, target, R, PAD, Hh, Ww):
    """head_base by SIFT (face features) or visible skin; hair pieces on the hair silhouette around it; neck under it"""
    rgb = R.astype(int); hh, ww = rgb.shape[:2]
    tal = np.pad(np.asarray(target.getchannel('A')) > 128, PAD)
    rows = np.where(tal.any(1))[0]; top = rows.min()
    zone = np.zeros_like(tal); zone[:top + int(0.45 * Hh)] = True
    skin = (rgb[..., 0] > 170) & (rgb[..., 0] - rgb[..., 2] > 35) & tal & zone
    hair = (rgb.max(-1) < 115) & tal & zone
    def arr(n, s):
        im = ims[n]; return np.asarray(im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS)).astype(np.float32) / 255
    # head_base
    sp = sift_place(ims['head_base'], target)
    if sp:
        s, tx, ty, ninl = sp; A = arr('head_base', s)
        parts['head_base'] = {'xy': [int(round(tx + PAD)), int(round(ty + PAD))], 'wh': [A.shape[1], A.shape[0]], 's': round(s, 3), 'cost': -ninl}
        how = f'SIFT ({ninl} inliers)'
    else:
        best = None; p0 = parts['head_base']; cx0 = p0['xy'][0] + p0['wh'][0] / 2; cy0 = p0['xy'][1] + p0['wh'][1] / 2
        ys_, xs_ = np.where(skin)
        for s in np.arange(0.92, 1.121, 0.02):
            A = arr('head_base', s); h, w = A.shape[:2]
            for dx in range(-50, 51, 3):
                for dy in range(-50, 51, 3):
                    x0, y0 = int(cx0 + dx - w / 2), int(cy0 + dy - h / 2)
                    hx, hy = xs_ - x0, ys_ - y0; ins = (hx >= 0) & (hy >= 0) & (hx < w) & (hy < h)
                    al = np.zeros(len(xs_), np.float32); al[ins] = A[hy[ins], hx[ins], 3]
                    # head skin must cover the visible skin and must not stick out of the figure
                    x1, y1 = max(0, x0), max(0, y0)
                    sub = A[y1 - y0:min(hh, y0 + h) - y0, x1 - x0:min(ww, x0 + w) - x0, 3] > 0.5
                    out = (sub & ~tal[y1:y1 + sub.shape[0], x1:x1 + sub.shape[1]]).sum()
                    c = float((al < 0.5).mean()) + 2.0 * out / max(1, sub.sum())
                    if best is None or c < best[0]: best = (c, x0, y0, s, w, h)
        c, x0, y0, s, w, h = best
        parts['head_base'] = {'xy': [x0, y0], 'wh': [w, h], 's': round(float(s), 3), 'cost': round(c, 3)}
        how = 'visible skin'
    hb = parts['head_base']; hcx = hb['xy'][0] + hb['wh'][0] / 2; hcy = hb['xy'][1] + hb['wh'][1] / 2
    hs = hb['s']
    back_view = d in ('back', 'back_right', 'back_left')
    HBM = np.zeros((hh, ww), np.float32)
    if not back_view:                      # hair_back sits behind head_base: only its part outside the head shows
        A = arr('head_base', hs); x0, y0 = hb['xy']
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + A.shape[1]), min(hh, y0 + A.shape[0])
        HBM[ya:yb, xa:xb] = A[ya - y0:yb - y0, xa - x0:xb - x0, 3]
    # hair pieces: jointly on the hair silhouette, same scale family as the head (+-6 %)
    hp = ['hair_back', 'hair_front']
    st = {}
    hx_ = np.where(hair.any(0))[0]; hair_cx = (hx_.min() + hx_.max()) / 2 if len(hx_) else hcx
    for n in hp:
        A = arr(n, hs); st[n] = [hair_cx if back_view else hcx, top + A.shape[0] / 2, hs]
    cache = {}
    def A_(n, s):
        k = (n, round(s, 3))
        if k not in cache: cache[k] = arr(n, s)
        return cache[k]
    def cost(state):
        U = np.zeros((hh, ww), np.float32); off = 0.0
        for n in hp:
            cx, cy, s = state[n]; A = A_(n, s); h, w = A.shape[:2]
            x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + w), min(hh, y0 + h)
            tot = float(A[..., 3].sum())
            if xa < xb and ya < yb:
                sub = A[ya - y0:yb - y0, xa - x0:xb - x0, 3]; tot -= float(sub.sum())
                if n == 'hair_back': sub = sub * (1 - HBM[ya:yb, xa:xb])
                U[ya:yb, xa:xb] = np.maximum(U[ya:yb, xa:xb], sub)
            off += tot
        return float(np.abs(U - hair)[zone].mean()) + 2.0 * float((U * skin)[zone].mean()) + off / max(1, zone.sum())
    best = cost(st)
    scales = [round(hs * f, 3) for f in (0.94, 0.97, 1.0, 1.03, 1.06)]
    for radius, step in ((48, 4), (10, 1)):
        for _ in range(2):
            for n in hp:
                cx0, cy0, s0 = st[n]; cand = (best, cx0, cy0, s0)
                for s in scales:
                    for dx in range(-radius, radius + 1, step):
                        for dy in range(-radius, radius + 1, step):
                            if not back_view and abs(cx0 + dx - hcx) > 0.35 * hb['wh'][0]: continue      # hair stays over the head
                            if back_view and n == 'hair_front' and abs(cx0 + dx - st['hair_back'][0]) > 0.22 * A_('hair_back', st['hair_back'][2]).shape[1]: continue
                            st[n] = [cx0 + dx, cy0 + dy, s]; e = cost(st)
                            if e < cand[0]: cand = (e, cx0 + dx, cy0 + dy, s)
                best = cand[0]; st[n] = list(cand[1:])
    for n in hp:
        cx, cy, s = st[n]; A = A_(n, s)
        parts[n] = {'xy': [int(round(cx - A.shape[1] / 2)), int(round(cy - A.shape[0] / 2))], 'wh': [A.shape[1], A.shape[0]], 's': s, 'cost': round(best, 4)}
    if back_view and not sp:
        # hair covers the head here: the head must fill the skin that shows beside / under the hair (ears, cheek,
        # nape) and show nowhere else
        U = np.zeros((hh, ww), np.float32)
        for n in hp:
            p_ = parts[n]; A = A_(n, p_['s']); x0, y0 = p_['xy']
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + A.shape[1]), min(hh, y0 + A.shape[0])
            U[ya:yb, xa:xb] = np.maximum(U[ya:yb, xa:xb], A[ya - y0:yb - y0, xa - x0:xb - x0, 3])
        hbk = parts['hair_back']; cx0 = hbk['xy'][0] + hbk['wh'][0] / 2; cy0 = hbk['xy'][1] + hbk['wh'][1] * 0.6
        bestc = None
        for s in np.arange(0.92, 1.121, 0.02):
            A = arr('head_base', s); h, w = A.shape[:2]
            for dx in range(-60, 61, 3):
                for dy in range(-60, 61, 3):
                    x0, y0 = int(cx0 + dx - w / 2), int(cy0 + dy - h / 2)
                    xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + w), min(hh, y0 + h)
                    vis = np.zeros((hh, ww), np.float32)
                    vis[ya:yb, xa:xb] = A[ya - y0:yb - y0, xa - x0:xb - x0, 3] * (1 - U[ya:yb, xa:xb])
                    v = vis > 0.5
                    c = float((skin & ~v).sum()) + 1.5 * float((v & ~skin).sum())
                    if bestc is None or c < bestc[0]: bestc = (c, x0, y0, s, w, h)
        c, x0, y0, s, w, h = bestc
        parts['head_base'] = {'xy': [x0, y0], 'wh': [w, h], 's': round(float(s), 3), 'cost': c}
        hb = parts['head_base']; hcx = x0 + w / 2
        how += ' -> back view: placed on the skin beside/under the hair'
    # neck: centred under the head, top at 80 % of the head height, same scale as the head
    A = arr('neck', hs)
    parts['neck'] = {'xy': [int(round(hcx - A.shape[1] / 2)), int(round(hb['xy'][1] + 0.80 * hb['wh'][1]))], 'wh': [A.shape[1], A.shape[0]], 's': hs, 'cost': 0}
    print(f'  {d}: head_base by {how}, scale {hs}; hair cost {best:.4f}')


def run(d):
    a = clean_sheet(d)
    objs, lab = objects(a)
    names, strokes = name_objects(d, objs)
    out = os.path.join(ROOT, 'validated_parts', d); os.makedirs(out, exist_ok=True)
    fig = crop(a, lab, names['figure'], pad=2)
    Image.fromarray(fig.clip(0, 255).astype(np.uint8)).save(f'{out}/reference_full.png')
    ims = {}
    for n, o in names.items():
        if n == 'figure': continue
        ims[n] = Image.fromarray(crop(a, lab, o).clip(0, 255).astype(np.uint8))
    for k, o in enumerate(strokes):
        Image.fromarray(crop(a, lab, o, pad=1).clip(0, 255).astype(np.uint8)).save(f'{out}/_closed_stroke_{k}.png')
    # fit on the full figure
    fam = FAMILY[d]
    target = Image.fromarray(fig.clip(0, 255).astype(np.uint8))
    PAD = AP.PAD; size = (target.width + 2 * PAD, target.height + 2 * PAD)
    tbg = AP.on_bg(target, size, (PAD, PAD)); R = np.asarray(tbg.convert('RGB')).astype(np.float32)
    Hh, Ww = target.height, target.width; cxf = PAD + Ww / 2
    AP.SCALES = np.arange(0.92, 1.121, 0.02)
    parts = {}
    def put(n, b): parts[n] = {'xy': [int(b[2][0]), int(b[2][1])], 'wh': [int(b[3][0]), int(b[3][1])], 's': round(float(b[1]), 3), 'cost': round(b[0], 1)}
    fig_cls = classes(np.asarray(tbg.convert('RGBA')) * 0 + np.pad(fig, ((PAD, PAD), (PAD, PAD), (0, 0))).clip(0, 255))
    BODY_SC = np.arange(0.92, 1.081, 0.02)
    for n in ('torso', 'neck', 'head_base', 'hair_back', 'hair_front'):
        fy, fr = AP.WIN[n]
        if n == 'torso':
            b = class_fit(ims[n], fig_cls, BODY_SC, cxf, PAD + fy * Hh, (0.30 * Ww, fr * Hh))
            parts[n] = {'xy': list(b[2]), 'wh': list(b[3]), 's': round(b[1], 3), 'cost': round(-b[0], 3)}; continue
        b = AP.best(R, ims[n], cxf, PAD + fy * Hh, (0.35 * Ww, fr * Hh))
        if b: put(n, b)
    limb = [k for k in ims if k.startswith(('arm', 'leg'))]
    for n in limb:
        fy, fr = AP.WIN['arm' if n.startswith('arm') else 'leg']
        if fam == 'back':
            side = -1 if n.endswith('left') else 1
        elif fam == 'side':
            side = 0
        else:
            near_left = NEAR_LEFT[d]
            side = (-1 if near_left else 1) * (1 if 'near' in n else -1)
        b = class_fit(ims[n], fig_cls, BODY_SC, cxf + side * 0.22 * Ww, PAD + fy * Hh, ((0.28 if side else 0.38) * Ww, fr * Hh))
        if b: parts[n] = {'xy': list(b[2]), 'wh': list(b[3]), 's': round(b[1], 3), 'cost': round(-b[0], 3)}
    head_fit(d, parts, ims, target, R, PAD, Hh, Ww)
    # save parts + rig
    rig, srcnames = {}, {}
    for n, p in parts.items():
        on = OUT_NAME.get(n, n); im = ims[n]
        im = im.resize(tuple(p['wh']), Image.LANCZOS) if tuple(p['wh']) != im.size else im
        im.save(f'{out}/{on}.png'); srcnames[on] = n
        arr = np.asarray(im)
        pv = PIV.get(on) or top_pivot(arr)
        rig[on] = dict(image=on + '.png', s=1.0, x=round(p['xy'][0] - PAD + pv[0] * p['wh'][0], 2), y=round(p['xy'][1] - PAD + pv[1] * p['wh'][1], 2),
                       r=0.0, pv=[round(float(pv[0]), 4), float(pv[1])], z=ZZ[fam][on], parent=PAR[on], source_part=n, fit_scale=p['s'])
    # provisional hips (re-cut by fit_mama_legs.py): a 1x1 transparent placeholder under the torso
    Image.new('RGBA', (2, 2), (0, 0, 0, 0)).save(f'{out}/hips.png')
    t = rig['torso']
    rig['hips'] = dict(image='hips.png', s=1.0, x=t['x'], y=t['y'], r=0.0, pv=[0.5, 0.15], z=ZZ[fam]['hips'], parent='torso', source_part='figure')
    data = {'direction': d, 'parts_dir': 'validated_parts', 'parts': rig, 'norm': {'ref_size': [target.width, target.height]},
            'fit': {'method': 'prepare_mama_7dir.py: template match + composite descent on the sheet figure'}}
    os.makedirs(os.path.join(ROOT, 'rigs_v2'), exist_ok=True)
    json.dump(data, open(os.path.join(ROOT, 'rigs_v2', f'{d}.json'), 'w'), indent=1)
    rp = os.path.join(ROOT, 'validated_parts', '_repairs.json'); RJ = json.load(open(rp))
    RJ['repairs'][d] = {'alpha': ['< 40 -> 0, > 235 -> 255'],
                        'scale': [f"{k}: x{v['s']}" for k, v in parts.items() if abs(v['s'] - 1) > 0.001]}
    RJ['source_names'][d] = srcnames; RJ.setdefault('sheets', {})[d] = f'source/candidates/parts_7dir_2026-11-19/{d}.png'
    json.dump(RJ, open(rp, 'w'), indent=1)
    print(d, {k: (v['s'], v['xy']) for k, v in parts.items()}, 'strokes', len(strokes))


if __name__ == '__main__':
    for d in sys.argv[1:] or list(FAMILY): run(d)


def make_eyes_closed(d):
    """eyes_closed = head_base (same canvas) with the open eyes painted with skin and the sheet's closed-eye strokes
    (scaled like the head) on the eye centres. Side views show one eye: the stroke closest in width is used."""
    vp = os.path.join(ROOT, 'validated_parts', d)
    rig = json.load(open(os.path.join(ROOT, 'rigs_v2', f'{d}.json')))['parts']
    hs = rig['head_base'].get('fit_scale', 1.0) or 1.0
    hb = np.asarray(Image.open(f'{vp}/head_base.png').convert('RGBA')).astype(np.float32)
    dark = (hb[..., :3].max(-1) < 90) & (hb[..., 3] > 200) & (hb[..., 0] < 110)
    lab, n = nd.label(dark); eyes = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        bl = lab[sl] == i; h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 60 < bl.sum() < 4000 and h >= 0.9 * w:
            m = np.zeros(dark.shape, bool); m[sl] = bl; eyes.append(m)
    eyes = sorted(eyes, key=lambda m: np.where(m)[1].mean())
    strokes = sorted([f for f in os.listdir(vp) if f.startswith('_closed_stroke_')])
    st_ims = [np.asarray(Image.open(f'{vp}/{f}').convert('RGBA')).astype(np.float32) for f in strokes]
    if not eyes or not st_ims:
        print(f'  {d}: eyes {len(eyes)} strokes {len(st_ims)} -> eyes_closed skipped'); return None
    em = nd.binary_dilation(np.logical_or.reduce([nd.binary_fill_holes(nd.binary_closing(m, iterations=3)) for m in eyes]), iterations=3)
    skin = np.median(hb[(hb[..., 3] > 200) & ~em & (hb[..., 0] > 200)][:, :3], 0)
    ec = hb.copy(); ec[em, :3] = skin
    ec[..., :3] = cv2.inpaint(np.ascontiguousarray(ec[..., :3].clip(0, 255).astype(np.uint8)), em.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
    if len(st_ims) > len(eyes):
        ew = np.mean([np.where(m)[1].max() - np.where(m)[1].min() for m in eyes])
        st_ims = sorted(st_ims, key=lambda s: abs(s.shape[1] * hs - 1.6 * ew))[:len(eyes)]
    for m, st in zip(eyes, st_ims):
        im = Image.fromarray(st.astype(np.uint8)); im = im.resize((max(1, round(im.width * hs)), max(1, round(im.height * hs))), Image.LANCZOS)
        st = np.asarray(im).astype(np.float32); ys, xs = np.where(m)
        h, w = st.shape[:2]; x0, y0 = int(round(xs.mean() - w / 2)), int(round(ys.mean() + 2 - h / 2))
        for yy in range(h):
            for xx in range(w):
                Y, X = y0 + yy, x0 + xx
                if 0 <= Y < ec.shape[0] and 0 <= X < ec.shape[1] and ec[Y, X, 3] > 200:
                    al = st[yy, xx, 3] / 255.0; ec[Y, X, :3] = ec[Y, X, :3] * (1 - al) + st[yy, xx, :3] * al
    Image.fromarray(ec.clip(0, 255).astype(np.uint8)).save(f'{vp}/eyes_closed.png')
    print(f'  {d}: eyes_closed from {len(eyes)} eye(s)')
    return True
