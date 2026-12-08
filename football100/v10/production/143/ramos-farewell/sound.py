"""Score the archival edit with restrained original music and transition sounds."""

import json
import math
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100


def place(destination, onset, waveform, gain, position=0):
    begin = round(onset * RATE)
    length = min(len(destination) - begin, len(waveform))
    destination[begin:begin + length, :] += gain * waveform[:length, None] * np.array([1 - position, 1 + position])


def main():
    timing = json.loads((HERE / 'voice-beat-timing.json').read_text())
    frames = math.ceil(timing['seconds'] * 24)
    duration = frames / 24
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(143)
    beat = 60 / 105
    t = np.arange(round(RATE * .38)) / RATE
    kick = np.sin(2 * np.pi * (55 * t + 3.2 * (1 - np.exp(-38 * t)))) * np.exp(-15 * t)
    kick *= np.minimum(1, 200 * t)
    t = np.arange(round(RATE * .18)) / RATE
    hat = np.diff(rng.normal(size=len(t) + 1)) * np.exp(-30 * t) * np.minimum(1, 450 * t)
    t = np.arange(round(RATE * .48)) / RATE
    notes = [55.0, 61.735, 65.406, 73.416]
    for i, start in enumerate(np.arange(.48, duration, beat)):
        mute = .45 if 20.60 < start < 25.75 else 1
        place(score, start, kick, .045 * mute)
        if start + beat / 2 < duration:
            place(score, start + beat / 2, hat, .006 * mute, .21 if i % 2 else -.21)
        hz = notes[(i // 4) % len(notes)]
        layer = np.sin(2 * np.pi * hz * t) + .21 * np.sin(4 * np.pi * hz * t)
        layer *= np.minimum(1, 45 * t) * np.exp(-4.5 * t)
        place(score, start, layer, .024 * mute)

    t = np.arange(round(RATE * .46)) / RATE
    crowd = np.interp(t, np.linspace(0, .46, 125), rng.normal(size=125))
    crowd *= np.sin(np.pi * t / .46) ** 2
    place(score, 14.10, crowd, .026, .15)
    t = np.arange(round(RATE * .22)) / RATE
    spark = (np.sin(2 * np.pi * 780 * t) + .28 * np.sin(2 * np.pi * 1470 * t))
    spark *= np.minimum(1, 180 * t) * np.exp(-18 * t)
    place(score, 17.55, spark, .037, .15)
    for t0 in (25.77, 26.10, 26.43):
        place(score, t0, spark, .047, .10)
    footfall = .54 * np.sin(2 * np.pi * (110 * t - 120 * t * t)) + .29 * rng.normal(size=len(t))
    footfall *= np.minimum(1, 210 * t) * np.exp(-24 * t)
    place(score, 8.19, footfall, .047, -.12)
    place(score, 19.66, footfall, .045, .02)
    for time in (1.70, 5.625, 11.08, 14.08, 27.20, 29.87):
        place(score, time, kick, .043)
        place(score, time, hat, .015, -.2)

    fade = min(round(.25 * RATE), len(score))
    score[-fade:] *= np.linspace(1, 0, fade)[:, None]
    stem = HERE / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'),
        '-i', str(OUT / 'voice.wav'), '-i', str(stem), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
        '-ar', str(RATE), '-t', f'{duration:.8f}', '-movflags', '+faststart',
        '-metadata', 'title=REAL MADRID LINED UP 22 TROPHIES FOR ONE GOODBYE.',
        str(OUT / '143-ramos-farewell.mp4')], check=True)


if __name__ == '__main__':
    main()
