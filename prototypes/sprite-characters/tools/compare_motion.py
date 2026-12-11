"""Before / after motion preview: animated WebP, old curves (SPRITE_ANIM_POLISH=0) left, polished right.

  .venv/bin/python compare_motion.py <alexander|mama> out.webp [dirs] [old_rigs_dir]
old_rigs_dir (optional, relative to the character root) renders the left side from a backup rig folder.
"""
import os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
CH = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander' else os.path.join(HERE, '..', 'characters', CH)) + '/'
os.environ['SPRITE_CHAR_ROOT'] = ROOT
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
from PIL import Image, ImageDraw
from rig8 import Rig
import anim8

def frames(d, polish, rigs_dir):
    anim8.POLISH = polish
    rig = Rig(d, rigs_dir=rigs_dir)
    idle = anim8.idle(d, rig); walk = anim8.walk(d, rig)[0]
    return [rig.render(p) for p in idle], [rig.render(p) for p in walk]

def main(out, dirs='front,front_right,right,back', old='rigs'):
    dirs = dirs.split(','); S = 300
    cells = {}
    for d in dirs:
        cells[(d, 0)] = frames(d, False, old); cells[(d, 1)] = frames(d, True, 'rigs')
    n = 48; o = []
    for f in range(n):
        im = Image.new('RGB', (S * 2 * len(dirs), S * 2), (215, 215, 215))
        dr = ImageDraw.Draw(im)
        for i, d in enumerate(dirs):
            for side in (0, 1):
                for row, kind in enumerate(('idle', 'walk')):
                    seq = cells[(d, side)][row]; fr = seq[f % len(seq)]
                    bg = Image.new('RGBA', (1024, 1024), (215, 215, 215, 255)); bg.alpha_composite(fr)
                    im.paste(bg.convert('RGB').crop((112, 40, 912, 1000)).resize((S, round(S * 960 / 800))).crop((0, 0, S, S)), ((2 * i + side) * S, row * S))
                dr.text(((2 * i + side) * S + 4, 4), f'{d} {"BEFORE" if side == 0 else "AFTER"}', fill=(0, 0, 0))
        o.append(im)
    o[0].save(out, save_all=True, append_images=o[1:], duration=1000 / 24, loop=0, quality=80)

if __name__ == '__main__':
    main(sys.argv[2], *sys.argv[3:5])
