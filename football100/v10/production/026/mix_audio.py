"""Compose the 026 neo-synthwave bed, match accents, speech ducking and stems."""

import json
import math
from pathlib import Path
import runpy
import subprocess

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
TOOLS = runpy.run_path(str(HERE.parent/'101/mix_audio.py'))
SR = TOOLS['SR']
axis = TOOLS['axis']
add = TOOLS['add']
env = TOOLS['envelope']
rng = np.random.default_rng(20261201026)
TAU = math.tau
BPM = 106

def raw_note(t, root, phase=0):
    return sum(np.sin(TAU*root*t*partial+phase)/partial**1.65 for partial in range(1,7))

def filtered_click(t):
    return np.diff(np.pad(rng.normal(0,.35,len(t)),(1,0)))

def bed(n):
    music=np.zeros((n,2))
    beat=60/BPM
    prog=[(0,3,7,10),(-2,2,5,9),(-4,0,3,7),(-7,-3,0,5)]
    for i in range(math.ceil(n/SR/beat)):
        t0=i*beat
        chord=prog[(i//4)%4]
        root=73.416*2**(chord[0]/12)
        t=axis(.44)
        sub=raw_note(t,root) * env(t,.009,.145)
        add(music,t0,sub,.125)
        if i%4 in (0,2):
            th=axis(.27)
            add(music,t0,np.sin(TAU*(44*th+1.6*(1-np.exp(-th/.037))))*env(th,.005,.056),.13)
        if i%4 in (1,3):
            th=axis(.18)
            add(music,t0,(filtered_click(th)+.32*np.sin(TAU*155*th))*env(th,.004,.046),.094,.12)
        for k in (0,1):
            arp=axis(.32)
            note=root*4.0*2**((chord[(i+k)%4]-chord[0])/12)
            line=raw_note(arp,note,phase=.33*k)*env(arp,.022,.085)
            add(music,t0+k*beat*.49,line,.038,-.5 if k==1 else .43)
        if i%4==0:
            pad=axis(2.1)
            for k,offset in enumerate(chord):
                tone=146.83*2**(offset/12)
                line=(np.sin(TAU*tone*pad)+.54*np.sin(TAU*tone*1.003*pad))*env(pad,.32,.71)
                add(music,t0,line,.036,(-.58,.44,-.39,.63)[k])
    return music

def build():
    voice_meta=json.loads((HERE/'voice-beat-timing.json').read_text())
    seconds=voice_meta['seconds']
    beats=voice_meta['beats']
    full=math.ceil((seconds+.85)*24)/24
    n=round(full*SR)
    music=bed(n)
    effects=np.zeros_like(music)
    c=round(beats[2]['start']*24)/24+.0
    cues=[
        (.17,'scoreboard power-up',.10),
        (c+58/24+.83,'free kick boot contact',.18),
        (c+58/24+1.4,'rising air moving across goal',.15),
        (c+58/24+2.94,'short net flutter',.15),
        (round(beats[5]['start']*24)/24+.72,'referee whistle on the 57th minute',.082),
        (seconds-.05,'soft brand close',.065)
    ]
    for ix,(stamp,_,gain) in enumerate(cues):
        t=axis((.40,.43,1.67,.43,.65,.51)[ix])
        signal=[
            lambda: np.sin(TAU*(500*t+410*t*t))*env(t,.014,.078),
            lambda: (.60*np.sin(TAU*(111*t-95*t*t))+.48*filtered_click(t))*env(t,.004,.072),
            lambda: np.convolve(filtered_click(t), np.hanning(55)/np.hanning(55).sum(),mode='same')*18*env(t,.22,.52),
            lambda: filtered_click(t)*env(t,.006,.12) + .18*np.sin(TAU*175*t)*env(t,.006,.10),
            lambda: (np.sin(TAU*(1470*t+120*t*t))+.4*np.sin(TAU*2090*t))*(.62+.38*np.sin(TAU*23*t))*env(t,.008,.18),
            lambda: (np.sin(TAU*370*t)+.4*np.sin(TAU*494*t))*env(t,.028,.16)
        ][ix]()
        add(effects,stamp,signal,gain,(-.18,-.34,.52,.22,.10,.00)[ix])
        if ix in (1,3,4):
            a=max(0,round((stamp-.16)*SR))
            b=min(n,round((stamp+.20)*SR))
            music[a:b]*=(.40+.60*np.abs(np.linspace(-1,1,b-a)))[:,None]
    dry=subprocess.run(['ffmpeg','-v','error','-i',str(HERE/'voice-dry.wav'),
        '-af','highpass=f=82,acompressor=threshold=0.105:ratio=2:attack=7:release=92:makeup=1.6',
        '-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True)
    voice=np.zeros(n)
    spoken=np.frombuffer(dry.stdout,dtype=np.float32)
    voice[:len(spoken)]=spoken
    step=SR//100
    rms=np.sqrt(np.mean(np.pad(voice,(0,(-n)%step)).reshape(-1,step)**2,axis=1))
    trigger=np.clip(rms/.084,0,1)
    trigger=np.convolve(trigger,np.ones(16)/16,mode='same')
    trigger=np.interp(np.arange(n)/step,np.arange(len(trigger)),trigger)
    music*= (.55-.43*trigger)[:,None]
    tail=round((seconds-.2)*SR)
    music[tail:]*=np.linspace(1,0,n-tail)[:,None]
    mix=.76*voice[:,None]+music+effects*(.83-.24*trigger[:,None])
    for name,value in [('music-ducked',music),('sfx',effects),('mix-pre',mix)]:
        sf.write(HERE/f'audio/{name}.wav',value,SR,subtype='PCM_24')
    (HERE/'audio/cues.json').write_text(json.dumps({'bpm':BPM,'copyright':'Original procedural About Football arrangement, no third-party samples',
        'cues':[{'time':round(t,3),'label':k} for t,k,_ in cues]},indent=2)+'\n')

if __name__=='__main__':
    build()
