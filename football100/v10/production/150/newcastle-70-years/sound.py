"""Score the Newcastle parade with an original terrace-inspired motif."""

import json
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100
MASTER = '150-newcastle-70-years.mp4'


def time(duration):
    return np.arange(round(duration * RATE)) / RATE


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    count = min(len(signal), len(mix) - start)
    if count > 0:
        mix[start:start + count] += signal[:count, None] * gain * np.array([1 - pan, 1 + pan])


def main():
    edit = json.loads((HERE / '150-edl.json').read_text())
    duration = edit['frames'] / edit['fps']
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(150)
    tempo = 60 / 104
    t = time(.34)
    kick = np.sin(2 * np.pi * (55 * t + 2.2 * (1 - np.exp(-46 * t)))) * np.exp(-14 * t) * np.minimum(1, 200 * t)
    t = time(.23)
    noise = rng.normal(size=len(t))
    low = np.interp(t, np.linspace(0, .23, 140), rng.normal(size=140))
    slap = (.58 * low + .30 * noise) * np.minimum(1, 280 * t) * np.exp(-40 * t)
    t = time(.74)
    notes = [73.416, 87.307, 65.406, 82.407, 73.416, 92.499, 98.000, 65.406]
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
        frequency = [293.66, 261.63, 329.63, 220][i % 4]
        chord = (np.sin(2 * np.pi * frequency * t) + .46 * np.sin(2 * np.pi * (frequency * 1.498) * t))
        chord *= np.minimum(1, 18 * t) * np.exp(-2.2 * t)
        place(score, start, chord, .012, .26 if i % 2 else -.24)

    pulses = {word: frame / 24 for frame, _, word in edit['caption_pulses']}
    for line in ('70 YEARS', 'A HEADER', '52ND MINUTE', 'HELD ON'):
        place(score, pulses[line], kick, .118, -.03)
    for shift in (.07, .19, .32, .45):
        place(score, pulses['70 YEARS'] + shift, slap, .052, -.3 + shift)

    t = time(1.52)
    for i in range(14):
        lean = rng.uniform(.0, .18)
        frequency = rng.uniform(138, 225)
        partial = (np.sin(2 * np.pi * (frequency * t + .022 * np.sin(13 * t))) + .34 * np.sin(2 * np.pi * frequency * 2.04 * t))
        env = np.sin(np.pi * t / 1.52) ** 1.8
        for label in ('AT WEMBLEY', 'THE CUP', 'BLACK AND WHITE'):
            place(score, pulses[label] - .12 + lean, partial * env, .0076, rng.uniform(-.42, .42))
    t = time(.56)
    whistle = np.sin(2 * np.pi * (1562 * t + .43 * np.sin(2 * np.pi * 6 * t)))
    place(score, pulses['HELD ON'] + .18, whistle * np.sin(np.pi * t / .56) ** 3, .025, .24)
    score[-round(.42 * RATE):] *= np.linspace(1, 0, round(.42 * RATE))[:, None]

    stem = HERE / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'uncompressed'))
        output.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(OUT / 'voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]', '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE), '-t', f'{duration:.8f}', '-movflags', '+faststart+use_metadata_tags',
        '-metadata', 'title=NEWCASTLE WAITED 70 YEARS FOR THIS BUS', '-metadata', 'artist=About Football',
        '-metadata', 'license=CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/',
        '-metadata', 'comment=Parade footage by FotoFree. Announced captions, crops and original sound design by About Football.',
        str(OUT / MASTER)], check=True)


if __name__ == '__main__':
    main()
