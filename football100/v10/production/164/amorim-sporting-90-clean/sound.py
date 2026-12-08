"""Original muted bass percussion and football or press-camera accents for the Short."""

from pathlib import Path
import wave

import numpy as np

ROOT=Path(__file__).resolve().parent
RATE=48_000
BEAT=60/121
EVENTS=((2.01,'camera shutter'),(6.05,'record pulse'),(10.44,'record pulse'),(14.22,'record pulse'),
        (17.16,'air sweep'),(18.25,'award hit'),(23.25,'camera shutter'),(29.14,'boot impact'))


def times(seconds):
    return np.arange(round(seconds*RATE),dtype=np.float64)/RATE


def mix(seconds):
    rng=np.random.default_rng(164)
    track=np.zeros((round(RATE*seconds),2),dtype=np.float64)

    def play(at,signal,pan=0):
        first=round(at*RATE)
        n=min(len(signal),len(track)-first)
        if n>0:
            track[first:first+n]+=signal[:n,None]*np.array([1-max(0,pan),1+min(0,pan)])

    t=times(.42)
    for beat in range(round(seconds/BEAT)+1):
        at=beat*BEAT
        note=(40,40,43,41,38,38,45,43)[beat%8]
        f=440*2**((note-69)/12)
        colour=(np.sin(2*np.pi*f*t)+.18*np.sin(4*np.pi*f*t)+.13*np.sin(6*np.pi*f*t))
        play(at,.068*colour*(1-np.exp(-66*t))*np.exp(-7*t))
        partial=f*(4 if beat%4 in {1,3} else 6)
        pluck=np.sin(2*np.pi*partial*t)+.4*np.sin(2*np.pi*partial*t*1.498)
        play(at+BEAT*.32,.019*pluck*(1-np.exp(-54*t))*np.exp(-8*t),.4 if beat%2 else -.4)
        hat=np.diff(rng.normal(0,1,len(t)),prepend=0)*np.exp(-37*t)
        play(at+BEAT*.52,.0085*hat,.28 if beat%2 else -.28)
        if beat%2==0:
            play(at,.048*np.sin(2*np.pi*(44*t+2.55*(1-np.exp(-35*t))))*np.exp(-18*t))
    for at,kind in EVENTS:
        noise=rng.normal(0,1,len(t))
        if kind in {'boot impact','award hit'}:
            hit=(np.sin(2*np.pi*100*t)+.22*noise)*np.exp(-22*t)
        elif kind in {'camera shutter','air sweep'}:
            rise=(1-np.exp(-38*t)) if kind=='air sweep' else 1
            hit=.72*np.diff(noise,prepend=0)*np.exp(-22*t)*rise
        else:
            hit=(np.sin(2*np.pi*554*t)+.42*np.sin(2*np.pi*831*t))*np.exp(-8*t)*(1-np.exp(-110*t))
        play(at,.076*hit)
    fade=round(.67*RATE)
    track[-fade:]*=np.linspace(1,0,fade)[:,None]
    out=ROOT/'164-music-and-foley.wav'
    with wave.open(str(out),'wb') as audio:
        audio.setparams((2,2,RATE,0,'NONE','not compressed'))
        audio.writeframes((track.clip(-.99,.99)*10.447).astype('<i2').tobytes())
    (ROOT/'164-sound-cues.tsv').write_text('second\teffect\n'+''.join(f'{at:.2f}\t{kind}\n' for at,kind in EVENTS))
    return out
