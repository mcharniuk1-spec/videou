#!/usr/bin/env python3
"""Lead with the reviewed Portuguese clip, then mix UK narration and the original stems."""

import json
from pathlib import Path
import subprocess
import runpy

import numpy as np
import soundfile as sf

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
SOURCE=PARENT/'media'/'lusa-20230322-original.webm'
RATE,FPS=44100,24
ORIGINAL_IN=2/FPS
QUOTE=117
PAN='pan=mono|c0=0.5*c0+0.5*c1'


def main():
    guide=json.loads((HERE/'155-voice-timing.json').read_text())
    narration,sr=sf.read(HERE/'155-voice.wav',dtype='float32')
    assert sr==RATE and narration.ndim==1
    length=QUOTE/FPS
    first=round(length*RATE)
    audio=subprocess.check_output(['ffmpeg','-v','error','-ss',str(ORIGINAL_IN),'-i',str(SOURCE),'-t',str(length),'-vn',
                                   '-af',PAN,'-ar',str(RATE),'-f','f32le','-'])
    quote=np.frombuffer(audio,dtype=np.float32)
    assert abs(len(quote)-first)<=1 and .03<np.abs(quote).max()<1
    quote=np.pad(quote,(0,max(0,first-len(quote))))[:first]
    total=round((len(narration)+first)*FPS/RATE)
    size=round(total*RATE/FPS)
    voice=np.concatenate((quote,narration))
    scale=min(1.48,.65/np.abs(quote).max())
    voice[:first] *= scale
    voice=np.pad(voice,(0,max(0,size-len(voice))))[:size]
    annotations=[]
    sequence=[('cap',guide['beats'][2],'hundred'),('score',guide['beats'][3],'four-nil')]
    for key,beat,word in sequence:
        cue=next(t['start'] for t in beat['words'] if t['word'].lower().rstrip('.')==word)
        visual=round((cue+length)*FPS)
        annotations.append({'scene':key,'start_frame':visual,'end_frame':visual+12})
    sound=runpy.run_path(str(PARENT/'sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=HERE,SR=RATE)
    stem,_=sf.read(sound(annotations,FPS,total/FPS),dtype='float32')
    assert stem.shape==(size,2)
    music=stem*.62
    music[:first]=0
    ramp=round(.18*RATE)
    music[first:first+ramp]*=np.linspace(0,1,ramp)[:,None]
    music[-round(.40*RATE):]*=np.linspace(1,0,round(.40*RATE))[:,None]
    sf.write(HERE/'mix-dry.wav',voice[:,None]+music,RATE,subtype='PCM_24')
    sf.write(HERE/'score.wav',music,RATE,subtype='PCM_24')
    translated=[(.01,1.20,'I WON’T LIE.'),(1.99,3.01,'IN LIFE,'),
                (3.08,3.57,'YOU HAVE TO'),(3.57,4.39,'WEIGH IT ALL'),(4.39,4.93,'UP.')]
    meta=[{'id':0,'start':0,'end':length,
           'words':[{'word':txt,'start':max(.01,a-ORIGINAL_IN),'end':b-ORIGINAL_IN} for a,b,txt in translated]}]
    for beat in guide['beats']:
        for k in ('start','end'):
            beat[k]+=length
            for word in beat['words']:
                word[k]+=length
        meta.append(beat)
    data={'frames':total,'duration':total/FPS,'quote':{'source_in':ORIGINAL_IN,'source_out':length+ORIGINAL_IN,'first':0,'end':QUOTE},'beats':meta}
    (HERE/'timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(data['duration'],total,first,scale)


if __name__=='__main__':
    main()
