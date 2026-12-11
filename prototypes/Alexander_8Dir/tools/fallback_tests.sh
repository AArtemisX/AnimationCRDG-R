#!/bin/zsh
# usage: fallback_tests.sh chrome|safari   default format + every forced KTX2 failure path (perftest, 1 character)
B=$1; T=${0:A:h}; tag=$([[ $B == chrome ]] && echo chromeheadless || echo safari)
run() { $T/browser_tests.sh $B $1 "$2&close=1"; }
run perf-$tag-v2-sd-uastc-c1.json         "perftest=1&crowd=1"
run perf-$tag-v2-sd-c1.json               "perftest=1&crowd=1&tier=sd&fmt=webp"
for f in loader transcoder file nosupport; do
  run perf-$tag-v2-sd-uastc-c1-fail-$f.json "perftest=1&crowd=1&tier=sd&ktx2fail=$f"
done
echo FALLBACK DONE
