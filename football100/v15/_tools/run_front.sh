#!/bin/bash
# card plates, voice regen, prep, gfxjson for all 10
cd "<VIDEO_OPS>/research/football100"
KP="<VIDEO_OPS>/research/video_build/kvenv/bin/python"
python3 v15/_tools/card_plate.py v15/work/v15_04 05 10
python3 v15/_tools/card_plate.py v15/work/v15_04 07 10
python3 v15/_tools/card_plate.py v15/work/v15_05 11 10
python3 v15/_tools/prep15.py > v15/stories_build/prep_all.log
for i in 07 08 09; do "$KP" v13/voice13.py v15/stories_build/v15_$i.json --voice-dir v15/voice > v15/voice/v15_$i.log 2>&1 || echo "VOICE FAIL $i"; done
for i in 01 02 03 04 05 06 07 08 09 10; do
  python3 v15/build15.py v15_$i --story v15/stories_build/v15_$i.json --stage gfxjson > v15/work/v15_$i/gfxjson.log 2>&1 && echo "gfx ok $i" || { echo "GFX FAIL $i"; tail -3 v15/work/v15_$i/gfxjson.log; }
done
