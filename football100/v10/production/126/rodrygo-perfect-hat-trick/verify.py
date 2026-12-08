"""Verify motion provenance and the rendered Rodrygo release files."""

import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
from PIL import Image


HERE=Path(__file__).resolve().parent
PRODUCTION=HERE.parents[1]
EXPORT=HERE/'export'
MASTER=EXPORT/'126-rodrygo-perfect-hat-trick.mp4'


def main():
    shared=runpy.run_path(str(PRODUCTION/'170/messi-hong-kong/verify.py'))
    small_frames,time=shared['small_frames'],shared['timestamp']
    e=json.loads((HERE/'126-edl.json').read_text())
    total=e['frames']; finals={}
    cuts=e['cuts']; moves=0; differences=[]
    assert cuts[0]['first']==e['cover'][1] and cuts[-1]['end']==total
    assert all(a['end']==b['first'] for a,b in zip(cuts,cuts[1:]))
    frames_by_source={}
    for cut in cuts:
        a,b=cut['first'],cut['end']; count=b-a
        view=tuple(cut['area']); x,y,width,height=view
        if view not in finals:
            finals[view]=small_frames(MASTER,f'crop={width}:{height}:{x}:{y}')
        final=finals[view]
        assert len(final)==total
        source=small_frames(HERE/'media'/cut['camera'],cut['filter'],('-ss',str(cut['source_in'])),('-frames:v',str(count)))
        assert len(source)==count
        error=np.abs(final[a:b]-source).mean(axis=(1,2))
        differences.extend(error.tolist())
        moves+=int((np.abs(np.diff(source,axis=0)).mean(axis=(1,2))>.10).sum())
        frames_by_source[cut['camera']]=frames_by_source.get(cut['camera'],0)+count
    assert max(differences)<6 and len(differences)==total-e['cover'][1] and moves>=.90*total,(max(differences),moves,total)
    for name in frames_by_source:
        ranges=sorted((cut['source_in'],cut['source_out']) for cut in cuts if cut['camera']==name)
        assert all(end<=start for (_,end),(start,_) in zip(ranges,ranges[1:])),(name,ranges)
    exact=[n for a,b in e['generated'] for n in range(a,b)]
    assert len(e['generated'])==3 and len(exact)==45
    placement=json.loads((HERE/'media/illustration-frames/placement.json').read_text())['placement']
    assert [row['frame'] for row in placement]==exact
    for row in placement:
        with Image.open(HERE/'media/illustration-frames'/row['file']) as image:
            assert image.mode=='RGBA' and image.getchannel('A').getbbox()
    clean=[]
    boundary=e['cover'][1]
    for start,end in e['generated']:
        clean.append((boundary,start)); boundary=end
    clean.append((boundary,total))
    coverage=runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect'](MASTER,clean,e['generated'])
    for name,dimensions in (('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))):
        with Image.open(EXPORT/name) as image:
            assert image.format=='JPEG' and image.size==dimensions
            image.verify()
    cues=MASTER.with_suffix('.srt').read_text().strip().split('\n\n'); previous_end=0
    for index,cue in enumerate(cues,1):
        num,span,caption=cue.splitlines()
        start,end=map(time,span.split(' --> '))
        assert int(num)==index and previous_end<=start<end<=total*1000/24 and caption==caption.upper()
        previous_end=end
    assert len(cues)==21
    audio=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries',
        'stream=codec_name,channels,sample_rate','-of','json',str(MASTER)]))['streams']
    assert audio==[{'codec_name':'aac','sample_rate':'44100','channels':2}]
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    report=dict(shots=len(cuts),frames_by_source=frames_by_source,verified_camera_frames=len(differences),
        elapsed_camera_change_steps=moves,max_mean_luma_error=round(max(differences),4),caps_cues=len(cues),**coverage)
    (EXPORT/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    (HERE/'qa/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({key:value for key,value in report.items() if not key.endswith('_ranges')},indent=2))


if __name__=='__main__':
    main()
