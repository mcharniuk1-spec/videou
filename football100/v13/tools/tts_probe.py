#!/usr/bin/env python3
"""tts_probe.py - prove TTS respellings with Kokoro + faster-whisper (nobody can listen; this is the measurable proxy).

Run with the kokoro venv python:
  kvenv/bin/python v13/tools/tts_probe.py --cases cases.json --out report.json [--voice bm_george] [--speed 1.1] [--models base.en,small.en]
  kvenv/bin/python v13/tools/tts_probe.py --map --out report.json      # test the live map in tools/tts_respell.py (display vs respelt)

cases.json = [{"id": "Puskas#2", "target": "Puskas", "text": "Then he tied Pushkash at Madrid."}, ...]
  target = the DISPLAY word(s) that Whisper should write; matching is accent/case/punctuation-insensitive on the joined transcript,
  plus target-specific accepted spellings from tts_respell.ASR_ACCEPT.
Each case is synthesised with the same chain as voice13 (sentence synth, EQ, compression, -16 LUFS), then transcribed by every model.
Output per case and model: transcript, matched words, min word probability over the match, hit = matched and prob >= 0.6.
"""
import argparse, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))           # .../v13
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "tools"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np


def fold(s):
    s = unicodedata.normalize("NFKD", s); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def match(words, target, accept):
    """words = [(w, s, e, p)]. Find the shortest run of consecutive words whose folded join equals one of the accepted forms."""
    forms = {fold(target)} | {fold(a) for a in accept}
    fw = [fold(w[0]) for w in words]
    best = None
    for i in range(len(words)):
        acc = ""
        for j in range(i, min(len(words), i + 4)):
            acc += fw[j]
            for f in forms:
                if acc == f or (len(f) >= 4 and acc.startswith(f) and len(acc) - len(f) <= 2):   # names: tolerate a possessive 's; letters: exact only
                    p = min(w[3] for w in words[i:j + 1])
                    if best is None or p > best[2]: best = (i, j, p)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases"); ap.add_argument("--map", action="store_true"); ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="bm_george"); ap.add_argument("--speed", type=float, default=1.1); ap.add_argument("--models", default="base.en,small.en")
    ap.add_argument("--wav-dir")
    a = ap.parse_args()
    import voice13 as V
    import tts_respell as TR
    cases = json.load(open(a.cases)) if a.cases else []
    if a.map:
        for case in TR.PROBE_SENTENCES:
            role = case.get("role")
            cases.append({"id": case["target"] + " (display)", "target": case["target"], "text": case["text"], "raw": True})
            cases.append({"id": case["target"] + " (respelt)", "target": case["target"], "text": TR.tts_text(TR.reveal_wording(case["text"], role), role=role), "raw": True, "display_text": case["text"]})
    from faster_whisper import WhisperModel
    models = {m: WhisperModel(m, device="cpu", compute_type="int8") for m in a.models.split(",")}
    pipe = V.pipeline_for(a.voice, {})
    wd = a.wav_dir or os.path.join(os.path.dirname(os.path.abspath(a.out)), "tts_probe_wavs"); os.makedirs(wd, exist_ok=True)
    rep = {"voice": a.voice, "speed": a.speed, "models": list(models), "threshold": 0.6, "cases": []}
    for n, c in enumerate(cases):
        raw = os.path.join(wd, f"c{n:02d}_raw.wav"); out = os.path.join(wd, f"c{n:02d}.wav")
        # text goes to Kokoro exactly as given (raw=True), or through voice13.spoken() + the live respell map
        txt = c["text"] if c.get("raw") else TR.tts_text(V.spoken(TR.reveal_wording(c["text"], c.get("role"))), role=c.get("role"))
        V.write_raw(raw, V.synth_plain(pipe, txt, a.voice, a.speed)); V.master_voice(raw, out); os.remove(raw)
        a16 = V.read_f32(out, 16000); row = {"id": c["id"], "target": c["target"], "tts_text": txt, "wav": out, "models": {}}
        for mn, M in models.items():
            seg, _ = M.transcribe(a16, language="en", word_timestamps=True, beam_size=5)
            ws = [(w.word.strip(), w.start, w.end, float(w.probability)) for sg in seg for w in sg.words]
            m = match(ws, c["target"], TR.ASR_ACCEPT.get(c["target"], []))
            row["models"][mn] = {"transcript": " ".join(w[0] for w in ws), "matched": " ".join(w[0] for w in ws[m[0]:m[1] + 1]) if m else None,
                                 "prob": round(m[2], 3) if m else 0.0, "hit": bool(m and m[2] >= 0.6)}
        row["hit_all"] = all(v["hit"] for v in row["models"].values())
        rep["cases"].append(row)
        print(f"{c['id']:<34} {txt[:60]:<60} " + "  ".join(f"{mn}:{'OK ' if v['hit'] else 'no '}{v['prob']:.2f} [{v['matched'] or v['transcript'][:40]}]" for mn, v in row["models"].items()), flush=True)
    json.dump(rep, open(a.out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
