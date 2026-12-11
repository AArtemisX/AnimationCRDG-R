"""Closed-eye overlays for the directions where the face is visible. Eyes are found as dark, roughly round blobs
on head_base (eyebrows are rejected by their flat shape); each is covered with sampled skin plus a lash line."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from common import ROOT, FACE_VISIBLE

def find_eyes(h):
    rgb = h[..., :3].astype(np.float32); a = h[..., 3]
    lum = rgb @ [0.299, 0.587, 0.114]
    m = (lum < 95) & (a > 230)
    lab, n = nd.label(m)
    eyes = []
    H, W = lum.shape
    for i, sl in enumerate(nd.find_objects(lab), 1):
        ys, xs = sl; hh, ww = ys.stop - ys.start, xs.stop - xs.start
        area = (lab[sl] == i).sum()
        if area < 60 or hh < 8: continue
        if hh / ww < 0.9: continue            # eyebrows / hairline are wide and flat
        if ys.start < H * 0.25 or ys.stop > H * 0.85: continue
        eyes.append((xs.start, ys.start, xs.stop, ys.stop, int(area)))
    eyes.sort(key=lambda e: -e[4])
    return sorted(eyes[:2])

def build(d):
    head = Image.open(f'{ROOT}parts/{d}/head_base.png').convert('RGBA'); h = np.asarray(head).astype(int)
    W, H = head.size; SS = 4
    eyes = find_eyes(h)
    out = np.zeros((H, W, 4), np.float32)
    for x0, y0, x1, y1, _ in eyes:
        ew, eh = x1 - x0, y1 - y0
        ex0, ex1 = x0 - ew * 0.30, x1 + ew * 0.30; ey0, ey1 = y0 - eh * 0.18, y1 + eh * 0.12
        ring = h[int(max(0, ey0)):int(ey1), int(max(0, ex0 - ew * 0.5)):int(min(W, ex1 + ew * 0.5))]
        ring = ring.reshape(-1, 4).astype(np.float64); ring = ring[(ring[:, 3] > 240) & ((ring[:, :3] * [0.299, 0.587, 0.114]).sum(1) > 150)]
        skin = np.median(ring[:, :3], 0) if len(ring) else np.array([240, 200, 170])
        m = Image.new('L', (W * SS, H * SS), 0); ImageDraw.Draw(m).ellipse([ex0 * SS, ey0 * SS, ex1 * SS, ey1 * SS], fill=255)
        m = np.asarray(m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
        l = Image.new('L', (W * SS, H * SS), 0)
        cy = y0 + eh * 0.62
        ImageDraw.Draw(l).arc([(x0 - ew * 0.05) * SS, (cy - eh * 0.28) * SS, (x1 + ew * 0.05) * SS, (cy + eh * 0.28) * SS],
                              start=15, end=165, fill=255, width=max(1, int(eh * 0.11)) * SS)
        l = np.asarray(l.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
        col = skin[None, None, :] * (1 - l[..., None]) + np.array([62, 40, 34], np.float32) * l[..., None]
        sel = m > 0
        out[sel, :3] = col[sel]; out[sel, 3] = np.maximum(out[sel, 3], m[sel] * 255)
    Image.fromarray(out.round().astype(np.uint8)).save(f'{ROOT}parts/{d}/eyes_closed.png')
    # register in the rig: same frame as head_base, just above it, hidden by default
    rj = json.load(open(f'{ROOT}rigs/{d}.json')); hb = rj['parts']['head_base']
    rj['parts']['eyes_closed'] = dict(image='eyes_closed.png', s=hb['s'], x=hb['x'], y=hb['y'], r=hb.get('r', 0), pv=hb['pv'],
                                      z=hb['z'] + 0.01, parent='head_base', op=0.0, generated=True)
    rj['eyes'] = [list(map(int, e[:4])) for e in eyes]
    json.dump(rj, open(f'{ROOT}rigs/{d}.json', 'w'), indent=1)
    prev = head.copy(); prev.alpha_composite(Image.open(f'{ROOT}parts/{d}/eyes_closed.png'))
    return head, prev, len(eyes)

if __name__ == '__main__':
    import sys
    tiles = []
    for d in sorted(FACE_VISIBLE):
        a, b, n = build(d); print(d, 'eyes found:', n)
        t = Image.new('RGBA', (a.width * 2 + 10, a.height), (60, 66, 90, 255)); t.alpha_composite(a, (0, 0)); t.alpha_composite(b, (a.width + 10, 0)); tiles.append(t)
    if len(sys.argv) > 1:
        Wt = max(t.width for t in tiles); o = Image.new('RGBA', (Wt, sum(t.height for t in tiles)), (60, 66, 90, 255)); y = 0
        for t in tiles: o.alpha_composite(t, (0, y)); y += t.height
        o.save(sys.argv[1])
