"""Score the Laureus edit with an original awards-night arrangement and sound effects."""

import json
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100
MASTER = '040-yamal-laureus.mp4'


def time(duration):
    return np.arange(round(duration * RATE)) / RATE


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    count = min(len(signal), len(mix) - start)
    if count > 0:
        mix[start:start + count] += signal[:count, None] * gain * np.array([1 - pan, 1 + pan])


def main():
    edit = json.loads((HERE / '040-laureus-edl.json').read_text())
    duration = edit['frames'] / edit['fps']
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(4040)
    tempo = 60 / 118
    t = time(.34)
    kick = np.sin(2 * np.pi * (55 * t + 2.2 * (1 - np.exp(-46 * t)))) * np.exp(-14 * t) * np.minimum(1, 200 * t)
    t = time(.23)
    noise = rng.normal(size=len(t))
    low = np.interp(t, np.linspace(0, .23, 140), rng.normal(size=140))
    slap = (.58 * low + .45 * np.diff(np.append(noise[0], noise))) * np.minimum(1, 280 * t) * np.exp(-40 * t)
    t = time(.74)
    notes = [55, 82.41, 65.41, 98, 73.42, 87.31, 65.41, 82.41]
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
        frequency = [261.63, 329.63, 349.23, 392.0][i % 4]
        chord = (np.sin(2 * np.pi * frequency * t) + .46 * np.sin(2 * np.pi * (frequency * 1.498) * t))
        chord *= np.minimum(1, 18 * t) * np.exp(-2.2 * t)
        place(score, start, chord, .012, .26 if i % 2 else -.24)

    pulses = {word: frame / 24 for frame, _, word in reversed(edit['caption_pulses'])}
    for line in ('18', 'TWO LAUREUS AWARDS', 'A BRAND-NEW PRIZE'):
        place(score, pulses[line], kick, .100, -.03)
    t = time(.35)
    for i, frequency in enumerate((880., 1318.51)):
        sine = (np.sin(2 * np.pi * frequency * t) + .21 * np.sin(2 * np.pi * 2.67 * frequency * t))
        chime = sine * np.minimum(1, t * 170) * np.exp(-15 * t)
        place(score, pulses['TWO LAUREUS AWARDS'] + .10 + .19 * i, chime, .038, i * .30 - .15)

    t = time(1.3)
    for i in range(13):
        delay = rng.uniform(.0, .19)
        dry = rng.normal(size=len(t))
        claps = (np.diff(np.append(0, dry)) * np.sin(np.pi * t / 1.3) ** 2
                 * (.60 + .40 * np.sin(t * (14.2 + i * .57) + i)))
        for moment in (pulses['A BRAND-NEW PRIZE'] + .58, pulses['YOUNGEST ATHLETE'] - .11):
            place(score, moment + delay, claps, .006, rng.uniform(-.49, .49))
    t = time(.18)
    photo_click = np.diff(np.append(0, rng.normal(size=len(t)))) * np.minimum(1, 150 * t) * np.exp(-37 * t)
    place(score, pulses['AND RUUD GULLIT'] + .14, photo_click, .028, .31)
    place(score, pulses['A BRAND-NEW PRIZE'] + .16, photo_click, .022, -.26)
    pause = round((pulses['“I HOPE'] - .24) * RATE)
    score[pause:] *= .39
    score[-round(.42 * RATE):] *= np.linspace(1, 0, round(.42 * RATE))[:, None]

    stem = HERE / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'uncompressed'))
        output.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(OUT / 'voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]', '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE), '-t', f'{duration:.8f}', '-movflags', '+faststart+use_metadata_tags',
        '-metadata', 'title=YAMAL WAS 18. HE ALREADY HAD TWO LAUREUS AWARDS.', '-metadata', 'artist=About Football',
        '-metadata', 'license=The Laureus World Sports Awards 2026 press pool, editorial use in relation to the 2026 awards',
        '-metadata', 'comment=Original ceremony and press room footage courtesy of The Laureus World Sports Awards. Exclusive event editorial-use terms. Original narration and sound by About Football.',
        str(OUT / MASTER)], check=True)


if __name__ == '__main__':
    main()
