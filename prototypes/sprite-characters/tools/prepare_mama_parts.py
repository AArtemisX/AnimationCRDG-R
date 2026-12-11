"""MAMA (reference V4 era): one per-direction parts sheet -> validated_parts/<dir>/ + rigs_v2/<dir>.json.

  .venv/bin/python prepare_mama_parts.py front

Per direction the config below names the sheet, the full-figure box, each part box, the measured scale corrections
and where the rig puts each piece (found by assemble/fit checks, see reference/MAMA_PARTS_SPEC.md section 8).
Repairs here only use the artwork itself:
  * alpha cleaned: < 40 -> 0 (dust), > 235 -> 255 (parts came at 242-254)
  * head group scaled by the eye-spacing ratio (full figure / head_base)
  * hips cut from the full figure (trousers between the shirt hem and just under the leg tops); the 14 px hidden
    under the shirt hem repeat the first trouser row below the hem (user decision 2026-11-19)
  * eyes_closed = head_base with the open eyes painted with skin and the sheet's closed-eye strokes on them
Output names follow Alexander's validated_parts so rig_v2 / calib8 / render8 run unchanged
(front/back: arm_near = arm_screen_left, arm_far = arm_screen_right, leg_a = leg_screen_left, leg_b = leg_screen_right).
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'mama')

CFG = {
    'front': {
        'sheet': 'source/candidates/parts_front_v2_2026-11-19.png',
        'figure': [26, 19, 468, 1069],
        'parts': {'head_base': [471, 89, 755, 342], 'hair_front': [771, 41, 1104, 317], 'hair_back': [1116, 54, 1418, 358],
                  'torso': [763, 419, 1087, 704], 'neck': [896, 349, 949, 402],
                  'arm_screen_left': [584, 470, 731, 697], 'arm_screen_right': [1122, 470, 1270, 695],
                  'leg_screen_left': [514, 722, 664, 1070], 'leg_screen_right': [1159, 722, 1309, 1073]},
        'closed_eye_strokes': [[552, 430, 602, 448], [655, 430, 705, 448]],
        # figure / part, measured: eye spacing 119.0 / 109.0 (head group); shoes 131 / 128 and shirt hem 205 / 209 -> 1.0
        'scale': {'head_base': 1.092, 'hair_front': 1.092, 'hair_back': 1.092, 'neck': 1.092},
        'figure_eyes': [[177.0, 266.5], [296.0, 266.5]],          # in figure-box coordinates
        'family': 'front',
    },
}
RENAME = {'arm_screen_left': 'arm_near', 'arm_screen_right': 'arm_far', 'leg_screen_left': 'leg_a', 'leg_screen_right': 'leg_b'}
PIV = {'torso': (0.5, 1.0), 'hips': (0.5, 0.15), 'neck': (0.5, 0.5), 'head_base': (0.5, 0.95), 'hair_front': (0.5, 0.5), 'hair_back': (0.5, 0.5)}
PAR = {'torso': None, 'hips': 'torso', 'neck': 'torso', 'head_base': 'torso', 'hair_front': 'head_base', 'hair_back': 'head_base',
       'arm_near': 'torso', 'arm_far': 'torso', 'leg_a': None, 'leg_b': None}
Z = {'front': dict(hair_back=0.2, arm_near=0.5, arm_far=0.6, hips=0.95, leg_a=1.0, leg_b=1.1, neck=2.9, torso=3, head_base=4, hair_front=4.2)}


def trim(a):
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), (int(xs.min()), int(ys.min()))


def scaled(a, s):
    if abs(s - 1) < 1e-6: return a
    im = Image.fromarray(a.astype(np.uint8))
    return np.asarray(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)).copy()


def eye_blobs(img):
    dark = (img[..., :3].max(-1) < 90) & (img[..., 3] > 200) & (img[..., 0] < 110)
    lab, n = nd.label(dark); out = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        bl = lab[sl] == i; h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 150 < bl.sum() < 4000 and h >= 0.9 * w:
            m = np.zeros(dark.shape, bool); m[sl] = bl; out.append(m)
    return sorted(out, key=lambda m: np.where(m)[1].mean())


def paste(dst, src, cx, cy):
    h, w = src.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    for yy in range(h):
        for xx in range(w):
            Y, X = y0 + yy, x0 + xx
            if 0 <= Y < dst.shape[0] and 0 <= X < dst.shape[1] and dst[Y, X, 3] > 200:
                al = src[yy, xx, 3] / 255.0
                dst[Y, X, :3] = dst[Y, X, :3] * (1 - al) + src[yy, xx, :3] * al


def run(d):
    c = CFG[d]
    sheet = np.asarray(Image.open(os.path.join(ROOT, c['sheet'])).convert('RGBA')).astype(np.float32)
    al = sheet[..., 3]; al[al < 40] = 0; al[al > 235] = 255
    out = os.path.join(ROOT, 'validated_parts', d); os.makedirs(out, exist_ok=True)
    log = {}
    fx0, fy0, fx1, fy1 = c['figure']
    fig = sheet[fy0:fy1 + 1, fx0:fx1 + 1].copy()
    # keep only the biggest piece inside the figure box (neighbouring parts may poke in)
    lab, n = nd.label(fig[..., 3] > 0); ar = nd.sum(fig[..., 3] > 0, lab, range(1, n + 1))
    fig[lab != 1 + int(np.argmax(ar))] = 0
    fig_t, fig_off = trim(fig)
    Image.fromarray(fig_t.astype(np.uint8)).save(f'{out}/reference_full.png')
    parts, pos = {}, {}
    for n_, (x0, y0, x1, y1) in c['parts'].items():
        a = sheet[y0 - 2:y1 + 3, x0 - 2:x1 + 3].copy()
        lab, k = nd.label(a[..., 3] > 0); ar = nd.sum(a[..., 3] > 0, lab, range(1, k + 1))
        keep = [i + 1 for i, v in enumerate(ar) if v >= 0.03 * ar.max()]
        a[~np.isin(lab, keep)] = 0
        a, _ = trim(a)
        s = c['scale'].get(n_, 1.0)
        parts[n_] = scaled(a, s)
        if s != 1.0: log.setdefault(n_, []).append(f'scaled x{s} (eye spacing full figure / head_base)')
    # eyes_closed on head_base
    hb = parts['head_base'].copy(); eyes = eye_blobs(hb)
    em = nd.binary_dilation(np.logical_or.reduce([nd.binary_fill_holes(nd.binary_closing(m, iterations=3)) for m in eyes]), iterations=3)   # include the white highlights
    skin = np.median(hb[(hb[..., 3] > 200) & ~em & (hb[..., 0] > 200)][:, :3], 0)
    ec = hb.copy(); ec[em, :3] = skin
    rgb = np.ascontiguousarray(ec[..., :3].clip(0, 255).astype(np.uint8))
    ec[..., :3] = cv2.inpaint(rgb, em.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
    hs = c['scale']['head_base']
    for m, (sx0, sy0, sx1, sy1) in zip(eyes, sorted(c['closed_eye_strokes'])):
        st = sheet[sy0 - 1:sy1 + 2, sx0 - 1:sx1 + 2].copy(); st, _ = trim(st); st = scaled(st, hs)
        ys, xs = np.where(m); paste(ec, st, xs.mean(), ys.mean() + 2)
    parts['eyes_closed'] = ec
    log['eyes_closed'] = ['head_base with open eyes painted with skin + the sheet closed-eye strokes (scaled with the head) on the eye centres; same canvas as head_base']
    # rig positions: fitted on the full figure (qa/parts_<dir>_v2_fit.json, canvas PAD 30, crop offset 2)
    fit = json.load(open(os.path.join(ROOT, 'qa', f'parts_{d}_v2_fit.json')))
    PAD = 30; ox, oy = (fx0 - 2) - fx0 + fig_off[0], (fy0 - 2) - fy0 + fig_off[1]   # fit canvas -> reference_full coords
    # hips cut from the full figure
    F = fig.astype(int)
    dark = (F[..., :3].max(-1) < 95) & (np.abs(F[..., 2] - F[..., 0]) < 20) & (F[..., 3] > 200)
    t = fit['torso']; tor = parts['torso']
    mid = tor[:, tor.shape[1] // 3: 2 * tor.shape[1] // 3, 3] > 128
    hem = t['xy'][1] - PAD - 2 + np.where(mid.any(1))[0].max()             # figure-box coords
    lg = fit['leg_screen_left']; L = parts['leg_screen_left'][..., 3] > 128
    legtop = lg['xy'][1] - PAD - 2 + np.where(L.any(1))[0].min()
    y0_, y1_ = hem - 14, legtop + 30
    blk = np.zeros(dark.shape, bool); blk[y0_:y1_] = dark[y0_:y1_]
    blk = nd.binary_closing(blk, iterations=2); lab, k = nd.label(blk); ar = nd.sum(blk, lab, range(1, k + 1))
    blk = nd.binary_fill_holes(lab == 1 + int(np.argmax(ar)))
    hp = np.zeros(F.shape, np.float32); hp[blk] = F[blk]
    first = hem + 3
    for y in range(y0_, first): hp[y] = hp[first]
    ys, xs = np.where(hp[..., 3] > 0); hips = hp[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    parts['hips'] = hips
    log['hips'] = [f'cut from the full figure rows {y0_}-{y1_} (shirt hem {hem}, leg top {legtop}); the {first - y0_} px under the hem repeat the first trouser row (user decision 2026-11-19)']
    hips_xy = (int(xs.min()), int(ys.min()))            # figure-box coords
    # save parts
    names = {}
    for n_, a in parts.items():
        on = RENAME.get(n_, n_); names[on] = n_
        Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f'{out}/{on}.png')
    # rig (Alexander rigs_v2 format: x, y = pivot in reference_full pixels)
    rig = {}
    def place(on, n_, left, top):
        a = parts[n_]; h, w = a.shape[:2]
        if on in PIV: pv = PIV[on]
        else:
            al_ = a[..., 3] > 128; row = np.where(al_.any(1))[0][0]; xs_ = np.where(al_[row:row + max(2, int(0.06 * h))].any(0))[0]
            pv = ((xs_[0] + xs_[-1]) / 2 / w, 0.0)
        rig[on] = dict(image=on + '.png', s=1.0, x=round(left + pv[0] * w, 2), y=round(top + pv[1] * h, 2), r=0.0,
                       pv=[round(float(pv[0]), 4), float(pv[1])], z=Z[c['family']][on], parent=PAR[on], source_part=n_)
    for n_ in ('torso', 'neck', 'hair_front', 'arm_screen_left', 'arm_screen_right', 'leg_screen_left', 'leg_screen_right'):
        p = fit[n_]; on = RENAME.get(n_, n_)
        place(on, n_, p['xy'][0] - PAD - 2 - fig_off[0], p['xy'][1] - PAD - 2 - fig_off[1])   # fit canvas = PAD + (sheet - (figure box - 2))
    # head_base on the figure's eyes
    hbe = eye_blobs(parts['head_base']); pex = np.mean([np.where(m)[1].mean() for m in hbe]); pey = np.mean([np.where(m)[0].mean() for m in hbe])
    fex = np.mean([e[0] for e in c['figure_eyes']]); fey = np.mean([e[1] for e in c['figure_eyes']])
    place('head_base', 'head_base', fex - pex - fig_off[0], fey - pey - fig_off[1])
    rig['eyes_closed_note'] = None
    del rig['eyes_closed_note']
    # hair_back: behind the head, centred under hair_front, top 10 px lower (hidden in the front view; checked by eye)
    hf = rig['hair_front']; hbk = parts['hair_back']; hfa = parts['hair_front']
    place('hair_back', 'hair_back', hf['x'] - hbk.shape[1] / 2, hf['y'] - hfa.shape[0] / 2 + 10)
    place('hips', 'hips', hips_xy[0] - fig_off[0], hips_xy[1] - fig_off[1])
    data = {'direction': d, 'parts_dir': 'validated_parts', 'parts': rig, 'norm': {'ref_size': [fig_t.shape[1], fig_t.shape[0]]},
            'fit': {'method': 'prepare_mama_parts.py: measured scales, template match on the sheet figure, head on the figure eyes, hips cut from the figure'}}
    os.makedirs(os.path.join(ROOT, 'rigs_v2'), exist_ok=True)
    json.dump(data, open(os.path.join(ROOT, 'rigs_v2', f'{d}.json'), 'w'), indent=1)
    rp = os.path.join(ROOT, 'validated_parts', '_repairs.json')
    R = json.load(open(rp)) if os.path.exists(rp) else {'repairs': {}, 'source_names': {}}
    R['repairs'][d] = log; R['source_names'][d] = names; R.setdefault('sheets', {})[d] = c['sheet']
    json.dump(R, open(rp, 'w'), indent=1)
    print(d, {k: list(v.shape[:2][::-1]) for k, v in parts.items()})


if __name__ == '__main__':
    for d in sys.argv[1:] or CFG: run(d)
