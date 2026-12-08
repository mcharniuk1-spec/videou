"""Original 176 instrumental and football transition effects."""

from pathlib import Path
import wave

import numpy as np

SR = 48_000
BEAT = 60 / 108
ROOT = Path(__file__).resolve().parent


def note(midi):
    return 440 * 2**((midi-69)/12)


def render_audio(shots, fps, duration):
    rng = np.random.default_rng(176)
    frames = round(SR*duration)
    music = np.zeros((frames,2),dtype=np.float32)
    effects = np.zeros_like(music)
    cues = []

    def ts(seconds):
        return np.arange(round(seconds*SR))/SR

    def add(target, when, audio, pan=0):
        start = round(when*SR)
        count = min(len(audio),frames-start)
        if count <= 0:
            return
        gain = np.array([1-max(0,pan),1+min(0,pan)])
        target[start:start+count] += audio[:count,None]*gain

    roots = (38,41,43,36)
    for i in range(round(duration / BEAT) + 1):
        when = i*BEAT
        root = roots[(i//4)%4]
        t = ts(.44)
        frequency = note(root + (0,0,12,7)[i%4])
        envelope = (1-np.exp(-150*t))*np.exp(-7*t)
        bass = .071*envelope*(np.sin(2*np.pi*frequency*t)+.18*np.sin(4*np.pi*frequency*t))
        add(music,when,bass)
        if i%4 in {0,2}:
            t = ts(.23)
            kick = .079*np.sin(2*np.pi*(44*t+4.0*(1-np.exp(-25*t))))*np.exp(-16*t)
            add(music,when,kick)
        for step in (0,.5):
            t = ts(.1)
            noise = rng.normal(0,1,len(t))
            hat = .014*np.diff(noise,prepend=0)*np.exp(-40*t)
            add(music,when+BEAT*step,hat, .2 if step else -.22)
        for step in (.25,.75):
            t = ts(.38)
            melody = note(root+24+(0,7,12,3,7,3,12,7)[2*(i%4)+int(step>.5)])
            chime = .029*np.sin(2*np.pi*melody*t)*(1-np.exp(-60*t))*np.exp(-13*t)
            add(music,when+BEAT*step,chime,-.25 if step<.5 else .25)

    def effect(kind):
        t = ts(.45)
        noise = rng.normal(0,1,len(t))
        if kind == 'crossbar':
            return .107*np.exp(-11*t)*sum(np.sin(2*np.pi*f*t)*g for f,g in ((402,1),(893,.47),(1671,.32)))
        if kind == 'kick':
            return .062*np.exp(-36*t)*(np.sin(2*np.pi*(135*t+1.6*(1-np.exp(-30*t))))+.3*noise)
        if kind == 'glove':
            return .038*np.exp(-26*t)*np.convolve(noise,np.ones(10)/10,mode='same')+.033*np.exp(-25*t)*np.sin(2*np.pi*93*t)
        if kind == 'net':
            crackle = np.diff(noise,prepend=0)
            return .019*(1-np.exp(-92*t))*np.exp(-10*t)*crackle+.044*np.exp(-13*t)*np.sin(2*np.pi*96*t)
        t = ts(.63)
        tail = (1-np.exp(-160*t))*np.exp(-6*t)
        return .033*tail*(np.sin(2*np.pi*note(62)*t)+np.sin(2*np.pi*note(69)*t)+.5*np.sin(2*np.pi*note(74)*t))

    previous = None
    for shot in shots:
        start = shot['start_frame']/fps
        length = (shot['end_frame']-shot['start_frame'])/fps
        scene = shot['scene']
        events = {'bar':((.33,'crossbar'),),'strike':((.31,'kick'),(.66,'crossbar')),'cross':((.29,'kick'),),
                  'glove':((.4,'glove'),),'volley':((.31,'kick'),(.87,'net'))}
        if scene in {'score','100'} and scene != previous:
            events[scene] = ((.06,'score'),)
        for position,kind in events.get(scene,()):
            at = start+position*length
            add(effects,at,effect(kind))
            cues.append((round(at,3),kind))
            left = max(0,round(SR*(at-.12)))
            right = min(frames,round(SR*(at+.31)))
            ramp = np.sin(np.linspace(0,np.pi,right-left))**2
            music[left:right] *= (1-.70*ramp[:,None])
        previous = scene
    fade = min(round(.6*SR),frames//2)
    music[-fade:] *= np.linspace(1,0,fade)[:,None]
    audio = np.int16(np.clip(music+effects,-.99,.99)*32767)
    output = ROOT / '176-music-and-foley.wav'
    with wave.open(str(output),'wb') as sound:
        sound.setparams((2,2,SR,0,'NONE','not compressed'))
        sound.writeframes(audio.tobytes())
    (ROOT / '176-sound-cues.tsv').write_text('second\teffect\n'+''.join(f'{at}\t{kind}\n' for at,kind in cues))
    return output
