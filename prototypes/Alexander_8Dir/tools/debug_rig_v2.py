"""Debug Rig + per-frame acceptance checks (debug output only; nothing here goes into the exported sprites).

Writes
  previews/debug_rig/<dir>.png   rest pose + max-swing walk frame; every limb tinted and numbered, each part named,
                                 pivots marked, the layer order listed bottom -> top
  previews/debug_rig/_all.png    all eight side by side
  previews/debug_rig/sleeve_<dir>.png  near-arm / sleeve close-ups at the extreme swing frames (3/4 + side)
  previews/acceptance_v2.json    numbers for every check:
    sleeve  - near arm in front of the torso: pixels of the arm that poke above the shirt's shoulder line, per frame
    emblem  - gold crest found where the reference has it (same side of the shirt), not mirrored, absent where hidden
    neck    - transparent pixels between head, neck and collar, every frame of every animation
Limb colours (debug only): 1 red = arm_near / arm_screen_left, 2 blue = arm_far / arm_screen_right,
                           3 orange = leg_near / leg_screen_left, 4 cyan = leg_far / leg_screen_right"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from common import ROOT, DIRS
from toe_check import toe_sign
from rig8 import Rig
import anim8

OUT = f'{ROOT}previews/debug_rig/'
COL = {0: (230, 40, 40), 1: (40, 90, 235), 2: (245, 150, 20), 3: (20, 200, 220)}
EMBLEM_EXPECTED = {'front', 'front_right', 'front_left', 'left'}          # character-left chest faces the camera

def limb_names(rig):
    return list(anim8.limbs(rig))

def layer(rig, pose, names):
    """render only `names` (others hidden) for this pose"""
    hide = {n: {**pose.get(n, {}), 'opacity': 0} for n in rig.parts if n not in names}
    keep = {n: {**pose.get(n, {}), 'opacity': pose.get(n, {}).get('opacity', rig.parts[n].get('op', 1.0))} for n in names}
    return rig.render({**pose, **hide, **keep})

def tinted(rig, pose):
    base = rig.render(pose)
    limbs = limb_names(rig)
    out = Image.new('RGBA', base.size, (0, 0, 0, 0)); out.alpha_composite(base)
    for n in sorted(rig.ims, key=lambda q: rig.parts[q]['z']):
        if n not in limbs: continue
        L = np.asarray(layer(rig, pose, [n])).astype(np.float32)
        a = L[..., 3:] / 255
        col = np.array(COL[limbs.index(n)], np.float32)
        tint = np.dstack([L[..., :3] * .45 + col * .55, L[..., 3]])
        # only where this limb is actually visible in the final composite (respect what covers it)
        vis = (np.abs(np.asarray(base).astype(np.float32)[..., :3] - L[..., :3]).sum(-1) < 30) & (L[..., 3] > 128)
        T = np.asarray(out).astype(np.float32); T[vis] = tint[vis]
        out = Image.fromarray(T.astype(np.uint8))
    return out

def pivots(rig, pose):
    k, ox, oy = rig.frame_transform(); W = rig.world(pose)
    return {n: (ox + W[n][0] * k, oy + W[n][1] * k) for n in rig.ims}

def debug_image(d):
    rig = Rig(d); idle = anim8.idle(d, rig)[0]; walk, _ = anim8.walk(d, rig)
    limbs = limb_names(rig)
    panels = []
    for title, pose in (('rest (idle 0)', idle), ('walk frame 5 (max swing)', walk[5])):
        im = tinted(rig, pose); bg = Image.new('RGBA', im.size, (238, 240, 245, 255)); bg.alpha_composite(im)
        dr = ImageDraw.Draw(bg)
        for n, (x, y) in pivots(rig, pose).items():
            if n == 'eyes_closed': continue
            c = COL[limbs.index(n)] if n in limbs else (20, 20, 20)
            dr.ellipse([x - 7, y - 7, x + 7, y + 7], outline=c, width=3); dr.ellipse([x - 2, y - 2, x + 2, y + 2], fill=c)
            tag = f'{limbs.index(n) + 1}:{n}' if n in limbs else n
            dr.text((x + 10, y - 6), tag, fill=c)
        dr.text((10, 10), f'{d} - {title}', fill=(0, 0, 0))
        panels.append(bg.crop((200, 40, 824, 1000)))
    order = sorted(rig.ims, key=lambda q: rig.parts[q]['z'])
    info = Image.new('RGBA', (330, 960), (255, 255, 255, 255)); dr = ImageDraw.Draw(info)
    dr.text((10, 10), f'{d}  facing {rig.data.get("facing_deg")} deg', fill=(0, 0, 0))
    dr.text((10, 34), 'layer order (bottom -> top):', fill=(0, 0, 0))
    y = 56
    for i, n in enumerate(order):
        p = rig.parts[n]; c = COL[limbs.index(n)] if n in limbs else (40, 40, 40)
        side = f"  screen:{p.get('screen_side', '-')}  char:{p.get('character_side', '-')}" if n in limbs else ''
        dr.text((10, y), f'{i + 1:2d}. z={p["z"]:<4} {n}', fill=c); y += 16
        if side: dr.text((34, y), side, fill=c); y += 16
    y += 12
    for i, n in enumerate(limbs):
        dr.rectangle([10, y, 24, y + 12], fill=COL[i]); dr.text((30, y), f'{i + 1} = {n}', fill=(0, 0, 0)); y += 18
    o = Image.new('RGBA', (panels[0].width * 2 + info.width, 960), (255, 255, 255, 255))
    o.alpha_composite(panels[0], (0, 0)); o.alpha_composite(panels[1], (panels[0].width, 0)); o.alpha_composite(info, (panels[0].width * 2, 0))
    o.save(f'{OUT}{d}.png')
    return o

# ------------------------------------------------------------------ checks
def sleeve_check(d):
    """near arm in front of the torso: arm pixels outside the shirt above its shoulder line (sleeve cap sticking up)"""
    rig = Rig(d)
    if 'arm_near' not in rig.parts: return None
    res = {}
    crops = []
    for kind in ('idle', 'walk'):
        poses = anim8.idle(d, rig) if kind == 'idle' else anim8.walk(d, rig)[0]
        worst = (0, 0)
        for f, pose in enumerate(poses):
            arm = np.asarray(layer(rig, pose, ['arm_near']).getchannel('A')) > 128
            tor = np.asarray(layer(rig, pose, ['torso']).getchannel('A')) > 128
            ys = np.where(tor.any(1))[0]; top = ys.min()
            shoulder = top + int((ys.max() - top) * 0.18)           # shoulder line: upper 18% of the shirt
            poke = int((arm[:shoulder] & ~tor[:shoulder]).sum())
            if poke > worst[0]: worst = (poke, f)
            if kind == 'walk' and f in (5, 15):
                full = rig.render(pose); bg = Image.new('RGBA', full.size, (238, 240, 245, 255)); bg.alpha_composite(full)
                xs = np.where(arm.any(0))[0]; ya = np.where(arm.any(1))[0]
                cx, cy = int(xs.mean()), int((ya.min() + ya.max()) / 2)
                crops.append(bg.crop((cx - 130, cy - 170, cx + 130, cy + 130)))
        res[kind] = {'max_poke_px': worst[0], 'frame': worst[1], 'frames': len(poses)}
    if crops:
        o = Image.new('RGBA', (260 * len(crops), 300), (255, 255, 255, 255))
        for i, c in enumerate(crops): o.alpha_composite(c, (i * 260, 0))
        o.save(f'{OUT}sleeve_{d}.png')
    return res

def gold_mask(a):
    """saturated gold of the crest (skin shadow on the neck/hands is orange but far less saturated)"""
    r, g, b, al = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int), a[..., 3]
    return (r > 160) & (g > 100) & (b < 95) & (r - b > 90) & (g - b > 35) & (al > 200)

def shirt_region(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    m = (r > g + 35) & (r > b + 20) & (r < 200) & (a[..., 3] > 200)
    return nd.binary_dilation(nd.binary_fill_holes(nd.binary_closing(m, iterations=3)), iterations=2)

def emblem_check(d):
    """crest present only where the character-left chest faces the camera; on the same side of the shirt's centre as in
    the reference; never from a mirrored torso (only 'right' parts were mirrored, and that torso's crest fragment was
    painted out). A side-by-side crop (frame | reference) goes to previews/debug_rig/emblem_<dir>.png for the eye check."""
    rig = Rig(d)
    full = np.asarray(Image.open(f'{ROOT}export/idle_{d}/idle_{d}_0000.png').convert('RGBA'))
    tor = np.asarray(layer(rig, anim8.idle(d, rig)[0], ['torso']))
    g = gold_mask(full) & (tor[..., 3] > 128)
    ref = np.asarray(Image.open(f'{ROOT}validated_parts/{d}/reference_full.png').convert('RGBA'))
    rsh = shirt_region(ref); rg = gold_mask(ref) & rsh
    fsh = shirt_region(full) | (tor[..., 3] > 128)
    res = {'gold_px_frame': int(g.sum()), 'gold_px_reference': int(rg.sum()), 'expected_visible': d in EMBLEM_EXPECTED,
           'torso_mirrored_from_sheet': d == 'right'}
    if g.sum() > 25 and rg.sum() > 25:
        fside = np.where(g)[1].mean() - np.where(fsh)[1].mean(); rside = np.where(rg)[1].mean() - np.where(rsh)[1].mean()
        res.update(frame_offset_px=round(float(fside), 1), reference_offset_px=round(float(rside), 1), same_side=bool(np.sign(fside) == np.sign(rside)))
        tiles = []
        for m, a, sc in ((g, full, 1), (rg, ref, 3)):
            yy, xx = np.where(m); cy, cx = int(yy.mean()), int(xx.mean()); r = int(60 / sc) if sc > 1 else 60
            c = Image.fromarray(a[max(0, cy - r):cy + r, max(0, cx - r):cx + r].astype(np.uint8)).resize((160, 160), Image.LANCZOS)
            t = Image.new('RGBA', (160, 160), (235, 235, 235, 255)); t.alpha_composite(c); tiles.append(t)
        o = Image.new('RGBA', (330, 175), (255, 255, 255, 255)); o.alpha_composite(tiles[0], (0, 15)); o.alpha_composite(tiles[1], (170, 15))
        ImageDraw.Draw(o).text((2, 1), f'{d}: frame | reference', fill=(0, 0, 0)); o.save(f'{OUT}emblem_{d}.png')
    if res['expected_visible']:
        res['ok'] = bool(res.get('same_side', False) and not res['torso_mirrored_from_sheet'])
    else:
        res['ok'] = res['gold_px_frame'] <= 25
    return res

def neck_check(d):
    """(a) static: at rest, pixels between head and collar that are solid in reference_full but see-through in the rig
       (b) motion: every frame of idle + walk, pixels that are solid at rest (eroded 2 px for the body bob) but become
           see-through between the bottom of the head group and the top of the shirt"""
    rig = Rig(d); worst = {}
    head = [n for n in ('head_base', 'hair_front', 'hair_back') if n in rig.parts]
    k, ox, oy = rig.frame_transform()
    rest_full = np.asarray(rig.render({}).getchannel('A')) > 64
    solid = nd.binary_erosion(rest_full, iterations=2)
    # neck corridor: where the neck / nape patch sit at rest (+3 px) - the head-to-collar joint itself. Outside it, the
    # shoulder and ear outlines shift by a pixel or two when the body sways; that is outline motion, not a gap.
    fill = [n for n in ('neck', 'nape_patch') if n in rig.parts]
    corridor = nd.binary_dilation(np.asarray(layer(rig, {}, fill).getchannel('A')) > 128, iterations=3)
    # static gap vs reference (reference drawn into the 1024 frame with the rig's transform)
    ref = Image.open(f'{ROOT}validated_parts/{d}/reference_full.png').convert('RGBA')
    refF = Image.new('RGBA', (1024, 1024)); rs = ref.resize((round(ref.width * k), round(ref.height * k)), Image.LANCZOS)
    refF.alpha_composite(rs, (int(round(ox)), int(round(oy))))
    refA = nd.binary_erosion(np.asarray(refF.getchannel('A')) > 128, iterations=2)
    hl = np.asarray(layer(rig, {}, head).getchannel('A')) > 128; tl = np.asarray(layer(rig, {}, ['torso']).getchannel('A')) > 128
    zone = np.zeros_like(hl)
    for x in np.where(hl.any(0))[0]:
        hy = np.where(hl[:, x])[0]; ty = np.where(tl[:, x])[0]
        if len(hy) and len(ty) and ty.min() > hy.max(): zone[hy.max():ty.min(), x] = True
    worst['static_vs_reference_px'] = int((zone & refA & ~rest_full & corridor).sum())
    worst['static_outline_diff_px'] = int((zone & refA & ~rest_full & ~corridor).sum())
    for kind in ('idle', 'walk'):
        poses = anim8.idle(d, rig) if kind == 'idle' else anim8.walk(d, rig)[0]
        mx, at = 0, 0
        for f, pose in enumerate(poses):
            hl = np.asarray(layer(rig, pose, head).getchannel('A')) > 128
            tl = np.asarray(layer(rig, pose, ['torso']).getchannel('A')) > 128
            full = np.asarray(rig.render(pose).getchannel('A')) > 64
            # cancel the whole-body bob/sway: shift this frame so its head pivot sits on the rest head pivot
            Wf = rig.world(pose)['head_base']; Wr = rig.world({})['head_base']
            sx_, sy_ = int(round((Wr[0] - Wf[0]) * k)), int(round((Wr[1] - Wf[1]) * k))
            full = np.roll(np.roll(full, sy_, 0), sx_, 1); hl = np.roll(np.roll(hl, sy_, 0), sx_, 1); tl = np.roll(np.roll(tl, sy_, 0), sx_, 1)
            gap = 0
            for x in np.where(hl.any(0))[0]:
                hy = np.where(hl[:, x])[0]; ty = np.where(tl[:, x])[0]
                if len(hy) == 0 or len(ty) == 0 or ty.min() <= hy.max(): continue
                y0, y1 = hy.max(), ty.min()
                gap += int((~full[y0:y1, x] & solid[y0:y1, x] & corridor[y0:y1, x]).sum())
            if gap > mx: mx, at = gap, f
        worst[kind] = {'max_gap_px': mx, 'frame': at, 'frames': len(poses)}
    return worst

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:] or DIRS
    imgs = [debug_image(d) for d in only]
    if len(only) == len(DIRS):
        w, h = imgs[0].size; o = Image.new('RGBA', (w * 2, h * 4), (255, 255, 255, 255))
        for i, im in enumerate(imgs): o.alpha_composite(im, ((i % 2) * w, (i // 2) * h))
        o.resize((o.width // 2, o.height // 2), Image.LANCZOS).save(f'{OUT}_all.png')
    FACE = {'right': 1, 'front_right': 1, 'back_right': 1, 'left': -1, 'front_left': -1, 'back_left': -1}
    def toe_check(d):
        rig = Rig(d); legs = [n for n in rig.parts if n.startswith('leg_')]
        r = {n: toe_sign(rig.ims[n])[0] for n in legs}
        return {'toe_sign': r, 'facing': FACE.get(d, 0), 'ok': all(v in (0, FACE[d]) for v in r.values()) if d in FACE else True}
    report = {d: {'sleeve': sleeve_check(d), 'emblem': emblem_check(d), 'neck': neck_check(d), 'toe': toe_check(d)} for d in only}
    path = f'{ROOT}previews/acceptance_v2.json'
    old = json.load(open(path)) if os.path.exists(path) and len(only) < len(DIRS) else {}
    old.update(report); json.dump(old, open(path, 'w'), indent=1)
    for d, r in report.items(): print(d, json.dumps(r))
