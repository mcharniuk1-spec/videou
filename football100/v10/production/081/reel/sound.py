"""Re-time the existing original score and football effects to the new cut."""

import json
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
SCORE = runpy.run_path(str(HERE.parent / 'mix_audio.py'))
RATE = SCORE['RATE']
synth, axis, env, add = (SCORE[k] for k in ('synth', 'axis', 'env', 'add'))


def main():
    edit = json.loads((HERE / 'edl.json').read_text())
    duration = edit['frames'] / edit['fps']
    count = round(RATE * duration)
    music = synth(count) * .30
    rng = np.random.default_rng(2026120105)
    effects = np.zeros_like(music)
    t = axis(.21)
    click = (np.sin(2 * np.pi * 710 * t) + .21 * np.sin(2 * np.pi * 1390 * t)) * env(t, .003, .046)
    kick = (.55 * np.sin(2 * np.pi * (110 * t - 120 * t * t)) + .30 * rng.normal(size=len(t))) * env(t, .004, .042)
    t = axis(.45)
    crowd = np.convolve(rng.normal(size=len(t)), np.ones(29) / 29, mode='same') * env(t, .025, .097)
    cues = [(edit['score_frames'][0], click, .079), (181, kick, .069), (372, crowd, .19),
            (439, click, .042), (edit['generated_overlay']['first'] + 6, click, .047),
            (edit['shots'][-1]['first'], kick, .045)]
    for frame, sound, gain in cues:
        add(effects, frame / 24, sound, gain)
    track = music + effects
    fade = round(.27 * RATE)
    track[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / 'score-and-foley.wav'), 'wb') as file:
        file.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        file.writeframes(np.around(np.clip(track, -1, 1) * 32767).astype('<i2').tobytes())

    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(OUT / 'voice.wav'),
        '-i', str(HERE / 'score-and-foley.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,'
        'loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
        '-ar', '44100', '-t', f'{duration:.8f}', '-movflags', '+faststart',
        '-metadata', 'title=PAU CUBARSÍ GOT 475 OUT OF 500.',
        str(OUT / '081-cubarsi-golden-boy.mp4')], check=True)


if __name__ == '__main__':
    main()
