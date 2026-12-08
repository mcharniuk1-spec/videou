"""Original terrace pulse and football timing effects for Palmer's final."""

from pathlib import Path
import wave

import numpy as np

SR = 48_000
BEAT = 60/108
ROOT = Path(__file__).resolve().parent


def render_mix_layers(shots, fps, duration):
    rng = np.random.default_rng(20250713)
    frames = round(duration*SR)
    bed = np.zeros((frames, 2), dtype=np.float32)
    foley = np.zeros_like(bed)
    cues = []

    def ts(seconds):
        return np.arange(round(seconds*SR))/SR

    def add(target, start, sound, pan=0):
        start = round(start*SR)
        n = min(len(sound), frames-start)
        if n>0:
            target[start:start+n] += sound[:n, None]*np.array([1-max(0,pan), 1+min(0,pan)])

    for i in range(round(duration/BEAT)+1):
        when = i*BEAT
        root = (38, 38, 45, 41, 36, 36, 43, 41)[i%8]
        f = 440*2**((root-69)/12)
        t = ts(.44)
        attack = 1-np.exp(-84*t)
        add(bed, when, .056*(np.sin(2*np.pi*f*t)+.21*np.sin(4*np.pi*f*t))*attack*np.exp(-6.3*t))
        kick = .037*np.sin(2*np.pi*(56*t+2.6*(1-np.exp(-36*t))))*np.exp(-22*t)
        if i%4!=3:
            add(bed, when, kick)
        noise = rng.normal(0, 1, len(t))
        hat = .0068*np.diff(noise, prepend=0)*np.exp(-52*t)
        add(bed, when+.50*BEAT, hat, -.27 if i%2 else .27)
        chime = .014*(np.sin(2*np.pi*4*f*t)+.30*np.sin(2*np.pi*6*f*t))*np.exp(-7.3*t)*attack
        add(bed, when+BEAT*.25, chime, .22 if i%2 else -.22)

    events = {'first': ((.11, 'score tick'), (.59, 'boot strike')), 'second': ((.12, 'score tick'), (.56, 'boot strike')),
              'assist': ((.19, 'boot strike'), (.71, 'score tick')), 'palmer': ((.32, 'trophy chime'),),
              'lift': ((.4, 'terrace swell'),), 'replay': ((.21, 'trophy chime'),)}
    headline = {'THE GOLDEN BALL.':'palmer', 'REECE JAMES LIFTS IT.':'lift', 'HE STAYED FOR THE LIFT.':'replay'}
    for shot in shots:
        start, end = shot['start_frame']/fps, shot['end_frame']/fps
        key = headline.get(shot['headline'], shot['scene'])
        for q, kind in events.get(key, ()):
            at = start+q*(end-start)
            t = ts(.44 if kind!='terrace swell' else .79)
            noise = rng.normal(0, 1, len(t))
            if kind=='trophy chime':
                signal = .057*np.exp(-7.7*t)*(1-np.exp(-103*t))*(np.sin(2*np.pi*462*t)+.49*np.sin(2*np.pi*688*t))
            elif kind=='terrace swell':
                packet = np.convolve(noise, np.hanning(120)/60, mode='same')
                signal = .24*packet*np.sin(np.pi*t/.79)**2
            else:
                hz = 102 if kind=='boot strike' else 227
                signal = .072*np.exp(-29*t)*(np.sin(2*np.pi*hz*t)+.24*noise)
            add(foley, at, signal)
            cues.append((round(at, 3), kind))
    n = round(.66*SR)
    bed[-n:] *= np.linspace(1, 0, n)[:, None]
    result = ROOT/'059-music-and-foley.wav'
    with wave.open(str(result),'wb') as out:
        out.setparams((2,2,SR,0,'NONE','not compressed'))
        out.writeframes(np.int16(np.clip(bed+foley, -.99, .99)*32767).tobytes())
    (ROOT/'059-sound-cues.tsv').write_text('second\teffect\n'+''.join(f'{at}\t{kind}\n' for at,kind in cues))
    return result
