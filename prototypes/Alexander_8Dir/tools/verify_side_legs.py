"""Side-leg fix verification (QA_Report_v4 section 11). Read-only: checks the shipped files, writes only previews/ and a json.

Per frame of idle/walk in left and right (and the four 3/4 views, which also have leg_near / leg_far) (the current rig and the pre-fix backup rig):
  toe      - each leg rendered alone at that frame's pose; the shoe must reach past the trouser hem on the facing side
  layer    - where the two legs overlap, the composite shows leg_near (near on top), never leg_far
  swing    - near and far legs swing in opposite phases, each arm opposite to the leg on its own side, and the
             forward-swung leg's shoe really is ahead (toward the facing side)
  export   - the exported PNG equals this rig render (the files on disk come from the checked rig)
For all 16 atlases (png + webp, now and before the fix):
  size     - atlas = columns x rows cells of the manifest frame size; cell vs export frame (crop + 0.5 scale)
  feet     - lowest opaque row per frame vs the manifest feet_anchor, figure height, foot centre x
Writes previews/side_leg_verification/*.png and previews/side_leg_verification.json"""
import json, os, math
import numpy as np
from PIL import Image, ImageDraw
from common import ROOT, DIRS
from rig8 import Rig
from toe_check import toe_sign
from debug_rig_v2 import layer, tinted
import anim8

BACKUP = 'backup/2026-11-11_before_toe_fix/'
OUT = f'{ROOT}previews/side_leg_verification/'
FACING = {'right': 1, 'left': -1, 'front_right': 1, 'back_right': 1, 'front_left': -1, 'back_left': -1}
SIDE = ('right', 'left')
os.makedirs(OUT, exist_ok=True)

def rig_before(d):
    data = json.load(open(f'{ROOT}{BACKUP}rigs/{d}.json')); data['parts_dir'] = BACKUP + 'validated_parts'
    return Rig(d, data=data)

def alpha(im): return np.asarray(im)[..., 3] > 128

def shoe_point(im):
    """centre of the shoe (bottom 18% of the opaque area) in frame px"""
    a = alpha(im); ys, xs = np.where(a); h = ys.max() - ys.min()
    sel = ys > ys.max() - h * .18
    return float(xs[sel].mean()), float(ys[sel].mean())

def frame_checks(d, rig, kind, check_export):
    res = getattr(anim8, kind)(d, rig); poses = res[0] if kind == 'walk' else res
    face = FACING[d]; rows = []
    rest = {n: shoe_point(layer(rig, poses[0], [n]))[0] for n in ('leg_near', 'leg_far')}
    for i, pose in enumerate(poses):
        comp = rig.render(pose)
        L = {n: layer(rig, pose, [n]) for n in ('leg_near', 'leg_far')}
        # the swing rotates the whole leg about the hip, which slides the hem sideways against the shoe; rotate that
        # frame's swing back out before reading the toe (the swing itself can never turn a shoe around)
        rot_of = {n: pose.get(n, {}).get('rot', 0) for n in L}
        toe = {n: toe_sign(L[n].rotate(rot_of[n], resample=Image.BICUBIC)) for n in L}
        raw = {n: toe_sign(L[n]) for n in L}
        # layering: of the overlap pixels, which leg does the composite actually show
        an, af = alpha(L['leg_near']), alpha(L['leg_far'])
        ov = an & af
        C = np.asarray(comp)[..., :3].astype(int)
        dn = np.abs(C - np.asarray(L['leg_near'])[..., :3].astype(int)).sum(-1)
        df = np.abs(C - np.asarray(L['leg_far'])[..., :3].astype(int)).sum(-1)
        shows_near = int((ov & (dn < 30)).sum()); shows_far = int((ov & (df < 30) & (dn >= 30)).sum())
        rn = pose.get('leg_near', {}).get('rot', 0); rf = pose.get('leg_far', {}).get('rot', 0)
        an_r = pose.get('arm_near', {}).get('rot', 0)
        # the forward-swung leg (rotation that moves the foot toward the facing side) must have its shoe ahead
        sx_n, _ = shoe_point(L['leg_near']); sx_f, _ = shoe_point(L['leg_far'])
        ahead = None
        if abs(rn - rf) > 12:
            fwd_leg = 'leg_near' if (rn - rf) * anim8.FWD[d] > 0 else 'leg_far'
            # measured against each shoe's own rest position (in 3/4 the feet stand apart across the screen)
            dn_, df_ = sx_n - rest['leg_near'], sx_f - rest['leg_far']
            ahead = ((dn_ - df_) if fwd_leg == 'leg_near' else (df_ - dn_)) * face > 0
        row = {'frame': i,
               'toe_near': toe['leg_near'][0], 'toe_near_reach': round(toe['leg_near'][1], 1),
               'toe_far': toe['leg_far'][0], 'toe_far_reach': round(toe['leg_far'][1], 1),
               'raw_toe_near': raw['leg_near'][0], 'raw_toe_far': raw['leg_far'][0],
               'z_near_over_far': rig.parts['leg_near']['z'] > rig.parts['leg_far']['z'],
               'overlap_px': int(ov.sum()), 'overlap_shows_near': shows_near, 'overlap_shows_far': shows_far,
               'rot_near': round(rn, 2), 'rot_far': round(rf, 2), 'arm_near_rot': round(an_r, 2),
               'opposite_phase': (rn == 0 and rf == 0) or rn * rf < 0,
               'contralateral_arm': (rn == 0 and an_r == 0) or rn * an_r <= 0 if kind == 'walk' else True,
               'forward_shoe_ahead': ahead}
        if check_export:
            ex = Image.open(f'{ROOT}export/{kind}_{d}/{kind}_{d}_{i:04d}.png')
            row['export_mad'] = round(float(np.abs(np.asarray(ex).astype(int) - np.asarray(comp).astype(int)).mean()), 4)
        # side views: both toes must point the facing way. 3/4: a shoe that points mostly at / away from the camera
        # reads as neutral (0); it only fails when it points backward
        toe_ok = lambda t: t == face if d in SIDE else t != -face
        row['toe_ok'] = toe_ok(row['toe_near']) and toe_ok(row['toe_far'])
        row['ok'] = (row['toe_ok'] and row['z_near_over_far'] and row['overlap_shows_far'] <= 0.01 * max(1, row['overlap_px'])
                     and row['opposite_phase'] and row['contralateral_arm'] and row['forward_shoe_ahead'] is not False
                     and row.get('export_mad', 0) < 0.5)
        rows.append(row)
    return rows

def atlas_checks(base):
    m = json.load(open(f'{ROOT}{base}Animation_Manifest.json')); a = m['atlas']
    fw, fh = a['frame_width'], a['frame_height']; foot_y = a['feet_anchor'][1] * fh
    out = {'cell': [fw, fh], 'feet_anchor': a['feet_anchor'], 'clips': {}}
    for name, c in m['animations'].items():
        r = {}
        for ext, folder in (('png', 'atlas/'), ('webp', 'atlas_webp/')):
            p = f'{ROOT}{base}{folder}alexander_{name}.{ext}'
            if not os.path.exists(p): continue
            im = Image.open(p).convert('RGBA'); A = np.asarray(im)
            bottoms, tops, cx = [], [], []
            for f in range(c['frame_count']):
                x0, y0 = (f % c['columns']) * fw, (f // c['columns']) * fh
                cell = A[y0:y0 + fh, x0:x0 + fw, 3] > 128
                ys, xs = np.where(cell)
                bottoms.append(int(ys.max())); tops.append(int(ys.min()))
                cx.append(float(xs[ys > ys.max() - 12].mean()))
            r[ext] = {'size': list(im.size), 'size_ok': im.size == (c['columns'] * fw, c['rows'] * fh),
                      'foot_row': [min(bottoms), max(bottoms)], 'foot_vs_anchor_px': round(max(bottoms) - foot_y, 1),
                      'height_px': [max(bottoms) - max(tops), max(bottoms) - min(tops)],
                      'foot_cx': [round(min(cx), 1), round(max(cx), 1)]}
        if base == '':
            # cell == export frame cropped and halved (what the controller samples is what was rendered)
            x0, y0, x1, y1 = a['crop_in_canvas']; diffs = []
            P = np.asarray(Image.open(f'{ROOT}atlas/alexander_{name}.png').convert('RGBA')).astype(int)
            for f in (0, c['frame_count'] // 2):
                ex = Image.open(f'{ROOT}export/{name}/{name}_{f:04d}.png').crop((x0, y0, x1, y1)).resize((fw, fh), Image.LANCZOS)
                cx0, cy0 = (f % c['columns']) * fw, (f // c['columns']) * fh
                diffs.append(float(np.abs(P[cy0:cy0 + fh, cx0:cx0 + fw] - np.asarray(ex).astype(int)).mean()))
            r['cell_vs_export_mad'] = round(max(diffs), 2)
        out['clips'][name] = r
    return out

def arrow(dr, x, y, sign, ok):
    col = (20, 160, 60) if ok else (220, 30, 30)
    x2 = x + sign * 46
    dr.line([x, y, x2, y], fill=col, width=5)
    dr.polygon([(x2, y), (x2 - sign * 14, y - 9), (x2 - sign * 14, y + 9)], fill=col)

def strip(d, rig, label, frames):
    poses, _ = anim8.walk(d, rig); face = FACING[d]; tiles = []
    for i in frames:
        pose = poses[i]; im = tinted(rig, pose)
        bg = Image.new('RGBA', im.size, (240, 242, 247, 255)); bg.alpha_composite(im); dr = ImageDraw.Draw(bg)
        for n, dy in (('leg_near', 0), ('leg_far', 26)):
            L = layer(rig, pose, [n]); s, _ = toe_sign(L.rotate(pose.get(n, {}).get('rot', 0), resample=Image.BICUBIC)); x, y = shoe_point(L)
            arrow(dr, x, y + 40 + dy, s or face, s == face)
            dr.text((x - 30, y + 52 + dy), ('near ' if n == 'leg_near' else 'far ') + ('OK' if s == face else 'WRONG'), fill=(0, 0, 0))
        dr.text((330, 60), f'f{i}', fill=(0, 0, 0))
        tiles.append(bg.crop((300, 50, 724, 1024)).resize((212, 487), Image.LANCZOS))
    w, h = tiles[0].size
    row = Image.new('RGBA', (w * len(tiles) + 170, h), (255, 255, 255, 255))
    ImageDraw.Draw(row).multiline_text((8, h // 2 - 30), f'{d}\n{label}', fill=(0, 0, 0))
    for k, t in enumerate(tiles): row.alpha_composite(t, (170 + k * w, 0))
    return row

def main():
    report = {'frames': {}, 'atlas_after': atlas_checks(''), 'atlas_before': atlas_checks(BACKUP)}
    for d in FACING:
        now, old = Rig(d), rig_before(d)
        for kind in ('walk', 'idle'):
            report['frames'][f'{kind}_{d}'] = {'after': frame_checks(d, now, kind, True), 'before': frame_checks(d, old, kind, False)}
        if d not in SIDE: continue
        frames = [0, 3, 5, 8, 10, 13, 15, 18]
        a, b = strip(d, old, 'BEFORE\n(backup)', frames), strip(d, now, 'AFTER\n(shipped)', frames)
        o = Image.new('RGBA', (a.width, a.height * 2 + 40), (255, 255, 255, 255))
        ImageDraw.Draw(o).text((8, 10), f'walk_{d}: orange = leg_near (3), cyan = leg_far (4); arrow = toe direction (green = same as facing, red = reversed)', fill=(0, 0, 0))
        o.alpha_composite(b if False else a, (0, 40)); o.alpha_composite(b, (0, 40 + a.height))
        o.convert('RGB').save(f'{OUT}walk_{d}_before_after.png')
    summ = {}
    for k, v in report['frames'].items():
        summ[k] = {s: {'frames': len(rows), 'ok': sum(r['ok'] for r in rows),
                       'bad_toe_frames': [r['frame'] for r in rows if not r['toe_ok']],
                       'neutral_toe_frames': len([r for r in rows if 0 in (r['toe_near'], r['toe_far'])]),
                       'forward_shoe_not_ahead': [r['frame'] for r in rows if r['forward_shoe_ahead'] is False],
                       'far_on_top_frames': [r['frame'] for r in rows if r['overlap_shows_far'] > 0.01 * max(1, r['overlap_px'])],
                       'min_reach': min(min(abs(r['toe_near_reach']), abs(r['toe_far_reach'])) for r in rows),
                       'max_export_mad': max((r.get('export_mad', 0) for r in rows), default=None)} for s, rows in v.items()}
    report['summary'] = summ
    json.dump(report, open(f'{ROOT}previews/side_leg_verification.json', 'w'), indent=1)
    print(json.dumps(summ, indent=1))
    for side in ('atlas_after', 'atlas_before'):
        A = report[side]; print(side, A['cell'], A['feet_anchor'])
        for n, r in A['clips'].items(): print(f'  {n:18s}', {e: (r[e]['size_ok'], r[e]['foot_vs_anchor_px'], r[e]['height_px'], r[e]['foot_cx']) for e in ('png', 'webp') if e in r}, r.get('cell_vs_export_mad', ''))

if __name__ == '__main__':
    main()
