#!/usr/bin/env python3
"""qa.py NNN... (run with kvenv python): contact sheet v7/qa/NNN.jpg (8 frames: cover, 5 interlude/footage mids, caption moment, outro) + ASR of the FINAL mix vs script (word match ratio) -> v7/qa/NNN.json"""
import json, os, re, subprocess, sys, difflib
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(t): return re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split()
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for no in [int(x) for x in sys.argv[1:]]:
    k = f"{no:03d}"; M = json.load(open(f"{H}/v7/out/{k}_meta.json")); f = M["file"]; J = json.load(open(f"{H}/scripts/{k}.json"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="en", beam_size=5, vad_filter=False, condition_on_previous_text=False)
    heard = norm(" ".join(s.text for s in segs)); want = norm(" ".join(l["vo"] for l in J["lines"]))
    ratio = difflib.SequenceMatcher(None, want, heard, autojunk=False).ratio()
    json.dump({"no": no, "asr_match": round(ratio, 3), "voice": J["voice"], "voice_prev": J.get("voice_prev")}, open(f"{H}/v7/qa/{k}.json", "w")); print(k, round(ratio, 3), flush=True)
