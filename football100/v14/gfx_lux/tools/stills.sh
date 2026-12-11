#!/bin/bash
# Usage: v13/gfx_dot/tools/stills.sh <gfx.json> <frames "a-b" | "n"> <outdir> [base.mp4]
# Renders just those frames of DotOverlay (PNG sequence with alpha) through the heavy-job semaphore and, when a base video is given,
# composites each over the matching base frame -> <outdir>/c_<frame>.png (otherwise <outdir>/ov_<frame>.png only). Fast QC loop
# for visual checks (a full render is not needed to LOOK at a few frames).
set -euo pipefail
IN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; FR="$2"; OUT="$3"; BASE="${4:-}"
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BROWSER="${V13_CHROME:-$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell}"
V13="$(dirname "$(dirname "$GFX")")/v13"
mkdir -p "$OUT/seq"; rm -f "$OUT"/seq/*.png
case "$FR" in *-*) RANGE="$FR" ;; *) RANGE="$FR-$FR" ;; esac
cd "$GFX"
"$V13/tools/slot.sh" heavy 3 -- ./node_modules/.bin/remotion render src/index.ts DotOverlay "$OUT/seq" --sequence --frames="$RANGE" --props="$IN" --image-format=png --browser-executable="$BROWSER" --log=error --timeout=120000 --concurrency=3 --overwrite
A="${RANGE%-*}"; B="${RANGE#*-}"
for f in $(seq "$A" "$B"); do
  src="$(ls "$OUT"/seq/element-*"$(printf %d "$f")".png 2>/dev/null | head -1 || true)"
  [ -n "$src" ] || src="$(ls "$OUT"/seq/*.png | sed -n "$((f-A+1))p")"
  if [ -n "$BASE" ]; then
    ffmpeg -v error -y -i "$BASE" -vf "select=eq(n\,$f)" -frames:v 1 "$OUT/base_$f.png"
    python3 -c "
from PIL import Image
b=Image.open('$OUT/base_$f.png').convert('RGBA'); o=Image.open('$src').convert('RGBA')
Image.alpha_composite(b,o).convert('RGB').save('$OUT/c_$f.png')"
  else cp "$src" "$OUT/ov_$f.png"; fi
done
ls "$OUT" | head -50
