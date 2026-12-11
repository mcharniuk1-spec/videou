#!/usr/bin/env python3
"""qc_audio.py - independent audio QC for a v15 build (measures the stems and the final files; does not trust mix.json).

  python3 v15/_tools/qc_audio.py <work dir> [--master path.mp4] [--json out.json]

Reads <work>/stems/{voice,music,sfx}.wav (pre-loudnorm; loudnorm is a linear gain, so ratios hold), <work>/mix.wav and, if given or
found next to <work>/out, the master mp4. Targets (v15/AUDIO_SPEC.md):
  music vs voice under speech  -14 dB +-1.5   (RMS in 10 ms frames where the voice is active, music in the same frames)
  music vs voice in pauses      -8 dB +-2.5   (gaps >= 0.3 s away from the fades; skipped if < 0.5 s of pauses)
  SFX peak                     <= VO peak - 6 dB (per cue window and overall)
  SFX never masks speech        SFX RMS <= speech RMS level - 10 dB in every 100 ms window where the voice is active
  loudness                     -14 LUFS +-1, true peak <= -1.5 dBTP (+0.1 tolerance) on mix.wav and on the master
  voice clarity                 speech-band (1-4 kHz) voice/music ratio >= 14 dB under speech
Exit code 0 = PASS, 1 = FAIL (flags printed).
"""
from __future__ import annotations
import argparse, json, math, re, subprocess, sys
from pathlib import Path
import numpy as np

SR = 48000


def load(path, ch=1):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, ch)[:, 0].astype(np.float64) if ch == 1 else np.frombuffer(raw, np.float32).reshape(-1, ch)


def ebur(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = e[e.rfind("Summary:"):]
    g = lambda pat: (float(m.group(1)) if (m := re.search(pat, tail)) else None)
    return {"I": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+(-?[\d.]+) LU"), "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def frames_rms(x, hop):
    F = len(x) // hop
    return np.sqrt((x[:F * hop].reshape(F, hop) ** 2).mean(1)) + 1e-12


def band(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def db(a, b): return round(20 * math.log10(a / b), 2)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("work"); ap.add_argument("--master"); ap.add_argument("--json")
    ap.add_argument("--speech-db", type=float, default=-14.0); ap.add_argument("--pause-db", type=float, default=-8.0)
    a = ap.parse_args(); W = Path(a.work)
    vo, mu, sx = (load(W / "stems" / f"{k}.wav") for k in ("voice", "music", "sfx"))
    n = min(len(vo), len(mu), len(sx)); vo, mu, sx = vo[:n], mu[:n], sx[:n]
    hop = SR // 100; v = frames_rms(vo, hop); m = frames_rms(mu, hop); s = frames_rms(sx, hop); F = len(v)
    vref = np.sqrt(np.mean(v[v > 10 ** (-40 / 20)] ** 2))
    speech = v > vref * 10 ** (-20 / 20)                      # voice frames within 20 dB of the voice RMS
    zone = np.zeros(F, bool); zone[60:F - 200] = True           # away from the music fade-in / fade-out
    # pauses: runs of non-speech >= 0.3 s, trimmed 0.1 s at each side (duck release)
    pause = np.zeros(F, bool); i = 0
    while i < F:
        if not speech[i]:
            j = i
            while j < F and not speech[j]: j += 1
            if j - i >= 30: pause[i + 10:j - 5] = True
            i = j
        else: i += 1
    sp = speech & zone; ps = pause & zone
    r = {"work": str(W), "duration_s": round(n / SR, 2)}
    r["voice_rms_dbfs"] = round(20 * math.log10(vref), 2)
    r["music_vs_voice_speech_db"] = db(np.sqrt(np.mean(m[sp] ** 2)), np.sqrt(np.mean(v[sp] ** 2))) if sp.sum() > 50 else None
    r["music_vs_voice_speech_p90_db"] = round(float(np.percentile(20 * np.log10(m[sp] / vref), 90)), 2) if sp.sum() > 50 else None
    r["music_vs_voice_pauses_db"] = db(np.sqrt(np.mean(m[ps] ** 2)), vref) if ps.sum() >= 50 else None
    r["pause_seconds_measured"] = round(ps.sum() / 100, 2)
    r["music_share_of_voice_pct_speech"] = round(100 * 10 ** (r["music_vs_voice_speech_db"] / 20), 1) if r["music_vs_voice_speech_db"] is not None else None
    # speech-band clarity
    vb, mb = band(vo, 1000, 4000), band(mu, 1000, 4000)
    vbf, mbf = frames_rms(vb, hop)[:F], frames_rms(mb, hop)[:F]
    r["speech_band_voice_over_music_db"] = db(np.sqrt(np.mean(vbf[sp] ** 2)), np.sqrt(np.mean(mbf[sp] ** 2))) if sp.sum() > 50 else None
    # SFX
    vpk = float(np.abs(vo).max()); spk = float(np.abs(sx).max())
    r["sfx_peak_vs_vo_peak_db"] = db(spk, vpk) if spk > 1e-6 else None
    act = s > 10 ** (-60 / 20); cues = []; i = 0
    while i < F:
        if act[i]:
            j = i
            while j < F and (act[j] or (j + 15 < F and act[j:j + 15].any())): j += 1
            seg = sx[i * hop:j * hop]; cues.append({"t0": round(i / 100, 2), "t1": round(j / 100, 2), "peak_vs_vo_peak_db": db(np.abs(seg).max() + 1e-12, vpk)})
            i = j
        else: i += 1
    r["sfx_cues"] = cues
    w = 10; Fw = F // w; vw = np.sqrt((v[:Fw * w] ** 2).reshape(Fw, w).mean(1)); sw = np.sqrt((s[:Fw * w] ** 2).reshape(Fw, w).mean(1))
    both = (vw > vref * 10 ** (-20 / 20)) & (sw > 10 ** (-60 / 20))
    r["sfx_over_speech_worst_db"] = round(float(np.max(20 * np.log10(sw[both] / vref))), 2) if both.any() else None          # vs the speech level
    r["sfx_over_local_voice_worst_db"] = round(float(np.max(20 * np.log10(sw[both] / vw[both]))), 2) if both.any() else None  # info only (word onsets)
    # loudness
    r["mix"] = ebur(W / "mix.wav")
    master = Path(a.master) if a.master else None
    if master is None:
        c = sorted((W / "out").glob("*-v15.mp4")) if (W / "out").exists() else []
        master = c[0] if c else None
    if master and master.exists(): r["master"] = {"path": str(master), **ebur(master)}
    # flags
    fl = []
    if r["music_vs_voice_speech_db"] is None or abs(r["music_vs_voice_speech_db"] - a.speech_db) > 1.5: fl.append(f"music under speech {r['music_vs_voice_speech_db']} dB (target {a.speech_db} +-1.5)")
    if r["music_vs_voice_pauses_db"] is not None and abs(r["music_vs_voice_pauses_db"] - a.pause_db) > 2.5: fl.append(f"music in pauses {r['music_vs_voice_pauses_db']} dB (target {a.pause_db} +-2.5)")
    if r["speech_band_voice_over_music_db"] is not None and r["speech_band_voice_over_music_db"] < 14: fl.append(f"speech band voice/music only {r['speech_band_voice_over_music_db']} dB (< 14)")
    if r["sfx_peak_vs_vo_peak_db"] is not None and r["sfx_peak_vs_vo_peak_db"] > -6.0 + 0.05: fl.append(f"SFX peak {r['sfx_peak_vs_vo_peak_db']} dB vs VO peak (> -6)")
    if r["sfx_over_speech_worst_db"] is not None and r["sfx_over_speech_worst_db"] > -10: fl.append(f"an SFX is only {r['sfx_over_speech_worst_db']} dB under the voice in a speech window (> -10)")
    for k in ("mix", "master"):
        if k in r:
            I, TP = r[k]["I"], r[k]["TP"]
            if I is None or abs(I + 14) > 1.0: fl.append(f"{k} integrated {I} LUFS (target -14 +-1)")
            if TP is None or TP > -1.4: fl.append(f"{k} true peak {TP} dBTP (target <= -1.5)")
    r["flags"] = fl; r["pass"] = not fl
    out = json.dumps(r, indent=1)
    if a.json: Path(a.json).write_text(out)
    print(out)
    print("AUDIO QC:", "PASS" if r["pass"] else "FAIL")
    return 0 if r["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
