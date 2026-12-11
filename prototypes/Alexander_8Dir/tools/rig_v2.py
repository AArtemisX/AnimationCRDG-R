"""Rig V2 (technical rig sheet v2 naming): rigs_v2/<dir>.json (assembled fit) -> rigs/<dir>.json (animation rig).

Part names follow source_v2/technical_rig_sheet_v2.webp exactly:
  head_base, neck, hair_front, hair_back, eyes_closed, torso, hips
  front / back:         arm_screen_left, arm_screen_right, leg_screen_left, leg_screen_right
  3/4 and side views:   arm_near, arm_far, leg_near, leg_far
Every limb also records screen_side (where it is on screen) and character_side (the character's OWN left/right).

Near/far is taken from where the limbs really are in the artwork, never from file names: tools/verify_sides.py
measures the visible arm in each reference_full and checks the fitted arm_near landed on that side
(previews/side_check_v2.json). Result, used below:
  front_right, front_left, back_right, back_left: near = the side the fitted arm_near sits on
  (front_right / back_left -> screen-left, front_left / back_right -> screen-right).
  NOTE: the guide's section-3 labels put front_right's near limbs on screen-right; its own drawing and our artwork
  both show the screen-left arm as the near (bigger, unhidden) one, so the artwork wins (see QA_Report_v4.md).
Layering (guide sections 3 and 4): near arm IN FRONT of the torso, far arm behind it, near leg over far leg.
front/back: both arms hang behind the shirt sleeves."""
import json, os
from PIL import Image
from common import ROOT, DIRS

FACE = {'front', 'front_right', 'right', 'left', 'front_left'}
FACING = {'front': 0, 'back': 180, 'right': 90, 'left': 270, 'front_right': 45, 'front_left': 315, 'back_right': 135, 'back_left': 225}

def character_side(d, screen_side):
    """character's own side of a limb that sits on screen_side ('screen_left' / 'screen_right')"""
    if d in ('front', 'front_right', 'front_left'):       # facing the camera: screen-left is the character's right
        return 'right' if screen_side == 'screen_left' else 'left'
    if d in ('back', 'back_right', 'back_left'):          # facing away: screen-left is the character's left
        return 'left' if screen_side == 'screen_left' else 'right'
    # side views: facing screen-right shows the character's RIGHT side to the camera, facing screen-left the LEFT side
    return None

def run(d):
    src = json.load(open(f'{ROOT}rigs_v2/{d}.json')); P = src['parts']
    side_check = json.load(open(f'{ROOT}previews/side_check_v2.json')) if os.path.exists(f'{ROOT}previews/side_check_v2.json') else {}
    ref = Image.open(f'{ROOT}validated_parts/{d}/reference_full.png')
    tx = P['torso']['x']
    out = {}
    def put(new, old, **extra):
        p = dict(P[old]); p.pop('match', None); p['source_part'] = old; p.update(extra); out[new] = p
    for n in ('torso', 'hips', 'neck', 'head_base', 'hair_front', 'hair_back'): put(n, n)
    screen = lambda n: 'screen_left' if P[n]['x'] < tx else 'screen_right'
    if d in ('front', 'back'):
        la, lb = sorted(('leg_a', 'leg_b'), key=lambda n: P[n]['x'])
        put('leg_screen_left', la, screen_side='screen_left', character_side=character_side(d, 'screen_left'), z=1.0)
        put('leg_screen_right', lb, screen_side='screen_right', character_side=character_side(d, 'screen_right'), z=1.1)
        aa, ab = sorted(('arm_near', 'arm_far'), key=lambda n: P[n]['x'])
        put('arm_screen_left', aa, screen_side='screen_left', character_side=character_side(d, 'screen_left'), z=0.5)
        put('arm_screen_right', ab, screen_side='screen_right', character_side=character_side(d, 'screen_right'), z=0.6)
    elif d in ('left', 'right'):
        facing = 1 if d == 'right' else -1
        own = 'right' if d == 'right' else 'left'                 # side shown to the camera
        other = 'left' if own == 'right' else 'right'
        tw = Image.open(f'{ROOT}validated_parts/{d}/torso.png').width * P['torso']['s']
        far = dict(P['arm_far']); far.update(x=P['arm_near']['x'] - facing * 0.12 * tw, y=P['arm_near']['y'] + 1, r=P['arm_near']['r']); P['arm_far'] = far
        put('arm_near', 'arm_near', screen_side='centre', character_side=own, z=3.5)
        put('arm_far', 'arm_far', screen_side='centre', character_side=other, z=0.5)
        nl, fl = ('leg_a', 'leg_b') if P['leg_a']['z'] >= P['leg_b']['z'] else ('leg_b', 'leg_a')
        put('leg_near', nl, screen_side=screen(nl), character_side=own, z=1.1)
        put('leg_far', fl, screen_side=screen(fl), character_side=other, z=1.0)
        hp = out['hips']; him = Image.open(f'{ROOT}validated_parts/{d}/hips.png')
        hp['sx_fit'] = round(min(1.0, 0.85 * tw / (him.width * hp['s'])), 3); hp['x'] = tx
    else:
        near_screen = screen('arm_near')
        measured = side_check.get(d, {}).get('bigger_visible_arm')
        if measured in ('screen_left', 'screen_right') and measured != near_screen:
            raise SystemExit(f'{d}: fitted arm_near is on {near_screen} but the artwork shows the near arm on {measured}')
        far_screen = 'screen_right' if near_screen == 'screen_left' else 'screen_left'
        put('arm_near', 'arm_near', screen_side=near_screen, character_side=character_side(d, near_screen), z=3.5)
        put('arm_far', 'arm_far', screen_side=far_screen, character_side=character_side(d, far_screen), z=0.5)
        ln = min(('leg_a', 'leg_b'), key=lambda n: abs(P[n]['x'] - P['arm_near']['x']))   # leg on the near arm's side
        lf = 'leg_b' if ln == 'leg_a' else 'leg_a'
        put('leg_near', ln, screen_side=screen(ln), character_side=character_side(d, screen(ln)), z=1.1)
        put('leg_far', lf, screen_side=screen(lf), character_side=character_side(d, screen(lf)), z=1.0)
    if d not in ('left', 'right'):
        legs = [k for k in out if k.startswith('leg_')]
        def edges(n):
            p = out[n]; im = Image.open(f'{ROOT}validated_parts/{d}/{p["image"]}'); w = im.width * p['s']
            x0 = p['x'] - p['pv'][0] * w; return x0, x0 + w
        l0 = min(edges(n)[0] for n in legs); r1 = max(edges(n)[1] for n in legs)
        hp = out['hips']; hw = Image.open(f'{ROOT}validated_parts/{d}/hips.png').width * hp['s']
        hp['sx_fit'] = round(min(1.0, 0.92 * (r1 - l0) / hw), 3); hp['x'] = round((l0 + r1) / 2, 2)
    for k in out:
        if k.startswith('arm_'): out[k]['parent'] = 'torso'
        if k.startswith('leg_'): out[k]['parent'] = None
    if d in FACE and os.path.exists(f'{ROOT}validated_parts/{d}/eyes_closed.png'):
        hb = out['head_base']
        out['eyes_closed'] = dict(image='eyes_closed.png', s=hb['s'], x=hb['x'], y=hb['y'], r=hb.get('r', 0), pv=hb['pv'],
                                  z=hb['z'] + 0.01, parent='head_base', op=0.0, generated=True)
    rig = {'direction': d, 'version': 2, 'naming': 'technical_rig_sheet_v2', 'facing_deg': FACING[d],
           'parts_dir': 'validated_parts', 'parts': out, 'norm': {'ref_size': list(ref.size)}, 'fit': src['fit']}
    json.dump(rig, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    print(f'{d:12s}', {k: (v.get('screen_side'), v.get('character_side'), v['z']) for k, v in out.items() if k.startswith(('arm', 'leg'))})

if __name__ == '__main__':
    for d in DIRS: run(d)
