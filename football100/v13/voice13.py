#!/usr/bin/env python3
r"""voice13.py - Kokoro narration for the v13 "broadcast-luxury" Shorts.

Run with the kokoro venv python (torch + kokoro + faster-whisper):
  <MAXITO>/Video\ Operations/research/video_build/kvenv/bin/python v13/voice13.py <story id | story.json> [...]
      [--voice bm_george] [--speed 1.0] [--voice-dir DIR]
  ... voice13.py --compare [--out DIR]      # A/B the candidate voices on one test sentence (metrics only)

Reads  v13/stories/<id>.json  (SCHEMA.md; only lines[].vo, optional lines[].speed, story.voice.{name,speed} are used)
Writes <voice-dir>/<id>_<n>.wav   48 kHz mono 24-bit, trimmed, EQ + light compression, -16 LUFS per line, no clipping
       <voice-dir>/<id>.json      {"voice","speed","durs":[s..],"words":[[[word,start,end],..]..],"text":[..],"lufs":[..],"peak":[..]}
Word times are relative to the start of that line's wav (same layout as v12). "tts_text" = the exact Kokoro input per line.
Names: the vo keeps the DISPLAY spelling (Puskas, Ornstein, Le Bris ...); tools/tts_respell.py respells them for Kokoro only and speaks
answer letters in reveal/closer lines in a Whisper-verified form (proof table: QUIZ_HOOK.md section 7). story.voice.respell {display: tts}
adds/overrides entries; story.voice.letter_roles overrides the roles that get the letter form (default reveal, closer).
Reveal wording: a reveal vo that starts "It's X" is spoken AND displayed as "The answer is X" (a bare "It's B" is mis-heard by Whisper);
the reworded text is stored in <id>.json "display_vo"[i] so build13 captions/.srt match the voice. story.voice.reveal_wording=false
keeps the original wording.

Luxury-storytelling treatment (all deterministic, no model calls besides Kokoro + the Whisper timing pass):
  * speed ~1.0 (0.98-1.02 band) instead of v12's 1.04
  * every sentence is synthesised on its own and joined with a real pause (. 0.30 s, ? 0.34 s, ! 0.28 s,
    explicit beat marker `|` in the vo text = 0.55 s) so the rhythm is natural and controlled
  * EQ: high-pass 75 Hz, +2 dB low shelf @ 140 Hz (warmth), +2 dB presence @ 3.2 kHz, -2.5 dB @ 7.2 kHz (gentle de-ess)
  * light compression (2.2:1), then two-pass loudnorm to -16 LUFS / TP -1.5 dBTP (linear) per line
Offline only: HF_HUB_OFFLINE=1 is forced, so a voice that is not already in the local cache is skipped, never downloaded.
"""
import json, math, os, re, subprocess, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import tts_respell as TR          # TTS-only respellings + answer-letter forms (display text stays in the story / captions / .srt)
DEFAULT_VOICE = "bm_lewis"      # chosen by the --compare metrics (v13/work/_asm_test/voice_test/voice_compare.json); bm_george stays selectable via story.voice.name or --voice
DEFAULT_SPEED = 1.0
TEST_SENTENCE = ("Last night he scored twice, then walked out of the stadium without a word. "
                 "The bookmakers shortened him within the hour, and nobody at the club would say why.")   # no numerals: keeps the ASR-based WER proxy fair
PAUSE = {".": 0.30, "?": 0.34, "!": 0.28, "|": 0.55}
SR_TTS = 24000
SR_OUT = 48000

# ------------------------------------------------------------------ text prep
def spoken(text):
    """Normalise the vo text for TTS. The script text is untouched elsewhere; build13 aligns the script tokens to the Whisper words."""
    t = text.replace("aboutfootball.uk", "about football dot U K")
    t = re.sub(r"([£€$])(\d+(?:\.\d+)?)\s?(bn|m)\b", lambda m: f"{m.group(2)} {'billion' if m.group(3) == 'bn' else 'million'} {dict(zip('£€$', ['pounds', 'euros', 'dollars']))[m.group(1)]}", t)
    t = re.sub(r"\bvs?\.?(?=\s+[A-Z])", "versus", t)
    t = t.replace("&", " and ")
    return re.sub(r"[ \t]+", " ", t).strip()


def split_sentences(t):
    """-> [(sentence, pause_after_s)]. '|' in the text is an explicit beat (0.55 s) after the sentence before it; the pause after the last sentence is dropped by the caller."""
    out = []
    blocks = [b.strip() for b in t.split("|")]
    for bi, blk in enumerate(blocks):
        sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", blk) if x.strip()]
        for si, snt in enumerate(sents):
            pause = PAUSE.get(snt[-1], PAUSE["."])
            if si == len(sents) - 1 and bi < len(blocks) - 1: pause = PAUSE["|"]
            out.append((snt, pause))
    return out


def trim_silence(x, sr, thr=0.006, keep=0.03):
    """Kokoro pads every sentence with its own silence; cut it so that the pauses we insert are the only pauses."""
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x
    k = int(keep * sr); return x[max(0, idx[0] - k):min(len(x), idx[-1] + k)]


# ------------------------------------------------------------------ audio helpers
def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def ffprobe_dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout)


def read_f32(path, sr, ch=1):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"])
    return np.frombuffer(raw, np.float32)


def ebur(path):
    """-> (integrated LUFS, true peak dBTP, sample peak linear)"""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)); tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    x = read_f32(path, 48000); return I, (float(tp.group(1)) if tp else None), float(np.abs(x).max())


CHAIN = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse,"
         "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse,"
         "highpass=f=75,bass=g=2:f=140:w=0.7,equalizer=f=3200:t=q:w=1.0:g=2,equalizer=f=7200:t=q:w=2.0:g=-2.5,"
         "acompressor=threshold=-21dB:ratio=2.2:attack=8:release=140:makeup=2")


def master_voice(raw_wav, out_wav, target=-16.0):
    """EQ + compression + two-pass loudnorm -> 48 kHz mono 24-bit wav. Returns (lufs, true_peak, sample_peak).
    If a peaky line cannot reach the target linearly under the -1.5 dBTP ceiling, a look-ahead limiter on the pre-stage is tightened step by step."""
    pre = out_wav + ".pre.wav"; best = None
    for lim in (None, 0.5, 0.38, 0.28, 0.2):
        chain = CHAIN + ("" if lim is None else f",alimiter=limit={lim}:attack=3:release=60:level=disabled")
        run(["ffmpeg", "-v", "error", "-y", "-i", raw_wav, "-af", chain, "-ar", str(SR_OUT), "-ac", "1", pre])
        m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", pre, "-af", f"loudnorm=I={target}:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
        mj = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
        ln = (f"loudnorm=I={target}:TP=-1.5:LRA=7:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}"
              f":measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true,alimiter=limit=0.93:level=disabled,aresample={SR_OUT}")
        run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", ln, "-ac", "1", "-c:a", "pcm_s24le", out_wav])
        best = ebur(out_wav)
        if abs(best[0] - target) <= 0.4: break
    os.remove(pre)
    return best


def pipeline_for(voice, cache):
    from kokoro import KPipeline
    lang = voice[0]                      # 'a' american, 'b' british
    if lang not in cache: cache[lang] = KPipeline(lang_code=lang)
    return cache[lang]


def tts_line(text, role=None, vcfg=None):
    """Story vo (display spelling) -> exact Kokoro input: spoken() normalisation, then the TTS-only respell map (tools/tts_respell.py),
    then the answer-letter form for reveal/closer lines. Captions/.srt never see this string."""
    vcfg = vcfg or {}
    return TR.tts_text(spoken(text), role=role, respell=vcfg.get("respell"), letters=(role in vcfg.get("letter_roles", TR.LETTER_ROLES)) if role else None)


def synth(pipe, text, voice, speed, role=None, vcfg=None):
    """Display text -> TTS text -> audio (see tts_line)."""
    return synth_plain(pipe, tts_line(text, role, vcfg), voice, speed)


def synth_plain(pipe, tts, voice, speed):
    """Sentence by sentence with real pauses (input is already TTS-ready). -> float32 24 kHz mono."""
    chunks = []
    sents = split_sentences(tts)
    for i, (s, pause) in enumerate(sents):
        segs = [np.asarray(a, np.float32) for _, _, a in pipe(s, voice=voice, speed=speed)]
        if not segs: continue
        x = trim_silence(np.concatenate(segs), SR_TTS)
        fi = int(0.004 * SR_TTS); x[:fi] *= np.linspace(0, 1, fi); x[-fi:] *= np.linspace(1, 0, fi)
        chunks.append(x)
        if i < len(sents) - 1: chunks.append(np.zeros(int(pause * SR_TTS), np.float32))
    return np.concatenate(chunks)


def write_raw(path, x):
    import soundfile as sf
    sf.write(path, x, SR_TTS)


_asr = None
def asr_words(path):
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel("small", device="cpu", compute_type="int8")
    a16 = read_f32(path, 16000)
    seg, _ = _asr.transcribe(a16, language="en", word_timestamps=True, beam_size=1)
    return [[w.word.strip(), round(w.start, 3), round(w.end, 3), round(float(w.probability), 3)] for sg in seg for w in sg.words]


# ------------------------------------------------------------------ story -> voice
def story_path(arg):
    if arg.endswith(".json") or os.sep in arg: return os.path.abspath(arg)
    return os.path.join(HERE, "stories", arg + ".json")


def do_story(arg, voice_dir, voice_opt, speed_opt):
    st = json.load(open(story_path(arg))); sid = st["id"]; os.makedirs(voice_dir, exist_ok=True)
    vcfg = st.get("voice", {}) or {}
    voice = voice_opt or vcfg.get("name") or DEFAULT_VOICE; speed = speed_opt or vcfg.get("speed") or DEFAULT_SPEED
    cache = {}; pipe = pipeline_for(voice, cache)
    res = {"voice": voice, "speed": speed, "durs": [], "words": [], "text": [], "tts_text": [], "lufs": [], "peak": [], "tpeak": [], "respell_map": "tools/tts_respell.py",
           "display_vo": []}            # display_vo[i] = reworded display vo (reveal "It's X" -> "The answer is X") or None; build13 uses it
    for i, ln in enumerate(st["lines"], 1):
        raw = f"{voice_dir}/{sid}_{i}_raw.wav"; out = f"{voice_dir}/{sid}_{i}.wav"
        sp = float(ln.get("speed", speed))
        if not str(ln.get("vo", "")).strip():          # silent line (quiz think-time): exact hold_s of digital silence, 48 kHz mono 24-bit
            hold = float(ln.get("hold_s", 2.5))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono", "-t", f"{hold:.3f}", "-c:a", "pcm_s24le", out], check=True)
            res["durs"].append(round(hold, 3)); res["lufs"].append(None); res["peak"].append(0.0); res["tpeak"].append(None)
            res["words"].append([]); res["text"].append(""); res["tts_text"].append(""); res["display_vo"].append(None); continue
        vo = TR.reveal_wording(ln["vo"], ln.get("role")) if vcfg.get("reveal_wording", True) else ln["vo"]
        res["display_vo"].append(vo if vo != ln["vo"] else None)
        tts = tts_line(vo, ln.get("role"), vcfg)
        write_raw(raw, synth_plain(pipe, tts, voice, sp))
        lufs, tp, pk = master_voice(raw, out); os.remove(raw)
        res["durs"].append(round(ffprobe_dur(out), 3)); res["lufs"].append(round(lufs, 2)); res["tpeak"].append(tp); res["peak"].append(round(pk, 4))
        res["words"].append(asr_words(out)); res["text"].append(spoken(vo)); res["tts_text"].append(tts)
        if pk > 0.97: print(f"  WARNING line {i}: sample peak {pk:.3f}")
    json.dump(res, open(f"{voice_dir}/{sid}.json", "w"), ensure_ascii=False)
    print(sid, voice, f"speed {speed}", f"{sum(res['durs']):.1f}s speech", res["durs"], "LUFS", res["lufs"], "peaks", res["peak"], flush=True)


# ------------------------------------------------------------------ voice comparison (metrics only - nobody here can listen)
def f0_median(x, sr):
    """Median F0 of voiced frames via normalised autocorrelation, 70-300 Hz."""
    n = int(0.04 * sr); hop = int(0.02 * sr); lo = int(sr / 300); hi = int(sr / 70); f0s = []
    for s in range(0, len(x) - n, hop):
        w = x[s:s + n] * np.hanning(n)
        if np.sqrt(np.mean(w ** 2)) < 0.01: continue
        ac = np.correlate(w, w, "full")[n - 1:]; ac /= ac[0] + 1e-12
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.55: f0s.append(sr / k)
    return float(np.median(f0s)) if f0s else float("nan")


def band_db(x, sr, f1, f2):
    sp = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr)
    return 10 * math.log10(sp[(fr >= f1) & (fr < f2)].sum() + 1e-12)


def metrics(path, text):
    x = read_f32(path, SR_OUT); dur = len(x) / SR_OUT
    aw = asr_words(path); W = [w[0] for w in aw]; P = [w[3] for w in aw]
    ref = re.sub(r"[^a-z0-9 ]", "", spoken(text).lower().replace("-", " ")).split(); hyp = re.sub(r"[^a-z0-9 ]", "", " ".join(W).lower().replace("-", " ")).split()
    # word error rate (Levenshtein on words)
    d = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev = d[:]; d[0] = i
        for j, h in enumerate(hyp, 1): d[j] = min(prev[j] + 1, d[j - 1] + 1, prev[j - 1] + (r != h))
    wer = d[-1] / max(1, len(ref))
    fr = int(0.3 * SR_OUT); st = [20 * math.log10(np.sqrt(np.mean(x[s:s + fr] ** 2)) + 1e-9) for s in range(0, len(x) - fr, fr // 2)]
    st = [v for v in st if v > -45]
    low = band_db(x, SR_OUT, 100, 400); pres = band_db(x, SR_OUT, 2000, 5000); hf = band_db(x, SR_OUT, 5000, 10000); tot = band_db(x, SR_OUT, 50, 12000)
    sp = np.abs(np.fft.rfft(x * np.hanning(len(x)))); fq = np.fft.rfftfreq(len(x), 1 / SR_OUT)
    return {"dur_s": round(dur, 2), "chars_per_s": round(len(text) / dur, 1), "f0_median_hz": round(f0_median(x, SR_OUT), 1),
            "centroid_hz": round(float((sp * fq).sum() / sp.sum()), 0), "low400_db": round(low - tot, 1), "presence_db": round(pres - tot, 1),
            "presence_minus_low_db": round(pres - low, 1), "sibilant_hf_db": round(hf - tot, 1),
            "loudness_std_db": round(float(np.std(st)), 2), "wer": round(wer, 3), "asr_mean_prob": round(float(np.mean(P)), 3)}


def score(m):
    """Transparent score, higher = better, built only from measurable proxies for 'warm, steady, intelligible, not sibilant'."""
    s = 0.0
    s -= 10.0 * m["wer"]                                   # intelligibility (a mis-heard word is a hard penalty)
    s += 2.0 * (m["asr_mean_prob"] - 0.9)                  # ASR confidence
    s -= 0.04 * abs(m["f0_median_hz"] - 105)               # warm male register ~105 Hz
    s -= 0.12 * abs(m["presence_minus_low_db"] + 9)        # balanced: presence about 9 dB below the 100-400 Hz body
    s -= 0.05 * max(0, m["sibilant_hf_db"] + 22)           # penalise strong 5-10 kHz energy
    s -= 0.4 * max(0, m["loudness_std_db"] - 3.0)          # steady delivery
    s -= 0.5 * abs(m["chars_per_s"] - 14.5) / 14.5         # ~storytelling pace
    return round(s, 3)


def do_compare(out_dir):
    os.makedirs(out_dir, exist_ok=True); cache = {}; res = {}
    cands = ["bm_george", "bm_lewis", "am_michael", "bm_fable"]
    vdir = [p for p in (os.path.expanduser("~/.cache/huggingface/hub/models--hexgrad--Kokoro-82M/snapshots"),) if os.path.isdir(p)]
    have = set()
    for sn in os.listdir(vdir[0]) if vdir else []:
        d = os.path.join(vdir[0], sn, "voices")
        if os.path.isdir(d): have |= {f[:-3] for f in os.listdir(d) if f.endswith(".pt")}
    for v in cands:
        if v not in have: res[v] = {"skipped": "voice pack not in the local HF cache; offline mode, not downloaded"}; print(v, "SKIPPED (not cached)"); continue
        pipe = pipeline_for(v, cache); raw = f"{out_dir}/test_{v}_raw.wav"; out = f"{out_dir}/test_{v}.wav"
        write_raw(raw, synth_plain(pipe, spoken(TEST_SENTENCE), v, 1.0)); lufs, tp, pk = master_voice(raw, out); os.remove(raw)
        m = metrics(out, TEST_SENTENCE); m["lufs"] = round(lufs, 2); m["sample_peak"] = round(pk, 3); m["score"] = score(m); res[v] = m; print(v, m, flush=True)
    ok = {k: v for k, v in res.items() if "score" in v}; best = max(ok, key=lambda k: ok[k]["score"]) if ok else None
    res["_choice"] = {"best_by_metric": best, "note": "Chosen from spectral/level/ASR metrics only; nobody could listen. Metrics are proxies (warmth, balance, steadiness, intelligibility) - a human ear check is still recommended.",
                      "weights": "see score() in voice13.py", "test_sentence": TEST_SENTENCE}
    json.dump(res, open(f"{out_dir}/voice_compare.json", "w"), indent=1); print("best by metric:", best)


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(name, default=None):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return default
    vd = opt("--voice-dir", os.path.join(HERE, "voice")); vo = opt("--voice"); sp = opt("--speed"); od = opt("--out", os.path.join(HERE, "work", "_asm_test", "voice_test"))
    if "--compare" in a: do_compare(od)
    else:
        for arg in a: do_story(arg, vd, vo, float(sp) if sp else None)
