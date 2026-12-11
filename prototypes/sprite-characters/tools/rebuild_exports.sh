#!/bin/zsh
# Re-render every export of a finished character from its current rigs/ (no re-fit, no re-cut parts).
#   tools/rebuild_exports.sh alexander|mama
# Steps: render8 (8 dirs in parallel) -> verify8 -> Motion -> atlas8 -> atlas_v2 -> KTX2 (UASTC; Alexander also ETC1S)
#        -> WebP copies (Alexander atlas_webp) -> debug rig + acceptance checks -> cycle sheets -> qa_character
set -e
T=${0:A:h}; PY=$T/.venv/bin/python; A=${T:h:h}/Alexander_8Dir/tools
C=$1
if [[ $C == alexander ]]; then
  unset SPRITE_CHAR_ROOT SPRITE_CHAR_ID; R=${A:h}
else
  export SPRITE_CHAR_ROOT=${T:h}/characters/$C/ SPRITE_CHAR_ID=$C; R=${SPRITE_CHAR_ROOT%/}
fi
cd $A
for d in front front_right right back_right back back_left left front_left; do $PY render8.py $d > /dev/null & done; wait
echo "render done"
$PY verify8.py | tail -3
if [[ $C == alexander ]]; then $PY motn8.py > /dev/null; else $PY $T/char_tools.py motion; fi
$PY atlas8.py > /dev/null
$PY atlas_v2.py > /dev/null
$T/ktx2/encode_dir.sh $R/atlas_v2
if [[ $C == alexander ]]; then
  NODE=${NODE:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node}
  for f in $R/atlas_v2/*/*.png; do "$NODE" $T/ktx2/encode.cjs $T/ktx2/basis_encoder.js etc1s "${f%.png}.etc1s.ktx2" "$f" > /dev/null 2>&1 & done; wait
  $PY atlas_webp.py > /dev/null
fi
echo "atlas done"
if [[ $C == alexander ]]; then $PY debug_rig_v2.py > /dev/null; else $PY $T/char_tools.py debug > /dev/null; fi
$PY sheet8.py walk 2 $R/previews/walk_cycles$([[ $C == alexander ]] && echo _v2).png > /dev/null
$PY sheet8.py idle 6 $R/previews/idle_cycles$([[ $C == alexander ]] && echo _v2).png > /dev/null
cd $T && $PY qa_character.py $C | tail -3
