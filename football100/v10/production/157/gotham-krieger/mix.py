#!/usr/bin/env python3
"""Mix the White House quote with locally synthesised narration, music and effects."""

import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
import soundfile as sf

from timeline import FPS, QUOTE_END, QUOTE_LOCAL, QUOTE_START, SOURCE, TOTAL


HERE=Path(__file__).resolve().parent
PARTS=HERE/'media'
SOUND=runpy.run_path(str(HERE.parents[1]/'173'/'mix.py'))
RATE=44_100
DURATION=TOTAL/FPS


def main():
    place,synth,percussion=[SOUND[name] for name in ('place','synth','percussion')]
    percussion.__globals__['rng']=np.random.default_rng(157)
    t=np.arange(round(DURATION*RATE))/RATE
    music=np.zeros((len(t),2));foley=np.zeros_like(music);sync=np.zeros_like(music)
    beat=60/124
    notes=(82.41,98.,110.,73.42)
    for i,start in enumerate(np.arange(0,DURATION,beat)):
        note=notes[i//8%len(notes)]
        place(music,synth(.34,note,11),start+.027,.026,-.10)
        place(music,percussion(.081,68),start+.54*beat,.028,.25)
        if i%4 in (0,2):
            place(music,synth(.16,66,23,-85),start,.047)
        else:
            place(music,percussion(.11,40),start,.042,-.13)
        if i%8 in (2,6):
            place(music,synth(.38,note*2,16),start+.27*beat,.017,.19)
    accents=((.31,'red-card whistle'),(5.33,'scoring thud'),(10.73,'substitution desk tap'),
             (12.68,'glove pop'),(15.05,'blocked ball'),(17.82,'three hundred minutes beep'))
    for i in (0,5):
        start=accents[i][0];place(foley,synth(.14,1260,28,420),start,.064,-.09)
    for i in (1,4):
        start=accents[i][0];place(foley,synth(.18,96,23,-133),start,.11)
        place(foley,percussion(.11,28),start,.092,.10)
    for i in (2,3):
        start=accents[i][0];place(foley,percussion(.22,19),start,.148,-.16)
        place(foley,synth(.10,494,29,-250),start+.09,.048,.12)
    quote_t=QUOTE_START/FPS;quote_length=(QUOTE_END-QUOTE_START)/FPS
    music*=np.interp(t,[0,.36,9.95,10.43,11.50,12.41,12.77,14.2,24.45,26.64,quote_t,
                       QUOTE_END/FPS,32.87,DURATION],[.32,.82,.83,.44,.85,.85,.25,.86,.81,.41,0,0,.24,0])[:,None]
    cmd=['ffmpeg','-v','error','-ss',str(QUOTE_LOCAL),'-i',str(SOURCE),'-vn','-ar',str(RATE),
         '-ac','2','-t',str(quote_length),'-f','f32le','-']
    q=np.frombuffer(sp.check_output(cmd),dtype=np.float32).reshape(-1,2).copy()
    gain=.65/max(.27,np.max(np.abs(q)))
    fade=round(.018*RATE)
    q[:fade]*=np.linspace(0,1,fade)[:,None];q[-fade:]*=np.linspace(1,0,fade)[:,None]
    start=round(quote_t*RATE);sync[start:start+len(q)]=q*gain
    voice,sr=sf.read(HERE/'157-voice.wav',dtype='float32')
    assert sr==RATE and voice.ndim==1
    speech=np.zeros(len(t));speech[:len(voice)]=voice
    stems=(('score.wav',music),('foley.wav',foley),('white-house-quote.wav',sync),
           ('mix-before-mastering.wav',music+foley+sync+speech[:,None]))
    for name,audio in stems:
        sf.write(PARTS/name,audio,RATE,subtype='PCM_24')
    sp.run(['ffmpeg','-v','error','-y','-i',str(PARTS/'mix-before-mastering.wav'),'-af',
            'loudnorm=I=-14:TP=-1.5:LRA=6,aresample=44100','-c:a','pcm_s24le',str(PARTS/'mix.wav')],check=True)
    (HERE/'qa'/'audio-cues.json').write_text(json.dumps({
        'music_bpm':124,'effects':accents,'quote_source_time':[QUOTE_LOCAL,QUOTE_LOCAL+quote_length],
        'quote_output_time':[quote_t,quote_t+quote_length],
    },indent=2)+'\n')


if __name__=='__main__':
    main()
