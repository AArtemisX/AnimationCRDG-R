"""Hierarchical rigid 2D rig, one per direction. Coordinates are in that direction's reference-figure pixels."""
import json, math
from PIL import Image
from common import ROOT

TARGET_H = 875          # feet-to-hair-top height in the 1024 frame (same framing as the first Alexander prototype)
FOOT = (512, 960)       # ground contact point in the 1024 frame

class Rig:
    def __init__(self, direction, data=None, rigs_dir='rigs'):
        self.dir = direction
        self.data = data or json.load(open(f'{ROOT}{rigs_dir}/{direction}.json'))
        self.parts = self.data['parts']
        self.ims = {}
        for n, p in self.parts.items():
            if p.get('image'):
                self.ims[n] = Image.open(f'{ROOT}{self.data.get("parts_dir", "parts")}/{direction}/{p["image"]}').convert('RGBA')

    def world(self, pose):
        out = {}
        P = self.parts
        def solve(n):
            if n in out: return out[n]
            r = P[n]; p = pose.get(n, {})
            lx = r['x'] + p.get('dx', 0); ly = r['y'] + p.get('dy', 0)
            rot = p.get('rot', 0) + r.get('r', 0); sx = p.get('sx', 1); sy = p.get('sy', 1)
            par = r.get('parent')
            if par:
                pr = P[par]; W = solve(par)
                ox = (lx - pr['x']) * W[3]; oy = (ly - pr['y']) * W[4]
                a = math.radians(W[2] - pr.get('r', 0)); c, s = math.cos(a), math.sin(a)
                out[n] = (W[0] + ox * c - oy * s, W[1] + ox * s + oy * c, W[2] - pr.get('r', 0) + rot, sx, sy)
            else:
                out[n] = (lx, ly, rot, sx, sy)
            return out[n]
        for n in P: solve(n)
        return out

    def frame_transform(self):
        """reference-space -> 1024 frame: (k, ox, oy) with X = ox + x*k"""
        n = self.data['norm']
        k = TARGET_H / n['height']
        return k, FOOT[0] - n['foot_x'] * k, FOOT[1] - n['foot_y'] * k

    def render(self, pose=None, size=None, k=None, ox=None, oy=None, bg=None):
        pose = pose or {}
        if size is None:
            size = (1024, 1024); k, ox, oy = self.frame_transform()
        canvas = Image.new('RGBA', size, bg or (0, 0, 0, 0))
        W = self.world(pose)
        for n in sorted(self.ims, key=lambda q: pose.get(q, {}).get('z', self.parts[q]['z'])):
            r = self.parts[n]; im = self.ims[n]
            x, y, rot, sx, sy = W[n]
            op = pose.get(n, {}).get('opacity', r.get('op', 1.0))
            if op <= 0: continue
            w = max(1, round(im.width * r['s'] * r.get('sx_fit', 1) * sx * k)); h = max(1, round(im.height * r['s'] * r.get('sy_fit', 1) * sy * k))
            part = im.resize((w, h), Image.LANCZOS)
            if op < 1:
                part.putalpha(part.getchannel('A').point(lambda v: int(v * op)))
            px, py = r['pv'][0] * w, r['pv'][1] * h
            pad = int(max(w, h) * 1.2) + 2
            big = Image.new('RGBA', (pad * 2, pad * 2), (0, 0, 0, 0))
            big.paste(part, (int(round(pad - px)), int(round(pad - py))))
            if rot: big = big.rotate(-rot, resample=Image.BICUBIC)
            canvas.alpha_composite(big, (int(round(ox + x * k - pad)), int(round(oy + y * k - pad))))
        return canvas
