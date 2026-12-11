"""Polish pass on a finished rig (rigs/<dir>.json): seat the head on the collar and fix the layer order.

  .venv/bin/python polish_rig.py <alexander|mama> [--dry]

Why (review 2026-11-21):
  * Neither design has a visible neck: the chin / back hair rests on the collar. The sheet pieces leave a small gap
    there, so the rig hid it with a generated skin cylinder (neck8) and a strip cut from reference_full (rigfix_v2
    nape_patch). The cylinder read as a neck, and the strip also caught ear / collar outlines that stayed on the torso
    while the head moved.
    -> the head (with its hair and eyelids) is lowered until the chin overlaps the collar by OVERLAP of the figure
       height, the nape strip is taken out of the rig, and the neck cylinder stays only as a filler hidden behind the
       head (it is shortened so it can never stick out under the chin).
  * front / back: both arms were behind the hips and trousers, so the hands disappeared behind the legs.
    -> arms go above the legs and hips, still under the shirt (sleeves belong to the torso piece).
Nothing is drawn or invented; only positions, layer order and which pieces are used change.
Writes rigs/<dir>.json and rigs/_polish.json (what moved, per direction).
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CH = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander'
                       else os.path.join(HERE, '..', 'characters', CH)) + '/'
os.environ['SPRITE_CHAR_ROOT'] = ROOT
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
from rig8 import Rig          # noqa: E402
from common import DIRS       # noqa: E402

DRY = '--dry' in sys.argv
OVERLAP = 0.006               # chin overlaps the collar by 0.6 % of the figure height
PAD = 40
HEAD = ('head_base', 'hair_front', 'hair_back')


def subtree(P, root):
    out = {root}
    grew = True
    while grew:
        grew = False
        for n, p in P.items():
            if n not in out and p.get('parent') in out: out.add(n); grew = True
    return out


def alpha(rig, names, size):
    pose = {n: {'opacity': 0} for n in rig.parts if n not in names}
    return np.asarray(rig.render(pose, size=size, k=1, ox=PAD, oy=PAD).getchannel('A')) > 128


def head_gap(rig):
    """smallest vertical gap (ref px) between the head group's bottom and the torso's top, over the central columns
    under the head (chin / back of the hair). Negative = already overlapping."""
    ref = rig.data['norm']['ref_size']; size = (ref[0] + 2 * PAD, ref[1] + 2 * PAD)
    h = alpha(rig, HEAD, size); t = alpha(rig, ('torso',), size)
    cols = np.where(h.any(0))[0]; cx = (cols.min() + cols.max()) / 2; hw = cols.max() - cols.min()
    gaps = []
    for x in range(int(cx - 0.18 * hw), int(cx + 0.18 * hw) + 1):
        hy = np.where(h[:, x])[0]; ty = np.where(t[:, x])[0]
        if len(hy) and len(ty): gaps.append(ty.min() - hy.max())
    return float(min(gaps)) if gaps else 0.0


def run(d, log):
    rp = f'{ROOT}rigs/{d}.json'; j = json.load(open(rp)); P = j['parts']
    rec = {}
    # 1. layer order: front/back arms above legs + hips, below the torso
    if d in ('front', 'back'):
        arms = sorted((n for n in P if n.startswith('arm_')), key=lambda n: P[n]['z'])
        for i, n in enumerate(arms):
            rec[f'{n}.z'] = [P[n]['z'], 2.5 + 0.1 * i]; P[n]['z'] = 2.5 + 0.1 * i
    # 2. nape strip out of the rig (the file stays in validated_parts)
    if 'nape_patch' in P:
        P.pop('nape_patch'); rec['nape_patch'] = 'removed from rig'
    # 3. seat the head
    H = j['norm']['height']
    rig = Rig(d, j)
    gap = head_gap(rig)
    dy = round(gap + OVERLAP * H, 2)
    if dy > 0:
        for n in subtree(P, 'head_base'): P[n]['y'] = round(P[n]['y'] + dy, 2)
    rec['head_dy'] = dy if dy > 0 else 0
    rec['gap_before'] = gap
    rig = Rig(d, j); rec['gap_after'] = head_gap(rig)
    # 4. neck: hidden filler only - shorten so its bottom stays under the collar and its top under the chin
    if 'neck' in P:
        n = P['neck']; n['z'] = round(P['torso']['z'] - 0.05, 2)
        n['sy_fit'] = round(n.get('sy_fit', 1) * 0.6, 3); n['sx_fit'] = round(n.get('sx_fit', 1) * 0.8, 3)
        rec['neck'] = 'kept as hidden filler, 60 % height / 80 % width'
    j.setdefault('fit', {})['polish'] = 'polish_rig.py 2026-11-21: head seated on the collar, nape strip removed, front/back arms above legs'
    log[d] = rec
    print(f'{d:12s} gap {gap:+.1f} -> {rec["gap_after"]:+.1f} ref px (head moved down {rec["head_dy"]})  {"z fixed" if d in ("front", "back") else ""}')
    if not DRY: json.dump(j, open(rp, 'w'), indent=1)


if __name__ == '__main__':
    log = {}
    for d in DIRS: run(d, log)
    if not DRY: json.dump(log, open(f'{ROOT}rigs/_polish.json', 'w'), indent=1)
