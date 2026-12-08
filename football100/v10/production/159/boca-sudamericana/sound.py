"""Score the Boca street story with original percussion and match-day foley."""

import json
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100
MASTER = '159-boca-first-game.mp4'


def time(duration):
    return np.arange(round(duration * RATE)) / RATE


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    count = min(len(signal), len(mix) - start)
    if count > 0:
        mix[start:start + count] += signal[:count, None] * gain * np.array([1 - pan, 1 + pan])


def main():
    edit = json.loads((HERE / '159-edl.json').read_text())
    duration = edit['frames'] / edit['fps']
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(159)
    tempo = 60 / 124
    t = time(.34)
    kick = np.sin(2 * np.pi * (55 * t + 2.2 * (1 - np.exp(-46 * t)))) * np.exp(-14 * t) * np.minimum(1, 200 * t)
    t = time(.23)
    noise = rng.normal(size=len(t))
    low = np.interp(t, np.linspace(0, .23, 140), rng.normal(size=140))
    slap = (.58 * low + .45 * np.diff(np.append(noise[0], noise))) * np.minimum(1, 280 * t) * np.exp(-40 * t)
    t = time(.74)
    notes = [49, 73.416, 61.735, 49, 65.406, 73.416, 55, 61.735]
    for i, start in enumerate(np.arange(.48, duration, tempo / 2)):
        frequency = notes[i // 4 % len(notes)]
        lowline = np.sin(2 * np.pi * frequency * t) + .36 * np.sin(2 * np.pi * (frequency * 3.01) * t)
        lowline *= np.minimum(1, 31 * t) * np.exp(-5.4 * t)
        if i % 2 == 0:
            place(score, start, lowline, .029)
        place(score, start, kick if i % 4 in (0, 1) else slap, .067 if i % 4 == 0 else .024,
              [-.18, .18, -.12, .12][i % 4])

    t = time(1.55)
    for i, start in enumerate(np.arange(1.1, duration - .8, 2 * tempo)):
        frequency = [196, 293.66, 246.94, 261.63][i % 4]
        chord = (np.sin(2 * np.pi * frequency * t) + .46 * np.sin(2 * np.pi * (frequency * 1.498) * t))
        chord *= np.minimum(1, 18 * t) * np.exp(-2.2 * t)
        place(score, start, chord, .012, .26 if i % 2 else -.24)

    pulses = {word: frame / 24 for frame, _, word in edit['caption_pulses']}
    for line in ('18 YEARS', 'STRUCK FIRST', 'MADE IT TWO', '2–0'):
        place(score, pulses[line], kick, .118, -.03)
    t = time(.23)
    ripple = np.diff(np.append(0, rng.normal(size=len(t))))
    ripple *= np.minimum(1, 150 * t) * np.exp(-27 * t)
    place(score, pulses['FIRST BOCA GAME'] + .10, ripple, .050, .32)
    place(score, pulses['FIRST BOCA GAME'] + .26, ripple, .028, -.12)

    t = time(1.35)
    for i in range(14):
        delay = rng.uniform(.0, .15)
        frequency = rng.uniform(138, 225)
        partial = (np.sin(2 * np.pi * (frequency * t + .022 * np.sin(13 * t))) + .34 * np.sin(2 * np.pi * frequency * 2.04 * t))
        env = np.sin(np.pi * t / 1.35) ** 1.8
        for moment in (.25, pulses['2–0'] - .11, pulses['AN INTERNATIONAL TROPHY']):
            place(score, moment + delay, partial * env, .0076, rng.uniform(-.42, .42))
    t = time(.48)
    whistle = np.sin(2 * np.pi * (1642 * t + .43 * np.sin(2 * np.pi * 6 * t)))
    place(score, pulses['BEFORE KICK-OFF'] + .32, whistle * np.sin(np.pi * t / .48) ** 3, .025, .24)
    score[-round(.42 * RATE):] *= np.linspace(1, 0, round(.42 * RATE))[:, None]

    stem = HERE / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'uncompressed'))
        output.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(OUT / 'voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]', '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE), '-t', f'{duration:.8f}', '-movflags', '+faststart+use_metadata_tags',
        '-metadata', 'title=THEIR FIRST BOCA GAME. THE END OF AN 18-YEAR WAIT', '-metadata', 'artist=About Football',
        '-metadata', 'license=CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/',
        '-metadata', 'comment=Original street footage by TribunaRola, CC BY. Edited with dated Bryan Berlin / WikiPortraits portrait (CC BY-SA 4.0) and original About Football sound.',
        str(OUT / MASTER)], check=True)


if __name__ == '__main__':
    main()
