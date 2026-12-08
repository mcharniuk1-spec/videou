"""Read the final picture back against the original native camera timelines."""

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
MASTER = EXPORT / '103-romero-two-saves-portrait.mp4'


def main():
    layout = json.loads((HERE/'103-edl.json').read_text())
    shifts = layout['cuts']
    frames = layout['frames']
    assert shifts[0]['first']==layout['cover'][0][1] and shifts[-1]['end']==frames
    assert all(a['end']==b['first'] for a,b in zip(shifts,shifts[1:]))
    shared = runpy.run_path(str(PRODUCTION/'170/messi-hong-kong/verify.py'))
    motion = shared['small_frames']
    camera_frames, observed_changes = 0, 0
    errors, worst_by_shot, verified_cameras, proven_by_view = [], {}, {}, {}
    for shot in shifts:
        start,end = shot['first'],shot['end']
        x,y,w,h = shot['area']
        check_y = 40
        check_height = 500 if h==608 else min(1000,h-96)
        output_position = (x,y+check_y,w,check_height)
        if output_position not in proven_by_view:
            proven_by_view[output_position] = motion(MASTER,f'crop={w}:{check_height}:{x}:{y+check_y}')
        encoded = proven_by_view[output_position]
        assert len(encoded)==frames
        source_filters = 'fps=24,scale=1280:720'
        if shot['crop']:
            left,top,right,bottom = shot['crop']
            source_filters+=f',crop={right-left}:{bottom-top}:{left}:{top}:exact=1'
        source_filters += f',scale={w}:{h}:flags=bicubic,crop={w}:{check_height}:0:{check_y}'
        original = motion(HERE/'media'/f"{shot['camera']}.mp4",source_filters,
                          ('-ss',str(shot['source_in'])),('-frames:v',str(end-start)))
        assert len(original)==end-start
        difference = np.abs(encoded[start:end]-original).mean(axis=(1,2))
        errors.extend(difference.tolist())
        worst_by_shot[start] = round(float(max(difference)), 4)
        camera_frames += len(original)
        observed_changes += int((np.abs(np.diff(original,axis=0)).mean(axis=(1,2))>.10).sum())
        verified_cameras.setdefault(shot['camera'],[]).append((shot['source_in'],shot['source_out'],start,end))
    assert max(errors)<6.0 and camera_frames==frames-12 and observed_changes>=frames*.9,(max(errors),camera_frames,observed_changes, worst_by_shot)
    for cam, ranges in verified_cameras.items():
        assert all(end<=start for (_,end,_,_),(start,*_) in zip(sorted(ranges),sorted(ranges)[1:])),(cam,ranges)
        meta = json.loads((HERE/'media'/f'{cam}.info.json').read_text())
        assert meta['channel']=='Télam' and meta['license']=='Creative Commons Attribution license (reuse allowed)'
    assert set(verified_cameras)=={'FYjsbwey3f4'}
    assert {p.stem for p in (HERE/'media').glob('*.mp4')}=={'FYjsbwey3f4'}
    exclude = {n for a,b in layout['cover']+layout['generated'] for n in range(a,b)}
    ranges = []
    for n in range(frames):
        if n in exclude:
            continue
        if ranges and ranges[-1][1]==n:
            ranges[-1][1]+=1
        else:
            ranges.append([n,n+1])
    codec = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,width,height,channels,sample_rate,avg_frame_rate','-of','json',str(MASTER)]))['streams']
    assert codec==[{'codec_name':'h264','width':1080,'height':1920,'avg_frame_rate':'24/1'},
                   {'codec_name':'aac','sample_rate':'44100','channels':2,'avg_frame_rate':'0/0'}],codec
    coverage = runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect'](MASTER,ranges,layout['generated'])
    assert coverage['generated_frames']==47 and coverage['frames']==frames
    sequence = HERE/'art/cel-sequence'
    placements = json.loads((sequence/'placement.json').read_text())['frames']
    assert {row['frame'] for row in placements}=={n for a,b in layout['generated'] for n in range(a,b)}
    for row in placements:
        with Image.open(sequence/row['file']) as image:
            assert image.mode=='RGBA' and image.getchannel('A').getbbox()
    stamp = shared['timestamp']
    cues = MASTER.with_suffix('.srt').read_text().strip().split('\n\n')
    previous=0
    for number,cue in enumerate(cues,1):
        i,span,caption=cue.splitlines()
        first,last=map(stamp,span.split(' --> '))
        assert int(i)==number and previous<=first<last<frames*1000/24 and caption==caption.upper()
        previous=last
    for width,height in ((1080,1920),(2160,3840)):
        with Image.open(EXPORT/f'poster-{width}x{height}.jpg') as image:
            assert image.format=='JPEG' and image.size==(width,height)
            image.verify()
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    loudness = subprocess.run(['ffmpeg','-hide_banner','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                               '-f','null','-'],capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
    paths=sorted([MASTER,MASTER.with_suffix('.srt'),*EXPORT.glob('poster-*.jpg'),HERE/'103-voice.wav',HERE/'103-music-and-foley.wav',*[HERE/'media'/f'{cam}.mp4' for cam in verified_cameras]])
    digests={str(path.relative_to(HERE)):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    assert digests[str(MASTER.relative_to(HERE))]==coverage['sha256']
    report=dict(cuts=len(shifts),portrait_cuts=sum(shot['crop'] is not None for shot in shifts),
                verified_camera_frames=camera_frames,native_camera_change_steps=observed_changes,
                cameras={cam:sum(end-start for _,_,start,end in ranges) for cam,ranges in verified_cameras.items()},
                maximum_picture_error=round(max(errors),4),caps_cues=len(cues),loudness=loudness.strip(),digests=digests,**coverage)
    (EXPORT/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    (HERE/'qa/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    (EXPORT/'SHA256SUMS.txt').write_text(''.join(f'{digest}  {path}\n' for path,digest in digests.items() if path.startswith('export/')))
    print({k:v for k,v in report.items() if k not in ('digests','real_motion_ranges','generated_ranges')})


if __name__ == '__main__':
    main()
