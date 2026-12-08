#!/bin/bash
# One-time setup: npm install + put Remotion's chrome-headless-shell on the INTERNAL disk.
# Why: chrome-headless-shell cannot start its GPU/renderer children from the external
# volume (<MAXITO> is mounted nodev/nosuid: "icudtl.dat not found in bundle",
# "Target closed"). Running the same binary from the internal disk works.
set -euo pipefail
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$GFX"
[ -d node_modules ] || npm ci
./node_modules/.bin/remotion browser ensure
SRC="$(ls -d "$GFX"/node_modules/.remotion/chrome-headless-shell/*/mac-arm64/chrome-headless-shell-mac-arm64 | head -1)"
DST="$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64"
if [ ! -x "$DST/chrome-headless-shell" ]; then
  mkdir -p "$(dirname "$DST")"
  cp -R "$SRC" "$DST"
fi
echo "browser: $DST/chrome-headless-shell"
