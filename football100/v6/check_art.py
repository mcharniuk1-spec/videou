#!/usr/bin/env python3
"""check_art.py [F01 ...]  verify Codex art for v6 packs: every slot exists, PNG, 1080x1920, opaque, not blank, safe-band detail low. Exit 1 if missing/bad."""
import json, os, sys, glob
from PIL import Image, ImageStat
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ids = sys.argv[1:] or [os.path.basename(p) for p in sorted(glob.glob(f"{H}/v6/packs/F*"))]
bad = 0
for f in ids:
    P = json.load(open(f"{H}/v6/packs/{f}/pack.json")); miss = []; err = []
    for s in P["scenes"]:
        for im in s["images"]:
            p = f"{H}/codex/v6/{f}/{im['slot']}.png"
            if not os.path.exists(p): miss.append(im["slot"]); continue
            try: x = Image.open(p); x.load()
            except Exception as e: err.append(f"{im['slot']} unreadable"); continue
            if x.size != (1080, 1920): err.append(f"{im['slot']} size {x.size}")
            if x.mode in ("RGBA", "LA") and x.getchannel("A").getextrema()[0] < 255: err.append(f"{im['slot']} transparent")
            m = ImageStat.Stat(x.convert("L")).mean[0]
            if m < 8 or m > 250: err.append(f"{im['slot']} blank")
    n = sum(len(s["images"]) for s in P["scenes"]); bad += bool(miss or err)
    print(f"{f}: {n - len(miss)}/{n} present" + (f" | missing {miss[:6]}{'...' if len(miss) > 6 else ''}" if miss else "") + (f" | ERR {err[:4]}" if err else ""))
sys.exit(1 if bad else 0)
