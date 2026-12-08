#!/usr/bin/env python3
"""Tempo pass: speed up the finished Short by 6 % (video and audio together) -> FINAL_100_v3/videos. Usage: finalize.py NNN ..."""
import glob, os, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SP = 1.06
for a in sys.argv[1:]:
    k = f"{int(a):03d}"; src = glob.glob(f"{H}/v3/stage/{k}_*.mp4")[0]; dst = f"{H}/FINAL_100_v3/videos/{os.path.basename(src)}"; tmp = dst + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", f"[0:v]setpts=PTS/{SP},fps=30[v];[0:a]atempo={SP}[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "4M", "-bufsize", "8M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", tmp], capture_output=True, text=True)
    if r.returncode: print("FAIL", k, r.stderr[-300:]); continue
    os.replace(tmp, dst); print("final", k, dst, flush=True)
