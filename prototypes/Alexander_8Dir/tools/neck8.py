"""Neck piece: a short skin-coloured cylinder between the jaw and the collar, behind both the head and the shirt.
The sheets have no neck, so in side and 3/4 views the head sat straight on the collar and a gap opened when the
head bobbed. Colour comes from the head's own skin; shading darkens toward the edges and under the chin."""
import json
import numpy as np
from PIL import Image, ImageDraw
from common import ROOT, DIRS

FACING = {'right': 1, 'front_right': 1, 'back_right': 1, 'left': -1, 'front_left': -1, 'back_left': -1, 'front': 0, 'back': 0}

NO_NECK = ('back', 'back_right', 'back_left')      # seen from behind the hair reaches the collar (as in the reference)

def run(d):
    j = json.load(open(f'{ROOT}rigs/{d}.json')); P = j['parts']
    if d in NO_NECK:
        P.pop('neck', None); json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1); print(d, 'no neck'); return
    hb, t = P['head_base'], P['torso']
    him = Image.open(f'{ROOT}parts/{d}/{hb["image"]}').convert('RGBA'); h = np.asarray(him).astype(np.float32)
    tim = Image.open(f'{ROOT}parts/{d}/{t["image"]}').convert('RGBA')
    q = h.reshape(-1, 4); q = q[(q[:, 3] > 250)]
    lum = (q[:, :3].astype(np.float64) * [0.299, 0.587, 0.114]).sum(1)
    skin = np.median(q[(lum > 150) & (q[:, 0] > q[:, 2] + 25)][:, :3], 0)      # warm, light pixels = skin
    hw, hh = him.width * hb['s'], him.height * hb['s']
    jaw_y = hb['y'] + (1 - hb['pv'][1]) * hh - hh * 0.16        # tucked well up under the jaw
    collar_y = t['y'] - tim.height * t['s'] * 0.92                # just below the top of the shirt
    W = max(6, int(hw * 0.28)); H = max(8, int(collar_y - jaw_y + hh * 0.10))
    SS = 4
    m = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W * SS - 1, H * SS - 1], radius=int(W * 0.35 * SS), fill=255)
    m = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32)
    xs = np.linspace(-1, 1, W)[None, :]; ys = np.linspace(0, 1, H)[:, None]
    shade = (1 - 0.18 * xs ** 2) * (0.80 + 0.20 * np.clip(ys / 0.6, 0, 1))      # round + shadow under the chin
    rgb = np.clip(skin[None, None, :] * shade[..., None], 0, 255)
    Image.fromarray(np.dstack([rgb, m]).astype(np.uint8)).save(f'{ROOT}parts/{d}/neck.png')
    # profile/3/4: the neck sits under the back half of the skull, not under the face
    x = hb['x'] + (0.5 - hb['pv'][0]) * hw - (FACING[d] * hw * 0.04 if d in ('left', 'right') else 0)
    P['neck'] = dict(image='neck.png', s=1.0, x=round(x, 2), y=round(jaw_y, 2), r=0, pv=[0.5, 0.0],
                     z=round(t['z'] - 0.05, 2), parent='torso', generated=True)
    json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    print(d, 'neck', W, 'x', H, 'skin', skin.round())

if __name__ == '__main__':
    for d in DIRS: run(d)
