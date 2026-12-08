#!/usr/bin/env python3
"""Tempo and beat times of every track in v8/music -> v9/beats.json (numpy/scipy only: spectral flux + autocorrelation + phase fit)."""
import glob, json, os, subprocess, numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 22050; HOP = 256; out = {}
for f in sorted(glob.glob(f"{H}/v8/music/*.mp3")):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32)
    n = 1024; fr = np.lib.stride_tricks.sliding_window_view(x, n)[::HOP] * np.hanning(n).astype(np.float32)
    mag = np.log1p(10 * np.abs(np.fft.rfft(fr, axis=1))); flux = np.maximum(np.diff(mag, axis=0), 0).sum(1); flux = np.concatenate([[0], flux])
    flux -= np.convolve(flux, np.ones(43) / 43, "same"); flux = np.maximum(flux, 0); fps = SR / HOP
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    lags = np.arange(int(fps * 60 / 180), int(fps * 60 / 85) + 2)
    sc = np.array([ac[l] + 0.5 * ac[2 * l] + 0.25 * ac[4 * l] for l in lags]); l0 = lags[sc.argmax()]
    best = (0, 0, 0)
    for per in np.arange(l0 - 1.0, l0 + 1.001, 0.02):
        for ph in np.arange(0, per, 1.0):
            idx = (ph + per * np.arange(int((len(flux) - ph - 1) / per))).astype(int); v = flux[idx].mean()
            if v > best[0]: best = (v, per, ph)
    v, per, ph = best; T = len(x) / SR
    beats = [(ph + per * k) / fps + n / 2 / SR for k in range(int((len(flux) - ph - 1) / per))]
    rms = np.array([np.sqrt((x[i:i + SR] ** 2).mean() + 1e-12) for i in range(0, len(x) - SR, SR)]); db = 20 * np.log10(rms)
    loud = np.median(db); start = next((i for i in range(len(db) - 4) if (db[i:i + 4] > loud - 1.5).all()), 0)
    name = os.path.basename(f)[:-4]
    out[name] = {"bpm": round(60 * fps / per, 1), "period": round(per / fps, 5), "pulse_strength": round(float(v / (flux.mean() + 1e-9)), 2), "energy_start_s": start, "dur": round(T, 1), "beats": [round(b, 3) for b in beats]}
    print(name, out[name]["bpm"], "bpm, pulse", out[name]["pulse_strength"], "| full energy from", start, "s")
json.dump(out, open(f"{H}/v9/beats.json", "w"))
