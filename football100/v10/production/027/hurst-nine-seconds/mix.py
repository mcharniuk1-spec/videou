"""Mix the British narration and local football Foley with a original football crowd pulse."""

from pathlib import Path
import subprocess as sp
import wave

import numpy as np


HERE=Path(__file__).resolve().parent
RATE=44_100
rng=np.random.default_rng(19660730)


def synth(duration, frequency, decay, sweep=0.0):
    t = np.arange(round(RATE * duration)) / RATE
    phase = 2 * np.pi * (frequency * t + sweep * t * t / 2)
    envelope = (1 - np.exp(-1000 * t)) * np.exp(-decay * t)
    return np.sin(phase) * envelope


def percussion(duration, decay):
    breath = rng.normal(0, .35, round(RATE * duration))
    t = np.arange(len(breath)) / RATE
    return np.convolve(breath, np.array([.22, .36, .29, .13]), mode='same') * np.exp(-decay * t)


def place(mix, wave, start, level, pan=0.0):
    first = round(start * RATE)
    if first >= len(mix):
        return
    wave = wave[:len(mix) - first]
    gains = np.array([1 - pan, 1 + pan]) * level
    mix[first:first + len(wave)] += wave[:, None] * gains


def main(duration,reflective_start,goal_start,quote_times):
    t=np.arange(round(duration*RATE))/RATE
    score=np.zeros((len(t),2))
    foley=np.zeros_like(score)
    beat=60/128
    bass=(46.25,69.30,61.74,77.78)
    for i,start in enumerate(np.arange(.12,duration,beat)):
        note=bass[i//8%4]
        place(score,synth(.34,note,9),start,.035,-.12)
        place(score,percussion(.062,60),start+beat*.48,.020,.24)
        if i%4 in (0,2):
            place(score,synth(.20,69,21,-109),start,.028)
        if i%4 in (1,3):
            place(score,percussion(.14,28),start+.008,.026,-.13)
        if i%8 in (2,6):
            place(score,synth(.31,note*5,10),start+beat*.31,.016,.16)
    for start in (2.04,goal_start-.06,goal_start+2.35):
        place(foley,percussion(.14,32),start,.049,-.04)
        place(foley,synth(.10,134,30,-219),start,.041,.03)
    place(foley,synth(.14,1050,22,510),goal_start+.66,.010,.24)
    silence = np.interp(t,[0,reflective_start-.35,reflective_start+.19,duration-.42,duration],
                        [.89,1,.32,.4,0])
    score*=silence[:,None]
    for first,last in quote_times:
        attenuation = np.interp(t,[first-.08,first,last,last+.12],[1,.18,.18,1])
        score *= attenuation[:,None]
    with wave.open(str(HERE/'voice.wav'),'rb') as stream:
        assert stream.getframerate()==RATE and stream.getnchannels()==1 and stream.getsampwidth()==2
        voice=np.frombuffer(stream.readframes(stream.getnframes()),dtype='<i2').astype(np.float32)/32768
    speech=np.zeros(len(t))
    speech[:len(voice)]=voice
    for name,value in [('hurst-nine-seconds-pulse.wav',score),('football-foley.wav',foley),
                       ('mix-dry.wav',score+foley+speech[:,None])]:
        pcm=np.round(np.clip(value,-1,.99996)*32768).astype('<i2').tobytes()
        with wave.open(str(HERE/'media'/name),'wb') as stream:
            stream.setparams((2,2,RATE,0,'NONE','not compressed'))
            stream.writeframes(pcm)
    sp.run(['ffmpeg','-v','error','-y','-i',str(HERE/'media'/'mix-dry.wav'),
            '-af','loudnorm=I=-14.4:TP=-1.5:LRA=6,aresample=44100','-c:a','pcm_s24le',
            str(HERE/'media'/'mix.wav')],check=True)


if __name__=='__main__':
    raise SystemExit('Run render.py with the synchronized footage and quote times.')
