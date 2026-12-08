"""Score Kyiv with a distinct synth bed and original sport-inspired accents."""

import json
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    length = max(0, min(len(signal), len(mix) - start))
    mix[start:start + length] += signal[:length, None] * gain * np.array([1 - pan, 1 + pan])


def times(duration):
    return np.arange(round(duration * RATE)) / RATE


def main():
    edits = json.loads((HERE / '158-edl.json').read_text())
    duration = edits['frames'] / edits['fps']
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(158)

    t = times(.30)
    kick = np.sin(2 * np.pi * (47 * t + 2.4 * (1 - np.exp(-50 * t)))) * np.exp(-16 * t)
    kick *= np.minimum(1, 200 * t)
    t = times(.15)
    hat = np.diff(rng.normal(size=len(t) + 1)) * np.exp(-39 * t) * np.minimum(1, 350 * t)
    t = times(.43)
    notes = [49.0, 58.27, 55.0, 43.65, 49.0, 65.41, 58.27, 43.65]
    beat = 60 / 112
    for i, start in enumerate(np.arange(.48, duration, beat / 2)):
        soft = .24 if 10.2 < start < 11.6 or 25.3 < start < 26.9 else 1
        frequency = notes[i // 4 % len(notes)]
        bass = np.sin(2 * np.pi * frequency * t) + .32 * np.sin(4 * np.pi * frequency * t)
        bass *= np.minimum(1, 85 * t) * np.exp(-8 * t)
        place(score, start, bass, .036 * soft)
        place(score, start, kick if i % 4 == 0 else hat, (.052 if i % 4 == 0 else .006) * soft,
              .20 if i % 2 else -.15)

    t = times(2 * beat)
    for i, start in enumerate(np.arange(.7, duration - .8, 2 * beat)):
        hz = [196, 233.08, 261.63, 220][i % 4]
        spread = np.sin(2 * np.pi * hz * t) + .35 * np.sin(2 * np.pi * (hz * 1.497) * t)
        envelope = np.exp(-3.2 * t) * np.minimum(1, 13 * t)
        place(score, start, spread * envelope, .007, .30 if i % 2 else -.26)

    pulses = {word: frame / 24 for frame, _, word in edits['caption_pulses']}
    t = times(.24)
    boot = (.65 * np.sin(2 * np.pi * (72 * t + 2.7 * (1 - np.exp(-35 * t)))) + .16 * rng.normal(size=len(t)))
    boot *= np.minimum(1, 185 * t) * np.exp(-22 * t)
    for label in ('61ST MINUTE', 'OVERHEAD KICK', '83RD'):
        place(score, pulses[label], boot, .085, -.05)

    t = times(.21)
    timer = np.sin(2 * np.pi * 1415 * t) * np.minimum(1, 330 * t) * np.exp(-35 * t)
    watch = edits['generated_overlay']['first'] / 24
    for i in range(3):
        place(score, watch + i * .16, timer, .045, -.24 + .24 * i)

    t = times(.68)
    whistle = np.sin(2 * np.pi * (1430 * t + 14 * np.sin(2 * np.pi * 5 * t)))
    whistle *= np.sin(np.pi * t / .68) ** 3
    place(score, pulses['3–1'], whistle, .013, .12)
    crowd = np.interp(t, np.linspace(0, .68, 153), rng.normal(size=153)) * np.sin(np.pi * t / .68) ** 2
    place(score, pulses['2–1 MADRID'], crowd, .023, -.10)
    place(score, pulses['THREE CHAMPIONS LEAGUES'], crowd, .025, .10)
    score[-round(.40 * RATE):] *= np.linspace(1, 0, round(.40 * RATE))[:, None]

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
        '-metadata', 'title=BALE STARTED ON THE BENCH. HE SCORED TWICE IN THE FINAL.',
        str(OUT / '158-bale-kyiv.mp4')], check=True)


if __name__ == '__main__':
    main()
