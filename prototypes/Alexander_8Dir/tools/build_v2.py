"""Rig V2 pipeline: source_v2/ sheets -> repaired parts -> rig -> 16 animations -> Motion / PNG / atlas / manifest.
Usage: python build_v2.py   (about 3 minutes)"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from common import DIRS
py = sys.executable
def run(*a, env=None): subprocess.run([py, *a], check=True, env={**os.environ, **(env or {})})
def par(script, dirs, env=None):
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda d: run(script, d, env=env), dirs))
run('slice_v2.py')                                             # 1. cut both sheets -> validated_parts_raw/
run('repair_v2.py')                                            # 2. repairs -> validated_parts/ (+ _repairs.json)
par('fit_v2.py', DIRS, env={'PARTS': 'validated_parts_raw', 'TAG': '_before'})   # 3. assembled preview, before
par('fit_v2.py', DIRS)                                         #    assembled preview, after (rigs_v2/)
run('recon_qa_v2.py')                                          #    before/after image + numbers
run('verify_sides.py')                                         #    near/far measured from the artwork itself
run('rig_v2.py')                                               # 4. animation rig -> rigs/ (technical sheet names)
run('rigfix_v2.py')                                            #    3/4 cuff alignment + nape patch from the reference
run('calib8.py')                                               # 5. same height / ground / foot centre
par('render8.py', DIRS)                                        # 6. 16 PNG sequences
run('verify8.py')                                              # 7. checks -> export/_verification.json
run('motn8.py')                                                # 8. 16 Apple Motion projects
run('atlas8.py')                                               # 9. atlases + Animation_Manifest.json
run('atlas_webp.py')                                           #    WebP copies for the game
run('debug_rig_v2.py')                                         # 10. Debug Rig images + sleeve / emblem / neck checks
run('sheet8.py', 'walk', '2', '../previews/walk_cycles_v2.png')
run('sheet8.py', 'idle', '6', '../previews/idle_cycles_v2.png')
