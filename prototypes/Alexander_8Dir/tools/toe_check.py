"""Which way does each shoe point? The toe is the side where the shoe sticks out past the trouser hem.
toe_sign: +1 = toe toward screen-right, -1 = toward screen-left, 0 = symmetric (front/back views)."""
import numpy as np
from PIL import Image

def toe_sign(path_or_im):
    im = Image.open(path_or_im) if isinstance(path_or_im, str) else path_or_im
    a = np.asarray(im.convert('RGBA')).astype(int)
    al = a[..., 3] > 128; rgb = a[..., :3]
    light = (rgb.min(-1) > 170) & al                      # white shoe
    dark = (rgb.max(-1) < 110) & al                        # dark trousers
    ys = np.where(al.any(1))[0]; h = ys.max() - ys.min()
    shoe_rows = slice(ys.max() - int(h * 0.18), ys.max() + 1)
    hem_rows = slice(ys.max() - int(h * 0.40), ys.max() - int(h * 0.20))
    sx = np.where(light[shoe_rows])[1]; tx = np.where(dark[hem_rows])[1]
    if len(sx) < 20 or len(tx) < 20: return 0, 0.0
    # how far the shoe reaches past the trouser on each side
    left_over = tx.min() - sx.min(); right_over = sx.max() - tx.max()
    d = right_over - left_over
    return (1 if d > 3 else -1 if d < -3 else 0), float(d)

if __name__ == '__main__':
    import sys
    from common import ROOT, DIRS
    FACE = {'front': 0, 'back': 0, 'right': 1, 'left': -1, 'front_right': 1, 'back_right': 1, 'front_left': -1, 'back_left': -1}
    for d in DIRS:
        ref = toe_sign(f'{ROOT}validated_parts/{d}/reference_full.png')
        legs = {n: toe_sign(f'{ROOT}validated_parts_raw/{d}/{n}.png') for n in ('leg_a', 'leg_b')}
        print(f'{d:12s} facing {FACE[d]:+d}  reference {ref}  ', '  '.join(f'{n} {v}' for n, v in legs.items()))
