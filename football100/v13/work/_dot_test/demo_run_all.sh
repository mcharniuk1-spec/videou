#!/bin/bash
# One-shot rebuild of the DOT demo: gfx json -> base video -> overlay render -> composite DOT_DEMO.mp4 -> contact sheets.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
python3 demo_make_gfx.py
node ../../gfx_dot/validate.mjs demo_gfx.json
../../tools/slot.sh heavy 3 -- ./demo_build_base.sh
(cd ../../gfx_dot && ./render.sh _dot_test demo_gfx 2>&1 | tail -1)
./demo_composite.sh
python3 ../../gfx_dot/tools/zone_check.py demo_gfx.mov demo_gfx.json
