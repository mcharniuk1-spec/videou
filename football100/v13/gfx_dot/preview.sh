#!/bin/bash
# Usage: v13/gfx_dot/preview.sh <overlay.mov> <bg.mp4> <outdir> [step_seconds=0.4]
# Composites the alpha overlay over a clip (bg is looped if shorter), writes composite.mp4 and
# contact sheets (5x2 tiles, 324x576) sampled every <step> s for visual QA. Same logic as v13/gfx/preview.sh.
set -euo pipefail
OV="$1"; BG="$2"; OUT="$3"; STEP="${4:-0.4}"
mkdir -p "$OUT"
ffmpeg -v error -y -stream_loop -1 -i "$BG" -i "$OV" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30[b];[b][1:v]overlay=format=auto:shortest=1,format=yuv420p" -c:v libx264 -crf 17 "$OUT/composite.mp4"
rm -f "$OUT"/fr_*.png "$OUT"/sheet_*.png
RATE=$(node -e "console.log(1/$STEP)")
ffmpeg -v error -y -i "$OUT/composite.mp4" -vf "fps=$RATE,scale=324:576:flags=lanczos,drawtext=text='%{pts\:hms}':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6" "$OUT/fr_%03d.png" 2>/dev/null || \
ffmpeg -v error -y -i "$OUT/composite.mp4" -vf "fps=$RATE,scale=324:576:flags=lanczos" "$OUT/fr_%03d.png"
N=$(ls "$OUT"/fr_*.png | wc -l | tr -d ' ')
i=0; s=1
while [ $i -lt $N ]; do
  ffmpeg -v error -y -start_number $((i+1)) -framerate 1 -i "$OUT/fr_%03d.png" -frames:v 10 -vf "tile=5x2:padding=4:color=black" -frames:v 1 "$OUT/sheet_$(printf %02d $s).png"
  i=$((i+10)); s=$((s+1))
done
echo "frames=$N sheets=$((s-1)) in $OUT"
