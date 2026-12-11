#!/bin/zsh
# Browser test runner for the integration pages (needs the test server on 127.0.0.1:4192).
#   browser_tests.sh chrome <result-file> "<query>" [page]   headless Chrome with GPU (ANGLE Metal)
#   browser_tests.sh safari <result-file> "<query>" [page]   Safari window; the page should finish with &close=1
# Waits until integration/results/<result-file> exists (max 150 s). page defaults to the integration index.
B=$1; F=$2; Q=$3; PAGE=${4:-}
ROOT=${0:A:h:h}
PROFILE=${TMPDIR:-/tmp}/alexander-chrome-headless
URL="http://127.0.0.1:4192/prototypes/Alexander_8Dir/integration/$PAGE?$Q"
cd $ROOT/integration || exit 1
rm -f results/$F
if [[ $B == chrome ]]; then
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir=$PROFILE --use-angle=metal --enable-gpu \
    --ignore-gpu-blocklist --window-size=1200,700 --force-device-scale-factor=2 --no-first-run "$URL" > /dev/null 2>&1 &
  P=$!
else
  open -a Safari "$URL"
fi
for i in {1..150}; do [[ -f results/$F ]] && break; sleep 1; done
[[ -n $P ]] && { kill $P 2>/dev/null; wait $P 2>/dev/null; }
[[ $B == safari ]] && sleep 2
[[ -f results/$F ]] && echo "ok $F" || echo "MISSING $F"
