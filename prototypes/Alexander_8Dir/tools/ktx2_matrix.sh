#!/bin/zsh
# usage: ktx2_matrix.sh chrome|safari  -> integration/results/perf-*-v2-<tier>[-<fmt>]-c<N>.json
B=$1; T=${0:A:h}; tag=$([[ $B == chrome ]] && echo chromeheadless || echo safari)
run() { $T/browser_tests.sh $B $1 "$2&close=1"; }
for c in 1 9 16; do
  run perf-$tag-v2-sd-uastc-c$c.json "perftest=1&crowd=$c&tier=sd&fmt=uastc"
  run perf-$tag-v2-hd-uastc-c$c.json "perftest=1&crowd=$c&tier=hd&fmt=uastc"
  run perf-$tag-v2-sd-c$c.json "perftest=1&crowd=$c&tier=sd"
done
run perf-$tag-v2-sd-etc1s-c9.json "perftest=1&crowd=9&tier=sd&fmt=etc1s"
run perf-$tag-v2-hd-c9.json "perftest=1&crowd=9&tier=hd"
run perf-$tag-v2-sd-uastc-c9-all.json "perftest=1&crowd=9&tier=sd&fmt=uastc&preload=all"
echo MATRIX DONE
