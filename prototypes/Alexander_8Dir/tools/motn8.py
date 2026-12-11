"""Write one Apple Motion project (.motn, 1024x1024, 24 fps, transparent background) per animation.
Each rig part is an Image layer with its Anchor Point on the joint; every frame is keyed (position, rotation,
scale, opacity) from the same rig the PNGs are rendered from. Keyframe times use Motion's rational format
("N 120000 1 0"), the format Motion actually reads (decimal seconds are ignored after the first key)."""
import math, os, re, json
from urllib.parse import quote
from common import ROOT, DIRS
from rig8 import Rig
import anim8
import motn_base as mb

class Project8(mb.Project):
    def build_rig(self, name, rig, poses, out_path):
        n = len(poses)
        k, ox, oy = rig.frame_transform()
        worlds = [rig.world(p) for p in poses]
        footage, nodes = [], []
        order = sorted(rig.ims, key=lambda q: rig.parts[q]['z'], reverse=True)    # Motion lists the top layer first
        for part in order:
            r = rig.parts[part]; im = rig.ims[part]; w, h = im.size
            clip_id, foot_id, node_id = self.nid(), self.nid(), self.nid()
            path = os.path.abspath(f'{ROOT}{rig.data.get("parts_dir", "parts")}/{rig.dir}/{r["image"]}')
            footage.append(self.footage_xml(part, foot_id, clip_id, path, w, h, n))
            px, py, rz, sx, sy, op = [], [], [], [], [], []
            for f in range(n):
                x, y, rot, psx, psy = worlds[f][part]
                px.append(ox + x * k - self.W / 2); py.append(self.H / 2 - (oy + y * k))
                rz.append(-math.radians(rot))
                sx.append(r['s'] * r.get('sx_fit', 1) * k * psx); sy.append(r['s'] * r.get('sy_fit', 1) * k * psy)
                op.append(poses[f].get(part, {}).get('opacity', r.get('op', 1.0)))
            ax = (r['pv'][0] - 0.5) * w; ay = (0.5 - r['pv'][1]) * h
            nodes.append(self.image_xml(part, node_id, clip_id, w, h, n, px, py, rz, sx, sy, op, ax, ay))
        group_id = self.nid()
        scene = self.scene_xml(name, n, group_id, nodes, footage, None)
        head = open(os.path.join(os.path.dirname(__file__), 'motn_header_template.xml')).read().split('<scene>')[0]
        head = re.sub(r'<factory id="[567]".*?</factory>\s*', '', head, flags=re.S)
        with open(out_path, 'w') as fh:
            fh.write(head + scene + '\n</ozml>\n')

if __name__ == '__main__':
    os.makedirs(f'{ROOT}motion', exist_ok=True)
    for d in DIRS:
        rig = Rig(d)
        for kind in ('idle', 'walk'):
            res = getattr(anim8, kind)(d, rig); poses = res[0] if kind == 'walk' else res
            name = f'Alexander_{kind}_{d}'
            Project8().build_rig(name, rig, poses, f'{ROOT}motion/{name}.motn')
    print('written', len(os.listdir(f'{ROOT}motion')), 'files')
