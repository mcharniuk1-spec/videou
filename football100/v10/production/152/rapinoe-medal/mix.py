#!/usr/bin/env python3
"""Score the short and carry the synchronous White House quote and applause."""

import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
import soundfile as sf

from timeline import (APPLAUSE_LOCAL, APPLAUSE_START, AWARD, FPS, PODIUM, QUOTE_END, QUOTE_LOCAL,
                    QUOTE_START, TOTAL, VOW_SHIFT, source_path)


HERE = Path(__file__).resolve().parent
PARTS = HERE / 'media'
SOUND = runpy.run_path(str(HERE.parents[1] / '173' / 'mix.py'))
RATE = 44_100
DURATION = TOTAL/FPS


def samples(path, begin, length):
    cmd = ['ffmpeg','-v','error','-ss',str(begin),'-i',str(path),'-vn','-ar',str(RATE),
           '-ac','2','-t',str(length),'-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),dtype=np.float32).reshape(-1,2).copy()


def main():
    place, synth, percussion = [SOUND[name] for name in ('place','synth','percussion')]
    percussion.__globals__['rng'] = np.random.default_rng(152)
    t = np.arange(round(DURATION*RATE))/RATE
    music = np.zeros((len(t),2))
    foley = np.zeros_like(music)
    sync = np.zeros_like(music)
    pulse = 60/103
    harmony = (130.81,110.,98.,82.41)
    for i, start in enumerate(np.arange(0,DURATION,pulse)):
        note = harmony[i//8 % len(harmony)]
        place(music,synth(.41,note,9),start+.035,.027,-.13)
        place(music,percussion(.081,68),start+.50*pulse,.017,.24)
        if i%4 in (0,2):
            place(music,synth(.17,64,26,-76),start,.045)
        else:
            place(music,percussion(.11,37),start,.038,-.18)
        if i%8 in (2,7):
            place(music,synth(.37,note*2,15),start+.31*pulse,.018,.1)
    accents = ((1.30,'mute kick drum'),(3.21,'short crowd-like riser'),(14.79,'illustrated ball-to-medal'),
               (21.52,'score hit'),(24.77,'ceremonial chime'))
    for i in (0,3):
        start = accents[i][0]
        place(foley,synth(.2,96,24,-110),start,.13)
        place(foley,percussion(.16,25),start,.093)
    for i in (1,2):
        start = accents[i][0]
        place(foley,percussion(.25,23),start,.16,-.1)
        place(foley,synth(.12,379,26,-700),start+.07,.05,.16)
    place(foley,synth(.15,673,23,-550),accents[4][0],.065,.10)
    quote_t,quote_len = QUOTE_START/FPS,(QUOTE_END-QUOTE_START)/FPS
    crowd_t = APPLAUSE_START/FPS
    music *= np.interp(t,[0,.36,3.21,3.64,4.76,14.5,15.92,16,19.5,20.14,27.75,crowd_t,DURATION],
                      [.39,.87,.74,.38,.82,.83,.3,.085,.085,.78,.70,0,0])[:,None]
    q = samples(source_path(PODIUM),QUOTE_LOCAL,quote_len)
    c = samples(source_path(AWARD),APPLAUSE_LOCAL,DURATION-crowd_t)
    for original,stamp,gain in ((q,quote_t,3.55),(c,crowd_t,.61)):
        gain *= .24/max(.24,np.max(np.abs(original)))
        start = round(stamp*RATE)
        fade = round((.012 if stamp == quote_t else .048)*RATE)
        original[:fade] *= np.linspace(0,1,fade)[:,None]
        original[-fade:] *= np.linspace(1,0,fade)[:,None]
        sync[start:start+len(original)] += original*gain
    voice, sample_rate = sf.read(HERE/'152-voice.wav',dtype='float32')
    assert sample_rate==RATE and voice.ndim==1
    split = round(16.16*RATE)
    voice_b = round((16.16+VOW_SHIFT)*RATE)
    speech = np.zeros(len(t))
    speech[:split] = voice[:split]
    speech[voice_b:voice_b+len(voice)-split] = voice[split:]
    stems = (('score.wav',music),('foley.wav',foley),('white-house-quote-and-applause.wav',sync),
             ('vo-aligned.wav',speech),('mix-before-mastering.wav',music+foley+sync+speech[:,None]))
    for name, audio in stems:
        sf.write(PARTS/name,audio,RATE,subtype='PCM_24')
    sp.run(['ffmpeg','-v','error','-y','-i',str(PARTS/'mix-before-mastering.wav'),'-af',
            'loudnorm=I=-14:TP=-1.5:LRA=6,aresample=44100','-c:a','pcm_s24le',str(PARTS/'mix.wav')],check=True)
    (HERE/'qa'/'audio-cues.json').write_text(json.dumps({
        'music_bpm':103,'effects':accents,'quote_source_file':source_path(PODIUM).name,
        'quote_source_time':[QUOTE_LOCAL,QUOTE_LOCAL+quote_len], 'quote_output_time':[quote_t,quote_t+quote_len],
        'applause_source_file':source_path(AWARD).name,
        'applause_source_time':[APPLAUSE_LOCAL,APPLAUSE_LOCAL+DURATION-crowd_t],
        'applause_output_time':[crowd_t,DURATION],
    },indent=2)+'\n')


if __name__ == '__main__':
    main()
