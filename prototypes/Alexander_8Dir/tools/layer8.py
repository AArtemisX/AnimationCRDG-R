"""Near/far layering for arms and legs.

Which side of the body faces the camera (screen-side of the piece in the sheet panel):
  front_right -> screen-left    front_left -> screen-right
  back_right  -> screen-right   back_left  -> screen-left
  (facing away to the right turns the character's RIGHT shoulder, on screen-right, toward the camera)
Side views (left/right): both arm pieces stand at about the same x, so the rule is the one asked for in review:
the BIGGER arm is the near (outside) arm and takes the slot closest to the torso centre, in front of the shirt;
the smaller arm goes behind the shirt.
3/4 views: both arms hang under the shirt sleeves, near over far. Legs: near over far everywhere.
front/back keep both arms behind the torso."""
import json
import numpy as np
from PIL import Image
from common import ROOT, DIRS

NEAR = {'front_right': 'left', 'back_right': 'right', 'front_left': 'right', 'back_left': 'left'}

def area(d, p):
    im = Image.open(f'{ROOT}parts/{d}/{p.get("orig_image", p["image"])}')
    return im.width * im.height * p['s'] ** 2

def arm_axis_deg(im):
    """angle (deg, clockwise-positive on screen) of the arm's long axis away from straight down"""
    a = np.asarray(im.getchannel('A')) > 128
    ys, xs = np.nonzero(a); xs = xs - xs.mean(); ys = ys - ys.mean()
    cov = np.cov(np.vstack([xs, ys])); w, v = np.linalg.eigh(cov); ax = v[:, np.argmax(w)]
    if ax[1] < 0: ax = -ax                          # point toward the hand (down)
    return float(np.degrees(np.arctan2(-ax[0], ax[1])))

def straighten(d, j, near, far):
    P = j['parts']
    F = json.load(open(f'{ROOT}rigs/front.json'))
    fa = F['parts']['arm_left']; fim = Image.open(f'{ROOT}parts/front/{fa["image"]}')
    arm_len = fim.height * fa['s'] / F['norm']['height'] * j['norm']['height']      # same proportion as the front view
    t = P['torso']; tim = Image.open(f'{ROOT}parts/{d}/{t["image"]}')
    tw, th = tim.width * t['s'], tim.height * t['s']
    facing = 1 if d == 'right' else -1
    top = t['y'] - th
    for n, k, dx in ((near, 1.0, 0.0), (far, 0.92, -0.10)):
        p = P[n]; im = Image.open(f'{ROOT}parts/{d}/{p["image"]}')
        p['s'] = round(arm_len * k / im.height, 4)
        p['r'] = round(-arm_axis_deg(im), 2)          # undo the drawn slant -> hangs vertically
        p['x'] = round(t['x'] + facing * dx * tw, 2)  # far shoulder a little toward the back
        p['y'] = round(top + th * 0.10, 2)

def run(d):
    j = json.load(open(f'{ROOT}rigs/{d}.json')); P = j['parts']
    if d in ('left', 'right'):
        if j.get('outside_arm'):                       # decided once, from the fitted sizes (re-runs keep it)
            big = j['outside_arm']; small = 'arm_right' if big == 'arm_left' else 'arm_left'
        else:
            al, ar = area(d, P['arm_left']), area(d, P['arm_right'])
            big, small = ('arm_left', 'arm_right') if al >= ar else ('arm_right', 'arm_left')
            j['outside_arm'] = big
        tx = P['torso']['x']
        # the slot nearer the torso centre is the outside arm's place; give it to the bigger arm
        front_slot = min(('arm_left', 'arm_right'), key=lambda n: abs(P[n]['x'] - tx))
        if front_slot != big:
            for k in ('x', 'y', 'r'):
                P[big][k], P[small][k] = P[small][k], P[big][k]
        P[big]['z'], P[small]['z'] = 3.5, 0.5
        # side view: the sheet's arm pieces are drawn slanted (front-view pose) and the fit scales them freely.
        # Hang both straight down from the shoulder, sized from the front view's arm length.
        straighten(d, j, big, small)
        ll, lr = area(d, P['leg_left']), area(d, P['leg_right'])
        nl = 'leg_left' if ll >= lr else 'leg_right'
        P[nl]['z'], P['leg_right' if nl == 'leg_left' else 'leg_left']['z'] = 2, 1
        j['near_side'] = big.split('_')[1]
    elif d in NEAR:
        n, f = NEAR[d], ('right' if NEAR[d] == 'left' else 'left')
        P[f'arm_{n}']['z'], P[f'arm_{f}']['z'] = 0.6, 0.5
        P[f'leg_{n}']['z'], P[f'leg_{f}']['z'] = 2, 1
        j['near_side'] = n
    else:
        P['arm_left']['z'], P['arm_right']['z'] = 0.5, 0.6
        P['leg_left']['z'], P['leg_right']['z'] = 1, 2
        j['near_side'] = None
    json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    print(d, 'near', j['near_side'], {k: (P[k]['z'], round(P[k]['x'])) for k in ('arm_left', 'arm_right', 'leg_left', 'leg_right')})

if __name__ == '__main__':
    for d in DIRS: run(d)
