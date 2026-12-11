"""Hand polish for the three directions whose sheet parts do not assemble cleanly (see QA_Report.md section 5).
The sheet's torso pieces for these views are drawn a little narrower than their full-figure reference, which
leaves the outer leg top showing beside the hem. Widen the shirt slightly around its hem centre."""
import json
from common import ROOT
TORSO_SCALE = {'front_right': 1.06, 'front_left': 1.06, 'back_left': 1.05}

if __name__ == '__main__':
    for d, k in TORSO_SCALE.items():
        j = json.load(open(f'{ROOT}rigs/{d}.json')); t = j['parts']['torso']
        base = t.get('fit_s', t['s']); t['fit_s'] = base; t['s'] = round(base * k, 4)
        json.dump(j, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
        print(d, 'torso scale', base, '->', t['s'])
