#!/usr/bin/env python3
"""Mix an original score under the voice and a short synchronous stadium-forecourt finish."""

import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
import soundfile as sf


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parent
SOURCE = HERE / 'source-review' / 'telam-S0M6DieLD2M.mp4'
SOUND = runpy.run_path(str(PRODUCTION / '173' / 'mix.py'))
RATE = 44_100
DURATION = 32
CROWD_START, CROWD_SOURCE = 705/24, 119.70


def main():
    place, synth, percussion = [SOUND[name] for name in ('place', 'synth', 'percussion')]
    percussion.__globals__['rng'] = np.random.default_rng(169)
    voice, sample_rate = sf.read(HERE / '169-voice.wav', dtype='float32')
    assert sample_rate == RATE and len(voice) < DURATION*RATE
    time = np.arange(DURATION*RATE) / RATE
    music = np.zeros((len(time), 2))
    foley = np.zeros_like(music)
    beat = 60/109
    harmony = (98., 110., 130.81, 87.31)
    for i, t in enumerate(np.arange(0, CROWD_START, beat)):
        root = harmony[i//8 % len(harmony)]
        place(music, synth(.34, root, 11), t + .14, .028, -.1)
        if i % 4 in (0, 2):
            place(music, synth(.21, 64, 19, -68), t, .043)
        else:
            place(music, percussion(.11, 37), t, .040, .17)
        place(music, percussion(.065, 74), t + beat/2, .024, -.16)
        if i % 8 == 3:
            place(music, synth(.58, root*2, 8), t+.18, .017, .21)
    for start, pitch in ((2.10, 287), (4.645, 341), (21.405, 508), (23.455, 383)):
        place(foley, synth(.13, pitch, 31, -95), start, .049, .08)
    place(foley, synth(.23, 115, 15, -230), 18.88, .17)
    place(foley, percussion(.19, 14), 18.88, .19, -.13)
    music *= np.interp(time, [0, .35, 18.12, 18.61, 19.49, 20.25, 28.95, CROWD_START, DURATION],
                      [.44, .84, .84, .28, .32, .85, .85, 0, 0])[:, None]
    crowd = np.zeros_like(music)
    raw = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str(CROWD_SOURCE), '-i', str(SOURCE), '-vn',
                           '-ar', str(RATE), '-ac', '2', '-t', str(DURATION-CROWD_START), '-f', 'f32le', '-'])
    original = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    tail_index = round(CROWD_START*RATE)
    tail = crowd[tail_index:]
    assert abs(len(tail) - len(original)) <= 2
    tail[:len(original)] = original[:len(tail)] * .34
    tail[:round(.09*RATE)] *= np.linspace(0, 1, round(.09*RATE))[:, None]
    tail[-round(.13*RATE):] *= np.linspace(1, 0, round(.13*RATE))[:, None]
    opening = sp.check_output(['ffmpeg', '-v', 'error', '-ss', '4.67', '-i', str(SOURCE), '-vn', '-ar', str(RATE),
                               '-ac', '2', '-t', '0.27', '-f', 'f32le', '-'])
    opening = np.frombuffer(opening, dtype=np.float32).reshape(-1, 2)
    crowd[:len(opening)] = opening * np.linspace(.13, 0, len(opening))[:, None]
    combined = music + foley + crowd
    combined[:len(voice)] += voice[:, None]
    for name, stem in (('169-score.wav', music), ('169-foley.wav', foley), ('169-source-atmos.wav', crowd),
                       ('169-mix-before-mastering.wav', combined)):
        sf.write(HERE / name, stem, RATE, subtype='PCM_24')
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / '169-mix-before-mastering.wav'),
            '-af', 'loudnorm=I=-14:TP=-1.5:LRA=6,aresample=44100', '-ar', str(RATE),
            '-c:a', 'pcm_s24le', str(HERE / '169-mix.wav')], check=True)
    (HERE / 'qa' / 'audio-cues.json').write_text(json.dumps({
        'score': {'bpm': 109, 'start_seconds': 0, 'ends_seconds': CROWD_START},
        'foley': [2.10, 4.645, 18.88, 21.405, 23.455],
        'crowd_first_intro': {'output_seconds': [0, .27], 'source_seconds': [4.67, 4.94]},
        'crowd_finish': {'output_seconds': [CROWD_START, 32], 'source_seconds': [CROWD_SOURCE,
                         CROWD_SOURCE+DURATION-CROWD_START]},
    }, indent=2) + '\n')


if __name__ == '__main__':
    main()
