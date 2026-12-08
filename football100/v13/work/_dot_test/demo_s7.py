#!/usr/bin/env python3
"""S7 freeze + SUB-PIXEL push-in (round 2). Reads the last frame of S6 (PNG), writes N frames of a centred zoom 1 -> 1+RATE*(N-1) as raw RGB to ffmpeg
(H.264 crf 8, yuv420p bt709 tv). Uses PIL EXTENT + BICUBIC with FLOAT crop boxes, so the picture moves smoothly every frame (the round-1
ffmpeg scale=...eval=frame + trunc(.../2)*2 recipe moved in whole-pixel steps every 4-5 frames = about 6 Hz stutter). Do not copy that recipe.
usage: demo_s7.py still.png out.mp4 N [rate]"""
import subprocess, sys
from PIL import Image
src, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
rate = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0004
im = Image.open(src).convert("RGB")
W, H = im.size
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
       "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
       "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(n):
    z = 1.0 + rate * i
    hw, hh = W / 2 / z, H / 2 / z
    fr = im.transform((W, H), Image.EXTENT, (W / 2 - hw, H / 2 - hh, W / 2 + hw, H / 2 + hh), Image.BICUBIC)
    p.stdin.write(fr.tobytes())
p.stdin.close()
sys.exit(p.wait())
