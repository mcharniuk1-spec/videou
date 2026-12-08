#!/usr/bin/env python3
"""Switch the 33 ElevenLabs scripts to the free Kokoro bm_george voice. Backs everything up first (originals are never deleted).
  prep_revoice.py  -> scripts.bak_el/NNN.json, v7/bak_el/{asr,timing,work_voice}/..., scripts/NNN.json gets voice=kokoro, voice_prev=EL_x"""
import glob, json, os, shutil
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f"{H}/scripts.bak_el", exist_ok=True)
for d in ("asr", "timing", "work_voice"): os.makedirs(f"{H}/v7/bak_el/{d}", exist_ok=True)
done = []
for f in sorted(glob.glob(f"{H}/scripts/[0-9][0-9][0-9].json")):
    j = json.load(open(f)); k = f"{j['no']:03d}"
    if not j["voice"].startswith("EL"): continue
    b = f"{H}/scripts.bak_el/{k}.json"
    if not os.path.exists(b): shutil.copy2(f, b)
    for src, dst in ((f"{H}/v2/asr/{k}.json", f"{H}/v7/bak_el/asr/{k}.json"), (f"{H}/v2/timing/{k}.json", f"{H}/v7/bak_el/timing/{k}.json"), (f"{H}/v2/work/{k}/voice.wav", f"{H}/v7/bak_el/work_voice/{k}.wav")):
        if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)
        if os.path.exists(src): os.remove(src)
    j["voice_prev"] = j["voice"]; j["voice"] = "kokoro"; json.dump(j, open(f, "w"), indent=1, ensure_ascii=False); done.append(k)
print(len(done), done)
