#!/bin/bash
# Usage: v13/gfx/render.sh <id> [name]
#   reads  v13/work/<id>/<name>.json  (default name: gfx)
#   writes v13/work/<id>/<name>.mov   (ProRes 4444 + alpha, 1080x1920, 30 fps)
# Runs through the heavy-job semaphore (max 3 machine-wide), Remotion concurrency 4.
set -euo pipefail
ID="${1:?usage: render.sh <id> [name]}"
NAME="${2:-gfx}"
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
V13="$(dirname "$GFX")"
WORK="$V13/work/$ID"
IN="$WORK/$NAME.json"
OUT="$WORK/$NAME.mov"
[ -f "$IN" ] || { echo "missing $IN" >&2; exit 2; }
BROWSER="${V13_CHROME:-$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell}"
[ -x "$BROWSER" ] || "$GFX/setup.sh"
cd "$GFX"
node validate.mjs "$IN"
START=$(date +%s)
"$V13/tools/slot.sh" heavy 3 -- ./node_modules/.bin/remotion render src/index.ts Overlay "$OUT" \
  --props="$IN" \
  --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png \
  --concurrency=4 --browser-executable="$BROWSER" --overwrite --log=warn --timeout=120000
END=$(date +%s)
DUR=$(node -e "console.log(JSON.parse(require('fs').readFileSync('$IN','utf8')).duration)")
echo "rendered $OUT in $((END-START))s for ${DUR}s of overlay -> $(node -e "console.log(($END-$START)/$DUR)" ) s per output second"
