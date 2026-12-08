"""Mix the 165 UK voice, original synth bed and point-synchronised football Foley."""

import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
AUDIO = runpy.run_path(str(HERE.parent / '162/mix_audio.py'))
RATE = AUDIO['RATE']
BPM = 106
MUSIC = AUDIO['synth']
RNG = np.random.default_rng(20261201165)
MUSIC.__globals__.update(BPM=BPM, rng=RNG)


def main():
    edit = json.loads((HERE / '165-edl.json').read_text())
    length = edit['total_frames'] / edit['fps']
    count = round(RATE * length)
    music = MUSIC(count)
    fx = np.zeros((count, 2))
    cues = [(.14, 'scoreboard ident'), (19.57, 'lift accent'), (21.16, 'boot contact'),
            (21.64, 'net rustle'), (26.88, 'illustrated crowd rise'), (43.21, 'thanks accent'),
            (51.25, 'closing match question')]
    for i, (start, name) in enumerate(cues):
        t = AUDIO['axis'](.86 if i == 4 else .37)
        noise = RNG.normal(0, .28, len(t))
        if i == 2:
            wave = .72 * np.sin(2 * np.pi * (110 * t - 164 * t * t)) + .25 * noise
        elif i == 3:
            wave = np.diff(np.pad(noise, (1, 0))) * .31
        elif i == 4:
            wave = np.convolve(noise, np.ones(8) / 8, mode='same') * 1.98
            wave *= 0.6 + 0.4 * np.square(np.sin(2 * np.pi * 6.1 * t))
        else:
            wave = .26 * (np.sin(2 * np.pi * 617 * t) + .36 * np.sin(2 * np.pi * 927 * t))
        envelope = AUDIO['env'](t, .054 if i == 4 else .008, .22 if i == 4 else .068)
        AUDIO['add'](fx, start, wave * envelope, .15, (-.2, .14, .02)[i % 3])
    dry = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(HERE / '165-voice.wav'), '-ac', '1',
                          '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True)
    words = np.frombuffer(dry.stdout, np.float32)
    voice = np.zeros(count)
    voice[:len(words)] = words
    step = RATE // 80
    levels = np.sqrt(np.mean(np.pad(voice, (0, (-count) % step)).reshape(-1, step) ** 2, axis=1))
    release = np.convolve(np.clip(levels / .10, 0, 1), np.ones(12) / 12, mode='same')
    duck = np.interp(np.arange(count) / step, np.arange(len(release)), release)
    music *= (.47 - .34 * duck)[:, None]
    fade = min(count, round(.7 * RATE))
    music[-fade:] *= np.linspace(1, 0, fade)[:, None]
    sf.write(HERE / '165-music.wav', music, RATE, subtype='PCM_24')
    sf.write(HERE / '165-foley.wav', fx, RATE, subtype='PCM_24')
    sf.write(HERE / '165-mix-pre.wav', .83 * voice[:, None] + music + fx, RATE, subtype='PCM_24')
    (HERE / 'sound-cues.json').write_text(json.dumps({'bpm': BPM, 'original_synthesis': True, 'cues': cues}, indent=2) + '\n')


if __name__ == '__main__':
    main()
