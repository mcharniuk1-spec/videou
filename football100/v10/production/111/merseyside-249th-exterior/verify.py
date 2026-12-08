"""Verify native camera pixels, exact timings, release files and checksums for 111."""

import hashlib
import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT = HERE / 'export'
MASTER = EXPORT / '111-merseyside-249th.mp4'


def main():
    layout = json.loads((HERE/'111-edl.json').read_text())
    frames, shots = layout['frames'], layout['cuts']
    assert shots[0]['first']==layout['cover'][0][1] and shots[-1]['end']==frames
    assert all(previous['end']==current['first'] for previous,current in zip(shots,shots[1:]))
    checks = runpy.run_path(str(PRODUCTION/'170/messi-hong-kong/verify.py'))
    small_frames = checks['small_frames']
    camera_spans, errors, changes = {}, [], 0
    for shot in shots:
        start, end = shot['first'], shot['end']
        x,y,w,h = shot['area']
        left,top,right,bottom = shot['crop']
        assert 0<=left<right<=1280 and 0<=top<bottom<=720
        source_id = shot['camera']
        extension = 'webm' if source_id == '3PGBSfz8H_c' else 'mp4'
        clip = str(HERE / 'media' / f'{source_id}.{extension}')
        observed = small_frames(MASTER,f"select='between(n,{start},{end-1})',crop={w}:{h}:{x}:{y}",
                                (), ('-fps_mode','passthrough','-frames:v',str(end-start)))
        transform=f'fps=24,scale=1280:720,crop={right-left}:{bottom-top}:{left}:{top}:exact=1,scale={w}:{h}:flags=bicubic'
        expected = small_frames(clip,transform,('-ss',str(shot['source_in'])),('-frames:v',str(end-start)))
        assert len(observed)==len(expected)==end-start,(start,len(observed),len(expected))
        discrepancy=np.abs(observed-expected).mean(axis=(1,2))
        assert max(discrepancy)<6.0,(start,float(max(discrepancy)))
        errors.extend(discrepancy.tolist())
        changes+=int((np.abs(np.diff(expected,axis=0)).mean(axis=(1,2))>.10).sum())
        camera_spans.setdefault(shot['camera'],[]).append((shot['source_in'],shot['source_out'],start,end))
    within_shot_steps = sum(shot['end']-shot['first']-1 for shot in shots)
    assert changes>=within_shot_steps*.9,(changes,within_shot_steps)
    assert set(camera_spans) == {'3PGBSfz8H_c', 'lqp9R7YfF7M', 'O8m9NkXBjP8', 'bCd3-Z9L0hI'}
    for camera, intervals in camera_spans.items():
        timeline=sorted(intervals)
        assert all(previous[1]<=current[0] for previous,current in zip(timeline,timeline[1:])),(camera,timeline)
        meta=json.loads((HERE/'media'/f'{camera}.info.json').read_text())
        expected_owner = 'That Drone Guy' if camera == '3PGBSfz8H_c' else 'Toffee TV : Everton Fan Channel'
        assert meta['channel'] == expected_owner and meta['license'] == 'Creative Commons Attribution license (reuse allowed)'
        if camera == 'bCd3-Z9L0hI':
            assert all(lo >= 12 for lo, _, _, _ in timeline)
        if camera == 'lqp9R7YfF7M':
            assert all(480 <= lo < hi <= 517 for lo, hi, _, _ in timeline)
    spans=runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))
    real=spans['remaining_ranges']([(shot['first'],shot['end']) for shot in shots],layout['generated'])
    coverage=spans['inspect'](MASTER,real,layout['generated'])
    assert coverage['generated_frames']==37 and coverage['frames']==frames
    sequence=HERE/'art/cel-sequence'
    placement=json.loads((sequence/'placement.json').read_text())['frames']
    assert {row['frame'] for row in placement}=={n for a,b in layout['generated'] for n in range(a,b)}
    for row in placement:
        with Image.open(sequence/row['file']) as image:
            assert image.mode=='RGBA' and image.getchannel('A').getbbox()
    stamp=checks['timestamp']
    cues=MASTER.with_suffix('.srt').read_text().strip().split('\n\n')
    previous=0
    for n,cue in enumerate(cues,1):
        index, timing, line=cue.splitlines()
        first,last=map(stamp,timing.split(' --> '))
        assert int(index)==n and previous<=first<last<frames*1000/24 and line==line.upper()
        previous=last
    for width,height in ((1080,1920),(2160,3840)):
        with Image.open(EXPORT/f'poster-{width}x{height}.jpg') as photo:
            assert photo.format=='JPEG' and photo.size==(width,height)
            photo.verify()
    codec=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,width,height,channels,sample_rate,avg_frame_rate','-of','json',str(MASTER)]))['streams']
    assert codec==[{'codec_name':'h264','width':1080,'height':1920,'avg_frame_rate':'24/1'},
                   {'codec_name':'aac','sample_rate':'44100','channels':2,'avg_frame_rate':'0/0'}],codec
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(MASTER),'-f','null','-'],check=True)
    loudness=subprocess.run(['ffmpeg','-hide_banner','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                             '-f','null','-'],capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
    files=sorted([MASTER,MASTER.with_suffix('.srt'),*EXPORT.glob('poster-*.jpg')])
    digests={asset.name:hashlib.sha256(asset.read_bytes()).hexdigest() for asset in files}
    assert digests[MASTER.name]==coverage['sha256']
    report=dict(cuts=len(shots),native_frame_differences=changes,native_within_shot_steps=within_shot_steps,
        maximum_picture_error=round(max(errors),4),
        camera_frames={key:sum(end-start for _,_,start,end in intervals) for key,intervals in camera_spans.items()},
        cues=len(cues),loudness=loudness.strip(),digests=digests,**coverage)
    (EXPORT/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    (HERE/'qa/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    (EXPORT/'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name,digest in digests.items()))
    print({k:v for k,v in report.items() if k not in ('real_motion_ranges','generated_ranges')})


if __name__=='__main__':
    main()
