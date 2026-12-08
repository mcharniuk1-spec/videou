"""Original hand-drum rhythm, boot impact and goalpost accents for episode 135."""

from pathlib import Path
import wave

import numpy as np

ROOT=Path(__file__).resolve().parent
RATE=44100
TEMPO=154
EVENTS=((1.39,'boot'),(3.00,'shutter'),(5.71,'hit'),(7.21,'shutter'),(11.25,'chime'),
        (13.19,'hit'),(15.71,'post'),(17.37,'air'),(18.47,'boot'),(20.54,'hit'),
        (22.31,'chime'),(24.28,'chime'),(26.77,'boot'))


def mix(duration):
    rng=np.random.default_rng(20250809)
    frames=round(duration*RATE)
    audio=np.zeros((frames,2))
    t=np.arange(round(.5*RATE))/RATE
    noise=rng.uniform(-1,1,len(t))
    snap=np.diff(noise,prepend=0)

    def play(at, data, pan=0):
        offset=round(at*RATE)
        n=min(len(data),frames-offset)
        if n>0:
            audio[offset:offset+n] += data[:n,None]*np.array([1-max(0,pan),1+min(0,pan)])

    low=np.sin(2*np.pi*(56*t+3.1*(1-np.exp(-35*t))))*np.exp(-22*t)
    mid=(np.sin(2*np.pi*(136*t+.55*(1-np.exp(-130*t))))+.3*noise)*np.exp(-46*t)
    hat=snap*np.exp(-78*t)
    for i in range(round(duration*TEMPO/60)):
        beat=i*60/TEMPO
        if i%4 in (0,2):
            play(beat,.094*low)
        if i%4 in (1,3):
            play(beat+.015,.06*mid,.32 if i%4==1 else -.32)
        play(beat+.17,.009*hat,-.4)
        play(beat+.31,.014*hat,.34)
        root=(34,41,50,45,38,43,52,36)[i%8]
        f=440*2**((root-69)/12)
        bass=(np.sin(2*np.pi*f*t)+.18*np.sin(4*np.pi*f*t))*np.exp(-9*t)*(1-np.exp(-65*t))
        play(beat+.08,.042*bass)
    effects={
        'shutter':.055*hat,
        'boot':.042*mid+.065*low,
        'hit':.09*low+.024*hat,
        'chime':.043*(np.sin(2*np.pi*656*t)+.34*np.sin(2*np.pi*984*t))*np.exp(-13*t),
        'post':.062*(np.sin(2*np.pi*736*t)+.47*np.sin(2*np.pi*1451*t))*np.exp(-24*t)+.024*hat,
        'air':.025*snap*(1-np.exp(-40*t))*np.exp(-14*t),
    }
    for at,kind in EVENTS:
        play(at,effects[kind])
    fade=round(1.45*RATE)
    ramp=round(1.8*RATE)
    audio[:ramp] *= np.linspace(.035,.88,ramp)[:,None]
    audio[-fade:] *= np.linspace(1,0,fade)[:,None]
    path=ROOT/'135-music-and-foley.wav'
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes(np.rint(audio.clip(-.99,.99)*32767).astype('<i2').tobytes())
    (ROOT/'135-sound-cues.tsv').write_text('second\teffect\n'+''.join(f'{at:.2f}\t{kind}\n' for at,kind in EVENTS))
    return path
