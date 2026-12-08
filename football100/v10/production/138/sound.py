"""Original pulse and football Foley for episode 138."""

from pathlib import Path
import wave

import numpy as np

SR = 48_000
BEAT = 60/102
ROOT = Path(__file__).resolve().parent


def render_mix_layers(shots,fps,duration):
    rng=np.random.default_rng(138)
    frames=round(duration*SR)
    bed=np.zeros((frames,2),dtype=np.float32)
    foley=np.zeros_like(bed)
    cues=[]

    def ts(seconds):
        return np.arange(round(seconds*SR))/SR

    def add(target,start,sound,pan=0):
        at=round(start*SR)
        n=min(len(sound),frames-at)
        if n>0:
            target[at:at+n]+=sound[:n,None]*np.array([1-max(0,pan),1+min(0,pan)])

    for i in range(round(duration/BEAT)+1):
        when=i*BEAT
        root=(36,43,41,38,34,41,39,45)[i%8]
        f=440*2**((root-69)/12)
        t=ts(.55)
        bass=(np.sin(2*np.pi*f*t)+.18*np.sin(4*np.pi*f*t))*(1-np.exp(-84*t))*np.exp(-5.3*t)
        add(bed,when,.072*bass)
        noise=rng.normal(0,1,len(t))
        hat=.0092*np.diff(noise,prepend=0)*np.exp(-40*t)
        add(bed,when+.48*BEAT,hat,-.25 if i%2 else .25)
        if i%4 in {0,2}:
            kick=.05*np.sin(2*np.pi*(52*t+2.7*(1-np.exp(-32*t))))*np.exp(-19*t)
            add(bed,when,kick)
        t=ts(.42)
        chime=.018*(np.sin(2*np.pi*4*f*t)+.38*np.sin(2*np.pi*6*f*t))*np.exp(-6.4*t)*(1-np.exp(-55*t))
        add(bed,when+BEAT*.25,chime,.3 if i%2 else -.3)

    for shot in shots:
        start=shot['start_frame']/fps
        end=shot['end_frame']/fps
        key=shot['scene']
        events={'ink':((.12,'pen stroke'),),'cup':((.14,'trophy chime'),(.62,'trophy chime')),
                'deal':((.12,'score hit'),),'calendar':((.23,'calendar tick'),(.56,'calendar tick'),(.90,'calendar tick'))}
        if shot['headline']=='THE HANDSHAKE':
            events['archive']=((.46,'handshake tick'),)
        for q,kind in events.get(key,()):
            at=start+q*(end-start)
            t=ts(.37)
            noise=rng.normal(0,1,len(t))
            if kind=='trophy chime':
                sound=.057*np.exp(-7*t)*(1-np.exp(-110*t))*(np.sin(2*np.pi*440*t)+.58*np.sin(2*np.pi*659*t))
            elif kind=='pen stroke':
                sound=.019*np.exp(-13*t)*np.diff(noise,prepend=0)*(1-np.exp(-67*t))
            else:
                sound=.081*np.exp(-25*t)*(np.sin(2*np.pi*107*t)+.2*noise)
            add(foley,at,sound)
            cues.append((round(at,3),kind))
    n=round(.55*SR)
    bed[-n:]*=np.linspace(1,0,n)[:,None]
    result=ROOT/'138-music-and-foley.wav'
    with wave.open(str(result),'wb') as out:
        out.setparams((2,2,SR,0,'NONE','not compressed'))
        out.writeframes(np.int16(np.clip(bed+foley,-.99,.99)*32767).tobytes())
    (ROOT/'138-sound-cues.tsv').write_text('second\teffect\n'+''.join(f'{at}\t{kind}\n' for at,kind in cues))
    return result
