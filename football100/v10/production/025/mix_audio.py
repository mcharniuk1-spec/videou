"""Generate an original 118 BPM synth arrangement and chronological effects for 025."""

import json
import math
from pathlib import Path
import runpy
import subprocess

import numpy as np
import soundfile as sf

HERE=Path(__file__).resolve().parent
MIX=runpy.run_path(str(HERE.parent/'101/mix_audio.py'))
RATE=MIX['SR']
axis=MIX['axis']
add=MIX['add']
env=MIX['envelope']
rng=np.random.default_rng(20261201025)
TAU=math.tau
BPM=118

def sine(hz,t):
    return np.sin(TAU*hz*t)

def noise(t):
    return rng.normal(0,.35,len(t))

def high(t):
    return np.diff(np.pad(noise(t),(1,0)))

def synth(length):
    out=np.zeros((length,2))
    beat=60/BPM
    progression=((0,7,10,14),(-2,5,8,12),(-4,3,7,10),(3,7,10,12))
    for n in range(math.ceil(length/RATE/beat)):
        start=n*beat
        chord=progression[(n//4)%4]
        root=61.735*2**(chord[0]/12)
        t=axis(.42)
        add(out,start,(sine(root,t)+.27*sine(root*2,t))*env(t,.014,.14),.12)
        k=axis(.29)
        add(out,start,np.sin(TAU*(54*k+1.18*(1-np.exp(-k/.028))))*env(k,.004,.046),.115)
        if n%2==1:
            s=axis(.16)
            add(out,start,(high(s)+.13*sine(221,s))*env(s,.004,.046),.098,-.10)
        for i in (0,1,2):
            q=axis(.26)
            hz=244.6*2**(chord[(n+i)%4]/12)
            tone=(sine(hz,q)+.26*sine(hz*2.013,q)+.19*sine(hz*3,q))*env(q,.011,.078)
            add(out,start+.26*beat*i,tone,.048,(-.35,.54,.19)[i])
        if n%4==0:
            s=axis(1.76)
            for i,transpose in enumerate(chord):
                hz=123.47*2**(transpose/12)
                add(out,start,(sine(hz,s)+.27*sine(hz*1.003,s))*env(s,.18,.56),.028,(-.45,.38,-.31,.55)[i])
    return out

def build():
    meta=json.loads((HERE/'voice-beat-timing.json').read_text())
    seconds=meta['seconds']
    start=[round(row['start']*24)/24 for row in meta['beats']]
    duration=math.ceil((seconds+.85)*24)/24
    count=round(RATE*duration)
    music,fx=synth(count),np.zeros((count,2))
    cues=[(.15,'opening digital tally'),
          (start[2]+2.20+.86,'corner contact'),
          (start[2]+2.20+2.35,'saved header'),
          (start[3]+2.5+.45,'first pass'),
          (start[3]+2.5+1.65,'second pass'),
          (start[3]+2.5+2.84,'scoring impact'),
          (start[5]+.52,'half-time whistle'),
          (seconds-.10,'soft site ident')]
    for index,(time,label) in enumerate(cues):
        t=axis((.32,.36,.33,.23,.23,.51,.55,.49)[index])
        if index==0 or index==7:
            signal=(sine(620 if index==0 else 462,t)+.22*sine(920,t))*env(t,.009,.094)
            gain=.06
        elif index==6:
            signal=(sine(1380,t)+.25*sine(2120,t))*(.67+.33*sine(22,t))*env(t,.008,.145)
            gain=.074
        else:
            signal=(.66*np.sin(TAU*(110*t-100*t*t))+.36*high(t))*env(t,.004,.064)
            gain=.18 if index in (1,2,5) else .11
        add(fx,time,signal,gain,-.30+.61*(index%3)/2)
        if index in (1,5,6):
            a=max(0,round((time-.09)*RATE))
            b=min(count,round((time+.21)*RATE))
            music[a:b]*=(.41+.59*np.abs(np.linspace(-1,1,b-a)))[:,None]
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
    music*= (.55-.43*trigger)[:,None]
    tail=round((seconds-.2)*RATE)
    music[tail:]*=np.linspace(1,0,count-tail)[:,None]
    mix=.76*voice[:,None]+music+fx*(.85-.24*trigger[:,None])
    for name,value in [('music-ducked',music),('sfx',fx),('mix-pre',mix)]:
        sf.write(HERE/f'audio/{name}.wav',value,RATE,subtype='PCM_24')
    (HERE/'audio/cues.json').write_text(json.dumps({'bpm':BPM,'copyright':'Original procedural About Football arrangement, no third-party samples',
        'cues':[{'time':round(t,3),'label':k} for t,k in cues]},indent=2)+'\n')

if __name__=='__main__':
    build()
