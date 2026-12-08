"""Mix Nasri’s authentic French audio, UK narration and original football foley."""

import json
from pathlib import Path
import subprocess
import wave
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
STEM = HERE/'score-and-foley.wav'
MASTER = '116-nasri-pep.mp4'
RATE = 44100


def time(duration):
    return np.arange(round(duration * RATE)) / RATE


def place(mix, after, signal, gain, pan=0):
    start = round(after * RATE)
    count = min(len(signal),len(mix)-start)
    if count > 0:
        mix[start:start+count] += signal[:count,None] * gain * np.array([1-pan,1+pan])


def main():
    plan=json.loads((HERE/'render-plan.json').read_text())
    edit=json.loads((HERE/'116-nasri-pep-edl.json').read_text())
    duration=edit['frames']/edit['fps']
    score=np.zeros((round(RATE*duration),2),dtype=np.float32)
    rng=np.random.default_rng(1162016)
    tempo=60/119
    t=time(.34)
    boot=np.sin(2*np.pi*(57*t+1.6*(1-np.exp(-43*t))))*np.exp(-15*t)*np.minimum(1,182*t)
    t=time(.19)
    dry=rng.normal(size=len(t))
    clap=(.37*np.diff(np.append(0,dry))+.72*np.interp(t,np.linspace(0,.19,280),rng.normal(size=280)))
    clap*=np.minimum(1,290*t)*np.exp(-28*t)*(np.exp(-1000*(t-.025)**2)+.32)
    t=time(.72)
    for i, start in enumerate(np.arange(.48,duration,tempo/2)):
        frequency=[51.91,69.30,77.78,87.31,46.25,69.30,77.78,69.30][i//4%8]
        bass=(np.sin(2*np.pi*frequency*t)+.21*np.sin(2*np.pi*frequency*2.013*t))*np.minimum(1,24*t)*np.exp(-8*t)
        if i%2==0:
            place(score,start,bass,.031)
        if i%4 in (0,1,2):
            place(score,start,boot if i%4 in (0,1) else clap,.055 if i%4==0 else .024,(-.16,.22,.15,0)[i%4])
    t=time(1.46)
    for i, start in enumerate(np.arange(.81,duration-.7,3*tempo)):
        f=[207.65,277.18,311.13,349.23,185.0,277.18,311.13,277.18][i%8]
        keys=(np.sin(2*np.pi*f*t)+.39*np.sin(2*np.pi*f*1.498*t)+.29*np.sin(2*np.pi*f*2.008*t))
        keys*=np.minimum(1,40*t)*np.exp(-3.2*t)
        place(score,start,keys,.012,.27 if i%2 else -.27)
    # The pulse gives way to clear, untouched athlete wording at each source cut-in.
    for speech in edit['original_audio']:
        a,b = (round(speech[key]/24*RATE) for key in ('first','end'))
        ramp=round(.11*RATE)
        score[a-ramp:a]*=np.linspace(1,.36,ramp)[:,None]
        score[a:b]*=.36
        score[b:b+ramp]*=np.linspace(.36,1,ramp)[:,None]
    cues={phrase:first/24 for first,_,phrase in reversed(edit['caption_pulses'])}
    # Synthetic crowd and clean tap give the two numbers their own sound, with no imported audio.
    t=time(1.10)
    for i in range(10):
        texture = np.interp(t,np.linspace(0,1.10,3100),rng.normal(size=3100))
        place(score,cues['15 MINUTES']-.40+rng.uniform(0,.18),texture*np.sin(np.pi*t/1.10)**2,.022,rng.uniform(-.48,.48))
    place(score,cues['15 MINUTES'],boot,.085,.06)
    place(score,cues['TWICE'],boot,.093,-.055)
    t=time(.38)
    for i,frequency in enumerate((738,985)):
        coin=(np.sin(2*np.pi*frequency*t)+.25*np.sin(2*np.pi*frequency*2.21*t))*np.minimum(1,160*t)*np.exp(-23*t)
        place(score,cues['THREE DAYS LATER']+.085*i,coin,.044,(-.29,.29)[i])
    score[-round(.42*RATE):]*=np.linspace(1,0,round(.42*RATE))[:,None]
    with wave.open(str(STEM),'wb') as output:
        output.setparams((2,2,RATE,0,'NONE','uncompressed'))
        output.writeframes((32767*np.clip(score,-1,1)).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(OUT/'voice.wav'),'-i',str(STEM),
        '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),'-t',f'{duration:.8f}',
        '-movflags','+faststart+use_metadata_tags','-metadata','title='+plan['title'],'-metadata','artist=About Football',
        '-metadata','license=Original studio interview by ZACK, CC BY 3.0. Etihad camera Pexels License. Photos CC BY 2.0. See credits.',
        '-metadata','comment=Original ZACK interview, 11 April 2023 upload. Independent 2021 Etihad by Mylo Kaye. Authored edit and music by AboutFootball.uk.',str(OUT/MASTER)],check=True)


if __name__ == '__main__':
    main()
