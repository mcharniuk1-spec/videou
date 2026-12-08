#!/usr/bin/env python3
"""Make the local football score, cue accents and voice mix."""

from pathlib import Path
import subprocess

import numpy as np
import soundfile as sf

HOME = Path(__file__).resolve().parent
RATE = 44_100
DURATION = 33.5
rng = np.random.default_rng(173)


def synth(duration, frequency, decay, sweep=0.0):
    t = np.arange(round(RATE * duration)) / RATE
    phase = 2 * np.pi * (frequency * t + sweep * t * t / 2)
    envelope = (1 - np.exp(-1000 * t)) * np.exp(-decay * t)
    return np.sin(phase) * envelope


def percussion(duration, decay):
    breath = rng.normal(0, .35, round(RATE * duration))
    t = np.arange(len(breath)) / RATE
    return np.convolve(breath, np.array([.22, .36, .29, .13]), mode='same') * np.exp(-decay * t)


def place(mix, wave, start, level, pan=0.0):
    first = round(start * RATE)
    if first >= len(mix):
        return
    wave = wave[:len(mix) - first]
    gains = np.array([1 - pan, 1 + pan]) * level
    mix[first:first + len(wave)] += wave[:, None] * gains


def main():
    samples = round(RATE * DURATION)
    music = np.zeros((samples, 2))
    effects = np.zeros_like(music)
    beat = 60 / 112
    bass = (103.83, 103.83, 130.81, 92.5)
    for i in range(63):
        start = i * beat
        if i % 4 in (0, 2):
            place(music, synth(.24, 58, 18, -57), start, .045)
        if i % 4 in (1, 3):
            place(music, percussion(.12, 38), start + .008, .041, .17)
        place(music, percussion(.06, 68), start + beat / 2, .019, -.17)
        f0 = bass[(i // 8) % len(bass)]
        place(music, synth(.34, f0, 10), start + beat * .17, .027, -.09)
        if i % 4 in (1, 2):
            place(music, synth(.43, f0 * 3, 10), start + beat * .66, .018, .2)
    for cue in (2.84, 5.2, 27.02):
        place(effects, synth(.12, 446, 42, -450), cue, .085, .13)
    place(effects, synth(.32, 113, 15, -90), 18.15, .16)
    place(effects, percussion(.19, 17), 18.15, .22)
    place(effects, synth(.25, 82, 27, -65), 29.1, .10)
    t = np.arange(samples) / RATE
    music *= np.interp(t, [0, .45, 16.8, 17.45, 18.05, 20.25, 31.9, 33.48],
                      [.7, 1, 1, .36, .28, 1, 1, 0])[:, None]
    parts = HOME / 'media'
    sf.write(parts / 'music-112bpm.wav', music, RATE)
    sf.write(parts / 'original-football-effects.wav', effects, RATE)
    sf.write(parts / 'music-and-effects.wav', music + effects, RATE)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HOME / '173-voice.wav'), '-i',
                    str(parts / 'music-and-effects.wav'), '-filter_complex',
                    '[0:a]apad=whole_dur=33.5,pan=stereo|c0=c0|c1=c0[voice];'
                    '[voice][1:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=6,'
                    'aresample=44100[out]', '-map', '[out]', '-t', '33.5',
                    str(parts / 'final-mix.wav')], check=True)


if __name__ == '__main__':
    main()
