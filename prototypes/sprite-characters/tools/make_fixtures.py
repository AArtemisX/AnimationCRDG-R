"""QA fixtures for the multi-character system (test data only, never characters; nothing here goes to the game).

qa_tint  - Alexander sd atlases with the shirt hue turned teal. Same cells/anchors. webp + KTX2 UASTC (encoded separately).
           Tests: loading by character id, separate cache entries, two characters with different textures on screen.
qa_short - Alexander sd atlases squeezed to 0.82 width, 24 px empty band added above every frame, world height 1.45.
           Tests: per-character height, cell size and feet pivot (nothing may assume Alexander's numbers); webp only
           (a character still in production without KTX2 yet).
Reads prototypes/Alexander_8Dir/atlas_v2 (read-only). Writes prototypes/sprite-characters/_qa_fixtures/<id>/."""
import json, os, copy, colorsys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.dirname(HERE)
ALEX = os.path.join(os.path.dirname(PIPE), 'Alexander_8Dir') + '/'
SRC = json.load(open(ALEX + 'atlas_v2/manifest.json'))
TEMPLATE = json.load(open(os.path.join(PIPE, 'templates', 'character.template.json')))

def up4(v): return int(-(-v // 4) * 4)

def teal_shirt(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255
    rgb = a[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    maroon = (r > g * 1.35) & (r > b * 1.25) & (s > .35) & (mx < .75) & (a[..., 3] > 0)       # the shirt, not skin
    out = a.copy()
    out[..., 0] = np.where(maroon, g * .9, r); out[..., 1] = np.where(maroon, r * .95, g); out[..., 2] = np.where(maroon, r * 1.0, b)
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

def squeeze(im, c, sx=.82, pad_top=24):
    fw, fh, cols, rows = c['frame_width'], c['frame_height'], c['columns'], c['rows']
    nw, nh = up4(fw * sx), fh + pad_top
    out = Image.new('RGBA', (cols * nw, rows * nh), (0, 0, 0, 0))
    for f in range(c['frame_count']):
        x0, y0 = (f % cols) * fw, (f // cols) * fh
        cell = im.crop((x0, y0, x0 + fw, y0 + fh)).resize((nw, fh), Image.LANCZOS)
        out.alpha_composite(cell, ((f % cols) * nw, (f // cols) * nh + pad_top))
    ax, ay = c['feet_anchor']
    return out, dict(frame_width=nw, frame_height=nh, atlas_size=list(out.size), feet_anchor=[ax, round((ay * fh + pad_top) / nh, 5)])

def make(fid, fn, height, formats, note, extra_cfg=None):
    root = os.path.join(PIPE, '_qa_fixtures', fid); os.makedirs(root + '/atlas_v2/sd', exist_ok=True); os.makedirs(root + '/qa', exist_ok=True)
    tier = copy.deepcopy(SRC['tiers']['sd']); clips = {}
    for name, c in tier['clips'].items():
        im = Image.open(ALEX + c['png'])
        out, changes = fn(im, c)
        base = f'atlas_v2/sd/{fid}_{name}'
        out.save(f'{root}/{base}.png', compress_level=6); out.save(f'{root}/{base}.webp', quality=92, method=6, exact=True)
        clips[name] = {**c, **changes, 'png': base + '.png', 'webp': base + '.webp',
                       'bytes': {'png': os.path.getsize(f'{root}/{base}.png'), 'webp': os.path.getsize(f'{root}/{base}.webp')}}
    tier['clips'] = clips
    man = {'version': 1, 'fixture': True, 'source': 'derived from Alexander atlas_v2/sd for QA only', 'canvas': SRC['canvas'], 'fps': SRC['fps'],
           'tiers': {'sd': tier}, 'stride_note': SRC['stride_note']}
    json.dump(man, open(root + '/atlas_v2/manifest.json', 'w'), indent=1)
    cfg = copy.deepcopy(TEMPLATE)
    cfg.update({'id': fid, 'displayName': fid, 'status': 'fixture', 'order': 90, 'card_artwork': '', 'game_roster': None,
                'asset_root': f'prototypes/sprite-characters/_qa_fixtures/{fid}/', 'world_height': height,
                'atlas': {'manifest_v2': 'atlas_v2/manifest.json', 'tiers': ['sd'], 'formats': formats},
                'fixture_note': note, 'reference_sheets': {}, 'missing_deliverables': []})
    if extra_cfg: cfg.update(extra_cfg)
    json.dump(cfg, open(root + '/character.json', 'w'), indent=1, ensure_ascii=False)
    print(fid, 'done', len(clips), 'clips')

if __name__ == '__main__':
    make('qa_tint', lambda im, c: (teal_shirt(im), {}), 1.75, ['uastc', 'webp'],
         'QA fixture: Alexander with a teal shirt. Different texture, same proportions. Not a character.')
    make('qa_short', squeeze, 1.45, ['webp'],
         'QA fixture: narrower cells (0.82), 24 px band above each frame, world height 1.45, WebP only. Not a character.')
