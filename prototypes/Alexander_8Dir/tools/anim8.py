"""Idle (48 f) and walk (20 f) curves for every direction, 24 fps. Amplitudes are written in 1024-frame pixels
and converted to each rig's reference space, so all eight directions move by the same on-screen amount."""
import math, os
from rig8 import Rig, TARGET_H
from common import FACE_VISIBLE
TAU = 2 * math.pi
IDLE_FRAMES, WALK_FRAMES = 48, 20

# screen direction the character moves toward when walking: -1 = toward screen-left... expressed as the sign
# of a clockwise leg rotation that puts the foot "forward" (positive rotation = clockwise on screen)
FWD = {'front': 0, 'back': 0, 'left': 1, 'right': -1, 'front_left': 1, 'back_left': 1, 'front_right': -1, 'back_right': -1}
SWING = {'front': 0, 'back': 0, 'left': 16, 'right': 16, 'front_left': 9, 'back_left': 9, 'front_right': 9, 'back_right': 9}
LIFT = {'front': 14, 'back': 14, 'left': 5, 'right': 5, 'front_left': 10, 'back_left': 10, 'front_right': 10, 'back_right': 10}
TOWARD_CAMERA = {'front': 1, 'front_left': 1, 'front_right': 1, 'left': 0, 'right': 0, 'back': -1, 'back_left': -1, 'back_right': -1}

def blink(f, start):
    return {start: 0.6, start + 1: 1.0, start + 2: 1.0, start + 3: 0.6}.get(f, 0.0)

def limbs(rig):
    """(arm_near, arm_far, leg_near, leg_far) by the technical-sheet names. In front/back there is no near/far:
    the screen-left limbs stand in the 'near' slot (they only decide which leg steps first)."""
    P = rig.parts
    if 'arm_near' in P: return 'arm_near', 'arm_far', 'leg_near', 'leg_far'
    return 'arm_screen_left', 'arm_screen_right', 'leg_screen_left', 'leg_screen_right'

def outward(rig, n):
    """+1 when a positive (clockwise) rotation swings this arm away from the body, else -1"""
    return 1 if rig.parts[n].get('screen_side') == 'screen_left' else -1

def leg_length(rig, n):
    p = rig.parts[n]; im = rig.ims[n]
    return im.height * p['s'] * (1 - p['pv'][1])

def idle(d, rig=None):
    rig = rig or Rig(d); px = 1 / (TARGET_H / rig.data['norm']['height'])   # output px -> ref px
    side = d in ('left', 'right')
    poses = []
    for f in range(IDLE_FRAMES):
        p = f / IDLE_FRAMES; b = math.sin(TAU * p); b2 = math.sin(TAU * p - 0.6)
        pose = {
            'torso': {'sy': 1 + 0.010 * b, 'sx': 1 - 0.003 * b, 'rot': 0.5 * math.sin(TAU * p + 0.4)},
            # head: gentle tilt plus a small left/right sway at the neck pivot (reads as a slight turn)
            'head_base': {'rot': 1.4 * math.sin(TAU * p - 0.9), 'dy': -1.0 * px * b2, 'dx': 1.5 * px * math.sin(TAU * p - 0.4)},
            'hair_front': {'rot': 0.5 * math.sin(TAU * p - 1.7)},
            'hair_back': {'rot': 0.4 * math.sin(TAU * p - 1.7)},
        }
        aN, aF, _, _ = limbs(rig)
        for n in (aN, aF):
            pose[n] = {'rot': (1.4 * b2) if side else (2.2 * b2 * outward(rig, n))}   # arms ease out on the in-breath
        if 'eyes_closed' in rig.parts:
            pose['eyes_closed'] = {'opacity': blink(f, 30)}
        poses.append(pose)          # legs untouched -> feet locked
    return polish(d, rig, poses, 'idle')

def leg_bottom(rig, n, rot_deg, sc=1.0):
    """lowest y (ref px, relative to the leg pivot) of the leg after rotating it rot_deg clockwise."""
    p = rig.parts[n]; im = rig.ims[n]
    import numpy as np
    a = np.asarray(im.getchannel('A')) > 128
    ys, xs = np.where(a)
    sel = ys > ys.max() - im.height * 0.25            # shoe region
    px = (xs[sel] - p['pv'][0] * im.width) * p['s'] * sc
    py = (ys[sel] - p['pv'][1] * im.height) * p['s'] * sc
    t = math.radians(rot_deg + p.get('r', 0))
    return float((px * math.sin(t) + py * math.cos(t)).max())

def walk(d, rig=None):
    rig = rig or Rig(d); px = 1 / (TARGET_H / rig.data['norm']['height'])
    fwd, A, lift_amt, cam = FWD[d], SWING[d], LIFT[d] * px, TOWARD_CAMERA[d]
    armN, armF, legN, legF = limbs(rig)
    L = (leg_length(rig, legN) + leg_length(rig, legF)) / 2
    P = rig.parts
    ground = max(P[n]['y'] + leg_bottom(rig, n, 0) for n in (legN, legF))
    poses = []
    for f in range(WALK_FRAMES):
        ph = TAU * f / WALK_FRAMES; s, c = math.sin(ph), math.cos(ph)
        thN, thF = A * s, -A * s                      # degrees, forward-positive
        liftN = lift_amt * max(0.0, c) if A else lift_amt * max(0.0, s)
        liftF = lift_amt * max(0.0, -c) if A else lift_amt * max(0.0, -s)
        legs = {}
        for n, th, lf in ((legN, thN, liftN), (legF, thF, liftF)):
            sc = 1 + 0.02 * cam * (lf / max(lift_amt, 1e-6))
            rot = fwd * th if A else -1.2 * s
            legs[n] = {'rot': rot, 'sx': sc, 'sy': sc, '_lift': lf}
        if A:
            # straight legs: drop the hips until the lowest planted shoe touches the floor again
            hip = ground - max(P[n]['y'] + leg_bottom(rig, n, legs[n]['rot'], legs[n]['sx']) - legs[n]['_lift'] for n in (legN, legF))
        else:
            hip = 0.0
        for n in legs:
            legs[n]['dy'] = hip - legs[n].pop('_lift')
        bob = hip if A else 4 * px * math.cos(2 * ph)
        armA = 12 if d in ('left', 'right') else 7
        pose = {
            'torso': {'dy': bob, 'rot': (-2.0 * s if not A else 0.8 * fwd * math.sin(2 * ph)), 'sy': 1 + 0.006 * math.cos(2 * ph)},
            'head_base': {'rot': 1.8 * math.sin(ph - 0.5), 'dy': 1.2 * px * math.cos(2 * ph - 0.6), 'dx': 1.2 * px * math.sin(ph - 0.3)},
            'hair_front': {'rot': 1.2 * math.sin(ph - 1.3)},
            'hair_back': {'rot': 1.0 * math.sin(ph - 1.3)},
            **legs,
        }
        if A:
            # side / 3/4: arms swing forward/back from the shoulder, each opposite to the leg on its own side
            pose[armN] = {'rot': -fwd * armA * s}; pose[armF] = {'rot': fwd * armA * s}
        else:
            # front / back: a forward swing is toward/away from the camera, so it shows as the arm shortening a little
            # plus a small outward tilt; contralateral: the screen-left leg lifts with s>0, so the screen-right arm swings
            for n, sw in ((armN, max(0.0, -s)), (armF, max(0.0, s))):
                pose[n] = {'rot': outward(rig, n) * (1.5 + 3.0 * sw), 'sy': 1 - 0.07 * sw}
        if 'eyes_closed' in rig.parts:
            pose['eyes_closed'] = {'opacity': 0.0}
        poses.append(pose)
    poses = polish(d, rig, poses, 'walk')
    k = TARGET_H / rig.data['norm']['height']
    stride = (4 * L * math.sin(math.radians(A)) * k) if A else 0.0     # output px travelled per cycle by a planted foot
    return poses, stride

# ---------------------------------------------------------------------------------------------------------------
# Polish pass (2026-11-21): overlap / follow-through on top of the base curves above. Legs and feet are never touched,
# so ground contact, foot lock and stride stay exactly as before. SPRITE_ANIM_POLISH=0 gives the old motion back.
POLISH = os.environ.get('SPRITE_ANIM_POLISH', '1') != '0'

def _get(poses, f, n, key, default=0.0):
    N = len(poses); f = f % N; i = int(math.floor(f)); t = f - i
    a = poses[i].get(n, {}).get(key, default); b = poses[(i + 1) % N].get(n, {}).get(key, default)
    return a + (b - a) * t

def _add(pose, n, key, v, default=0.0):
    q = pose.setdefault(n, {}); q[key] = q.get(key, default) + v

def polish(d, rig, poses, kind):
    if not POLISH: return poses
    px = 1 / (TARGET_H / rig.data['norm']['height']); N = len(poses)
    base = [{n: dict(v) for n, v in p.items()} for p in poses]
    armN, armF, legN, legF = limbs(rig)
    has = lambda n: n in rig.parts
    for f, pose in enumerate(poses):
        if kind == 'walk':
            # 1. arms trail the legs by one frame (overlap) - the swing reads as driven by the body, not in lock-step
            for n in (armN, armF):
                if has(n): pose[n]['rot'] = _get(base, f - 1.0, n, 'rot')
            # 2. head settles late: it keeps a part of the torso's previous height and tilt (follow-through)
            dy_now, dy_lag = _get(base, f, 'torso', 'dy'), _get(base, f - 1.5, 'torso', 'dy')
            _add(pose, 'head_base', 'dy', 0.45 * (dy_lag - dy_now))
            _add(pose, 'head_base', 'rot', -0.35 * _get(base, f - 1.5, 'torso', 'rot'))
            # 3. front / back: weight shifts over the planted foot (screen-left leg lifts while sin > 0)
            if d in ('front', 'back'):
                s = math.sin(2 * math.pi * f / N)
                _add(pose, 'torso', 'dx', 2.2 * px * s)
                _add(pose, 'torso', 'rot', 0.6 * s)
                _add(pose, 'head_base', 'rot', -0.5 * s)        # head stays level-ish against the body tilt
            hair_gain, hair_lag = 0.9, 2.0
        else:
            hair_gain, hair_lag = 0.7, 3.0
        # 4. hair follows the head late and a little further (both kinds)
        for n in ('hair_front', 'hair_back'):
            if not has(n): continue
            lagged = _get(base, f - hair_lag, 'head_base', 'rot') + _get(base, f - hair_lag, 'torso', 'rot')
            now = _get(base, f, 'head_base', 'rot') + _get(base, f, 'torso', 'rot')
            _add(pose, n, 'rot', hair_gain * (lagged - now))
            _add(pose, n, 'dy', 0.5 * (_get(base, f - hair_lag, 'torso', 'dy') - _get(base, f, 'torso', 'dy')))
        if kind == 'idle' and d in ('front', 'back'):
            # 5. shoulders lift a touch on the in-breath (arms ride up with the chest, half a frame behind). Front/back
            #    only: there the arms sit under the shirt; in 3/4 / side the near arm is over the sleeve and would poke out
            b = math.sin(2 * math.pi * (f - 0.5) / N)
            for n in (armN, armF):
                if has(n): _add(pose, n, 'dy', -0.8 * px * b)
    return poses

ANIMS = {'idle': idle, 'walk': walk}
