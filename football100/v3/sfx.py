#!/usr/bin/env python3
"""Synthesise bright, melodic sound effects (original, no licence issues) into v3/sfx/*.wav (44.1 kHz stereo)."""
import os, numpy as np, wave
SR = 44100; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx"); os.makedirs(D, exist_ok=True)
def t(d): return np.arange(int(SR * d)) / SR
def bell(f, d=1.0, vol=1.0):
    x = t(d); y = np.zeros_like(x)
    for r, a, dec in ((1, 1.0, 5.0), (2.0, 0.45, 7.0), (2.76, 0.35, 9.0), (4.1, 0.2, 12.0), (5.4, 0.12, 15.0)): y += a * np.sin(2 * np.pi * f * r * x) * np.exp(-dec * x)
    y *= np.minimum(1, x / 0.003); return y * vol
def mar(f, d=0.5, vol=1.0):  # marimba-like
    x = t(d); y = np.sin(2 * np.pi * f * x) * np.exp(-9 * x) + 0.4 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-25 * x)
    y *= np.minimum(1, x / 0.002); return y * vol
def place(parts, total):
    y = np.zeros(int(SR * total))
    for off, s in parts:
        i = int(off * SR); n = min(len(s), len(y) - i); y[i:i + n] += s[:n]
    return y
def save(name, y):
    y = y / (np.abs(y).max() + 1e-9) * 0.9; fade = int(0.01 * SR); y[-fade:] *= np.linspace(1, 0, fade)
    s = np.stack([y, y], 1); s = (s * 32767).astype("<i2")
    with wave.open(f"{D}/{name}.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s.tobytes())
N = {"C5": 523.25, "E5": 659.25, "G5": 783.99, "A5": 880.0, "B5": 987.77, "C6": 1046.5, "D6": 1174.7, "E6": 1318.5, "G6": 1568.0, "C7": 2093.0}
save("ding", bell(N["E6"], 0.9))
save("dingdong", place([(0, bell(N["G6"], 0.7)), (0.16, bell(N["E6"], 0.9))], 1.1))
save("chime_up", place([(i * 0.07, bell(N[n], 0.9, 0.9)) for i, n in enumerate(["C6", "E6", "G6", "C7"])], 1.2))
save("coin", place([(0, bell(N["B5"], 0.25)), (0.07, bell(N["E6"], 0.8))], 0.9))
save("marimba", place([(0, mar(N["G5"], 0.4)), (0.09, mar(N["C6"], 0.5))], 0.7))
x = t(0.14); save("pop", np.sin(2 * np.pi * (900 * np.exp(-14 * x) + 300) * x) * np.exp(-22 * x))
x = t(0.35); save("boing", np.sin(2 * np.pi * np.cumsum(300 + 500 * np.sin(np.pi * x / 0.35)) / SR) * np.exp(-4 * x))
save("sparkle", place([(i * 0.05, bell(N[n], 0.5, 0.7)) for i, n in enumerate(["E6", "G6", "D6", "C7", "G6"])], 0.9))
x = t(0.5); thud = np.sin(2 * np.pi * (70 * np.exp(-6 * x) + 45) * x) * np.exp(-7 * x); save("thud", thud)
print("sfx ok", sorted(os.listdir(D)))
# --- soft set (v4): gentle, low, no alarm-like bells
def pad(freqs, d, att, vol=1.0):
    x = t(d); y = sum(np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2 * x) for f in freqs)
    env = np.minimum(1, x / att) * np.exp(-1.6 * np.maximum(0, x - att)); return y * env * vol
save("swell", pad([196.0, 293.66, 392.0], 1.6, 0.7))
save("soft_chime", place([(0, bell(523.25, 1.6, 0.6)), (0.25, bell(783.99, 1.8, 0.5))], 2.2))
print("soft ok")
# --- soft topic set (v5): warm, low, pentatonic, short; one per scene type
def pluck(f, d=0.9, vol=1.0):
    x = t(d); y = (np.sin(2*np.pi*f*x) + 0.25*np.sin(2*np.pi*f*2*x)) * np.exp(-4.5*x); y *= np.minimum(1, x/0.01); return y*vol
def air(d=1.2, lo=300, hi=1500):
    rng = np.random.default_rng(7); x = t(d); n = rng.standard_normal(len(x)); k = np.ones(40)/40; n = np.convolve(n, k, "same")
    env = np.sin(np.pi*np.minimum(1, x/d))**2; return n*env*0.6
N2 = {"C4": 261.6, "D4": 293.7, "E4": 329.6, "G4": 392.0, "A4": 440.0, "C5": 523.25, "E5": 659.25, "G5": 783.99}
save("s_hook", pad([130.8, 196.0, 261.6], 1.8, 0.9) + 0.4*air(1.8)[:int(1.8*SR)])                                   # low rise: attention
save("s_news", place([(0, pluck(N2["G4"], 1.0)), (0.22, pluck(N2["C5"], 1.2, 0.8))], 1.6))             # two soft notes: new info
save("s_story", place([(i*0.18, pluck(N2[n], 1.0, 0.8)) for i, n in enumerate(["C4", "E4", "G4"])], 1.6))  # warm arpeggio: story
save("s_flash", place([(0, pluck(N2["E4"], 1.0)), (0.3, pluck(N2["D4"], 1.2, 0.8))], 1.7) + 0.25*np.pad(air(1.5),(0,int(0.2*SR))))  # falling pair: flashback
save("s_ask", place([(0, pluck(N2["A4"], 0.9)), (0.3, pluck(N2["E5"], 1.3, 0.9))], 1.8))               # rising open interval: question
save("s_vote", place([(0, pluck(N2["G4"], 0.5)), (0.14, pluck(N2["G4"], 0.5)), (0.34, pluck(N2["C5"], 1.0))], 1.6))  # tap tap done
save("s_num", place([(0, mar(N2["C5"], 0.6, 0.8)), (0.12, mar(N2["G5"], 0.8, 0.7))], 1.0))            # soft marimba: numbers
save("s_end", place([(0, bell(N2["C5"], 2.0, 0.5)), (0.3, bell(N2["G5"], 2.2, 0.4))], 2.6))            # warm resolve
print("topic ok")
