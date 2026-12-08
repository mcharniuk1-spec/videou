#!/usr/bin/env python3
"""Use the reviewed LUSA audio and the previous cut's original score generator."""

import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
SOURCE = PARENT / 'media' / 'lusa-belem.webm'
RATE, FPS = 44100, 24
SOURCE_QUOTE = 19.5
QUOTE_FRAMES = 72


def main():
    timings = json.loads((HERE / '091-voice-timing.json').read_text())
    english = timings['beats']
    guide = english[3]
    guide_audio, rate = sf.read(HERE / '091-voice.wav', dtype='float32')
    assert rate == RATE and guide_audio.ndim == 1
    start_frame = round(guide['start']*FPS)
    end_frame = start_frame+QUOTE_FRAMES
    start, end = [n/FPS for n in (start_frame, end_frame)]
    old_stop = round(guide['end']*RATE)
    cut_in, cut_out = round(start*RATE), round(end*RATE)
    duration = cut_out-cut_in
    quote = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(SOURCE_QUOTE), '-i', str(SOURCE),
                            '-t', '3', '-vn', '-af', 'pan=mono|c0=0.5*c0+0.5*c1', '-ar', str(RATE), '-f', 'f32le', '-']), dtype=np.float32)
    assert abs(len(quote)-duration) <= 1
    quote = np.resize(quote, duration)
    shifted = np.concatenate((guide_audio[:cut_in], quote, guide_audio[old_stop:]))
    shift = (cut_out-old_stop)/RATE
    after = english[4]
    for key in ('start', 'end'):
        after[key] += shift
        for word in after['words']:
            word[key] += shift
    guide.update(start=start, end=end, words=[
        {'word': 'That would be', 'start': start+.33, 'end': start+.89},
        {'word': 'a dream.', 'start': start+.89, 'end': start+2.56},
    ])
    frames = round((len(shifted)/RATE)*FPS)
    samples = round(frames*RATE/FPS)
    voice = np.pad(shifted, (0,max(0,samples-len(shifted))))[:samples]
    sf.write(HERE / 'voice-with-lusa.wav', voice, RATE, subtype='PCM_24')
    engine = runpy.run_path(str(PARENT/'mix_audio.py'))
    music = engine['synth'](samples) * .19
    sound_effects = np.zeros_like(music)
    t = np.arange(samples)/RATE
    volume = np.interp(t, [0,.45,start-.15,start,end,end+.22,frames/FPS-.6,frames/FPS],
                        [.28,1,1,0,0,1,1,0])
    music *= volume[:,None]
    music[cut_in:cut_out] = 0
    events = [(1.87, 552, .075), (2.79, 552, .048), (6.14, 660, .037),
              (after['words'][4]['start']+.36, 95, .15), (after['words'][-1]['start'], 85, .045)]
    for time, hz, gain in events:
        axis = engine['axis'](.18)
        pitch = hz*axis-50*axis**2
        kick = np.sin(2*np.pi*pitch)*engine['env'](axis,.004,.04)
        engine['add'](sound_effects,time,kick,gain)
    sound_effects[cut_in:cut_out] = 0
    peak = float(np.max(np.abs(quote)))
    assert 0.02 < peak <= 1.0
    final_mix = voice[:,None] + music + sound_effects
    sf.write(HERE / 'mix-dry.wav', final_mix, RATE, subtype='PCM_24')
    sf.write(HERE / 'score-and-effects.wav', music+sound_effects, RATE, subtype='PCM_24')
    timings.update(duration=frames/FPS, frames=frames,
                    quote={'source_in':SOURCE_QUOTE,'source_out':SOURCE_QUOTE+3,
                           'start':start,'end':end,'first':start_frame,'last_exclusive':end_frame})
    (HERE/'timing.json').write_text(json.dumps(timings,ensure_ascii=False,indent=2)+'\n')
    print(f'{frames/FPS:.3f}s | Portuguese quote at frame {start_frame}, {QUOTE_FRAMES} frames')


if __name__ == '__main__':
    main()
