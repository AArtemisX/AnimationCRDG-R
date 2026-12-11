"""Negative test for qa_character.py: builds a temporary, deliberately broken character (_qa_fixtures/_negtest), runs QA
and checks that every planted defect is reported. The temporary folder is removed afterwards. Reads Alexander's rigs and
parts and qa_short's atlases (read-only; parts are linked, not copied).

Planted defects
  rig       right: arm_far missing · front_right: near arm put behind the torso · back_left: a part image path that does not exist
  manifest  idle_front frame count wrong · walk_right cell width not a multiple of 4 · uastc declared but no .ktx2 files
  pixels    walk_left frame 3 blank · idle_back feet moved by 6 px on one frame
  reference sheets missing"""
import json, os, shutil, sys, subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.dirname(HERE)
ALEX = os.path.join(os.path.dirname(PIPE), 'Alexander_8Dir')
SHORT = os.path.join(PIPE, '_qa_fixtures', 'qa_short')
NEG = os.path.join(PIPE, '_qa_fixtures', '_negtest')

def build():
    shutil.rmtree(NEG, ignore_errors=True); os.makedirs(NEG + '/rigs'); os.makedirs(NEG + '/atlas_v2/sd')
    os.symlink(os.path.join(ALEX, 'validated_parts'), NEG + '/validated_parts')
    for f in os.listdir(ALEX + '/rigs'):
        if f.endswith('.json'): shutil.copy(os.path.join(ALEX, 'rigs', f), NEG + '/rigs/' + f)
    r = json.load(open(NEG + '/rigs/right.json')); del r['parts']['arm_far']; json.dump(r, open(NEG + '/rigs/right.json', 'w'))
    r = json.load(open(NEG + '/rigs/front_right.json')); r['parts']['arm_near']['z'] = 0.2; json.dump(r, open(NEG + '/rigs/front_right.json', 'w'))
    r = json.load(open(NEG + '/rigs/back_left.json')); r['parts']['hair_back']['image'] = 'nope.png'; json.dump(r, open(NEG + '/rigs/back_left.json', 'w'))
    m = json.load(open(SHORT + '/atlas_v2/manifest.json')); clips = m['tiers']['sd']['clips']
    for n, c in clips.items():
        src = os.path.join(SHORT, c['webp']); dst = os.path.join(NEG, c['webp'].replace('qa_short', '_negtest'))
        im = Image.open(src).convert('RGBA'); fw, fh = c['frame_width'], c['frame_height']
        if n == 'walk_left':                       # blank frame 3
            a = np.asarray(im).copy(); x0, y0 = (3 % c['columns']) * fw, (3 // c['columns']) * fh; a[y0:y0 + fh, x0:x0 + fw] = 0; im = Image.fromarray(a)
        if n == 'idle_back':                       # lift frame 10 by 6 px (feet no longer locked)
            a = np.asarray(im).copy(); x0, y0 = (10 % c['columns']) * fw, (10 // c['columns']) * fh
            cell = a[y0:y0 + fh, x0:x0 + fw].copy(); a[y0:y0 + fh, x0:x0 + fw] = 0; a[y0:y0 + fh - 6, x0:x0 + fw] = cell[6:]; im = Image.fromarray(a)
        im.save(dst, lossless=True); c['webp'] = c['webp'].replace('qa_short', '_negtest'); c['png'] = c['png'].replace('qa_short', '_negtest')
    clips['idle_front']['frame_count'] = 40
    clips['walk_right']['frame_width'] += 2; clips['walk_right']['atlas_size'][0] = clips['walk_right']['columns'] * clips['walk_right']['frame_width']
    json.dump(m, open(NEG + '/atlas_v2/manifest.json', 'w'), indent=1)
    cfg = json.load(open(SHORT + '/character.json'))
    cfg.update({'id': '_negtest', 'displayName': 'negative test', 'status': 'in_production', 'asset_root': 'prototypes/sprite-characters/_qa_fixtures/_negtest/',
                'atlas': {'manifest_v2': 'atlas_v2/manifest.json', 'tiers': ['sd'], 'formats': ['uastc', 'webp']},
                'reference_sheets': {'turnaround_8dir': 'reference/turnaround_8dir.webp'}})
    json.dump(cfg, open(NEG + '/character.json', 'w'), indent=1)

EXPECT = [  # (group, check substring, detail substring) that must FAIL
    ('B reference', 'production sheets', 'turnaround_8dir'),
    ('C rig', 'right: technical-sheet part names', 'arm_far'),
    ('C rig', 'front_right: near arm > torso > far arm', ''),
    ('C rig', 'back_left: part images exist', 'nope.png'),
    ('D manifest', 'frame counts, fps, grid, cells, anchors', 'idle_front: 40 frames'),
    ('D manifest', 'frame counts, fps, grid, cells, anchors', 'walk_right: cell not multiple of 4'),
    ('D manifest', 'every declared format exists', '.uastc.ktx2'),
    ('D manifest', 'file sizes match the manifest', 'walk_right.webp'),
    ('E pixels', 'no empty frames', 'walk_left#3'),
    ('E pixels', 'idle feet locked', 'idle_back'),
]

if __name__ == '__main__':
    build()
    try:
        subprocess.run([sys.executable, os.path.join(HERE, 'qa_character.py'), '_negtest'], check=True, stdout=subprocess.DEVNULL)
        rep = json.load(open(NEG + '/qa/qa_report.json')); fails = [c for c in rep['checks'] if c['ok'] is False]
        ok = True
        for g, name, det in EXPECT:
            hit = any(c['group'] == g and name in c['check'] and det in c['detail'] for c in fails)
            print(('caught ' if hit else 'MISSED ') + f'{g} / {name} / {det}'); ok &= hit
        print('QA verdict:', rep['qa'], '·', len(fails), 'failed checks'); ok &= rep['qa'] == 'FAIL'
        print('NEGATIVE TEST', 'PASSED' if ok else 'FAILED'); sys.exit(0 if ok else 1)
    finally:
        shutil.rmtree(NEG, ignore_errors=True)
