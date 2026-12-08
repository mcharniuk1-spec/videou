#!/usr/bin/env python3
"""qa.py NNN... (run with kvenv python): contact sheet v7/qa/NNN.jpg (8 frames: cover, 5 interlude/footage mids, caption moment, outro) + ASR of the FINAL mix vs script (word match ratio) -> v7/qa/NNN.json"""
import json, os, re, subprocess, sys, difflib
import numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(t): return re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split()
def frame(f, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(r, np.uint8).reshape(480, 270, 3)) if len(r) == 270 * 480 * 3 else Image.new("RGB", (270, 480))
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for no in [int(x) for x in sys.argv[1:]]:
    k = f"{no:03d}"; M = json.load(open(f"{H}/v7/out/{k}_meta.json")); f = M["file"]; J = json.load(open(f"{H}/scripts/{k}.json"))
    ts = [0.05] + [(s["start"] + s["end"]) / 2 for s in M["seq"][:4]] + [M["seq"][-1]["end"] + 1.0 if M["seq"] else 20.0, M["total"] * 0.5, M["total"] - 1.0]
    ts = ts[:8]; sheet = Image.new("RGB", (270 * 4, 480 * 2))
    for i, t in enumerate(ts):
        im = frame(f, t); d = ImageDraw.Draw(im); d.text((6, 6), f"{t:.1f}s", fill=(255, 0, 255)); sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
    sheet.save(f"{H}/v7/qa/{k}.jpg", quality=80)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="en", beam_size=5, vad_filter=False, condition_on_previous_text=False)
    heard = norm(" ".join(s.text for s in segs)); want = norm(" ".join(l["vo"] for l in J["lines"]))
    ratio = difflib.SequenceMatcher(None, want, heard, autojunk=False).ratio()
    json.dump({"no": no, "asr_match": round(ratio, 3), "voice": J["voice"], "voice_prev": J.get("voice_prev")}, open(f"{H}/v7/qa/{k}.json", "w")); print(k, round(ratio, 3), flush=True)
