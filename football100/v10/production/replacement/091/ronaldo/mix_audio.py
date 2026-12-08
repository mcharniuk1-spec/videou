"""Generate an original 119 BPM Belém synth arrangement and football effects for replacement 091."""

import json
import math
from pathlib import Path
import runpy
import subprocess

import numpy as np
import soundfile as sf

HERE=Path(__file__).resolve().parent
MIX=runpy.run_path(str(HERE.parents[2]/'101/mix_audio.py'))
RATE=MIX['SR']
axis=MIX['axis']
add=MIX['add']
env=MIX['envelope']
rng=np.random.default_rng(202612019122)
TAU=math.tau
BPM=119

def sine(hz,t):
    return np.sin(TAU*hz*t)

def noise(t):
    return rng.normal(0,.35,len(t))

def high(t):
    return np.diff(np.pad(noise(t),(1,0)))

def synth(length):
    out=np.zeros((length,2))
    beat=60/BPM
    progression=((0,3,7,11),(-2,2,7,10),(-5,2,5,9),(-4,3,8,11))
    for n in range(math.ceil(length/RATE/beat)):
        start=n*beat
        chord=progression[(n//4)%4]
        root=73.42*2**(chord[0]/12)
        t=axis(.42)
        add(out,start,(sine(root,t)+.27*sine(root*2,t))*env(t,.014,.14),.12)
        k=axis(.29)
        add(out,start,np.sin(TAU*(54*k+1.18*(1-np.exp(-k/.028))))*env(k,.004,.046),.115)
        if n%2==1:
            s=axis(.16)
            add(out,start,(high(s)+.13*sine(221,s))*env(s,.004,.046),.098,-.10)
        for i in (0,1,2):
            q=axis(.26)
            hz=293.67*2**(chord[(n+i)%4]/12)
            tone=(sine(hz,q)+.26*sine(hz*2.013,q)+.19*sine(hz*3,q))*env(q,.011,.078)
            add(out,start+.26*beat*i,tone,.048,(-.35,.54,.19)[i])
        if n%4==0:
            s=axis(1.76)
            for i,transpose in enumerate(chord):
                hz=146.83*2**(transpose/12)
                add(out,start,(sine(hz,s)+.27*sine(hz*1.003,s))*env(s,.18,.56),.028,(-.45,.38,-.31,.55)[i])
    return out

def build():
    meta=json.loads((HERE/'voice-beat-timing.json').read_text())
    seconds=meta['seconds']
    start=[round(row['start']*24)/24 for row in meta['beats']]
    duration=math.ceil((seconds+.85)*24)/24
    count=round(RATE*duration)
    music,fx=synth(count),np.zeros((count,2))
    cues = [
        (.14, 'opening scoreboard ident', 'button'),
        (start[1] + .40, 'golden ball reveal', 'button'),
        (start[2] + .96, 'medal detail transition', 'button'),
        (start[4] + 1.15, 'football boot contact illustration', 'contact'),
        (start[4] + 2.45, 'synthetic crowd after the illustrated strike', 'crowd'),
        (start[4] + 6.66, 'table row change', 'button'),
        (start[4] + 9.94, 'opening defeat whistle', 'whistle'),
        (seconds - .05, 'site ident', 'button')
    ]
    for index, (time, label, event) in enumerate(cues):
        t = axis(.62 if event in ('whistle', 'crowd') else .32)
        if event == 'net':
            signal = high(t) * env(t, .027, .11)
            gain = .07
        elif event == 'whistle':
            signal = (sine(1450, t) + .27*sine(2135, t)) * (1 + .26*sine(24, t)) * env(t, .006, .125)
            gain = .088
        elif event == 'button':
            signal = (sine(658, t) + .24*sine(1343, t)) * env(t, .008, .053)
            gain = .043
        elif event == 'crowd':
            signal = np.convolve(noise(t), np.ones(13) / 13, mode='same') * env(t, .092, .19)
            gain = .46
        else:
            signal = (.7*np.sin(TAU*(105*t-110*t*t)) + .29*high(t)) * env(t, .005, .068)
            gain = .148
        add(fx, time, signal, gain, (-.26, .19, -.04)[index % 3])
        if event in ('contact', 'whistle'):
            a = max(0, round((time-.09)*RATE))
            b = min(count, round((time+.21)*RATE))
            music[a:b] *= (.32 + .68*np.abs(np.linspace(-1,1,b-a)))[:,None]
    dry=subprocess.run(['ffmpeg','-v','error','-i',str(HERE/'voice-dry.wav'),
        '-af','highpass=f=82,acompressor=threshold=0.105:ratio=2:attack=7:release=92:makeup=1.6',
        '-ar',str(RATE),'-ac','1','-f','f32le','-'],capture_output=True,check=True)
    words=np.frombuffer(dry.stdout,dtype=np.float32)
    voice=np.zeros(count)
    voice[:len(words)]=words
    step=RATE//100
    energy=np.sqrt(np.mean(np.pad(voice,(0,(-count)%step)).reshape(-1,step)**2,axis=1))
    trigger=np.clip(energy/.085,0,1)
    trigger=np.convolve(trigger,np.ones(16)/16,mode='same')
    trigger=np.interp(np.arange(count)/step,np.arange(len(trigger)),trigger)
    music *= (.55-.43*trigger)[:,None]
    quote=meta['quote_window']
    a,b=(round(quote[key]*RATE/24) for key in ('first','end'))
    fade=min(round(.18*RATE),a,count-b)
    music[a-fade:a] *= np.linspace(1,0,fade)[:,None]
    music[a:b]=0
    music[b:b+fade] *= np.linspace(0,1,fade)[:,None]
    fx[a:b]=0

    tail=round((seconds-.2)*RATE)
    music[tail:]*=np.linspace(1,0,count-tail)[:,None]
    mix=.76*voice[:,None]+music+fx*(.85-.24*trigger[:,None])
    for name,value in [('music-ducked',music),('sfx',fx),('mix-pre',mix)]:
        sf.write(HERE/f'audio/{name}.wav',value,RATE,subtype='PCM_24')
    (HERE/'audio/cues.json').write_text(json.dumps({'bpm':BPM,'copyright':'Original procedural About Football arrangement, no third-party samples',
        'cues':[{'time':round(t,3),'label':k} for t,k,_ in cues]},indent=2)+'\n')

if __name__=='__main__':
    build()
