#!/bin/bash
# One-time setup for gfx_dot. node_modules is a SYMLINK to ../gfx/node_modules (no fresh npm install).
# Puts Remotion's chrome-headless-shell on the INTERNAL disk (shared with v13/gfx): it cannot start its
# renderer children from <MAXITO> (mounted nodev/nosuid: "icudtl.dat not found in bundle", "Target closed").
set -euo pipefail
GFX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$GFX"
[ -e node_modules ] || ln -s ../gfx/node_modules node_modules
[ -e public/fonts ] || { mkdir -p public && ln -s ../fonts public/fonts; }
./node_modules/.bin/remotion versions >/dev/null
DST="$HOME/.cache/v13-remotion/chrome-headless-shell-mac-arm64"
if [ ! -x "$DST/chrome-headless-shell" ]; then
  SRC="$(ls -d "$GFX"/node_modules/.remotion/chrome-headless-shell/*/mac-arm64/chrome-headless-shell-mac-arm64 | head -1)"
  mkdir -p "$(dirname "$DST")"
  cp -R "$SRC" "$DST"
fi
echo "browser: $DST/chrome-headless-shell"
