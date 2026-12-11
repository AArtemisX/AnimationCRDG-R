"""Per-character acceptance QA for the nine-character pipeline (read-only on assets; writes only <character>/qa/).

  python3 qa_character.py alexander        # one character (or fixture id)
  python3 qa_character.py --all            # every character + fixture, plus prototypes/sprite-characters/QA_ROSTER.md

Nothing here assumes Alexander's numbers: sizes, pivots, anchors, heights and part lists come from each character's own
character.json, rigs and manifest. Result: qa/qa_report.json + qa/QA_SUMMARY.md with PASS / FAIL / PENDING.

Checks
 A structure   character.json fields, card art, asset root
 B reference   the four production sheets (turnaround + parts cardinal/diagonal + technical rig) exist
 C rig         8 rigs; technical-sheet part names per view; every limb has screen_side + character_side; part images exist
               and are not empty; pivots inside the image; parents exist; layer rules (near arm over torso over far arm,
               near leg over far leg; front/back arms behind the shirt); extra_parts from character.json present
 D manifest    every declared tier has 16 clips (8 directions x idle/walk) with the declared frame counts; atlas size =
               columns x rows x cell; cells multiple of 4; feet anchor inside the cell; every declared format exists
               (WebP decoded size, KTX2 header size/magic)
 E pixels      every frame has pixels; idle feet do not move; feet rest on the anchor (+-4 px)
 F deep QA     results of the character's own detailed checks when present (Alexander: emblem, sleeve, neck, toe,
               side legs, verify8 loops)"""
import json, os, sys, struct, glob
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PIPE))
DIRS = ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']
CORE = ['torso', 'hips', 'neck', 'head_base', 'hair_front', 'hair_back']
FB_LIMBS = ['arm_screen_left', 'arm_screen_right', 'leg_screen_left', 'leg_screen_right']
NF_LIMBS = ['arm_near', 'arm_far', 'leg_near', 'leg_far']
KTX2_MAGIC = bytes([0xAB, 0x4B, 0x54, 0x58, 0x20, 0x32, 0x30, 0xBB, 0x0D, 0x0A, 0x1A, 0x0A])

def find(cid):
    for folder in ('characters', '_qa_fixtures'):
        p = os.path.join(PIPE, folder, cid)
        if os.path.exists(os.path.join(p, 'character.json')): return p
    raise SystemExit(f'no character.json for {cid}')

class Report:
    def __init__(self): self.checks = []
    def add(self, group, name, ok, detail=''):
        self.checks.append({'group': group, 'check': name, 'ok': bool(ok) if ok is not None else None, 'detail': detail}); return ok
    def failed(self): return [c for c in self.checks if c['ok'] is False]

def check_rigs(r, cfg, root):
    rigs_dir = os.path.join(root, cfg['rig']['rigs_dir'])
    for d in DIRS:
        p = os.path.join(rigs_dir, f'{d}.json')
        if not r.add('C rig', f'{d}: rig file', os.path.exists(p), os.path.relpath(p, REPO)): continue
        rig = json.load(open(p)); P = rig['parts']; parts_dir = os.path.join(root, rig.get('parts_dir', cfg['rig']['parts_dir']), d)
        limbs = FB_LIMBS if d in ('front', 'back') else NF_LIMBS
        extra = [e if isinstance(e, str) else e['name'] for e in cfg['rig'].get('extra_parts', [])
                 if isinstance(e, str) or d in e.get('directions', DIRS)]      # an extra part may exist only in some views (Milo: no glasses in back)
        need = CORE + limbs + extra
        miss = [n for n in need if n not in P]
        r.add('C rig', f'{d}: technical-sheet part names', not miss, f'missing {miss}' if miss else f'{len(P)} parts')
        bad_side = [n for n in limbs if n in P and not (P[n].get('screen_side') and P[n].get('character_side') is not None or d in ('left', 'right') and P[n].get('character_side'))]
        r.add('C rig', f'{d}: limbs carry screen_side + character_side', not bad_side, f'{bad_side}' if bad_side else '')
        img_bad, piv_bad, par_bad = [], [], []
        for n, q in P.items():
            if q.get('parent') and q['parent'] not in P: par_bad.append(n)
            pv = q.get('pv', [0, 0])
            if not (0 <= pv[0] <= 1 and 0 <= pv[1] <= 1): piv_bad.append(n)
            if q.get('image'):
                ip = os.path.join(parts_dir, q['image'])
                if not os.path.exists(ip): img_bad.append(f'{n}: missing {q["image"]}'); continue
                a = np.asarray(Image.open(ip).convert('RGBA'))[..., 3]
                if (a > 8).sum() < 50: img_bad.append(f'{n}: empty')
        r.add('C rig', f'{d}: part images exist and are not empty', not img_bad, '; '.join(img_bad))
        r.add('C rig', f'{d}: pivots inside images', not piv_bad, f'{piv_bad}' if piv_bad else '')
        r.add('C rig', f'{d}: parents exist', not par_bad, f'{par_bad}' if par_bad else '')
        z = lambda n: P[n]['z']
        if d in ('front', 'back'):
            ok = all(n in P for n in ('arm_screen_left', 'arm_screen_right', 'torso')) and z('arm_screen_left') < z('torso') and z('arm_screen_right') < z('torso')
            r.add('C rig', f'{d}: arms layered behind the shirt', ok, f"arms z {P.get('arm_screen_left', {}).get('z')}/{P.get('arm_screen_right', {}).get('z')} torso {P.get('torso', {}).get('z')}")
        elif not miss:
            r.add('C rig', f'{d}: near arm > torso > far arm', z('arm_near') > z('torso') > z('arm_far'), f"{z('arm_near')} > {z('torso')} > {z('arm_far')}")
            r.add('C rig', f'{d}: near leg over far leg', z('leg_near') > z('leg_far'), f"{z('leg_near')} > {z('leg_far')}")
        r.add('C rig', f'{d}: frame normalisation present', all(k in rig.get('norm', {}) for k in ('height', 'foot_x', 'foot_y')), 'norm.height / foot_x / foot_y')

def ktx2_size(p):
    b = open(p, 'rb').read(32)
    if b[:12] != KTX2_MAGIC: return None
    return struct.unpack('<II', b[20:28])

def check_manifest(r, cfg, root, pixel_tier='sd'):
    mp = os.path.join(root, cfg['atlas']['manifest_v2'])
    if not r.add('D manifest', 'atlas manifest exists', os.path.exists(mp), os.path.relpath(mp, REPO)): return
    m = json.load(open(mp))
    for tier in cfg['atlas']['tiers']:
        t = m['tiers'].get(tier)
        if not r.add('D manifest', f'{tier}: tier present', t is not None): continue
        names = {f'{s}_{d}' for s in cfg['states'] for d in cfg['directions']}
        r.add('D manifest', f'{tier}: 16 clips (8 directions x idle/walk)', set(t['clips']) == names, f'{len(t["clips"])} clips')
        probs, files_missing, size_bad, pix = [], [], [], []
        for n, c in t['clips'].items():
            st = cfg['states'].get(c['state'], {})
            if c['frame_count'] != st.get('frames'): probs.append(f'{n}: {c["frame_count"]} frames, expected {st.get("frames")}')
            if c['fps'] != st.get('fps'): probs.append(f'{n}: fps {c["fps"]}')
            if c['atlas_size'] != [c['columns'] * c['frame_width'], c['rows'] * c['frame_height']]: probs.append(f'{n}: atlas size != grid')
            if c['frame_width'] % 4 or c['frame_height'] % 4: probs.append(f'{n}: cell not multiple of 4')
            if c['columns'] * c['rows'] < c['frame_count']: probs.append(f'{n}: grid too small')
            ax, ay = c['feet_anchor']
            if not (0 < ax < 1 and 0 < ay <= 1): probs.append(f'{n}: feet anchor outside cell')
            for fmt in cfg['atlas']['formats']:
                fp = os.path.join(root, c['webp'] if fmt == 'webp' else c['webp'].replace('.webp', f'.{fmt}.ktx2'))
                if not os.path.exists(fp): files_missing.append(os.path.relpath(fp, root)); continue
                size = Image.open(fp).size if fmt == 'webp' else ktx2_size(fp)
                if size is None: size_bad.append(f'{n}.{fmt}: not a KTX2 file')
                elif list(size) != c['atlas_size']: size_bad.append(f'{n}.{fmt}: {size} != {c["atlas_size"]}')
            if tier == pixel_tier and 'webp' in cfg['atlas']['formats']:
                fp = os.path.join(root, c['webp'])
                if os.path.exists(fp): pix.append((n, c, fp))
        r.add('D manifest', f'{tier}: frame counts, fps, grid, cells, anchors', not probs, '; '.join(probs[:6]))
        r.add('D manifest', f'{tier}: every declared format exists ({"/".join(cfg["atlas"]["formats"])})', not files_missing, '; '.join(files_missing[:6]) + (f' (+{len(files_missing) - 6})' if len(files_missing) > 6 else ''))
        r.add('D manifest', f'{tier}: file sizes match the manifest (WebP decoded, KTX2 header)', not size_bad, '; '.join(size_bad[:6]))
        if pix: check_pixels(r, tier, pix)

def check_pixels(r, tier, pix):
    empty, moved, off = [], [], []
    for n, c, fp in pix:
        A = np.asarray(Image.open(fp).convert('RGBA'))[..., 3] > 128; fw, fh = c['frame_width'], c['frame_height']; bottoms = []
        for f in range(c['frame_count']):
            x0, y0 = (f % c['columns']) * fw, (f // c['columns']) * fh; cell = A[y0:y0 + fh, x0:x0 + fw]
            ys = np.where(cell.any(1))[0]
            if not len(ys): empty.append(f'{n}#{f}'); continue
            bottoms.append(int(ys.max()))
        if not bottoms: continue
        anchor = c['feet_anchor'][1] * fh
        if c['state'] == 'idle' and max(bottoms) - min(bottoms) > 1: moved.append(f'{n}: feet row {min(bottoms)}-{max(bottoms)}')
        if abs(max(bottoms) - anchor) > 4: off.append(f'{n}: feet {max(bottoms)} vs anchor {anchor:.1f}')
    r.add('E pixels', f'{tier}: no empty frames', not empty, ', '.join(empty[:8]))
    r.add('E pixels', f'{tier}: idle feet locked', not moved, '; '.join(moved[:6]))
    r.add('E pixels', f'{tier}: feet on the anchor (+-4 px)', not off, '; '.join(off[:6]))

def check_deep(r, cfg, root):
    acc = os.path.join(root, 'previews/acceptance_v2.json')
    if os.path.exists(acc):
        a = json.load(open(acc))
        for key, label in (('emblem', 'one-sided details on their own side, not mirrored (emblem / earbud / pocket)'), ('toe', 'shoes point the facing way')):
            have = [d for d, v in a.items() if isinstance(v.get(key), dict) and 'ok' in v[key]]
            bad = [d for d in have if not a[d][key]['ok']]
            r.add('F deep QA', label, bool(have) and not bad, f'directions failing: {bad}' if bad else f'{len(have)} directions measured')
        eyes = {d: v['eyes'] for d, v in a.items() if isinstance(v.get('eyes'), dict)}
        if eyes:
            bad = [d for d, v in eyes.items() if not v['ok']]
            r.add('F deep QA', 'eyes visible through the glasses lenses (rest frame)', not bad, f'directions failing: {bad}' if bad else f'{len(eyes)} directions measured')
        poke = {d: max(v['sleeve'][k]['max_poke_px'] for k in ('idle', 'walk')) for d, v in a.items() if v.get('sleeve')}   # front/back: arms sit behind the shirt, no sleeve check
        r.add('F deep QA', 'near arm never pokes out of the sleeve (every frame)', bool(poke) and max(poke.values()) == 0, f'max poke px per direction {poke}')
        # QA_Report_v4: outline slivers up to 128 px in motion are accepted; anything larger is a visible hole
        gaps = {d: max(v['neck'][k]['max_gap_px'] for k in ('idle', 'walk')) for d, v in a.items() if v.get('neck')}
        r.add('F deep QA', 'head / neck / collar gaps <= 128 px (QA_Report_v4 limit)', bool(gaps) and max(gaps.values()) <= 128, f'max gap px {gaps}')
    side = os.path.join(root, 'previews/side_leg_verification.json')
    if os.path.exists(side):
        s = json.load(open(side))['summary']
        bad = [k for k, v in s.items() if v['after']['ok'] != v['after']['frames']]
        r.add('F deep QA', 'leg near/far + toe direction every frame (side + 3/4)', not bad, f'{len(s)} clips' if not bad else f'{bad}')
    man = os.path.join(root, 'Animation_Manifest.json')
    if os.path.exists(man):
        m = json.load(open(man)); bad = [n for n, a in m['animations'].items() if not a.get('verification', {}).get('loop_ok', True)]
        r.add('F deep QA', 'verify8: loops seamless, foot contact', not bad, f'{len(m["animations"])} clips' if not bad else f'{bad}')

def qa(cid):
    folder = find(cid); cfg = json.load(open(os.path.join(folder, 'character.json'))); r = Report()
    root = os.path.join(REPO, cfg['asset_root'])
    r.add('A structure', 'character.json schema', cfg.get('schema') == 'sprite-character/1' and cfg.get('id') == cid)
    for k in ('world_height', 'frame', 'directions', 'states', 'atlas', 'rig'):
        r.add('A structure', f'field {k}', k in cfg)
    if cfg.get('card_artwork'): r.add('A structure', 'card artwork in the game assets', os.path.exists(os.path.join(REPO, cfg['card_artwork'])), cfg['card_artwork'])
    r.add('A structure', 'asset root exists', os.path.isdir(root), cfg['asset_root'])
    sheets = cfg.get('reference_sheets', {})
    missing = [k for k, p in sheets.items() if not os.path.exists(os.path.join(root, p))]
    if cfg['status'] != 'fixture':
        r.add('B reference', 'production sheets present (turnaround, parts cardinal/diagonal, technical rig)', not missing, f'missing: {missing}' if missing else ', '.join(sheets.values()))
    if cfg['status'] == 'pending' and missing:
        status = 'PENDING'
    else:
        if cfg['status'] != 'fixture': check_rigs(r, cfg, root)
        check_manifest(r, cfg, root)
        check_deep(r, cfg, root)
        status = 'FAIL' if r.failed() else 'PASS'
    out = {'id': cid, 'displayName': cfg['displayName'], 'status': cfg['status'], 'qa': status,
           'passed': sum(c['ok'] is True for c in r.checks), 'failed': len(r.failed()), 'info': sum(c['ok'] is None for c in r.checks),
           'missing_deliverables': missing if cfg['status'] == 'pending' else [], 'checks': r.checks}
    os.makedirs(os.path.join(folder, 'qa'), exist_ok=True)
    json.dump(out, open(os.path.join(folder, 'qa', 'qa_report.json'), 'w'), indent=1, ensure_ascii=False)
    lines = [f"# QA — {cfg['displayName']} (`{cid}`)", '', f"**{status}** · status `{cfg['status']}` · passed {out['passed']} · failed {out['failed']}", '']
    if status == 'PENDING': lines += ['Waiting for production sheets:', ''] + [f'- `{k}` → `{sheets[k]}`' for k in missing] + ['']
    lines += ['| group | check | result | detail |', '|---|---|---|---|']
    lines += [f"| {c['group']} | {c['check']} | {'✅' if c['ok'] else '❌' if c['ok'] is False else 'ℹ️'} | {c['detail'].replace('|', '/')} |" for c in r.checks]
    open(os.path.join(folder, 'qa', 'QA_SUMMARY.md'), 'w').write('\n'.join(lines) + '\n')
    print(f'{cid:10s} {status:8s} passed {out["passed"]:3d} failed {out["failed"]}' + (f'  missing {missing}' if status == 'PENDING' else '') + ''.join(f'\n    FAIL {c["group"]} / {c["check"]}: {c["detail"]}' for c in r.failed()))
    return out

if __name__ == '__main__':
    ids = sys.argv[1:]
    if ids == ['--all']:
        ids = [os.path.basename(os.path.dirname(p)) for folder in ('characters', '_qa_fixtures') for p in sorted(glob.glob(os.path.join(PIPE, folder, '*', 'character.json')))]
        res = [qa(i) for i in ids]
        L = ['# Nine-character QA roster', '', 'Generated by `tools/qa_character.py --all`.', '', '| id | name | status | QA | passed | failed | waiting for |', '|---|---|---|---|---|---|---|']
        L += [f"| `{x['id']}` | {x['displayName']} | {x['status']} | **{x['qa']}** | {x['passed']} | {x['failed']} | {', '.join(x['missing_deliverables'])} |" for x in res]
        open(os.path.join(PIPE, 'QA_ROSTER.md'), 'w').write('\n'.join(L) + '\n')
    else:
        for i in ids: qa(i)
