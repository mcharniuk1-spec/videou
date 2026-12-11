#!/bin/bash
# Usage: v13/gfx_dot/tools/render_any.sh <gfx.json> <out.mov> [frames "a-b"]
# Same render as render.sh (validate first, ProRes 4444 + alpha, heavy-job semaphore) but for ANY input/output path (examples, scratch QA),
# so test renders never write into a story's v13/work/<id>/ folder. Optional frame range for partial renders.
set -euo pipefail
IN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
OUT="$2"; FR="${3:-}"
mkdir -p "$(dirname "$OUT")"; OUT="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")"
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
V13="$(dirname "$(dirname "$GFX")")/v13"
BROWSER="${V13_CHROME:-$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell}"
[ -x "$BROWSER" ] || "$GFX/setup.sh"
cd "$GFX"
node validate.mjs "$IN"
EXTRA=()
[ -n "$FR" ] && EXTRA=(--frames="$FR")
START=$(date +%s)
"$V13/tools/slot.sh" heavy 3 -- ./node_modules/.bin/remotion render src/index.ts DotOverlay "$OUT" \
  --props="$IN" --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png \
  --concurrency=4 --browser-executable="$BROWSER" --overwrite --log=warn --timeout=120000 ${EXTRA[@]+"${EXTRA[@]}"}
echo "rendered $OUT in $(( $(date +%s) - START ))s"
