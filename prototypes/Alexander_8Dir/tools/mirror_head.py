"""back_left: its own head pieces do not assemble into the reference (the sheet's back_left head has a different
haircut cap and fringe). Use the back_right head group mirrored instead. Seen from behind there is no logo/pocket,
only the cowlick curl flips side, which is noted in the QA report."""
import json
from PIL import Image, ImageOps
from common import ROOT
src, dst = 'back_right', 'back_left'
# whole head group: tried keeping back_left's own head_base under mirrored hair, but its built-in dark hair cap shows
MIRROR = ('head_base', 'hair_front', 'hair_back')
S = json.load(open(f'{ROOT}rigs/{src}.json')); D = json.load(open(f'{ROOT}rigs/{dst}.json'))
k = D['norm']['height'] / S['norm']['height']
st, dt = S['parts']['torso'], D['parts']['torso']
for n in MIRROR:
    ImageOps.mirror(Image.open(f'{ROOT}parts/{src}/{n}.png')).save(f'{ROOT}parts/{dst}/{n}_mirrored_from_{src}.png')
    p = dict(S['parts'][n])
    p['image'] = f'{n}_mirrored_from_{src}.png'
    p['x'] = round(dt['x'] - (p['x'] - st['x']) * k, 2)
    p['y'] = round(dt['y'] + (p['y'] - st['y']) * k, 2)
    p['s'] = round(p['s'] * k, 4); p['r'] = -p.get('r', 0); p['pv'] = [round(1 - p['pv'][0], 4), p['pv'][1]]
    p['mirrored_from'] = src
    D['parts'][n] = p
D['fit']['head_note'] = 'head group mirrored from back_right'
json.dump(D, open(f'{ROOT}rigs/{dst}.json', 'w'), indent=1)
print('mirrored head group', src, '->', dst)
