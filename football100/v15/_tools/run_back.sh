#!/bin/bash
# gfx render + audio/video build + audio QC for the given ids (default all)
cd "<VIDEO_OPS>/research/football100"
IDS="${@:-01 02 03 04 05 06 07 08 09 10}"
one() {
  i=$1; W=v15/work/v15_$i
  bash v14/gfx_lux/render.sh v15_$i > $W/render.log 2>&1 || { echo "RENDER FAIL $i"; tail -5 $W/render.log; return; }
  V13_STAGGER=1 V13_TWOPASS=1 python3 v15/build15.py v15_$i --story v15/stories_build/v15_$i.json --stage all --require-gfx > $W/build.log 2>&1 || { echo "BUILD FAIL $i"; tail -5 $W/build.log; return; }
  python3 v15/_tools/qc_audio.py $W --master v15/out/v15_$i/v15_$i-v15.mp4 --json $W/qc_audio.json > $W/qc_audio.log 2>&1
  echo "done $i"
}
for i in $IDS; do one $i & sleep 20; done; wait
