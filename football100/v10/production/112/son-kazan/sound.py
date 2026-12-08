"""Score the Kazan story with an original rhythm, crowd, steps and football foley."""

import json
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100
MASTER = '112-son-kazan.mp4'


def time(duration):
    return np.arange(round(duration * RATE)) / RATE


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    count = min(len(signal), len(mix) - start)
    if count > 0:
        mix[start:start + count] += signal[:count, None] * gain * np.array([1 - pan, 1 + pan])


def main():
    edit = json.loads((HERE / '112-son-kazan-edl.json').read_text())
    duration = edit['frames'] / edit['fps']
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(1122018)
    tempo = 60 / 142
    t = time(.34)
    kick = np.sin(2 * np.pi * (55 * t + 2.2 * (1 - np.exp(-46 * t)))) * np.exp(-14 * t) * np.minimum(1, 200 * t)
    t = time(.23)
    noise = rng.normal(size=len(t))
    low = np.interp(t, np.linspace(0, .23, 140), rng.normal(size=140))
    slap = (.58 * low + .45 * np.diff(np.append(noise[0], noise))) * np.minimum(1, 280 * t) * np.exp(-40 * t)
    t = time(.74)
    notes = [51.91, 61.74, 65.41, 77.78, 82.41, 69.30, 55.0, 60.0]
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
        frequency = [220.00, 293.66, 369.99, 277.18][i % 4]
        chord = (np.sin(2 * np.pi * frequency * t) + .46 * np.sin(2 * np.pi * (frequency * 1.498) * t))
        chord *= np.minimum(1, 18 * t) * np.exp(-2.2 * t)
        place(score, start, chord, .012, .26 if i % 2 else -.24)

    pulses = {word: frame / 24 for frame, _, word in reversed(edit['caption_pulses'])}
    for line in ('90+3′', 'AT 90+6′', 'LAST 16'):
        place(score, pulses[line], kick, .075, -.03)
    t = time(.16)
    for i, frequency in enumerate((1340., 1050., 1425.)):
        sine = np.sin(2 * np.pi * frequency * t) + .31 * np.sin(2 * np.pi * 2.67 * frequency * t)
        tick = sine * np.minimum(1, t * 170) * np.exp(-48 * t)
        place(score, pulses['AN OPEN GOAL'] + .07 + .145 * i, tick, .045, i * .30 - .30)

    t = time(.46)
    wheel = np.diff(np.append(0, rng.normal(size=len(t)))) * (.07 + .22 * (np.sin(2 * np.pi * 43 * t) + 1)) * np.sin(np.pi * t / .46) ** 2
    place(score, pulses['AN OPEN GOAL'] + .10, wheel, .029, .23)

    t = time(.24)
    dry = rng.normal(size=len(t))
    boot = (.64 * np.sin(2 * np.pi * (60 * t + .8 * (1 - np.exp(-35 * t))))
            + .28 * np.diff(np.append(0, dry))) * np.minimum(1, 200 * t) * np.exp(-26 * t)
    place(score, pulses['HAD GONE FORWARD'] + .035, kick, .052, -.13)
    place(score, pulses['LONG'] + .05, boot, .076, .14)

    t = time(1.55)
    for i in range(13):
        delay = rng.uniform(.0, .22)
        dry = rng.normal(size=len(t))
        crowd = np.interp(t, np.linspace(0, 1.55, 2900), dry[:2900])
        rise = crowd * np.sin(np.pi * t / 1.55) ** 2 * (.64 + .36 * np.sin(t * (14.2 + i * .57) + i))
        for moment in (pulses['AN OPEN GOAL'] - .15, pulses['CELEBRATED'] - .40):
            place(score, moment + delay, rise, .019, rng.uniform(-.49, .49))
    pause = round((pulses['LONG'] - .24) * RATE)
    score[pause:pause+round(.28*RATE)] *= .34
    score[-round(.42 * RATE):] *= np.linspace(1, 0, round(.42 * RATE))[:, None]

    stem = HERE / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'uncompressed'))
        output.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(OUT / 'voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]', '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE), '-t', f'{duration:.8f}', '-movflags', '+faststart+use_metadata_tags',
        '-metadata', 'title=SON SCORED INTO AN EMPTY NET. MEXICO WENT THROUGH.', '-metadata', 'artist=About Football',
        '-metadata', 'license=Original homecoming cameras by 고려 and Ministry of Sport of the Republic of Tatarstan photography, CC BY 4.0. See credits.',
        '-metadata', 'comment=First-hand Incheon homecoming footage by 고려 via Wikimedia Commons and Kazan match photos by Tatarstan.ru, CC BY 4.0. Trimmed, reframed, captioned and muted. AboutFootball.uk narration and sound.',
        str(OUT / MASTER)], check=True)


if __name__ == '__main__':
    main()
