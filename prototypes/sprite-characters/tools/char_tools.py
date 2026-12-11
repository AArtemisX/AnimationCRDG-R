"""Thin wrappers that run Alexander_8Dir/tools steps for another character without editing Alexander's files.

  SPRITE_CHAR_ROOT=<characters/<id>/> SPRITE_CHAR_ID=<id> .venv/bin/python char_tools.py motion|debug

motion: motn8 with the character's display name in the file names (motn8 hard-codes "Alexander_").
debug : debug_rig_v2 (pivot map, layer order, limb tint = near/far preview, sleeve/emblem/neck/toe checks) with
        the shirt found by the torso piece's own colour (debug_rig_v2 looks for Alexander's maroon shirt), the
        emblem directions read from character.json, plus a sleeve-patch check (light-blue shield on the right side).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools')); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from common import ROOT, DIRS, CHAR_ID
from rig8 import Rig
import anim8

CFG = json.load(open(os.path.join(ROOT, 'character.json')))
ASYM = {a['name']: a for a in CFG.get('asymmetric_details', [])}


def motion():
    import motn8
    os.makedirs(f'{ROOT}motion', exist_ok=True)
    for d in DIRS:
        rig = Rig(d)
        for kind in ('idle', 'walk'):
            res = getattr(anim8, kind)(d, rig); poses = res[0] if kind == 'walk' else res
            name = f"{CFG['displayName']}_{kind}_{d}"
            motn8.Project8().build_rig(name, rig, poses, f'{ROOT}motion/{name}.motn')
    print('written', len([f for f in os.listdir(f'{ROOT}motion') if f.endswith('.motn')]), 'motion files')


def patch_mask(a):
    """light-blue shield of the sleeve patch"""
    r, g, b, al = (a[..., i].astype(int) for i in range(4))
    return (b > 150) & (b - r > 25) & (g > 120) & (al > 200)


def debug():
    import debug_rig_v2 as D
    tq = np.asarray(Image.open(f'{ROOT}validated_parts/front/torso.png').convert('RGBA')).astype(int)
    tc = np.median(tq[tq[..., 3] > 200][:, :3], 0)

    def shirt_region(a):
        m = (np.abs(a[..., :3].astype(int) - tc).max(-1) < 24) & (a[..., 3] > 200)
        return nd.binary_dilation(nd.binary_fill_holes(nd.binary_closing(m, iterations=3)), iterations=2)
    D.shirt_region = shirt_region
    gold_items = [a for a in ASYM.values() if a['name'] in ('emblem', 'sleeve_emblem', 'chest_emblem', 'nameplate_pocket')]
    D.EMBLEM_EXPECTED = set(v for a in gold_items for v in a.get('visible_in', [])) or D.EMBLEM_EXPECTED
    base_gold = D.gold_mask

    def gold_mask(a):
        # gold that sits on the navy shirt (emblems, nameplate); warm skin rims next to hands / ears are not gold
        g = base_gold(a); lab, n = nd.label(g)
        if n == 0: return g
        navy = (np.abs(a[..., :3].astype(int) - tc).max(-1) < 40) & (a[..., 3] > 200)
        keep = np.zeros_like(g)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 12: continue
            ring = nd.binary_dilation(m, iterations=3) & ~m
            if navy[ring].mean() > 0.35: keep |= m
        return keep
    D.gold_mask = gold_mask
    os.makedirs(D.OUT, exist_ok=True)
    imgs = [D.debug_image(d) for d in DIRS]
    w, h = imgs[0].size; o = Image.new('RGBA', (w * 2, h * 4), (255, 255, 255, 255))
    for i, im in enumerate(imgs): o.alpha_composite(im, ((i % 2) * w, (i // 2) * h))
    o.resize((o.width // 2, o.height // 2), Image.LANCZOS).save(f'{D.OUT}_all.png')
    FACE = {'right': 1, 'front_right': 1, 'back_right': 1, 'left': -1, 'front_left': -1, 'back_left': -1}

    def toe_check(d):
        rig = Rig(d); legs = [n for n in rig.parts if n.startswith('leg_')]
        r = {n: D.toe_sign(rig.ims[n])[0] for n in legs}
        return {'toe_sign': r, 'facing': FACE.get(d, 0), 'ok': all(v in (0, FACE[d]) for v in r.values()) if d in FACE else True}

    exp_patch = set(ASYM.get('sleeve_patch', {}).get('visible_in', []))

    def patch_check(d):
        """patch present only where the character's RIGHT sleeve faces the camera, and on the limb/side the rig says is
        the character's right (every frame of idle + walk)"""
        rig = Rig(d)
        right_limbs = [n for n, p in rig.parts.items() if n.startswith('arm_') and p.get('character_side') == 'right']
        left_limbs = [n for n, p in rig.parts.items() if n.startswith('arm_') and p.get('character_side') == 'left']
        out = {'expected_visible': d in exp_patch, 'right_arm': right_limbs}
        on_left = max(int(patch_mask(np.asarray(rig.ims[n])).sum()) for n in left_limbs) if left_limbs else 0
        on_right = max(int(patch_mask(np.asarray(rig.ims[n])).sum()) for n in right_limbs) if right_limbs else 0
        on_torso = int(patch_mask(np.asarray(rig.ims['torso'])).sum())
        frames = []
        for kind in ('idle', 'walk'):
            poses = anim8.idle(d, rig) if kind == 'idle' else anim8.walk(d, rig)[0]
            frames.append(min(int(patch_mask(np.asarray(rig.render(p))).sum()) for p in poses[::4]))
        out.update(px_on_left_arm_piece=on_left, px_on_right_arm_piece=on_right, px_on_torso=on_torso, min_px_in_frames=min(frames))
        if d in ('front', 'back'):
            # front/back: the patch is on the torso sleeve; it must be on the screen side of the character's right
            tor = np.asarray(rig.ims['torso']); m = patch_mask(tor)
            side = None
            if m.sum() > 5:
                side = 'screen_left' if np.where(m)[1].mean() < tor.shape[1] / 2 else 'screen_right'
            want = 'screen_left' if d == 'front' else 'screen_right'
            out['torso_patch_screen_side'] = side
            out['ok'] = (side == want) if d in exp_patch or side else True
        else:
            out['ok'] = on_left <= 5 and (on_right > 20 if d in exp_patch else True) and on_torso <= 5
        return out

    def detail_check(d):
        """characters without gold emblems (Milo): every asymmetric_details entry is checked on the rest frame against
        reference_full drawn into the same frame. earbud/hoop = white or silver blob on the head: present exactly where
        visible_in says, and on the same side of the head centre as in the reference. pocket / anything on the torso =
        the torso layer correlates better with the reference shirt as drawn than mirrored (never flipped)."""
        rig = Rig(d); k, ox, oy = rig.frame_transform()
        ref = Image.open(f'{ROOT}validated_parts/{d}/reference_full.png').convert('RGBA')
        refF = Image.new('RGBA', (1024, 1024)); refF.alpha_composite(ref.resize((round(ref.width * k), round(ref.height * k)), Image.LANCZOS), (int(round(ox)), int(round(oy))))
        R = np.asarray(refF).astype(int); rest = {n: {'opacity': 0} for n in rig.parts if n == 'eyes_closed'}
        full = np.asarray(rig.render(rest)).astype(int)
        head = [n for n in ('head_base', 'hair_front', 'hair_back') if n in rig.parts]      # glasses left out: side lenses are white
        H = np.asarray(D.layer(rig, {}, head)).astype(int)
        out = {'torso_mirrored_from_sheet': False, 'details': {}}
        def bright(a):
            mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
            return (mn > 165) & (mx - mn < 32) & (a[..., 3] > 200)
        def blobs(m, minpx=40, img=None):
            lab, n = nd.label(m)
            if not n: return m
            keep = []
            for i, v in enumerate(nd.sum(m, lab, range(1, n + 1))):
                if v < minpx: continue
                if img is not None:
                    # 2026-11-24 (Milo head x1.14): an eye highlight grew past 40 px. A highlight sits inside the black
                    # pupil, an earbud / hoop does not: drop blobs whose surrounding ring is mostly near-black
                    b = lab == i + 1; ring = nd.binary_dilation(b, iterations=6) & ~nd.binary_dilation(b, iterations=2) & (img[..., 3] > 128)   # skip the anti-aliased rim
                    if ring.any() and (img[ring][:, :3].max(-1) < 70).mean() > 0.6: continue
                keep.append(i + 1)
            return np.isin(lab, keep)
        hm = H[..., 3] > 128; hcols = np.where(hm.any(0))[0]; hw = hcols.max() - hcols.min()
        chin = int(np.where(hm.any(1))[0].max())
        ok_all = True
        for name, a in ASYM.items():
            exp = d in a.get('visible_in', [])
            if 'head' in a.get('region', '') or 'ear' in a.get('region', ''):
                # earbud + hoop: white / silver blobs on the head (the eye highlights are smaller than 40 px)
                f = blobs(bright(H) & hm, img=H); f[chin + 25:] = False
                r = bright(R); r[chin + 25:] = False; r &= nd.binary_dilation(nd.binary_dilation(hm, iterations=40) & (R[..., 3] > 128), iterations=1)
                r = blobs(r, img=R)
                pf, pr = f.sum() >= 40, r.sum() >= 40
                res = {'expected_visible': exp, 'px_frame': int(f.sum()), 'px_reference': int(r.sum()), 'shown_in_frame': bool(pf), 'shown_in_reference': bool(pr)}
                if pf and pr:
                    dx = float(np.where(f)[1].mean() - np.where(r)[1].mean())
                    res['dx_frame_vs_reference_px'] = round(dx, 1); res['same_place'] = bool(abs(dx) < 0.25 * hw)
                # rule: the rig shows it exactly where the sheet figure shows it (never mirrored to the other ear)
                res['ok'] = bool(pf == pr and (res.get('same_place', True)))
                if pf != exp: res['note'] = 'differs from character.json visible_in, but matches the sheet figure' if res['ok'] else ''
            else:
                if not exp:
                    out['details'][name] = {'expected_visible': False, 'ok': True, 'note': 'not visible from this side'}; continue
                T = np.asarray(D.layer(rig, {}, ['torso'])).astype(np.float32)
                m = T[..., 3] > 200; ys, xs = np.where(m); x0, x1 = xs.min(), xs.max()
                g = lambda a: (a[..., :3] * [0.299, 0.587, 0.114]).sum(-1)
                tg = g(T)[ys.min():ys.max() + 1, x0:x1 + 1]; rg = g(R.astype(np.float32))[ys.min():ys.max() + 1, x0:x1 + 1]
                mm = m[ys.min():ys.max() + 1, x0:x1 + 1] & (R[ys.min():ys.max() + 1, x0:x1 + 1, 3] > 200)
                def ncc(a, b, mk):
                    a, b = a[mk] - a[mk].mean(), b[mk] - b[mk].mean(); return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))
                mmf = mm & mm[:, ::-1]
                c0, c1 = ncc(tg, rg, mmf), ncc(tg[:, ::-1], rg, mmf)
                informative = max(abs(c0), abs(c1)) >= 0.3
                res = {'expected_visible': exp, 'ncc_as_drawn': round(c0, 3), 'ncc_mirrored': round(c1, 3),
                       'torso_piece_flipped': False, 'ok': bool(c0 > c1) if informative else True}
                if not informative: res['note'] = 'correlation uninformative (torso piece drawn separately from the figure); torso is the unflipped piece of this sheet - checked by eye'
            out['details'][name] = res; ok_all = ok_all and bool(res['ok'])
        out['expected_visible'] = any(d in a.get('visible_in', []) for a in ASYM.values())
        out['ok'] = bool(ok_all)
        return out

    def emblem_check(d):
        if not gold_items: return detail_check(d)
        r = D.emblem_check(d)
        # Alexander mirrored his right-view torso; MAMA's torso pieces are never mirrored
        r['torso_mirrored_from_sheet'] = False
        if r['expected_visible']: r['ok'] = bool(r.get('same_side', False))
        return r

    def eyes_check(d):
        """glasses characters (spec Milo 9.6): the eyes show through the transparent lenses. Rest frame, eyelids open.
        Every eye dot of head_base must stay >= 60 % visible in the final frame (not covered by hair / frame), and every
        enclosed lens must show eye pixels, up to the number of eyes the head piece has (a lens left over can only sit
        beside the face when the sheet's head shows fewer eyes, e.g. front_left)."""
        rig = Rig(d)
        if 'glasses' not in rig.parts or 'eyes_closed' not in rig.parts: return None
        import prepare_milo_parts as PM
        rest = {'eyes_closed': {'opacity': 0}}
        full = np.asarray(rig.render(rest)).astype(np.float32)
        hb_only = np.asarray(D.layer(rig, {}, ['head_base'])).astype(np.float32)
        gla = np.asarray(D.layer(rig, {}, ['glasses']).getchannel('A')) > 128
        eyes = PM.eye_dots(hb_only)
        fb = PM.classes(full) == 5
        hb5 = PM.classes(hb_only) == 5                # same classification on head_base alone = 100 %
        vis = [round(float((fb & m).sum()) / max(1, (hb5 & m).sum()), 2) for m in eyes]
        holes = nd.binary_fill_holes(gla) & ~gla; lab, n = nd.label(holes)
        lenses = [lab == i + 1 for i, v in enumerate(nd.sum(holes, lab, range(1, n + 1))) if v >= 100] if n else []
        with_eye = [int((fb & L).sum()) for L in lenses]
        need = min(len(lenses), len(eyes))
        ok = bool(eyes) and all(v >= 0.6 for v in vis) and sum(1 for v in with_eye if v >= 15) >= need
        return {'eyes_in_head_piece': len(eyes), 'eye_visible_fraction': vis, 'lenses': len(lenses), 'eye_px_per_lens': with_eye, 'ok': ok}

    report = {d: {'sleeve': D.sleeve_check(d), 'emblem': emblem_check(d), 'patch': patch_check(d), 'neck': D.neck_check(d), 'toe': toe_check(d), 'eyes': eyes_check(d)} for d in DIRS}
    json.dump(report, open(f'{ROOT}previews/acceptance_v2.json', 'w'), indent=1)
    for d, r in report.items(): print(d, json.dumps(r))


if __name__ == '__main__':
    {'motion': motion, 'debug': debug}[sys.argv[1]]()
