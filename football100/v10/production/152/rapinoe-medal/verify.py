#!/usr/bin/env python3
"""Check every original camera frame and both synchronised audio excerpts."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np
from PIL import Image,ImageDraw

from timeline import FPS,TOTAL,source_path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MASTER = HERE/'152-rapinoe-medal-of-freedom.mp4'
DURATION = TOTAL/FPS
TIME = re.compile(r'\d\d:\d\d:\d\d,\d\d\d')
COLLISIONS = re.compile(r'7Uo23f4bHNU|P_gsmXmhBww|2022[- /]07[- /]07|2019[- /]07[- /]10|'
                        r'rapinoe.{0,45}(freedom|jamaica)|(freedom|jamaica).{0,45}rapinoe',re.I)


def milliseconds(text):
    assert TIME.fullmatch(text)
    h,m,s,ms = map(int,re.split('[:,]',text))
    return (h*3600+m*60+s)*1000+ms


def captions():
    groups = [part.splitlines() for part in (HERE/'152-en-GB.srt').read_text().strip().split('\n\n')]
    story = json.loads((HERE/'story.json').read_text())
    expected = [x['vo'].upper() for x in story['beats']]
    expected.insert(3,'AND THE FIRST SOCCER PLAYER TO RECEIVE THE MEDAL OF FREEDOM.')
    assert ' '.join(expected) == ' '.join(g[2] for g in groups)
    previous = 0
    for i,(n,duration,words) in enumerate(groups,1):
        start,end = [milliseconds(k) for k in duration.split(' --> ')]
        assert int(n)==i and previous<=start<end<=DURATION*1000
        assert words.upper()==words and len(words.split())<=3
        previous=end
    return len(groups)


def catalogue():
    sources = (
        ('queue','v10/production/QUEUE.tsv','\t'), ('legacy','v10/audit/legacy_stories.csv',','),
        ('public channel snapshot','v10/audit/public_channel_metadata_20261201.jsonl','jsonl'),
        ('release ledger','publish/published_v10.json','json'),
    )
    results = {}
    for label,path,mode in sources:
        with (ROOT/path).open() as stream:
            if mode=='jsonl':
                rows=[json.loads(x) for x in stream if x.strip()]
            elif mode=='json':
                rows=json.load(stream)
            else:
                rows=list(csv.DictReader(stream,delimiter=mode))
        hits=[x.get('id',x.get('number')) for x in rows if COLLISIONS.search(json.dumps(x,ensure_ascii=False))]
        if label=='queue':
            assert all(str(hit)=='152' for hit in hits),(label,hits)
        else:
            assert hits==[],(label,hits)
        results[label]={'examined':len(rows),'matching_rows':hits}
    return results


def frames(path,extra,vf,count,width,height):
    cmd=['ffmpeg','-v','error',*extra,'-i',str(path),'-an','-vf',vf,'-frames:v',str(count),
         '-threads','1','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(sp.check_output(cmd),dtype=np.uint8).reshape((count,height,width,3))


def resized_source(source_id, offset, count, width, height):
    # Match the edit's RGB Lanczos conversion and final YUV 4:2:0 sampling.
    raw_cmd=['ffmpeg','-v','error','-threads','4','-ss',str(offset),'-i',str(source_path(source_id)),
             '-an','-vf',f'fps={FPS}','-frames:v',str(count),'-pix_fmt','rgb24','-f','rawvideo','-']
    scale_cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}',
               '-i','-','-vf','format=yuv420p,scale=108:62','-pix_fmt','rgb24','-f','rawvideo','-']
    with sp.Popen(raw_cmd,stdout=sp.PIPE) as archive:
        raw=[]
        for _ in range(count):
            frame=archive.stdout.read(1920*1080*3)
            im=Image.frombytes('RGB',(1920,1080),frame)
            raw.append(im.resize((width,height),Image.Resampling.LANCZOS).tobytes())
        assert archive.wait()==0
    return np.frombuffer(sp.check_output(scale_cmd,input=b''.join(raw)),dtype=np.uint8).reshape((count,62,108,3))


def pictures(edl):
    x,y,width,height=edl['source_rectangle']
    assert (x,y,width,height)==(0,966,1080,608)
    master=frames(MASTER,[],f'crop={width}:{height}:{x}:{y},scale=108:62',TOTAL,108,62)
    cursor,rows,used=0,[],[]
    for cut in edl['camera_windows']:
        start,end=cut['start_frame'],cut['end_frame']
        assert cursor==start<end and start<TOTAL
        cursor=end
        offset,finish=cut['source_start_seconds'],cut['source_end_seconds']
        source_id=cut['source_id']
        assert finish <= {174:32.0,2570:105.0}[source_id]
        assert all(old!=source_id or min(finish,b)<=max(offset,a) for old,a,b in used)
        used.append((source_id,offset,finish))
        s=resized_source(source_id,offset,end-start,width,height)
        target=master[start:end]
        diff=np.abs(s.astype(float)-target.astype(float))
        means=diff.mean(axis=(1,2,3))
        marks=diff[:,46:58,82:106].mean(axis=(1,2,3))
        interpreter=diff[:,16:45,82:106].mean(axis=(1,2,3))
        max_err=[float(e.max()) for e in (means,marks,interpreter)]
        assert all(a<3.6 for a in max_err),(cut,max_err)
        steps=np.abs(np.diff(s.astype(float),axis=0)).mean(axis=(1,2,3))
        changing=int(np.count_nonzero(steps>.14))
        assert changing>=.70*len(steps),(cut,changing,len(steps))
        rows.append({'window':[start,end], 'source_start_seconds':offset,'source_id':source_id,
                     'max_native_and_mark_and_interpreter_mean_delta':[round(e,4) for e in max_err],
                     'visibly_different_internal_step_count':changing})
    assert cursor==TOTAL
    return rows


def samples(path,begin,length):
    cmd=['ffmpeg','-v','error','-ss',str(begin),'-i',str(path),'-t',str(length),'-vn','-ar','44100',
         '-ac','1','-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),dtype=np.float32)


def audio_correlations(edl):
    out={}
    for key in ('verbatim_quote','authentic_close_audio'):
        row=edl[key]
        begin=row['first_frame']/FPS
        duration=(row['end_frame']-row['first_frame'])/FPS
        a=samples(source_path(row['source_id']),row['source_begin']+.12,duration-.24)
        b=samples(MASTER,begin+.12,duration-.24)
        n=min(len(a),len(b))
        corr=float(np.corrcoef(a[:n],b[:n])[0,1])
        assert corr>.94,(key,corr)
        out[key]=round(corr,5)
    return out


def thumbnails():
    stamps=[0,.542,1.77,3.8,5.25,6.17,8.52,10.75,11.98,14.23,15.10,16.58,
            18.2,19.7,21.82,23.1,24.50,26.67,28.67,30.5]
    imgs=frames(MASTER,[],'scale=108:192',TOTAL,108,192)
    canvas=Image.new('RGB',(126*7,247*3),'#111111')
    label=ImageDraw.Draw(canvas)
    for i,t in enumerate(stamps):
        idx=min(TOTAL-1,round(t*FPS)); x,y=i%7*126,i//7*247
        canvas.paste(Image.fromarray(imgs[idx]).resize((126,224),Image.Resampling.BICUBIC),(x,y))
        label.text((x+5,y+226),f'{t:.3f}s',fill='white')
    canvas.save(HERE/'qa'/'contact.jpg',quality=92)
    for t,name in ((0,'first-frame'),(.541667,'thumbnail-0.542'),(15.166667,'comic-accent'),
                   (16.583333,'original-quote'),(23.125,'medal'),(30.5,'closing-real')):
        sp.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(MASTER),'-frames:v','1','-q:v','2',
                str(HERE/'qa'/f'{name}.jpg')],check=True)


def main():
    media=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=media['streams']
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'],v['r_frame_rate'],v['nb_frames'])==(
        1080,1920,'h264','yuv420p','24/1','24/1',str(TOTAL))
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert float(media['format']['duration'])==DURATION
    with MASTER.open('rb') as stream:
        header=stream.read(1024*1024)
    assert 0<header.index(b'moov')<header.index(b'mdat')
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(MASTER),'-f','null','-'],check=True)
    for f,dims in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(HERE/f) as im: assert im.size==dims
    edl=json.loads((HERE/'edl.json').read_text())
    assert edl['photo_overlays']==[]
    art=set(range(*edl['illustration_overlay']))
    assert len(art)==len(list((HERE/'frames').glob('*.png')))==23
    for i in range(len(art)):
        with Image.open(HERE/'frames'/f'{i:03d}.png') as im:
            assert im.size==(1080,1920) and im.mode=='RGBA' and im.getbbox()[1]>=1574
    clean=TOTAL-len(art)
    assert clean/FPS>=27 and clean/TOTAL>=.90
    mappings=pictures(edl)
    correlations=audio_correlations(edl)
    thumbnails()
    output={'master_sha256':hashlib.sha256(MASTER.read_bytes()).hexdigest(),
            'source_sha256':{str(k):hashlib.sha256(source_path(k).read_bytes()).hexdigest() for k in (174,2570)},
            'duration':DURATION,'frames_at_24fps':TOTAL,'native_motion_frames':TOTAL,
            'full_decoded':True,'fast_start':True,'caps_caption_count':captions(),
            'camera_windows_verified':mappings,'source_audio_correlation':correlations,'dedupe':catalogue(),
            'clean_native_motion_frames':clean,'clean_native_motion_percent':round(100*clean/TOTAL,4),
            'native_motion_seconds_without_illustration':clean/FPS,'photo_overlay_frames':0,
            'illustration_overlay_frames':len(art),'illustration_percent':round(100*len(art)/TOTAL,4),
            'poster_sizes':[[1080,1920],[2160,3840]]}
    (HERE/'qa'/'verification.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print(output['master_sha256'],output['clean_native_motion_percent'],output['caps_caption_count'],correlations)


if __name__=='__main__':
    main()
