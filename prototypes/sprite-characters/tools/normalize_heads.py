"""Same head size in all eight directions of a finished rig (rigs/<dir>.json), any character.

  .venv/bin/python normalize_heads.py <alexander|mama|milo|...> [--target 0.42] [--dry]

Why (review 2026-11-24): every direction was fitted to its own turnaround figure, and the AI turnaround draws the head
at a different scale in each view (Milo 0.39-0.46 of the body height, MAMA 0.36-0.39). After calib8 makes every
direction the same height, the head visibly grows and shrinks when the character turns, and the legs look short in
the views with the big head.
  -> per direction, the head group (head_base and everything parented to it: hair, eyelids, glasses) is scaled about
     the bottom centre of the group (chin / nape on the collar, so the head stays seated) until head height / total
     height equals the target. Default target = the median of the eight directions (keeps the character's own look).
Nothing is drawn: only part scale and position change. Run calib8 afterwards (total height changes).
Writes rigs/<dir>.json and rigs/_heads.json (ratio before/after, scale used).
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
TARGET = float(sys.argv[sys.argv.index('--target') + 1]) if '--target' in sys.argv else None
PAD = 300


def subtree(P, root):
    out = {root}; grew = True
    while grew:
        grew = False
        for n, p in P.items():
            if n not in out and p.get('parent') in out: out.add(n); grew = True
    return out


def measure(d, j):
    """head height / total height at rest, plus the head group's bottom centre (ref coords)"""
    rig = Rig(d, j); P = j['parts']; ref = j['norm']['ref_size']; size = (ref[0] + 2 * PAD, ref[1] + 2 * PAD)
    def a(names):
        pose = {n: {'opacity': 0} for n in rig.parts if n not in names}
        return np.asarray(rig.render(pose, size=size, k=1, ox=PAD, oy=PAD).getchannel('A')) > 128
    allm = a(set(rig.parts)); head = a(subtree(P, 'head_base'))
    ys, _ = np.where(allm); hy, hx = np.where(head)
    tot = ys.max() - ys.min(); hh = hy.max() - hy.min()
    bottom = hy.max(); cols = hx[hy >= bottom - 6]
    return hh / tot, hh, tot, ((cols.min() + cols.max()) / 2 - PAD, bottom - PAD)


def scale_head(j, k, anchor):
    P = j['parts']; ax, ay = anchor
    for n in subtree(P, 'head_base'):
        p = P[n]
        p['x'] = round(ax + (p['x'] - ax) * k, 2); p['y'] = round(ay + (p['y'] - ay) * k, 2)
        p['s'] = round(p['s'] * k, 4)


if __name__ == '__main__':
    rigs = {d: json.load(open(f'{ROOT}rigs/{d}.json')) for d in DIRS}
    before = {d: measure(d, rigs[d]) for d in DIRS}
    target = TARGET or float(np.median([before[d][0] for d in DIRS]))
    print(f'{CH}: target head ratio {target:.3f}')
    log = {'target': round(target, 4)}
    for d in DIRS:
        j = rigs[d]; r0 = before[d][0]; ktot = 1.0
        for _ in range(3):                      # rendered mask is not exactly linear in scale: converge
            r, hh, tot, anchor = measure(d, j)
            if abs(r - target) < 0.002: break
            k = target * (tot - hh) / (hh * (1 - target))
            scale_head(j, k, anchor); ktot *= k
        r1 = measure(d, j)[0]
        j.setdefault('fit', {})['heads'] = f'normalize_heads.py 2026-11-24: head group x{ktot:.3f} -> head ratio {r1:.3f} (target {target:.3f})'
        log[d] = {'ratio_before': round(r0, 4), 'ratio_after': round(r1, 4), 'scale': round(ktot, 4)}
        print(f'{d:12s} {r0:.3f} -> {r1:.3f}  head x{ktot:.3f}')
        if not DRY: json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    if not DRY: json.dump(log, open(f'{ROOT}rigs/_heads.json', 'w'), indent=1)
