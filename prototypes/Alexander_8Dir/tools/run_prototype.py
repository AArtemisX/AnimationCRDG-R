"""Run-cycle feasibility sketch (performance pass). Preview only: writes previews/perf/run_prototype.png and nothing else.
Reuses the verified rig and the walk generator with run settings (12 frames, wider swing, more lift, forward lean,
stronger arm swing) to see how far the current rigid rig (one-piece legs, no knee) can go."""
import math
from PIL import Image, ImageDraw
from common import ROOT
from rig8 import Rig
import anim8

RUN_FRAMES = 12
DIRS = ('right', 'front_right', 'front')

def run_poses(d, rig):
    sw, lf, wf = dict(anim8.SWING), dict(anim8.LIFT), anim8.WALK_FRAMES
    try:
        anim8.WALK_FRAMES = RUN_FRAMES
        anim8.SWING.update({k: v * 1.7 for k, v in sw.items()})
        anim8.LIFT.update({k: v * 2.2 for k, v in lf.items()})
        poses, stride = anim8.walk(d, rig)
    finally:
        anim8.WALK_FRAMES = wf; anim8.SWING.clear(); anim8.SWING.update(sw); anim8.LIFT.clear(); anim8.LIFT.update(lf)
    fwd = anim8.FWD[d]; px = 1 / (anim8.TARGET_H / rig.data['norm']['height'])
    armN, armF, _, _ = anim8.limbs(rig)
    for i, p in enumerate(poses):
        ph = 2 * math.pi * i / RUN_FRAMES
        p['torso']['rot'] = p['torso'].get('rot', 0) - fwd * 6            # lean into the run
        p['torso']['dy'] = p['torso'].get('dy', 0) - 10 * px * abs(math.sin(ph))   # flight phase: whole body up
        for n in p:
            if n.startswith('leg_'): p[n]['dy'] = p[n].get('dy', 0) - 10 * px * abs(math.sin(ph))
        if fwd:
            p[armN] = {'rot': -fwd * 28 * math.sin(ph)}; p[armF] = {'rot': fwd * 28 * math.sin(ph)}
    return poses, stride

def main():
    rows = []
    for d in DIRS:
        rig = Rig(d); poses, stride = run_poses(d, rig)
        tiles = []
        for i in range(0, RUN_FRAMES, 2):
            im = rig.render(poses[i]); bg = Image.new('RGBA', im.size, (240, 242, 247, 255)); bg.alpha_composite(im)
            tiles.append(bg.crop((250, 60, 774, 1000)).resize((175, 313), Image.LANCZOS))
        row = Image.new('RGB', (150 + 175 * len(tiles), 313), 'white')
        ImageDraw.Draw(row).multiline_text((6, 140), f'{d}\nrun sketch\nstride {stride:.0f}px', fill=(0, 0, 0))
        for k, t in enumerate(tiles): row.paste(t.convert('RGB'), (150 + 175 * k, 0))
        rows.append(row); print(d, 'stride px/cycle (1024 frame)', round(stride, 1))
    o = Image.new('RGB', (rows[0].width, 313 * len(rows) + 30), 'white')
    ImageDraw.Draw(o).text((6, 8), 'Run feasibility sketch on the current rig (every 2nd of 12 frames). One-piece legs: no knee bend.', fill=(0, 0, 0))
    for k, r in enumerate(rows): o.paste(r, (0, 30 + 313 * k))
    o.save(f'{ROOT}previews/perf/run_prototype.png')

if __name__ == '__main__':
    main()
