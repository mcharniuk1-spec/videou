#!/usr/bin/env python3
"""sheet.py - contact sheet of a prepped clip: frames every STEP s, optional subject_track box overlay.
  python3 v13/tools/sheet.py CLIP.mp4 [--step 0.5] [--cols 8] [--boxes] [--out sheet.jpg] [--width 270]"""
import argparse, json, os, subprocess, tempfile, glob
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser()
ap.add_argument("clip"); ap.add_argument("--step", type=float, default=0.5); ap.add_argument("--cols", type=int, default=8)
ap.add_argument("--boxes", action="store_true"); ap.add_argument("--out"); ap.add_argument("--width", type=int, default=270)
ap.add_argument("--start", type=float, default=0.0)
a = ap.parse_args()
out = a.out or os.path.splitext(a.clip)[0] + "_sheet.jpg"
d = tempfile.mkdtemp()
subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.start), "-i", a.clip, "-vf", f"fps=1/{a.step},scale={a.width}:-1", f"{d}/f%04d.png"], check=True)
fs = sorted(glob.glob(d + "/f*.png"))
side = os.path.splitext(a.clip)[0] + ".json"
tr = json.load(open(side))["subject_track"] if a.boxes and os.path.exists(side) else None
ims = []
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB")
    t = a.start + i * a.step
    dr = ImageDraw.Draw(im)
    if tr:
        k = min(len(tr) - 1, int(round(t * 30)))
        b = tr[k]; W, H = im.size
        dr.rectangle([(b["cx"] - b["w"] / 2) * W, (b["cy"] - b["h"] / 2) * H, (b["cx"] + b["w"] / 2) * W, (b["cy"] + b["h"] / 2) * H], outline=(255, 60, 60), width=2)
    dr.text((4, 3), f"{t:.1f}", fill=(255, 255, 0))
    ims.append(im)
w, h = ims[0].size; rows = (len(ims) + a.cols - 1) // a.cols
S = Image.new("RGB", (w * a.cols, h * rows))
for i, im in enumerate(ims): S.paste(im, ((i % a.cols) * w, (i // a.cols) * h))
S.save(out, quality=90); print(out, S.size)
