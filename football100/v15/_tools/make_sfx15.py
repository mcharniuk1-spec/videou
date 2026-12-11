#!/usr/bin/env python3
"""make_sfx15.py - synthesise the v15 UI-only SFX with numpy (no third-party recordings, so no licence beyond this repo).

  python3 v15/_tools/make_sfx15.py          -> v15/_tools/sfx/{ui_tick,mech_roll,split_flap,clock_tick,stamp_thud,riser_short}.wav

All files: 48 kHz mono 24-bit, peak normalised to -3 dBFS, deterministic (fixed seeds). They are graphics-interface sounds
(SFX_LIBRARY rule 1: "our own graphics' UI sound") plus one synth riser and one synth thud; football foley stays real recordings (Mixkit).
"""
from __future__ import annotations
import math, subprocess, sys
from pathlib import Path
import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parent / "sfx"


def env_exp(n, tau_s):
    return np.exp(-np.arange(n) / (tau_s * SR))


def bp_noise(n, lo, hi, rng):
    from scipy.signal import butter, sosfilt
    x = rng.standard_normal(n)
    return sosfilt(butter(4, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def click(rng, f0=3200.0, dur=0.035, tau=0.006, noise=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    tone = np.sin(2 * math.pi * f0 * t) * env_exp(n, tau)
    nz = bp_noise(n, 1800, 9000, rng) * env_exp(n, tau * 0.5) * noise
    return tone + nz


def ui_tick(rng):
    x = click(rng, 3400, 0.05, 0.005, 0.35)
    return np.concatenate([np.zeros(int(0.002 * SR)), x])


def clock_tick(rng):
    a = click(rng, 2100, 0.06, 0.008, 0.6) + 0.5 * click(rng, 5200, 0.06, 0.003, 0.2)
    return a


def mech_roll(rng, dur=1.1):
    """odometer drum roll: a run of detent clicks accelerating then slowing (matches the 1.1 s roll of Odometer.tsx) + low gear hum."""
    n = int(dur * SR); x = np.zeros(n)
    # click times: density follows the cubicInOut velocity of the roll
    t = 0.0; times = []
    while t < dur:
        p = t / dur; v = 6 * p * (1 - p) + 0.08          # derivative-shape of cubicInOut-ish
        times.append(t); t += 0.012 / v
    for i, tt in enumerate(times):
        c = click(rng, 2600 + 400 * rng.random(), 0.03, 0.004, 0.8) * (0.55 + 0.45 * rng.random())
        i0 = int(tt * SR); j = min(n, i0 + len(c)); x[i0:j] += c[:j - i0]
    hum = bp_noise(n, 90, 400, rng) * 0.25 * np.sin(np.linspace(0, math.pi, n))
    final = click(rng, 1500, 0.08, 0.02, 1.0) * 1.6                 # the lock-in clunk at the end
    out = np.concatenate([x + hum, np.zeros(int(0.1 * SR))]); k = int((dur - 0.02) * SR); out[k:k + len(final)] += final[:len(out) - k]
    return out


def split_flap(rng, dur=0.7):
    n = int(dur * SR); x = np.zeros(n); t = 0.0
    while t < dur - 0.04:
        c = bp_noise(int(0.02 * SR), 1200, 6000, rng) * env_exp(int(0.02 * SR), 0.004)
        i0 = int(t * SR); x[i0:i0 + len(c)] += c * (0.6 + 0.4 * rng.random()); t += 0.028 + 0.01 * rng.random()
    x *= np.linspace(1, 0.6, n)
    return x


def stamp_thud(rng):
    n = int(0.45 * SR); t = np.arange(n) / SR
    body = np.sin(2 * math.pi * (95 * t - 30 * t * t)) * env_exp(n, 0.06)
    slap = bp_noise(n, 600, 5000, rng) * env_exp(n, 0.012) * 0.7
    return body + slap


def riser_short(rng, dur=1.4):
    n = int(dur * SR); t = np.arange(n) / SR; p = t / dur
    nz = bp_noise(n, 400, 9000, rng) * (p ** 2.2)
    f = 180 + 900 * p ** 2; tone = np.sin(2 * math.pi * np.cumsum(f) / SR) * (p ** 2) * 0.35
    x = nz + tone; x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return x


def write(name, x):
    x = x / (np.abs(x).max() + 1e-12) * 10 ** (-3 / 20)
    fi = int(0.001 * SR); x[:fi] *= np.linspace(0, 1, fi)
    OUT.mkdir(parents=True, exist_ok=True); p = OUT / f"{name}.wav"
    raw = (x.astype("<f4")).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", str(p)], input=raw, check=True)
    print(f"{p}  {len(x) / SR:.2f}s")


def main():
    gens = {"ui_tick": ui_tick, "clock_tick": clock_tick, "mech_roll": mech_roll, "split_flap": split_flap, "stamp_thud": stamp_thud, "riser_short": riser_short}
    for i, (k, f) in enumerate(gens.items()):
        write(k, f(np.random.default_rng(1500 + i)))


if __name__ == "__main__":
    sys.exit(main())
