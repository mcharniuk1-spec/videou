#!/usr/bin/env python3
"""Score the edit with original stripes of percussion, plus synchronous visual accents."""

import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
import soundfile as sf


HERE = Path(__file__).resolve().parent
PARTS = HERE / 'media'
SOUND = runpy.run_path(str(HERE.parents[1] / '173' / 'mix.py'))
RATE = 44_100
DURATION = 32.25


def main():
    place, synth, percussion = [SOUND[name] for name in ('place', 'synth', 'percussion')]
    percussion.__globals__['rng'] = np.random.default_rng(142)
    t = np.arange(round(DURATION * RATE)) / RATE
    music = np.zeros((len(t), 2))
    foley = np.zeros_like(music)
    pulse = 60 / 116
    notes = (110.0, 130.81, 146.83, 98.0)
    for i, start in enumerate(np.arange(0, DURATION, pulse)):
        note = notes[i // 8 % len(notes)]
        place(music, synth(.29, note, 9), start+.03, .028, -.1)
        place(music, percussion(.07, 72), start+.65*pulse, .030, -.24)
        if i % 4 in (0, 2):
            place(music, synth(.17, 69, 24, -98), start, .049)
        else:
            place(music, percussion(.11, 33), start, .050, .15)
        if i % 8 in (2, 6, 7):
            place(music, synth(.34, note*2, 18), start+.32*pulse, .016, .15)
    accents = ((6.21, 'flagpole tick'), (7.98, 'glove catch'), (13.75, 'date cut'),
               (17.04, 'illustrated flag unfurl'), (26.39, 'substitution whistle'), (28.54, 'score hit'))
    for i in (0, 2):
        start = accents[i][0]
        place(foley, synth(.17, 320, 27, -500), start, .074, -.13)
    for i in (1, 5):
        start = accents[i][0]
        place(foley, synth(.19, 90, 29, -220), start, .13)
        place(foley, percussion(.12, 35), start, .11)
    place(foley, percussion(.27, 21), accents[3][0], .24, -.1)
    place(foley, synth(.15, 435, 29, -630), accents[3][0] + .1, .08, .1)
    place(foley, synth(.13, 1440, 38, 800), accents[4][0], .056)
    music *= np.interp(t, [0, .35, 7.75, 8.3, 8.94, 15.9, 16.95, 17.85, 24.7, 29.5, 32.25],
                      [.52, .87, .87, .57, .86, .86, .20, .87, .87, .75, 0])[:, None]
    for name, audio in (('score.wav', music), ('foley.wav', foley), ('score-and-effects.wav', music+foley)):
        sf.write(PARTS / name, audio, RATE, subtype='PCM_24')
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / '142-voice.wav'), '-i',
            str(PARTS / 'score-and-effects.wav'), '-filter_complex',
            '[0:a]apad=whole_dur=32.25,pan=stereo|c0=c0|c1=c0[voice];'
            '[voice][1:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=6,'
            'aresample=44100,apad=whole_dur=32.25[out]', '-map', '[out]', '-t', str(DURATION), '-c:a', 'pcm_s24le',
            str(PARTS / 'mix.wav')], check=True)
    (HERE / 'qa' / 'audio-cues.json').write_text(json.dumps({
        'music_bpm': 116, 'effects': accents, 'original_team_audio_in_master_seconds': 0,
    }, indent=2) + '\n')


if __name__ == '__main__':
    main()
