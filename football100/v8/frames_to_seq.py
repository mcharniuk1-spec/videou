#!/usr/bin/env python3
"""anim8/NNN/sKK/f0001..fNNNN.png (24 fps) -> v8/seq/NNN/sKK.mp4 (1080x1920, 30 fps, exact duration N/24 s).
Usage: frames_to_seq.py [NNN ...] [--src DIR] [--force]   (default: 079 091 096 097 from anim8/). Needs check_v8.py to pass first."""
import sys, os, json, subprocess
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]; force = "--force" in A
src = A[A.index("--src") + 1] if "--src" in A else f"{H}/anim8"
ids = [x for x in A if x.isdigit()] or ["079", "091", "096", "097"]; P = json.load(open(f"{H}/codex/v8/plan.json"))
for n in ids:
    os.makedirs(f"{H}/v8/seq/{n}", exist_ok=True)
    for s in P[n]["sequences"]:
        d = f"{src}/{n}/{s['id']}"; out = f"{H}/v8/seq/{n}/{s['id']}.mp4"; N = s["frames"]
        if os.path.exists(out) and not force: continue
        if not all(os.path.exists(f"{d}/f{i:04d}.png") for i in range(1, N + 1)): print("SKIP", n, s["id"], "frames missing"); continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/f%04d.png", "-vf", "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-an", out], check=True)
        du = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
        print(n, s["id"], f"{du:.2f}s (want {N/24:.2f})")
