"""Publish complete reviewed 074 sequences without replacing existing folders."""
import json
from pathlib import Path

SRC = Path(__file__).resolve().parent
ART = SRC.parents[1]
PLAN = json.loads((ART.parent / "plan.json").read_text())["074"]
for scene in PLAN["scenes"]:
    for shot in scene["shots"]:
        sid, count = shot["id"], shot["frames"]
        origin, dest = SRC/sid/"review-frames", ART/"074"/sid
        if dest.exists():
            continue
        required = [f"f{i:04d}.png" for i in range(1, count+1)]
        assert sorted(p.name for p in origin.iterdir()) == required, sid
        assert all((origin/name).stat().st_size>10000 for name in required), sid
        origin.rename(dest)
        print(sid, count, flush=True)
