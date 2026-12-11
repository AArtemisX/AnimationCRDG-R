"""Rebuild everything from the three source sheets, in order. Usage: python build_all8.py"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from common import DIRS
py = sys.executable
def run(*a): subprocess.run([py, *a], check=True)
def par(script, dirs):
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda d: run(script, d), dirs))
run('slice8.py')                                  # 1. cut 8 x 9 parts out of the sheets
run('fit8.py', 'front')                           # 2. front first: it is the prior for the others
par('fit8.py', [d for d in DIRS if d != 'front'])
par('headfit.py', ['front_right', 'right', 'back_right', 'left', 'front_left'])
run('mirror_head.py')                             #    back_left head group <- mirrored back_right
run('layer8.py')                                  #    near/far layering of arms and legs from the facing direction
run('polish8.py')                                 #    hand polish: slightly wider shirt in front_right/front_left/back_left
run('neck8.py')                                   #    neck piece between jaw and collar (the sheets have none)
run('eyelids8.py')                                # 3. closed-eye overlays (face-visible directions)
run('legfix8.py')                                 # 4. leg tops under the shirt + hip block
run('calib8.py')                                  # 5. same height / ground / foot centre for all 8
par('render8.py', DIRS)                           # 6. 16 PNG sequences
run('verify8.py')                                 # 7. automatic checks -> export/_verification.json
run('motn8.py')                                   # 8. 16 Apple Motion projects
run('atlas8.py')                                  # 9. sprite sheets + Animation_Manifest.json
run('fitcompare.py')                              # 10. QA comparison image
