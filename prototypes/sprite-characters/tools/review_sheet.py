"""Side-by-side review sheet: per direction, reference_full | rig at rest | idle extreme | walk contact | walk passing.

  .venv/bin/python review_sheet.py <alexander|mama> out.png [rigs_dir]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CH = sys.argv[1]
ROOT = os.path.join(HERE, '..', '..', 'Alexander_8Dir') if CH == 'alexander' else os.path.join(HERE, '..', 'characters', CH)
os.environ['SPRITE_CHAR_ROOT'] = os.path.abspath(ROOT) + '/'
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Alexander_8Dir', 'tools'))
from PIL import Image, ImageDraw
from rig8 import Rig
import anim8
from common import DIRS

def main(out, rigs_dir='rigs'):
    S = 256; cols = []
    for d in DIRS:
        rig = Rig(d, rigs_dir=rigs_dir)
        ref = Image.open(f'{ROOT}/validated_parts/{d}/reference_full.png').convert('RGBA')
        rest = rig.render({})
        k, ox, oy = rig.frame_transform()
        rr = Image.new('RGBA', (1024, 1024)); w, h = round(ref.width * k), round(ref.height * k)
        rr.alpha_composite(ref.resize((w, h), Image.LANCZOS), (round(ox), round(oy)))
        idle = anim8.idle(d, rig); walk = anim8.walk(d, rig)[0]
        ims = [rr, rest, rig.render(idle[12]), rig.render(walk[0]), rig.render(walk[5])]
        col = Image.new('RGB', (S, S * len(ims)), (200, 200, 200))
        for i, im in enumerate(ims):
            bg = Image.new('RGBA', (1024, 1024), (205, 205, 205, 255)); bg.alpha_composite(im)
            col.paste(bg.convert('RGB').crop((112, 60, 912, 1000)).resize((S, round(S * 940 / 800))).crop((0, 0, S, S)), (0, i * S))
        ImageDraw.Draw(col).text((4, 4), d, fill=(0, 0, 0))
        cols.append(col)
    o = Image.new('RGB', (S * len(cols), cols[0].height), (255, 255, 255))
    for i, c in enumerate(cols): o.paste(c, (i * S, 0))
    o.save(out)

if __name__ == '__main__':
    main(sys.argv[2], *(sys.argv[3:4]))
