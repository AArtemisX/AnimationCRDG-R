"""Render every idle_/walk_ PNG sequence (1024x1024 RGBA). Usage: render8.py [dir ...]"""
import sys, os, json
from common import ROOT, DIRS
from rig8 import Rig
import anim8

def run(d):
    rig = Rig(d); info = {}
    for kind in ('idle', 'walk'):
        res = getattr(anim8, kind)(d, rig)
        poses, stride = (res if kind == 'walk' else (res, 0.0))
        name = f'{kind}_{d}'; out = f'{ROOT}export/{name}'; os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            if f.endswith('.png'): os.remove(f'{out}/{f}')
        for i, p in enumerate(poses):
            rig.render(p).save(f'{out}/{name}_{i:04d}.png', optimize=False, compress_level=6)
        info[name] = {'frames': len(poses), 'stride_px_per_cycle': round(stride, 1)}
    json.dump(info, open(f'{ROOT}export/_render_{d}.json', 'w'), indent=1)
    print(d, info)

if __name__ == '__main__':
    for d in (sys.argv[1:] or DIRS): run(d)
