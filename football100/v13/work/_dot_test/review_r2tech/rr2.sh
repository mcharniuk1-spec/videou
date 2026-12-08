#!/bin/bash
V13="<VIDEO_OPS>/research/football100/v13"
cd "$V13/gfx_dot"
BROWSER="$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell"
R="$V13/work/_dot_test/review_r2tech"
S=$(date +%s)
"$V13/tools/slot.sh" heavy 3 -- ./node_modules/.bin/remotion render src/index.ts DotOverlay "$R/q_full_varC.mov" --props="$R/q_varC.json" --frames=0-894 --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --concurrency=4 --browser-executable="$BROWSER" --overwrite --log=error --timeout=120000
echo "full varC 895 frames render $(( $(date +%s)-S )) s"
