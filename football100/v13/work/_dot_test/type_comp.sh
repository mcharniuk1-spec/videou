#!/bin/bash
# Usage: type_comp.sh <overlay.mov> <bg.mp4> <outdir> <prefix> <t1> [t2 ...]
# Composites the overlay over the looped bg (bg length read via ffprobe) and writes full-res PNG frames at the given seconds.
set -euo pipefail
OV="$1"; BG="$2"; OUT="$3"; PFX="$4"; shift 4
mkdir -p "$OUT"
BL=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$BG")
for t in "$@"; do
  bt=$(awk -v t="$t" -v l="$BL" 'BEGIN{printf "%.3f", t-int(t/l)*l}')
  ffmpeg -v error -y -ss "$bt" -i "$BG" -ss "$t" -i "$OV" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[b];[b][1:v]overlay=format=auto,format=rgb24" -frames:v 1 "$OUT/${PFX}_$(printf %06.2f "$t").png"
done
