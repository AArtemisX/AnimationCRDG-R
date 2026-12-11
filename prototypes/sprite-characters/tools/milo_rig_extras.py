"""Milo: extra parts the generic rig_v2 does not know (run right after Alexander rig_v2).

glasses (character.json rig.extra_parts): copied from rigs_v2/<dir>.json into rigs/<dir>.json as a child of head_base,
so it turns and moves with the head and never swings on its own. Layer (spec section 8): top of the head group in
front, 3/4 front and side views (over hair_front, the lenses are alpha 0 so eyes and blinks show through); in back 3/4
under hair_front / head_base (only the temple tip beside the ear shows); none in back.
Also checks eyes_closed exists exactly in the face views (no eyes_closed from behind)."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'characters', 'milo')
DIRS = ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']
FACE = {'front', 'front_right', 'right', 'left', 'front_left'}
# near arm lowered into the shirt so its sleeve cap never rises above the shoulder line while it swings (debug_rig_v2
# sleeve check: 271 px poke at 0, 5 px at 10, 0 from 14 ref px; same kind of fix as MAMA front_right / left, 2026-11-19)
SLEEVE_DY = {'front_right': 14}
# glasses position kept from the frame-mask fit (an older composite descent had moved the left view's 87 px back)


def eye_anchor_glasses(d, P):
    """glasses over the eyes (spec section 9.6: the eyes show through the transparent lenses). The glasses were fitted
    to the sheet figure's frame and head_base to the figure's face, but the separately drawn pieces do not agree, so
    the eyes sat 25-35 px under the lens centres (left: outside the lens, front_left: behind the bridge).
    Anchor = head_base eye dots: two eyes + two lenses -> glasses scaled so the lens spacing equals the eye spacing and
    centred on the eyes; one eye -> the near (bigger) lens centred on it. Returns a log string."""
    import fit_milo_parts as F
    if 'glasses' not in P or d not in FACE: return None
    vp = f'{ROOT}/validated_parts/{d}'
    hb = np.asarray(Image.open(f"{vp}/{P['head_base']['image']}").convert('RGBA')).astype(np.float32)
    gl = np.asarray(Image.open(f"{vp}/{P['glasses']['image']}").convert('RGBA')).astype(np.float32)
    lenses = F.lenses_piece(gl)
    if not lenses: return 'no enclosed lens (side lens drawn as a white plate): kept on the figure frame'
    eyes = F.eye_centres(hb)
    h, g = P['head_base'], P['glasses']
    hx, hy = h['x'] - h['pv'][0] * hb.shape[1] * h['s'], h['y'] - h['pv'][1] * hb.shape[0] * h['s']
    E = [(hx + x * h['s'], hy + y * h['s']) for x, y, _ in eyes]
    s0 = g['s']; gw, gh = gl.shape[1] * s0, gl.shape[0] * s0
    def lens_xy(s):            # lens centres in reference coords for glasses scale s (pivot = image centre)
        return [(g['x'] + (x - gl.shape[1] / 2) * s, g['y'] + (y - gl.shape[0] / 2) * s) for x, y, _ in lenses]
    if len(E) >= 2 and len(lenses) == 2:
        E2 = [E[0], E[-1]]; L0 = lens_xy(s0)
        s1 = s0 * (E2[1][0] - E2[0][0]) / (L0[1][0] - L0[0][0])
        L1 = lens_xy(s1); dx = np.mean([e[0] for e in E2]) - np.mean([l[0] for l in L1]); dy = np.mean([e[1] for e in E2]) - np.mean([l[1] for l in L1])
        how = f'scale x{s1 / s0:.3f} (lens spacing = eye spacing), centred on both eyes'
    else:
        s1 = s0; L1 = lens_xy(s1); k = int(np.argmax([l[2] for l in lenses]))
        big_eye = max(range(len(eyes)), key=lambda i: eyes[i][2])
        dx, dy = E[big_eye][0] - L1[k][0], E[big_eye][1] - L1[k][1]
        how = 'near (bigger) lens centred on the eye'
    g['s'] = round(s1, 4); g['x'] = round(g['x'] + dx, 2); g['y'] = round(g['y'] + dy, 2); g['eye_anchor'] = how
    return f'glasses moved {dx:+.1f},{dy:+.1f} px, {how}'


if __name__ != '__main__':
    DIRS = []
for d in DIRS:
    rp = f'{ROOT}/rigs/{d}.json'; j = json.load(open(rp)); P = j['parts']
    src = json.load(open(f'{ROOT}/rigs_v2/{d}.json'))['parts']
    msg = []
    if 'glasses' in src:
        g = dict(src['glasses']); g['parent'] = 'head_base'; g['swing'] = 'none'
        g['z'] = round(P['hair_front']['z'] + 0.2, 2) if d in FACE else round(P['hair_front']['z'] - 0.1, 2)
        P['glasses'] = g; msg.append(f"glasses z {g['z']}")
        a = eye_anchor_glasses(d, P)
        if a: msg.append(a)
    else:
        P.pop('glasses', None); msg.append('no glasses')
    if d in SLEEVE_DY:
        P['arm_near']['y'] = round(P['arm_near']['y'] + SLEEVE_DY[d], 2); P['arm_near']['sleeve_dy'] = SLEEVE_DY[d]
        msg.append(f'arm_near down {SLEEVE_DY[d]} px')
    has_ec = 'eyes_closed' in P
    assert has_ec == (d in FACE), (d, has_ec)
    msg.append('eyes_closed' if has_ec else 'no eyes_closed')
    json.dump(j, open(rp, 'w'), indent=1)
    print(f'{d:12s}', ', '.join(msg))
