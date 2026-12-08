#!/usr/bin/env python3
"""Check real-picture share, precise source continuity, original quote and captions."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
MASTER=HERE/'091-ronaldo-belem-reel.mp4'
SOURCE=PARENT/'media'/'lusa-belem.webm'
OLDER=PARENT/'091-ronaldo-belem.mp4'
RATE=44100
QUOTE_FILTER='pan=mono|c0=0.5*c0+0.5*c1'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd(argv):
    return subprocess.check_output(argv)


def frames(path, options, filters, count):
    output=cmd(['ffmpeg','-v','error',*options,'-i',str(path),'-an','-vf',filters,'-frames:v',str(count),
                '-fps_mode','passthrough','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    return np.frombuffer(output,dtype=np.uint8).reshape((count,59,108,3))


def sound(path,start,duration,filterchain=''):
    filters=['-af',filterchain] if filterchain else []
    output=cmd(['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(duration),'-vn',
                *filters,'-ar',str(RATE),'-f','f32le','-'])
    return np.frombuffer(output,dtype=np.float32)


def timed(text):
    h,m,s,ms=map(int,re.split('[:,]',text))
    return (h*3600+m*60+s)*1000+ms


def main():
    edl=json.loads((HERE/'edl.json').read_text())
    story=json.loads((HERE/'story.json').read_text())
    md=json.loads(cmd(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=md['streams']
    assert (v['width'],v['height'],v['r_frame_rate'],v['avg_frame_rate'],v['codec_name'],v['pix_fmt'])==(1080,1920,'24/1','24/1','h264','yuv420p')
    assert int(v['nb_frames'])==edl['frames']
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert 28<=float(md['format']['duration'])<=36 and float(v['duration'])==edl['frames']/24
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(MASTER),'-f','null','-'],check=True)
    assert digest(OLDER)=='a016e3c0ea9f8699cb9ee53396270d3e11e407fec1666eaabd12176207fc1e2f'
    assert digest(SOURCE)=='fa8d126921a32356d5e0eaf8cc56271f7b64d34076dc7de67108054a41956235'
    totals={'real_motion':0,'generated':0,'photo_only':0}
    image_reviews=[]
    cursor=0
    for shot in edl['shots']:
        start,end=shot['first'],shot['end']
        kind=shot['visual']
        assert start==cursor<end
        cursor=end
        count=end-start
        if shot['source_in'] is None:
            totals['generated']+=count
            paths=sorted((HERE/'frames'/kind).glob('*.png'))
            assert [x.name for x in paths]==[f'{i:04d}.png' for i in range(count)]
            assert all(Image.open(x).size==(1080,1920) for x in paths)
            assert len({digest(x) for x in paths})>=25
        else:
            totals['real_motion']+=count
            source=frames(SOURCE,['-ss',str(shot['source_in'])],
                          'fps=24,scale=1080:594,format=rgb24,scale=108:59',count)
            x,y,w,h=shot['source_box']
            destination=frames(MASTER,[],f'select=between(n\\,{start}\\,{end-1}),crop={w}:{h}:{x}:{y},scale=108:59',count)
            error=np.abs(source.astype(np.int16)-destination.astype(np.int16))
            # Skip central subtitles. Compare every frame and its native lower-left marks.
            margins=error[:,np.r_[0:24,42:59]]
            lower=error[:,45:59,:48]
            assert margins.mean()<5 and lower.mean()<6 and margins.mean(axis=(1,2,3)).max()<10
            image_reviews.append({'frames':[start,end-1],'source_in':shot['source_in'],
                                  'mean_kept_regions_delta':round(float(margins.mean()),3),
                                  'mean_source_marks_delta':round(float(lower.mean()),3)})
    assert cursor==sum(totals.values())==edl['frames']
    assert totals['real_motion']>=edl['frames']*.9 and totals['generated']<=edl['frames']*.1
    assert edl['shots'][0]['source_in'] is not None
    opening=cmd(['ffmpeg','-v','error','-i',str(MASTER),'-vf','scale=108:192','-frames:v','24','-an','-f','framemd5','-']).decode()
    hashes=[line.rsplit(', ',1)[-1] for line in opening.splitlines() if not line.startswith('#')]
    assert len(set(hashes))>18
    q=edl['quote']
    expected=sound(SOURCE,q['source_in'],3,QUOTE_FILTER)
    encoded=sound(MASTER,q['start'],3,QUOTE_FILTER)
    n=min(len(expected),len(encoded))
    correl=float(np.corrcoef(expected[:n],encoded[:n])[0,1])
    control=float(np.corrcoef(expected[:n],sound(MASTER,q['start']-4,3,QUOTE_FILTER)[:n])[0,1])
    assert correl>.9 and abs(control)<.1,(correl,control)
    score=sound(HERE/'score-and-effects.wav',q['start']+.01,2.98,QUOTE_FILTER)
    assert np.abs(score).max()==0
    srt=(HERE/'091-en-GB.srt').read_text().strip().split('\n\n')
    last=0
    lines=[]
    for i,cue in enumerate(srt,1):
        n,time,value=cue.splitlines()
        left,right=[timed(x) for x in time.split(' --> ')]
        assert int(n)==i and last<=left<right<=edl['frames']/24*1000 and value==value.upper()
        last=right
        lines.append(value)
    assert ' '.join(lines)==' '.join(x['vo'].upper() for x in story['beats'])
    assert 'THAT WOULD BE' in lines and 'A DREAM.' in lines
    assert Image.open(HERE/'poster.png').size==(1080,1920)
    assert Image.open(HERE/'poster-4k.jpg').size==(2160,3840)
    audio=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                          '-f','null','-'],check=True,capture_output=True,text=True).stderr
    loudness=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',audio)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',audio)[-1])
    assert -15.5<=loudness<=-12.5 and peak<=-1.0
    data={'sha256':digest(MASTER),'older_sha256':digest(OLDER),'exact_frame_counts':totals,
          'duration_seconds':edl['frames']/24,'real_motion_percent':totals['real_motion']/edl['frames']*100,
          'generated_percent':totals['generated']/edl['frames']*100,'captions':len(srt),
          'audio_lufs':loudness,'audio_dbtp':peak,'original_quote_correlation':correl,
          'negative_control_correlation':control,'source_geometry_for_all_picture_frames':image_reviews}
    (HERE/'qa'/'verification.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({k:v for k,v in data.items() if not k.startswith('source_geometry')}))


if __name__=='__main__':
    main()
