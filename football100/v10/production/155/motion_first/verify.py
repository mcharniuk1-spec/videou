#!/usr/bin/env python3
"""Verify motion share, full LUSA source geometry, quotes and release isolation."""

import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
MASTER=HERE/'155-ronaldo-cap197-motion-first.mp4'
SOURCE=PARENT/'media'/'lusa-20230322-original.webm'
ORIGINAL=PARENT/'155-upload.mp4'
REF=runpy.run_path(str(HERE.parents[1]/'173'/'verify.py'))
FRAMES=REF['frames']
STAMP=REF['milliseconds']
RATE=44100
PAN='pan=mono|c0=0.5*c0+0.5*c1'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(path,time,length):
    data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(time),'-i',str(path),'-t',str(length),'-vn',
                                  '-af',PAN,'-ar',str(RATE),'-f','f32le','-'])
    return np.frombuffer(data,dtype=np.float32)


def image_check(shot):
    start,end=shot['first'],shot['end']
    x,y,w,h=shot['source_rectangle']
    n=end-start
    origin=FRAMES(SOURCE,['-ss',str(shot['source_in'])],f'fps=24,scale={w}:{h}:flags=lanczos,format=rgb24,scale=108:61',n)
    target=FRAMES(MASTER,[],f'select=between(n\\,{start}\\,{end-1}),crop={w}:{h}:{x}:{y},scale=108:61',n)
    delta=np.abs(origin.astype(np.int16)-target.astype(np.int16))
    content=delta[:,np.r_[0:25,43:61]]
    mark=delta[:,1:10,98:106]
    lower=delta[:,46:61,:60]
    original_logo=origin[:,1:10,98:106]
    final_logo=target[:,1:10,98:106]
    similarity=float(np.corrcoef(original_logo.ravel(),final_logo.ravel())[0,1])
    valid_rows=np.r_[0:25,43:61]
    weights=np.array([.213,.715,.072])
    native_light=origin[:,valid_rows]@weights
    final_light=target[:,valid_rows]@weights
    min_match=min(float(np.corrcoef(a.ravel(),b.ravel())[0,1]) for a,b in zip(native_light,final_light))
    assert content.mean()<8 and mark.mean()<16 and similarity>.93 and lower.mean()<8 and min_match>.98, (start,content.mean(),mark.mean(),similarity,lower.mean(),min_match)
    return {'out_frames':[start,end-1],'source_in':shot['source_in'],'uncaptioned_picture_delta':float(content.mean()),
            'logo_correlation':similarity,'min_frame_luma_correlation':min_match,'lower_source_text_delta':float(lower.mean())}


def main():
    edl=json.loads((HERE/'edl.json').read_text())
    timing=json.loads((HERE/'timing.json').read_text())
    video, audio=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(MASTER)]))['streams']
    assert (video['codec_name'],video['width'],video['height'],video['r_frame_rate'],video['avg_frame_rate'],
            int(video['nb_frames']),video['pix_fmt'])==('h264',1080,1920,'24/1','24/1',edl['frames'],'yuv420p')
    assert (audio['codec_name'],audio['channels'],audio['sample_rate'])==('aac',2,'44100')
    assert 28<=float(video['duration'])<=36 and abs(float(video['duration'])-edl['frames']/24)<1e-5
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(MASTER),'-f','null','-'],check=True)
    assert digest(ORIGINAL)=='dafb65e25df26d0c9166cb2229239a58b3d1743b22c101423b126d8988872071'
    assert digest(SOURCE)=='fa35034a5089e4be425a7e3f3c3c6a65010b27c324c2cdceb519e588e08d727e'
    n=0
    any_overlay=0
    intervals=[]
    video_checks=[]
    for shot in edl['shots']:
        a,b=shot['first'],shot['end']
        assert n==a<b
        n=b
        if shot['type']=='quote_overlay':
            any_overlay+=b-a
        intervals.append((shot['source_in'],shot['source_out']))
        video_checks.append(image_check(shot))
    assert n==edl['frames'] and (n-any_overlay)>=n*.9 and any_overlay<=n*.1
    opening_raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(MASTER),'-vf','crop=1080:608:0:602,scale=108:61',
                                         '-frames:v','24','-an','-f','rawvideo','-pix_fmt','rgb24','-'])
    run_first=np.frombuffer(opening_raw,np.uint8).reshape((24,61,108,3))
    assert run_first.mean(axis=(1,2,3)).min()>70
    assert np.abs(run_first[0].astype(int)-run_first[23]).mean()>1.0
    intervals.sort()
    assert all(x[1]<=y[0]+1e-8 for x,y in zip(intervals,intervals[1:]))
    cels=sorted((HERE/'frames'/'scales').glob('*.png'))
    assert len(cels)==any_overlay and len({digest(f) for f in cels})==any_overlay
    for p in cels:
        cel=Image.open(p)
        assert cel.size==(1080,1920) and cel.getchannel('A').getbbox()[1]>=1210
    length=edl['quote']['end']/24
    src=extract(SOURCE,edl['quote']['source_in'],length)
    mix=extract(MASTER,0,length)
    match=min(len(src),len(mix))
    correlation=float(np.corrcoef(src[:match],mix[:match])[0,1])
    negative=float(np.corrcoef(src[:match],extract(MASTER,length+1,length)[:match])[0,1])
    assert correlation>.90 and abs(negative)<.1,(correlation,negative)
    assert np.abs(extract(HERE/'score.wav',.02,length-.04)).max()==0
    entries=(HERE/'155-en-GB.srt').read_text().strip().split('\n\n')
    payload=[]
    old_stop=0
    for idx,entry in enumerate(entries,1):
        i,t,value=entry.splitlines()
        first,last=[STAMP(j) for j in t.split(' --> ')]
        assert str(idx)==i and old_stop<=first<last<edl['frames']/24*1000 and value==value.upper()
        payload.append(value)
        old_stop=last
    expected=' '.join(term['word'].upper() for b in timing['beats'] for term in b['words'])
    assert ' '.join(payload)==expected
    assert Image.open(HERE/'poster.png').size==(1080,1920) and Image.open(HERE/'poster-4k.jpg').size==(2160,3840)
    mix_info=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                             '-f','null','-'],check=True,text=True,capture_output=True).stderr
    loudness=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',mix_info)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',mix_info)[-1])
    assert -15.5<=loudness<=-12.5 and peak<=-1,(loudness,peak)
    data={'sha256':digest(MASTER),'previous_sha256':digest(ORIGINAL),'duration_s':edl['frames']/24,
          'real_motion_clean':n-any_overlay,'motion_with_generated_overlay':any_overlay,
          'real_motion_visible':n,'still_only':0,'generated_only':0,'captions':len(entries),
          'loudness':loudness,'peak_dbtp':peak,'original_quote_correlation':correlation,
          'negative_control_correlation':negative,'source_geometry':video_checks}
    (HERE/'qa'/'verification.json').write_text(json.dumps(data,indent=2)+'\n')
    print({k:v for k,v in data.items() if k!='source_geometry'})


if __name__=='__main__':
    main()
