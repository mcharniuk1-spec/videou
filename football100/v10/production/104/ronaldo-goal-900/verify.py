"""Verify every original camera panel, caption and the press-conference quote for 104."""

import hashlib
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image


HERE=Path(__file__).resolve().parent
PRODUCTION=HERE.parents[1]
EXPORT=HERE/'export'
MASTER=EXPORT/'104-ronaldo-goal-900.mp4'


def audio_at(path,start,duration,filters=()):
    command=['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(duration),'-vn',
             *filters,'-ac','1','-ar','16000','-f','f32le','-']
    return np.frombuffer(sp.check_output(command),dtype=np.float32)


def audio_match(quote):
    start,end=quote['first']/24,quote['end']/24
    original=audio_at(HERE/'media'/f"{quote['source']}.mp4",quote['source_in']+.12,end-start-.24,('-af','highpass=f=115'))
    observed=audio_at(MASTER,start+.10,end-start-.20)
    lags=np.lib.stride_tricks.sliding_window_view(observed,len(original))
    source=original-original.mean()
    trial=lags-lags.mean(axis=1,keepdims=True)
    correlation=(trial@source)/(np.linalg.norm(trial,axis=1)*np.linalg.norm(source))
    best=int(np.argmax(correlation))
    assert correlation[best]>.8 and abs(best/16000-.02)<.012,(correlation[best],best/16000)
    return round(float(correlation[best]),5),round((best/16000-.02)*1000,3)


def main():
    data=json.loads((HERE/'104-edl.json').read_text());frames=data['frames'];shots=data['cuts'];quote=data['original_quote']
    assert shots[0]['first']==data['cover'][0][1] and shots[-1]['end']==frames
    assert all(previous['end']==current['first'] for previous,current in zip(shots,shots[1:]))
    check=runpy.run_path(str(PRODUCTION/'170/messi-hong-kong/verify.py'))
    sample=check['small_frames'];ranges={};changes=0;worst=0
    for shot in shots:
        start,end=shot['first'],shot['end'];x,y,w,h=shot['area'];left,top,right,bottom=shot['crop']
        path=HERE/'media'/f"{shot['camera']}.mp4"
        pane=sample(MASTER,f"select='between(n,{start},{end-1})',crop={w}:{h}:{x}:{y}:exact=1",(),
                    ('-fps_mode','passthrough','-frames:v',str(end-start)))
        original=sample(path,f'fps=24,scale=1280:720,crop={right-left}:{bottom-top}:{left}:{top}:exact=1,scale={w}:{h}:flags=bicubic',
                        ('-ss',str(shot['source_in'])),('-frames:v',str(end-start)))
        assert len(pane)==len(original)==end-start
        error=float(np.abs(pane-original).mean(axis=(1,2)).max());assert error<6,(start,error)
        worst=max(error,worst);changes+=int((np.abs(np.diff(original,axis=0)).mean(axis=(1,2))>.10).sum())
        ranges.setdefault(shot['camera'],[]).append((shot['source_in'],shot['source_out'],start,end))
    possible=frames-data['cover'][0][1]-len(shots)
    assert changes>=possible*.9,(changes,possible)
    for intervals in ranges.values():
        ordered=sorted(intervals)
        assert all(previous[1]<=current[0] for previous,current in zip(ordered,ordered[1:])),ordered
    assert set(ranges)=={'_ydQ7fvj5us','luz-true-moments'}
    meta=json.loads((HERE/'media/_ydQ7fvj5us.info.json').read_text())
    assert meta['channel']=='Agencia LUSA' and meta['license']=='Creative Commons Attribution license (reuse allowed)'
    assert quote['first'] in {shot['first'] for shot in shots} and quote['end'] in {shot['end'] for shot in shots}
    aligned=audio_match(quote)
    helper=runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))
    camera=helper['remaining_ranges']([(shot['first'],shot['end']) for shot in shots],data['generated'])
    coverage=helper['inspect'](MASTER,camera,data['generated']);assert coverage['frames']==frames and coverage['generated_frames']==41
    sequence=HERE/'art/cel-sequence';placements=json.loads((sequence/'placement.json').read_text())['frames']
    assert {row['frame'] for row in placements}=={n for a,b in data['generated'] for n in range(a,b)}
    for row in placements:
        with Image.open(sequence/row['file']) as image:
            assert image.mode=='RGBA' and image.getchannel('A').getbbox()
    cues=MASTER.with_suffix('.srt').read_text().strip().split('\n\n');previous=0
    for n,cue in enumerate(cues,1):
        index,timing,text=cue.splitlines();start,end=map(check['timestamp'],timing.split(' --> '))
        assert int(index)==n and previous<=start<end<1000*frames/24 and text==text.upper()
        previous=end
    for w,h in ((1080,1920),(2160,3840)):
        with Image.open(EXPORT/f'poster-{w}x{h}.jpg') as photo:
            assert photo.size==(w,h) and photo.format=='JPEG';photo.verify()
    codec=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,channels,sample_rate',
                                    '-of','json',str(MASTER)]))['streams']
    assert codec==[{'codec_name':'h264','width':1080,'height':1920,'avg_frame_rate':'24/1'},
                   {'codec_name':'aac','sample_rate':'44100','channels':2,'avg_frame_rate':'0/0'}]
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(MASTER),'-f','null','-'],check=True)
    loudness=sp.run(['ffmpeg','-hide_banner','-i',str(MASTER),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
    files=sorted([MASTER,MASTER.with_suffix('.srt'),*EXPORT.glob('poster-*.jpg')]);hashes={item.name:hashlib.sha256(item.read_bytes()).hexdigest() for item in files}
    assert hashes[MASTER.name]==coverage['sha256']
    report=dict(cuts=len(shots),source_frames={name:sum(end-start for _,_,start,end in spans) for name,spans in ranges.items()},
                change_steps=changes,possible_change_steps=possible,maximum_picture_error=round(worst,4),caps_cues=len(cues),
                quote_correlation=aligned[0],quote_offset_millis=aligned[1],loudness=loudness.strip(),digests=hashes,**coverage)
    (EXPORT/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    (HERE/'qa/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    (EXPORT/'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name,digest in hashes.items()))
    print({k:v for k,v in report.items() if not k.endswith('_ranges')})


if __name__=='__main__':
    main()
