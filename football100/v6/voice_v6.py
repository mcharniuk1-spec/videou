#!/usr/bin/env python3
"""Kokoro (bm_george) voice for v6 packs. Run with the kvenv python:  voice_v6.py F01 [F02 ...]
Writes voice/F01_<i>.wav per line + voice/F01.json (durations). Same chain as voice_kokoro.py."""
import json, os, sys, subprocess, numpy as np, soundfile as sf
from kokoro import KPipeline
H = "<VIDEO_OPS>/research/football100"; os.makedirs(f"{H}/voice", exist_ok=True)
pipe = KPipeline(lang_code="b")
for f in sys.argv[1:]:
    P = json.load(open(f"{H}/v6/packs/{f}/pack.json")); durs = []
    for L in P["lines"]:
        i = L["i"]; raw = f"{H}/voice/{f}_{i}_raw.wav"; out = f"{H}/voice/{f}_{i}.wav"
        txt = L["vo"].replace("aboutfootball.uk", "about football dot U K")
        a = [x for _, _, x in pipe(txt, voice="bm_george", speed=1.05)]
        sf.write(raw, np.concatenate(a), 24000)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100", out], check=True)
        os.remove(raw)
        durs.append(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out])), 2))
    json.dump(durs, open(f"{H}/voice/{f}.json", "w")); print(f, round(sum(durs), 1), "s", flush=True)
