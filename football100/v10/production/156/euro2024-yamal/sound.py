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
    rng = np.random.default_rng(156)
    beat = 60 / 117
    t = np.arange(round(RATE * .38)) / RATE
    kick = np.sin(2 * np.pi * (55 * t + 3.2 * (1 - np.exp(-38 * t)))) * np.exp(-15 * t)
    kick *= np.minimum(1, 200 * t)
    t = np.arange(round(RATE * .18)) / RATE
    hat = np.diff(rng.normal(size=len(t) + 1)) * np.exp(-30 * t) * np.minimum(1, 450 * t)
    t = np.arange(round(RATE * .48)) / RATE
    notes = [82.407, 73.416, 61.735, 65.406]
    for i, start in enumerate(np.arange(.48, duration, beat)):
        mute = .45 if 14.45 < start < 17.65 else 1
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
    place(score, 25.90, crowd, .040, .15)
    t = np.arange(round(RATE * .22)) / RATE
    spark = (np.sin(2 * np.pi * 780 * t) + .28 * np.sin(2 * np.pi * 1470 * t))
    spark *= np.minimum(1, 180 * t) * np.exp(-18 * t)
    place(score, 1.37, spark, .055, .15)
    footfall = .54 * np.sin(2 * np.pi * (110 * t - 120 * t * t)) + .29 * rng.normal(size=len(t))
    footfall *= np.minimum(1, 210 * t) * np.exp(-24 * t)
    place(score, 12.63, footfall, .051, -.12)
    place(score, 18.83, footfall, .05, .02)
    for time in (3.13, 9.08, 15.66, 23.63, 28.20):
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
        '-metadata', 'title=YAMAL TURNED 17. THE NEXT DAY HE WON THE EUROS.',
        str(OUT / '156-yamal-euro-2024.mp4')], check=True)


if __name__ == '__main__':
    main()
