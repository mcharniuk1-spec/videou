#!/bin/bash
# re-render every trans_<kind> overlay and compare per-frame pixel md5 (alpha included) with the previous render
set -u
GFX="<VIDEO_OPS>/research/football100/v13/gfx_dot"
T="<VIDEO_OPS>/research/football100/v13/work/_dot_test"
for k in ${KINDS:-dot_wipe hourglass hourglass_window halftone streak streak_total card}; do
  cp "$T/trans_$k.mov" "$T/trans_${k}_run1.mov"
  "$GFX/render.sh" _dot_test "trans_$k" >/dev/null 2>&1
  ffmpeg -v error -i "$T/trans_${k}_run1.mov" -f framemd5 -pix_fmt yuva444p10le - 2>/dev/null | grep -v '^#' | cut -d, -f6 > "$T/trans_${k}_run1.md5"
  ffmpeg -v error -i "$T/trans_$k.mov" -f framemd5 -pix_fmt yuva444p10le - 2>/dev/null | grep -v '^#' | cut -d, -f6 > "$T/trans_${k}_run2.md5"
  n1=$(wc -l < "$T/trans_${k}_run1.md5"); n2=$(wc -l < "$T/trans_${k}_run2.md5")
  if cmp -s "$T/trans_${k}_run1.md5" "$T/trans_${k}_run2.md5"; then echo "$k: IDENTICAL ($n1 vs $n2 frames, all hashes equal)"; else echo "$k: DIFFERENT ($(diff "$T/trans_${k}_run1.md5" "$T/trans_${k}_run2.md5" | grep -c '^<') frames differ)"; fi
  rm -f "$T/trans_${k}_run1.mov"
done
