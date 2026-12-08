"""Re-voice lines 3 and 6 of 074 into the same time slots (header claim and 39th-minute wording). Run with kvenv."""
import json, os, re, subprocess, difflib, numpy as np, soundfile as sf
from kokoro import KPipeline
from faster_whisper import WhisperModel
H = "<VIDEO_OPS>/research/football100"; V = f"{H}/v9/voice"; B = f"{H}/v9/art/_src/fixwork/074_voice_bak"; SR = 44100
NEW = {3: "Then Cardiff's Jack Moylan scored. And scored. A hat-trick, complete in the thirty-ninth minute.",
       6: "Then Jarrod Bowen crossed, Max Kilman turned it in, and three-nil had become three-all."}
pipe = KPipeline(lang_code="b"); asr = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
pcm = lambda p, sr: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout, np.float32)
J = json.load(open(f"{B}/voice_074.json")); full = pcm(f"{B}/074.wav", SR).copy()
story = json.load(open(f"{H}/v9/story/074.json"))
for n, text in NEW.items():
    a, b = J["line_starts"][n-1], J["line_ends"][n-1]; i0 = int(round(a * SR)); slot = int(round((b - a) * SR))
    raw, mid, out = f"{V}/074_{n}_raw.wav", f"{V}/074_{n}_mid.wav", f"{V}/074_{n}.wav"
    sf.write(raw, np.concatenate([x for _, _, x in pipe(text, voice="bm_george", speed=1.12)]), 24000)
    chain = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.08,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", chain, mid], check=True)
    r = len(pcm(mid, SR)) / slot
    assert 0.85 < r < 1.15, (n, r)
    x = pcm(mid, SR)
    if r > 1.0:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mid, "-af", f"atempo={r:.5f}", out], check=True); x = pcm(out, SR)
    y = np.zeros(slot, np.float32); y[:min(slot, len(x))] = x[:slot]
    full[i0:i0+slot] = y[:len(full[i0:i0+slot])]; sf.write(out, y, SR); os.remove(raw); os.remove(mid)
    segs, _ = asr.transcribe(pcm(out, 16000).copy(), language="en", word_timestamps=True, beam_size=5)
    heard = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
    toks = text.split(); ws = [{"w": t, "line": n-1} for t in toks]
    sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [h[0] for h in heard], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and i2-i1 == j2-j1):
            for k in range(i2-i1): ws[i1+k]["s"], ws[i1+k]["e"] = a + heard[j1+k][1], a + heard[j1+k][2]
    tot = sum(len(t)+1 for t in toks); acc = 0; prev = a
    for w in ws:
        est = a + (b-a)*acc/tot; acc += len(w["w"])+1; end = a + (b-a)*acc/tot
        s = min(max(w.get("s", est), prev), b-0.05); e = min(max(w.get("e", end), s+0.06), b+0.05); prev = s+0.02
        w["s"], w["e"] = round(s, 3), round(e, 3)
    k = [i for i, w in enumerate(J["words"]) if w["line"] == n-1]
    J["words"][k[0]:k[-1]+1] = ws
    story["beats"][n-1]["vo"] = text
    print(n, "tempo", round(r, 3), "heard:", " ".join(h[0] for h in heard))
sf.write(f"{V}/074.wav", full, SR)
json.dump(J, open(f"{V}/074.json", "w")); json.dump(story, open(f"{H}/v9/story/074.json", "w"), indent=1, ensure_ascii=False)
