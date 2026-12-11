#!/bin/bash
# Usage: v14/gfx_lux/render.sh <id> [name] [--work DIR]
#   reads  v15/work/<id>/<name>.json  (default name: gfx)   (composition DotOverlay, props = the json)
#   writes v15/work/<id>/<name>.mov   (--work DIR overrides the work folder; env V15_WORK also works)   (ProRes 4444 yuva444p10le + alpha, 1080x1920, 30 fps)
# Validates first (PROPS_DOT.md contract), then runs through the heavy-job semaphore (max 3 machine-wide).
set -euo pipefail
POS=(); WORK_OPT="${V15_WORK:-}"
while [ $# -gt 0 ]; do case "$1" in --work) WORK_OPT="$2"; shift 2;; --work=*) WORK_OPT="${1#--work=}"; shift;; *) POS+=("$1"); shift;; esac; done
ID="${POS[0]:?usage: render.sh <id> [name] [--work DIR]}"
NAME="${POS[1]:-gfx}"
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$(dirname "$GFX")")"           # .../football100
V13="$ROOT/v13"                                  # slot.sh + shared chrome live in v13 (read-only use)
WORK="${WORK_OPT:-$ROOT/v15/work/$ID}"
IN="$WORK/$NAME.json"
OUT="$WORK/$NAME.mov"
[ -f "$IN" ] || { echo "missing $IN" >&2; exit 2; }
BROWSER="${V13_CHROME:-$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell}"
[ -x "$BROWSER" ] || "$GFX/setup.sh"
cd "$GFX"
node validate.mjs "$IN"
START=$(date +%s)
"$V13/tools/slot.sh" heavy 3 -- ./node_modules/.bin/remotion render src/index.ts DotOverlay "$OUT" \
  --props="$IN" \
  --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png \
  --concurrency=4 --browser-executable="$BROWSER" --overwrite --log=warn --timeout=120000
END=$(date +%s)
DUR=$(node -e "console.log(JSON.parse(require('fs').readFileSync('$IN','utf8')).duration)")
echo "rendered $OUT in $((END-START))s for ${DUR}s of overlay -> $(node -e "console.log(($END-$START)/$DUR)") s per output second"
