"""Score the Palmeiras night with percussion and original crowd foley."""

import json
from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
RATE = 44100
MASTER = '154-palmeiras-sosa.mp4'


def time(duration):
    return np.arange(round(duration * RATE)) / RATE


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    count = min(len(signal), len(mix) - start)
    if count > 0:
        mix[start:start + count] += signal[:count, None] * gain * np.array([1 - pan, 1 + pan])


def main():
    edit = json.loads((HERE / '154-edl.json').read_text())
    duration = edit['frames'] / edit['fps']
    score = np.zeros((round(RATE * duration), 2), dtype=np.float32)
    rng = np.random.default_rng(154)
    tempo = 60 / 116
    t = time(.34)
    kick = np.sin(2 * np.pi * (55 * t + 2.2 * (1 - np.exp(-46 * t)))) * np.exp(-14 * t) * np.minimum(1, 200 * t)
    t = time(.23)
    noise = rng.normal(size=len(t))
    low = np.interp(t, np.linspace(0, .23, 140), rng.normal(size=140))
    slap = (.58 * low + .45 * np.diff(np.append(noise[0], noise))) * np.minimum(1, 280 * t) * np.exp(-40 * t)
    t = time(.74)
    notes = [55, 82.407, 73.416, 55, 65.406, 82.407, 73.416, 65.406]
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
        frequency = [220, 277.18, 330, 293.66][i % 4]
        chord = (np.sin(2 * np.pi * frequency * t) + .46 * np.sin(2 * np.pi * (frequency * 1.498) * t))
        chord *= np.minimum(1, 18 * t) * np.exp(-2.2 * t)
        place(score, start, chord, .012, .26 if i % 2 else -.24)

    pulses = {word: frame / 24 for frame, _, word in edit['caption_pulses']}
    for line in ('6 MINUTES', 'A HEADER', 'SOSA FINISHED', '1–0'):
        place(score, pulses[line], kick, .118, -.03)
    t = time(.105)
    phone_haptic = (np.sin(2 * np.pi * 155 * t) + .36 * np.sin(2 * np.pi * 311 * t))
    phone_haptic *= np.sin(np.pi * t / .105) ** 2
    for shift in (.052, .20):
        place(score, pulses['SAYS HIS DAD'] + shift, phone_haptic, .055, .15)

    t = time(1.52)
    for i in range(14):
        lean = rng.uniform(.0, .18)
        frequency = rng.uniform(138, 225)
        partial = (np.sin(2 * np.pi * (frequency * t + .022 * np.sin(13 * t))) + .34 * np.sin(2 * np.pi * frequency * 2.04 * t))
        env = np.sin(np.pi * t / 1.52) ** 1.8
        for label in ('1–0', 'A FOURTH LIBERTADORES', 'THE CUP'):
            place(score, pulses[label] - .12 + lean, partial * env, .0076, rng.uniform(-.42, .42))
    t = time(.56)
    whistle = np.sin(2 * np.pi * (1562 * t + .43 * np.sin(2 * np.pi * 6 * t)))
    place(score, pulses['SOSA FINISHED'] + .18, whistle * np.sin(np.pi * t / .56) ** 3, .025, .24)
    score[-round(.42 * RATE):] *= np.linspace(1, 0, round(.42 * RATE))[:, None]

    stem = HERE / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'uncompressed'))
        output.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(OUT / 'voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]', '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE), '-t', f'{duration:.8f}', '-movflags', '+faststart+use_metadata_tags',
        '-metadata', 'title=SOSA’S DAD SAID HE’D SCORE. THEN HE WON THE FINAL', '-metadata', 'artist=About Football',
        '-metadata', 'license=CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/',
        '-metadata', 'comment=Original street footage by Tv Alviverde, CC BY. Edited with dated NullReason portraits (CC BY-SA 4.0) and original About Football sound.',
        str(OUT / MASTER)], check=True)


if __name__ == '__main__':
    main()
