"""Pack the 16 sequences into sprite sheets with one shared cell size and feet anchor, and write Animation_Manifest.json."""
import json, os
from PIL import Image
from common import ROOT, DIRS, FPS, PANELS, FACE_VISIBLE, CHAR_ID
from rig8 import FOOT, TARGET_H

SCALE = 0.5
names = [f'{k}_{d}' for k in ('idle', 'walk') for d in DIRS]
frames = {n: [Image.open(f'{ROOT}export/{n}/{f}') for f in sorted(os.listdir(f'{ROOT}export/{n}')) if f.endswith('.png')] for n in names}
x0 = y0 = 10 ** 9; x1 = y1 = 0
for fl in frames.values():
    for im in fl:
        b = im.getchannel('A').point(lambda v: 255 if v > 4 else 0).getbbox()
        x0, y0, x1, y1 = min(x0, b[0]), min(y0, b[1]), max(x1, b[2]), max(y1, b[3])
pad = 8
x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(1024, x1 + pad), min(1024, y1 + pad)
# keep the foot point horizontally centred in the cell
half = max(FOOT[0] - x0, x1 - FOOT[0]); x0, x1 = FOOT[0] - half, FOOT[0] + half
cw, ch = round((x1 - x0) * SCALE), round((y1 - y0) * SCALE)
anchor = [round((FOOT[0] - x0) / (x1 - x0), 4), round((FOOT[1] - y0) / (y1 - y0), 4)]
renders = {}
for d in DIRS: renders.update(json.load(open(f'{ROOT}export/_render_{d}.json')))
ver = json.load(open(f'{ROOT}export/_verification.json'))
os.makedirs(f'{ROOT}atlas', exist_ok=True)
anims = {}
for n in names:
    fl = frames[n]; cols = 8; rows = (len(fl) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cw, rows * ch), (0, 0, 0, 0))
    for i, im in enumerate(fl):
        sheet.paste(im.crop((x0, y0, x1, y1)).resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
    fn = f'{CHAR_ID}_{n}.png'; sheet.save(f'{ROOT}atlas/{fn}', optimize=True)
    kind, d = n.split('_', 1)
    stride = renders[n]['stride_px_per_cycle'] * SCALE
    anims[n] = {
        'character_id': CHAR_ID, 'animation_name': n, 'state': kind, 'direction': d,
        'fps': FPS, 'frame_count': len(fl), 'loop': True,
        'frame_width': cw, 'frame_height': ch, 'columns': cols, 'rows': rows,
        'feet_anchor': anchor, 'source_atlas': f'atlas/{fn}', 'source_frames': f'export/{n}/',
        'ground_stride_px_per_cycle': round(stride, 1),
        'blink': kind == 'idle' and d in FACE_VISIBLE,
        'verification': {k: ver[n][k] for k in ('foot_contact_y', 'loop_ok', 'loop_seam_delta', 'mean_frame_delta', 'min_edge_margin_px')},
    }
rigs = {d: json.load(open(f'{ROOT}rigs/{d}.json')) for d in DIRS}
SL = json.load(open(f'{ROOT}validated_parts/_slices.json')) if os.path.exists(f'{ROOT}validated_parts/_slices.json') else None
REP = json.load(open(f'{ROOT}validated_parts/_repairs.json')) if os.path.exists(f'{ROOT}validated_parts/_repairs.json') else {}
manifest = {
    'character_id': CHAR_ID, 'version': 3, 'fps': FPS,
    'canvas': {'width': 1024, 'height': 1024, 'feet_point': list(FOOT), 'figure_height_px': TARGET_H, 'background': 'transparent'},
    'atlas': {'scale_from_canvas': SCALE, 'crop_in_canvas': [x0, y0, x1, y1], 'frame_width': cw, 'frame_height': ch,
              'feet_anchor': anchor, 'feet_anchor_note': 'fraction of the cell from top-left; three.js sprite.center = (x, 1 - y)'},
    'directions': DIRS,
    'direction_angles_deg': {d: i * 45 for i, d in enumerate(DIRS)},
    'direction_angle_note': '0 = facing the camera (front), increasing toward screen-right, 180 = back',
    'animations': anims,
    'direction_sources': {d: {'parts_sheet': SL[d]['sheet'] if SL else PANELS[d][0], 'panel_col_row': SL[d]['panel'] if SL else PANELS[d][1:],
                              'parts_mirrored_from_sheet': bool(SL and SL[d].get('mirrored')),
                              'repairs': sorted(REP.get(d, {}).keys()),
                              'mirrored_parts': sorted(n for n, p in rigs[d]['parts'].items() if p.get('mirrored_from')),
                              'generated_parts': sorted(n for n, p in rigs[d]['parts'].items() if p.get('generated')),
                              'leg_pieces': 'one piece per leg (hip to shoe), hips piece fills the crotch behind them'} for d in DIRS},
    'rig_version': 2,
}
json.dump(manifest, open(f'{ROOT}Animation_Manifest.json', 'w'), indent=1)
print('cell', cw, ch, 'anchor', anchor, 'crop', [x0, y0, x1, y1])
