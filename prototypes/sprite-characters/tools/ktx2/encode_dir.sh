#!/bin/zsh
# usage: encode_dir.sh <atlas_v2 dir>   -> <name>.uastc.ktx2 next to every <name>.png (6 in parallel)
# node: set NODE, default = the codex runtime node found on this machine
NODE=${NODE:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node}
K=${0:A:h}
enc() { "$NODE" "$K/encode.cjs" "$K/basis_encoder.js" uastc "${1%.png}.uastc.ktx2" "$1" > /dev/null 2>&1 || echo "FAIL $1"; }
n=0
for f in $1/*/*.png; do enc "$f" & (( ++n % 6 == 0 )) && wait; done; wait
