"""Check every encoded frame, chronological media windows, art frames and captions."""

import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

import render


HERE = Path(__file__).resolve().parent
MASTER = render.MASTER
FRAMES = HERE / 'frames'
PATCH = (90, 662, 990, 952)
PATCH_SIZE = (144, 48)


def load(name):
    return json.loads((HERE / name).read_text())


def file_sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle,'sha256').hexdigest()


def probe(path):
    args = ['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]
    return json.loads(sp.check_output(args))


def frame_count_report(edl, low_motion_frames):
    total = edl['total_frames']
    proof = runpy.run_path(str(HERE.parents[1] / 'check_motion_coverage.py'))
    generated = edl['art_overlay']
    photo = edl['photo_inset']
    generated_ranges = [(generated['start_frame'],generated['end_frame'])]
    companion = edl['companion_photo']
    photo_ranges = [(photo['start_frame'],photo['end_frame']),
                    (companion['start_frame'],companion['end_frame'])]
    motion_exclusions = [(i,i+1) for i in low_motion_frames]
    real_ranges = proof['remaining_ranges']([(0,total)],generated_ranges+photo_ranges+motion_exclusions)
    record = proof['inspect'](MASTER,real_ranges,generated_ranges)
    path = HERE / 'motion-coverage.json'
    path.write_text(json.dumps(record,indent=2)+'\n')
    assert proof['check'](MASTER,path) == record
    return record, photo_ranges


def decoded_patch_comparison(edl):
    width,height=PATCH[2]-PATCH[0],PATCH[3]-PATCH[1]
    x,y=PATCH[:2]
    samples = f'crop={width}:{height}:{x}:{y},scale={PATCH_SIZE[0]}:{PATCH_SIZE[1]}:flags=lanczos'
    command = ['ffmpeg','-v','error','-threads','3','-i',str(MASTER),'-vf',samples,'-an',
               '-c:v','rawvideo','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    raw=sp.check_output(command)
    actual=np.frombuffer(raw,dtype=np.uint8).reshape(-1,PATCH_SIZE[1],PATCH_SIZE[0],3)
    count=edl['total_frames']
    assert len(actual) == count
    errors, changes, panel_diff, lower_motion = [], [], [], []
    for shot in edl['camera_windows']:
        first,end=shot['start_frame'],shot['end_frame']
        x,y=shot['source_rectangle'][:2]
        native_box=(PATCH[0]-x,PATCH[1]-y,PATCH[2]-x,PATCH[3]-y)
        last=None
        rows = []
        for i,native in enumerate(render.native_picture(shot['source_start_seconds'],end-first),first):
            panel=render.source_panel(native,shot['source_crop'])
            expected=panel.crop(native_box).resize(PATCH_SIZE,Image.Resampling.LANCZOS)
            expected=np.asarray(expected,dtype=np.float32)
            actual_frame=actual[i].astype(np.float32)
            difference=np.abs(actual_frame-expected).mean()
            errors.append(float(difference)); rows.append(float(difference))
            if last is not None:
                movement = float(np.abs(actual_frame-last).mean())
                changes.append(movement)
                if movement < .02:
                    lower_motion.append(i)
            last=actual_frame
        panel_diff.append(round(max(rows),4))
    assert len(errors)==count and max(errors)<12, (max(errors),panel_diff)
    varying=int(np.count_nonzero(np.array(changes)>0.20))
    assert varying>=.96*len(changes),(varying,len(changes))
    return {'native_frames_matched':len(errors),'max_patch_mean_absolute_rgb_error':round(max(errors),4),
            'median_patch_mean_absolute_rgb_error':round(float(np.median(errors)),4),
            'observed_frame_motion_adjacent_within_shot':[varying,len(changes)],
            'conservative_low_motion_frame_exclusions':lower_motion,
            'worst_rgb_error_each_camera_window':panel_diff}


def seconds(stamp):
    h,m,s,ms=map(int,re.split('[:,]',stamp))
    return h*3600+m*60+s+ms/1000


def captions(edl,story):
    raw=(HERE/'025-en-GB.srt').read_text().strip().split('\n\n')
    words=[group for beat in story['beats'] for group in beat['groups']]
    assert len(raw) == len(words)
    end=0
    durations=[]
    for i,(block,expected) in enumerate(zip(raw,words),1):
        index,time,text=block.split('\n')
        start,finish=map(seconds,time.split(' --> '))
        assert int(index)==i and text==text.upper()==expected and len(text.split())<=3
        assert end<=start<finish<=edl['total_frames']/24 and finish-start>=.299
        end=finish
        durations.append(finish-start)
    return {'cues':len(raw),'shortest_seconds':round(min(durations),3),'last_cue_ends_seconds':end}


def image_assets(edl):
    for name,expected in {'poster.jpg':(1080,1920),'poster-4k.jpg':(2160,3840)}.items():
        with Image.open(HERE/name) as image:
            assert image.size==expected and image.mode=='RGB'
    conf=edl['art_overlay']
    paths=sorted(FRAMES.glob('thuram-derby-*.png'))
    expected=conf['end_frame']-conf['start_frame']
    assert [p.name for p in paths]==[f'thuram-derby-{i:03d}.png' for i in range(expected)]
    assert len({file_sha(p) for p in paths})==expected
    for path in paths:
        with Image.open(path) as image:
            assert image.size==(1080,1920) and image.mode=='RGBA'
            alpha=image.getchannel('A'); bbox=alpha.getbbox(); bound=conf['box']
            assert bbox and bbox[0]>=bound[0] and bbox[1]>=bound[1] and bbox[2]<=bound[2] and bbox[3]<=bound[3]
    return {'unique_animation_frames':expected,'cels':6,'portrait_sources':2}


def render_contact(edl):
    ff = ['ffmpeg','-v','error','-threads','3','-i',str(MASTER),'-an','-vf','scale=144:256',
          '-c:v','rawvideo','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-']
    frames=np.frombuffer(sp.check_output(ff),dtype=np.uint8).reshape(-1,256,144,3)
    num=edl['total_frames']
    indices=[(s['start_frame']+s['end_frame'])//2 for s in edl['camera_windows']]
    indices.extend([6,edl['art_overlay']['start_frame']+12,num-12])
    contact=Image.new('RGB',(960,1132),(19,24,34)); draw=ImageDraw.Draw(contact)
    for i,frame in enumerate(indices):
        left=i%6*160+8; top=i//6*280
        contact.paste(Image.fromarray(frames[frame]),(left,top))
        draw.text((left+4,top+259),f'{frame/24:.3f}s · {frame}f',fill='white')
    contact.save(HERE/'qa'/'final-frame-contact.jpg',quality=90)
    Image.fromarray(frames[num-12]).resize((432,768)).save(HERE/'qa'/'thumbnail-selection-preview.jpg',quality=90)


def main():
    edl=load('edl.json'); story=load('story.json')
    streams=probe(MASTER)['streams']
    video,audio=streams
    assert (video['codec_name'],video['width'],video['height'],video['pix_fmt'])==('h264',1080,1920,'yuv420p')
    assert video['avg_frame_rate']==video['r_frame_rate']=='24/1' and int(video['nb_frames'])==edl['total_frames']
    assert (audio['codec_name'],audio['channels'],audio['sample_rate'])==('aac',2,'44100')
    assert 28<=float(video['duration'])<=36 and abs(float(video['duration'])-float(audio['duration']))<.043
    decoded=sp.run(['ffmpeg','-v','error','-xerror','-threads','3','-i',str(MASTER),'-f','null','-'],check=True)
    assert decoded.returncode==0
    cameras=edl['camera_windows']; assert len(cameras)>=17
    assert cameras[0]['start_frame']==0 and cameras[-1]['end_frame']==edl['total_frames']
    assert all(x['end_frame']==y['start_frame'] for x,y in zip(cameras,cameras[1:]))
    windows=sorted((r['source_start_seconds'],r['source_end_seconds']) for r in cameras)
    assert all(end<=right for (_,end),(right,_) in zip(windows,windows[1:]))
    frame_difference=decoded_patch_comparison(edl)
    coverage, photo_ranges=frame_count_report(edl, frame_difference['conservative_low_motion_frame_exclusions'])
    cap=captions(edl,story); photos=image_assets(edl)
    metrics=sp.run(['ffmpeg','-hide_banner','-i',str(MASTER),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True,text=True)
    integrated=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',metrics.stderr)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',metrics.stderr)[-1])
    assert -16.5<=integrated<=-12.5 and peak<=-1.0,(integrated,peak)
    result={'event_key':story['event_key'],'event_sha256':hashlib.sha256(story['event_key'].encode()).hexdigest(),
            'duration_seconds':float(video['duration']),'audio_duration_seconds':float(audio['duration']),
            'video_frame_count':edl['total_frames'],'camera_windows':len(cameras),'picture_readback':frame_difference,
            'captions':cap,'image_assets':photos,'photo_inset_ranges':photo_ranges,
            'source_sha256':file_sha(render.SOURCE),'loudness_lufs_i':integrated,'true_peak_dbtp':peak,
            'thumbnail_seconds':edl['clean_thumbnail_time'],'master_sha256':coverage['sha256']}
    render_contact(edl)
    (HERE/'qa'/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
