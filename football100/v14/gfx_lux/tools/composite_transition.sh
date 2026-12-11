#!/bin/bash
# Usage: v13/gfx_dot/tools/composite_transition.sh <kind> [--no-render]
#   kind: dot_wipe | hourglass | hourglass_window | halftone | streak | streak_total | card
# Builds a 4 s test: writes work/_dot_test/trans_<kind>.json, renders the overlay with gfx_dot/render.sh (ProRes 4444 + alpha),
# builds a base video from two DIFFERENT real clips (work/_palmier_test/clip1.mp4 | clip2.mp4) cut EXACTLY at the half-way frame
# (cutTimeOf = t + len/2, via cuts.mjs), overlays the transition, extracts frames at 0/25/50/75/100 % of the item and the
# overlay alpha at cut-1/cut/cut+1 (alphaextract + signalstats). Window mode has no cut: clip1 only.
set -euo pipefail
KIND="${1:?usage: composite_transition.sh <kind> [--no-render]}"
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
V13="$(dirname "$(dirname "$GFX")")/v13"
T="$V13/work/_dot_test"
CL="$V13/work/_palmier_test"
NAME="trans_$KIND"
mkdir -p "$T"

# ---- 1. gfx json -----------------------------------------------------------------------------------------------------------
node - "$KIND" "$T/$NAME.json" <<'JS'
const fs = require('fs');
const [kind, out] = process.argv.slice(2);
const P = {
  dot_wipe: {t: 1.65, len: 0.7, props: {kind: 'dot_wipe', anchor: {x: 640, y: 820}, anchor_out: {x: 420, y: 1010}, theme: 'ink'}},
  hourglass: {t: 1.5, len: 1.0, props: {kind: 'hourglass', mode: 'cover', theme: 'ink', seed: 3}},
  hourglass_window: {t: 0.4, len: 3.1, props: {kind: 'hourglass', mode: 'window', theme: 'ink', seed: 7}},
  halftone: {t: 1.6, len: 0.8, props: {kind: 'halftone', theme: 'ink', anchor: {x: 540, y: 960}, grid: 36}},
  streak: {t: 1.7, len: 0.6, props: {kind: 'streak', theme: 'ink', label: '61 %', seed: 5}},
  streak_total: {t: 1.7, len: 0.6, props: {kind: 'streak', theme: 'paper', label: '3 - 1', seed: 9, covers_cut: true}},
  card: {t: 1.65, len: 0.7, props: {kind: 'card', theme: 'ink'}},
};
const it = P[kind];
if (!it) { console.error('unknown kind ' + kind); process.exit(2); }
const g = {fps: 30, duration: 4, style: 'dot', captions: [], subject_tracks: [], items: [{type: 'transition', t: it.t, len: it.len, props: it.props}]};
fs.writeFileSync(out, JSON.stringify(g, null, 1));
JS

# ---- 2. render the overlay ---------------------------------------------------------------------------------------------------
if [ "${2:-}" != "--no-render" ]; then
  "$GFX/render.sh" _dot_test "$NAME"
fi

# ---- 3. cut frame + base video ---------------------------------------------------------------------------------------------
read -r START LASTF CUTF COV0 COV1 WIN < <(node - "$T/$NAME.json" <<'JS'
const fs = require('fs');
const g = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const it = g.items[0];
const s = Math.round(it.t * 30), last = Math.round((it.t + it.len) * 30) - 1;
const win = it.props.mode === 'window';
const cut = Math.round((it.t + it.len / 2) * 30);
const hold = it.props.hold ?? 0.1;
const n = Math.max(2, Math.round(Math.min(0.2, Math.max(2 / 30, hold)) * 30));
const c0 = cut - Math.floor(n / 2);
console.log(s, last, cut, win ? -1 : c0, win ? -1 : c0 + n, win ? 1 : 0);
JS
)
# cross-check with the contract tool (cuts.mjs, same timing.ts as the overlay)
if [ "$WIN" = "0" ]; then
  CJ=$(node "$GFX/cuts.mjs" "$T/$NAME.json")
  CF2=$(echo "$CJ" | node -e "const j=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(j.cuts[0].cut_frame)")
  [ "$CF2" = "$CUTF" ] || { echo "cut frame mismatch: $CF2 vs $CUTF" >&2; exit 1; }
fi
BASE="$T/${NAME}_base.mp4"
if [ "$WIN" = "1" ]; then
  ffmpeg -v error -y -i "$CL/clip1.mp4" -vf "fps=30,format=yuv420p" -frames:v 120 -c:v libx264 -crf 12 -preset fast "$BASE"
else
  ffmpeg -v error -y -i "$CL/clip1.mp4" -i "$CL/clip2.mp4" -filter_complex \
   "[0:v]fps=30,select='lt(n,$CUTF)',setpts=N/30/TB[a];[1:v]fps=30,select='gte(n,$CUTF)',setpts=N/30/TB[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]" \
   -map "[v]" -frames:v 120 -c:v libx264 -crf 12 -preset fast "$BASE"
fi
ffmpeg -v error -y -i "$BASE" -i "$T/$NAME.mov" -filter_complex "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p" -c:v libx264 -crf 14 -preset fast "$T/${NAME}_comp.mp4"

# ---- 4. frames at 0 / 25 / 50 / 75 / 100 % of the item (and base cut frames) ---------------------------------------------------
i=0
for pct in 0 25 50 75 100; do
  F=$(( START + (LASTF - START) * pct / 100 ))
  ffmpeg -v error -y -i "$T/${NAME}_comp.mp4" -vf "select=eq(n\,$F)" -frames:v 1 "$T/${NAME}_p${pct}.png"
  echo "frame $F (${pct} %) -> ${NAME}_p${pct}.png"
done
# contact sheet: every 2nd frame of the item (8 per row)
NF=$(( (LASTF - START) / 2 + 1 ))
ffmpeg -v error -y -i "$T/${NAME}_comp.mp4" -vf "select='between(n,$START,$LASTF)*not(mod(n-$START,2))',scale=216:384,tile=8x$(( (NF+7)/8 )):padding=3:color=gray" -frames:v 1 "$T/${NAME}_strip.png" || true

# ---- 5. overlay alpha around the cut --------------------------------------------------------------------------------------------
if [ "$WIN" = "0" ]; then
  for F in $((CUTF-2)) $((CUTF-1)) $CUTF $((CUTF+1)) $((CUTF+2)); do
    S=$(ffmpeg -v error -i "$T/$NAME.mov" -vf "select=eq(n\,$F),alphaextract,format=gray,signalstats,metadata=print:file=-" -frames:v 1 -f null - 2>&1 | grep -E 'YAVG|YMIN' | tr '\n' ' ')
    echo "alpha frame $F (cut=$CUTF, contract cover [$COV0,$COV1)): $S"
  done
fi
echo "done: $T/${NAME}_comp.mp4"
