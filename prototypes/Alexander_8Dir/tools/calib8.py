"""Normalise every rig from its own assembled rest pose (not the reference sheet), so all eight directions share
the same height (875 px), the same ground line (y=960) and the same foot centre (x=512) in the 1024 frame."""
import json
import numpy as np
from common import ROOT, DIRS
from rig8 import Rig

def calibrate(d):
    j = json.load(open(f'{ROOT}rigs/{d}.json'))
    j.setdefault('ref_norm', j['norm'])
    rig = Rig(d, j)
    PAD = 200
    w, h = j['norm']['ref_size']
    im = rig.render({}, size=(w + 2 * PAD, h + 2 * PAD), k=1, ox=PAD, oy=PAD)
    a = np.asarray(im.getchannel('A')) > 8          # same threshold the verifier uses for the foot contact line
    ys, xs = np.where(a); top, bottom = ys.min(), ys.max()
    fx = np.where(a[bottom - 12:bottom + 1].any(0))[0]
    j['norm'] = {'height': int(bottom - top), 'foot_x': float((fx[0] + fx[-1]) / 2 - PAD), 'foot_y': float(bottom - PAD), 'ref_size': [w, h]}
    json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    print(d, j['norm'])

if __name__ == '__main__':
    for d in DIRS: calibrate(d)
