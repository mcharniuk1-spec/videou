"""Kokoro narration for v12. Run with the kokoro venv:
  ../video_build/kvenv/bin/python v12/voice12.py v12/stories/NAME.json
Writes v12/voice/NAME_<i>.wav (44.1 kHz mono, trimmed, -16 LUFS) and v12/voice/NAME.json with durations."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

H = os.path.dirname(os.path.abspath(__file__)); OUT = f"{H}/voice"; os.makedirs(OUT, exist_ok=True)
pipe = KPipeline(lang_code="b")
from faster_whisper import WhisperModel
asr = WhisperModel("small", device="cpu", compute_type="int8")
for path in sys.argv[1:]:
    sys.path.insert(0, H); from stories import STORIES; j = STORIES[path]; name = j["name"]; voice = j.get("voice", "bm_george"); speed = j.get("speed", 1.04); durs = []; words = []
    for i, ln in enumerate(j["lines"], 1):
        raw = f"{OUT}/{name}_{i}_raw.wav"; out = f"{OUT}/{name}_{i}.wav"
        txt = ln["vo"].replace("aboutfootball.uk", "about football dot U K")
        a = [x for _, _, x in pipe(txt, voice=voice, speed=ln.get("speed", speed))]
        sf.write(raw, np.concatenate(a), 24000)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        "silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,"
                        "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=6,aresample=44100", "-ac", "1", out], check=True)
        os.remove(raw)
        durs.append(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out])), 3))
        a16 = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", out, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32)
        seg, _ = asr.transcribe(a16, language="en", word_timestamps=True, beam_size=1)
        words.append([[w.word.strip(), round(w.start, 3), round(w.end, 3)] for sg in seg for w in sg.words])
    json.dump({"durs": durs, "words": words}, open(f"{OUT}/{name}.json", "w")); print(name, round(sum(durs), 1), "s", durs)
