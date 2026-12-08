#!/usr/bin/env python3
"""Run with ../video_build/kvenv/bin/python. v9/story/NNN.json -> v9/voice/NNN.wav (Kokoro bm_george, same chain as the other videos, 0.4 s between beats)
and v9/voice/NNN.json {dur, line_starts, line_ends, words:[{w,line,s,e}]} (faster-whisper word times aligned to the script)."""
import difflib, json, os, re, subprocess, sys, numpy as np, soundfile as sf
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = f"{H}/v9/voice"; GAP = 0.4; SR = 44100
from kokoro import KPipeline
from faster_whisper import WhisperModel
pipe = KPipeline(lang_code="b"); asr = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
def pcm(p, sr): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout, np.float32)
for n in sys.argv[1:]:
    B = json.load(open(f"{H}/v9/story/{n}.json"))["beats"]; parts = []; ls = []; le = []; t = 0.0
    for i, b in enumerate(B, 1):
        raw = f"{V}/{n}_{i}_raw.wav"; out = f"{V}/{n}_{i}.wav"
        a = [x for _, _, x in pipe(b["vo"].replace("dot UK", "dot U K"), voice="bm_george", speed=1.12)]
        sf.write(raw, np.concatenate(a), 24000)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.08,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100", out], check=True)
        os.remove(raw); x = pcm(out, SR); ls.append(round(t, 3)); le.append(round(t + len(x) / SR, 3)); parts.append(x); t += len(x) / SR
        if i < len(B): parts.append(np.zeros(int(GAP * SR), np.float32)); t += int(GAP * SR) / SR
    full = np.concatenate(parts); sf.write(f"{V}/{n}.wav", full, SR)
    segs, _ = asr.transcribe(pcm(f"{V}/{n}.wav", 16000).copy(), language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    hw = [(norm(w.word), w.start, w.end) for s in segs for w in (s.words or []) if norm(w.word)]
    words = [{"w": tok, "line": li} for li, b in enumerate(B) for tok in b["vo"].split()]
    sm = difflib.SequenceMatcher(None, [norm(w["w"]) for w in words], [h[0] for h in hw], autojunk=False)
    hit = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): words[i1 + k]["s"], words[i1 + k]["e"] = hw[j1 + k][1], hw[j1 + k][2]; hit += tag == "equal"
    for li in range(len(B)):   # fill gaps by character length inside the exact line window, keep monotonic
        ws = [w for w in words if w["line"] == li]; tot = sum(len(w["w"]) + 1 for w in ws); acc = 0; prev = ls[li]
        for w in ws:
            est = ls[li] + (le[li] - ls[li]) * acc / tot; acc += len(w["w"]) + 1; end = ls[li] + (le[li] - ls[li]) * acc / tot
            a = w.get("s", est); e = w.get("e", end)
            a = min(max(a, prev), le[li] - 0.05); e = min(max(e, a + 0.06), le[li] + 0.05); prev = a + 0.02
            w["s"], w["e"] = round(a, 3), round(e, 3)
    json.dump({"dur": round(len(full) / SR, 3), "line_starts": ls, "line_ends": le, "words": words, "asr_exact_match": round(hit / len(words), 3)}, open(f"{V}/{n}.json", "w"))
    print(n, round(len(full) / SR, 1), "s, asr exact", round(hit / len(words), 2), flush=True)
