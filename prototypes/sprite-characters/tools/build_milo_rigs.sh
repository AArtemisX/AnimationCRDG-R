#!/bin/zsh
# Milo: rigs_v2 (fit_milo_parts.py) -> rigs/ animation rigs, same chain as MAMA after the 2026-11-21 polish:
#   fit_mama_legs (legs onto the figure trousers + hips cut from the figure) -> Alexander rig_v2 -> milo_rig_extras
#   (glasses as an extra part of head_base, eyes_closed check) -> calib8 -> polish_rig (head seated on the collar, no
#   neck shows) -> fit_leg_tops (hips re-cut, leg tops curved + faded) -> calib8
# rigfix_v2 is not used: its cuff alignment looks for a white cuff (Milo's cuffs are cream like the shirt) and its
# nape patch is removed by polish_rig anyway.
set -e
T=${0:A:h}; PY=$T/.venv/bin/python; A=${T:h:h}/Alexander_8Dir/tools
export SPRITE_CHAR_ROOT=${T:h}/characters/milo/ SPRITE_CHAR_ID=milo
DIRS=(front front_right right back_right back back_left left front_left)
cd $T
$PY -c "
import os, sys; sys.path.insert(0, '$T')
import fit_mama_legs as F
F.ROOT = os.environ['SPRITE_CHAR_ROOT'].rstrip('/')
for d in sys.argv[1:]: F.main(d)
" $DIRS
cd $A && $PY rig_v2.py
cd $T && $PY milo_rig_extras.py
cd $A && $PY calib8.py > /dev/null
cd $T && $PY polish_rig.py milo
$PY fit_leg_tops.py milo ${=LEGTOP_DIRS:-front_right back_right back_left front_left}
cd $A && $PY calib8.py
