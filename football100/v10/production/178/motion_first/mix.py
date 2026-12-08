#!/usr/bin/env python3
"""Insert the two synchronised White House source excerpts into UK narration."""

import json
from pathlib import Path
import subprocess

import numpy as np
import soundfile as sf

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
SOURCE=PARENT/'media'/'obama-whitehouse-uswnt.mp4'
RATE,FPS=44100,24
ASIDE,ASIDE_FRAMES=452.65,84
PAYOFF,PAYOFF_FRAMES=459.12,249
PAN='pan=mono|c0=0.5*c0+0.5*c1'


def samples(frames):
    return round(frames*RATE/FPS)


def source_audio(seconds,length):
    count=round(length*RATE)
    audio=subprocess.check_output(['ffmpeg','-v','error','-ss',str(seconds),'-i',str(SOURCE),'-t',str(length),
                                   '-vn','-af',PAN,'-ar',str(RATE),'-f','f32le','-'])
    wave=np.frombuffer(audio,dtype=np.float32)
    assert len(wave)==count and 0.02<np.max(np.abs(wave))<=1
    gain=1.8 if seconds==ASIDE else 2.0
    return wave*gain


def words(source_in,output_in,length):
    original=json.loads((PARENT/'qa'/'whitehouse-asr.json').read_text())
    result=[]
    for sentence in original:
        for a,b,w in sentence['words']:
            if not source_in<=a<source_in+length:
                continue
            t=float(a-source_in)+output_in
            z=min(output_in+length,b-source_in+output_in)
            w=w.strip().replace("Carly's",'Carli’s').replace("that's",'that’s')
            if source_in==ASIDE and w=="that’s":
                for left,right,part in ((454.91,455.13,"that’s"),(455.13,455.23,"a"),
                                        (455.23,455.57,"that’s"),(455.57,455.59,"a")):
                    result.append({'word':part,'start':left-source_in+output_in,'end':right-source_in+output_in})
                continue
            if source_in==ASIDE and w=="a" and 455.40<a<455.65:
                continue
            if w.startswith('-'):
                result[-1]['word']+=w
                result[-1]['end']=z
            else:
                result.append({'word':w,'start':t,'end':z})
    return result


def which(source,start,n):
    return {'source_in':source,'source_out':source+n/FPS,'first':start,'end':start+n}


def main():
    timing=json.loads((HERE/'178-voice-timing.json').read_text())
    guide=timing['beats']
    narration,sr=sf.read(HERE/'178-voice.wav',dtype='float32')
    assert sr==RATE and narration.ndim==1
    aside_first=round(guide[2]['start']*FPS)
    aside=which(ASIDE,aside_first,ASIDE_FRAMES)
    a,z=samples(aside_first),samples(aside['end'])
    guide_stop=round(guide[2]['end']*RATE)
    edited=np.concatenate((narration[:a],source_audio(ASIDE,ASIDE_FRAMES/FPS),narration[guide_stop:]))
    shift=(z-guide_stop)/RATE
    guide[2].update(start=aside_first/FPS,end=aside['end']/FPS,words=words(ASIDE,aside_first/FPS,ASIDE_FRAMES/FPS))
    for key in ('start','end'):
        guide[3][key]+=shift
        for w in guide[3]['words']:
            w[key]+=shift
    payoff_first=round(len(edited)*FPS/RATE)
    b=samples(payoff_first)
    payoff=which(PAYOFF,payoff_first,PAYOFF_FRAMES)
    tail=source_audio(PAYOFF,PAYOFF_FRAMES/FPS)
    voice=np.concatenate((np.pad(edited,(0,max(0,b-len(edited))))[:b],tail))
    count=samples(payoff['end'])
    voice=np.pad(voice,(0,max(0,count-len(voice))))[:count]
    guide.append({'id':5,'start':payoff_first/FPS,'end':payoff['end']/FPS,
                  'words':words(PAYOFF,payoff_first/FPS,PAYOFF_FRAMES/FPS)})
    music,sr=sf.read(PARENT/'178-score-and-foley.wav',dtype='float32')
    assert sr==RATE and music.shape[1]==2 and len(music)>=count
    music=music[:count]*.76
    for cita in (aside,payoff):
        q1,q2=(samples(cita[k]) for k in ('first','end'))
        music[q1:q2]=0
        fade=round(.18*RATE)
        music[q1-fade:q1] *= np.linspace(1,0,fade)[:,None]
        if q2+fade<=count:
            music[q2:q2+fade] *= np.linspace(0,1,fade)[:,None]
    sf.write(HERE/'mix-dry.wav',voice[:,None]+music,RATE,subtype='PCM_24')
    sf.write(HERE/'separate-score.wav',music,RATE,subtype='PCM_24')
    edit={'frames':payoff['end'],'duration':payoff['end']/FPS,'aside':aside,'payoff':payoff,'beats':guide}
    (HERE/'timing.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    print(edit['duration'],aside,payoff)


if __name__=='__main__':
    main()
