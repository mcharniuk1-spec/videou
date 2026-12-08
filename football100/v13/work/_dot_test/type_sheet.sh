#!/bin/bash
# Usage: type_sheet.sh <overlay.mov> <bg.mp4> <out.png> <crop WxHxXxY> <scale> <cols> <t1> [t2 ...]
# Composites frames at the given times, crops a region, scales, and tiles them into one contact sheet PNG (QA by eye).
set -euo pipefail
OV="$1"; BG="$2"; OUT="$3"; CROP="$4"; SC="$5"; COLS="$6"; shift 6
TMP=$(mktemp -d); N=0
BL=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$BG")
IFS=x read -r CW CH CX CY <<<"$CROP"
for t in "$@"; do
  bt=$(awk -v t="$t" -v l="$BL" 'BEGIN{printf "%.3f", t-int(t/l)*l}')
  ffmpeg -v error -y -ss "$bt" -i "$BG" -ss "$t" -i "$OV" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[b];[b][1:v]overlay=format=auto,format=rgb24,crop=$CW:$CH:$CX:$CY,scale=iw*$SC:-1" -frames:v 1 "$TMP/$(printf %03d $N).png"
  N=$((N+1))
done
ROWS=$(( (N + COLS - 1) / COLS ))
ffmpeg -v error -y -framerate 1 -i "$TMP/%03d.png" -vf "tile=${COLS}x${ROWS}:padding=4:color=black" -frames:v 1 "$OUT"
rm -rf "$TMP"
