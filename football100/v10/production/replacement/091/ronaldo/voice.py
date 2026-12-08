"""Generate UK commentary and a correctly timed English translation of the Portuguese quote."""

import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parents[2] / '040'
RATE = 24000
FPS = 24


def timecode(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def main():
    job=json.loads((HERE/'render-plan.json').read_text())
    quote=job['quote']
    reference=runpy.run_path(str(REFERENCE/'record_voice.py'))
    record=reference['main']
    record.__globals__.update(HERE=HERE,GAP=round(.3*RATE),PRONUNCIATION={
        'Ronaldo':'ɹəˈnɑːldəʊ','Ribéry':'ɹɪbɛˈɹiː','Cavaco':'kəˈvɑːkəʊ',
        'Silva':'ˈsɪlvə','Ballon d’Or':'bælən ˈdɔː','Ghana':'ˈɡɑːnə'
    })
    record()
    path=HERE/'voice-beat-timing.json'
    meta=json.loads(path.read_text())
    i=quote['beat']-1
    original=meta['beats'][i]
    src=sf.read(HERE/'voice-dry.wav',dtype='float32')[0]
    old_start=round(original['start']*RATE)
    old_end=round(original['end']*RATE)
    start=round(original['start']*FPS)*RATE//FPS
    end=start+quote['frames']*RATE//FPS
    duration=end-start
    shift=end-old_end
    usable=src[old_start:old_end]
    assert len(usable)<=duration
    head=np.pad(src[:old_start],(0,max(0,start-old_start)))[:start]
    guide=np.concatenate([head,np.pad(usable,(0,duration-len(usable))),src[old_end:]])
    arch=subprocess.check_output(['ffmpeg','-v','error','-ss',str(quote['from']),'-i',str(HERE/'media/lusa-belem.webm'),
        '-t',str(duration/RATE),'-vn','-ar',str(RATE),'-ac','1','-f','f32le','-'])
    spoken=np.frombuffer(arch,dtype=np.float32)
    assert len(spoken)==duration
    prepared=np.concatenate([head,spoken,src[old_end:]])
    sf.write(HERE/'voice-dry.wav',guide,RATE)
    meta['seconds']=len(guide)/RATE
    meta['quote_window']={'first':round(start*FPS/RATE),'end':round(end*FPS/RATE),'source_in':quote['from']}
    original.update(start=start/RATE,end=end/RATE)
    for row in meta['beats'][i+1:]:
        row['start']=round(row['start']+shift/RATE,5)
        row['end']=round(row['end']+shift/RATE,5)
    path.write_text(json.dumps(meta,indent=2)+'\n')
    alignment=runpy.run_path(str(REFERENCE/'align_voice.py'))['main']
    alignment.__globals__['HERE']=HERE
    alignment()
    sf.write(HERE/'voice-dry.wav',prepared,RATE)
    align_path=HERE/'voice-words.json'
    a=json.loads(align_path.read_text())
    groups=[g for g in a['groups'] if g[0]['line']!=i]
    translations=[{'w':w,'line':i,'s':start/RATE+(.38+n*.23),'e':start/RATE+(.61+n*.23)}
                  for n,w in enumerate(quote['english'].split())]
    translations[-1]['e']=start/RATE+2.67
    groups.extend([translations[:3],translations[3:]])
    groups.sort(key=lambda grp:grp[0]['s'])
    if [w['w'].upper() for w in groups[-2]]==['ABOUT','FOOTBALL','DOT'] and [w['w'].upper() for w in groups[-1]]==['UK.']:
        boundary=groups[-1][0]['s']
        groups[-2][-1]['e']=min(boundary,groups[-2][-1]['e'])
        groups[-1][0]['e']=meta['seconds']
        groups[-2].extend(groups.pop())
    a['groups']=groups
    a['words']=[term for group in groups for term in group]
    align_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
    blocks=[]
    for n,g in enumerate(groups,1):
        left=g[0]['s']
        limit=groups[n][0]['s'] if n<len(groups) else meta['seconds']
        right=min(limit,max(left+.05,g[-1]['e']+.08))
        assert left<right,(g,left,right)
        words=' '.join(word['w'] for word in g).upper()
        blocks.append(f'{n}\n{timecode(left)} --> {timecode(right)}\n{words}')
    (HERE/'091.srt').write_text('\n\n'.join(blocks)+'\n')
    (HERE/'040.srt').unlink()


if __name__=='__main__':
    main()
