#!/bin/bash
# Usage: type_render.sh <gfx.json> <out.mov> [frames a-b]   (TYPE lane test helper; heavy job through the slot semaphore)
set -euo pipefail
IN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; OUT="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; FR="${3:-}"
GFX="<VIDEO_OPS>/research/football100/v13/gfx_dot"
V13="<VIDEO_OPS>/research/football100/v13"
BROWSER="$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell"
cd "$GFX"
ARGS=()
[ -n "$FR" ] && ARGS+=("--frames=$FR")
"$V13/tools/slot.sh" heavy 3 -- ./node_modules/.bin/remotion render src/index.ts DotOverlay "$OUT" --props="$IN" \
  --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png \
  --concurrency=4 --browser-executable="$BROWSER" --overwrite --log=warn --timeout=120000 ${ARGS[@]+"${ARGS[@]}"}
