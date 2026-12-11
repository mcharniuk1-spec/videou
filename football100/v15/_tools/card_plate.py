#!/usr/bin/env python3
"""card_plate.py <work dir> <clip id> [seconds] - dark ember plate for typographic-card shots (no footage, nothing repeated).
Slow-drifting radial ember glow on near-black, film grain. Writes clips/NN.mp4 + NN.json (no events, centred track)."""
import json, subprocess, sys
from pathlib import Path
wd, cid = Path(sys.argv[1]), sys.argv[2]; dur = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
out = wd / "clips" / f"{cid}.mp4"; out.parent.mkdir(parents=True, exist_ok=True)
seed = int(cid) * 37
vf = ("format=rgb24,geq=r='clip(10+70*exp(-((X-540-120*sin(T*0.35+%d))^2+(Y-760-160*cos(T*0.27))^2)/240000),0,255)':"
      "g='clip(8+24*exp(-((X-540-120*sin(T*0.35+%d))^2+(Y-760-160*cos(T*0.27))^2)/240000),0,255)':"
      "b='clip(10+8*exp(-((X-540)^2+(Y-1300)^2)/400000),0,255)',noise=alls=7:allf=t,format=yuv420p") % (seed, seed)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r=30:d={dur}", "-vf", vf,
                "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", str(out)], check=True)
n = int(dur * 30)
json.dump({"src_url": "", "src_file": "generated:card_plate", "src_in": 0.0, "src_out": dur, "src_fps": 30.0, "src_res": [1080, 1920],
           "speed_map": [[0.0, 1.0], [dur, 1.0]], "subject_track": [{"t": round(k / 30, 4), "cx": 0.5, "cy": 0.42, "w": 0.4, "h": 0.4} for k in range(n)],
           "events": [], "notes": "typographic card plate, generated (card_plate.py)", "subject": "card"},
          open(out.with_suffix(".json"), "w"))
print(out)
