#!/bin/bash
cd "<VIDEO_OPS>/research/football100/v13"; S=work/t05/scratch
for spec in "m04:1.0" "m04:3.8" "m07:1.9" "m09:5.7" "m11:1.0" "m08:1.0"; do
  n=${spec%%:*}; t=${spec##*:}
  python3 tools/peek.py --src work/t05/raw/$n.mp4 --t $t --out $S/peek_${n}_$t.png </dev/null > $S/peek_${n}_$t.json 2>&1; echo $n $t $?
done
