"""Verify the complete rendered camera aperture, speech, captions and event identity."""

import csv
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image,ImageDraw

import render


HERE=Path(__file__).resolve().parent
ROOT=render.PRODUCTION.parents[1]
TOTAL=0
TIME=re.compile(r'\d\d:\d\d:\d\d,\d\d\d')
COLLISIONS=re.compile(r'jHIFD2qJQVU|68885831|1982-10-14.{0,60}pel[eé]|pel[eé].{0,110}(rose garden|1982|reagan)|(?:reagan|moyers).{0,80}pel[eé]',re.I)


def frames(path,extra,filters,count,width,height):
    cmd=['ffmpeg','-v','error',*extra,'-i',str(path),'-an','-vf',filters,'-frames:v',str(count),
         '-threads','1','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(sp.check_output(cmd),dtype=np.uint8).reshape((count,height,width,3))


def pictures(edl):
    x,y,width,height=edl['source_rectangle']
    assert tuple(edl['source_rectangle']) == render.CAM
    master=frames(render.MASTER,[],f'crop={width}:{height}:{x}:{y},scale=108:80',TOTAL,108,80)
    cursor,rows,used=0,[],[]
    for cut in edl['camera_windows']:
        start,end=cut['start_frame'],cut['end_frame']
        assert cursor==start<end
        cursor=end
        offset,finish=cut['source_start_seconds'],cut['source_end_seconds']
        assert finish <= 788.854 and all(min(finish,b)<=max(offset,a) for a,b in used)
        used.append((offset,finish))
        raw=b''.join(im.resize((width,height),render.LANCZOS).tobytes() for im in render.native_picture(offset,end-start))
        cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-i','-',
             '-vf','format=yuv420p,scale=108:80','-pix_fmt','rgb24','-f','rawvideo','-']
        s=np.frombuffer(sp.check_output(cmd,input=raw),dtype=np.uint8).reshape((end-start,80,108,3))
        delta=np.abs(s.astype(float)-master[start:end].astype(float))
        mean=delta[:,1:-1,:,:].mean(axis=(1,2,3))
        border=delta[:,1:-1,1:5,:].mean(axis=(1,2,3))
        assert mean.max()<3.2 and border.max()<4,(cut,float(mean.max()),float(border.max()))
        steps=np.abs(np.diff(s.astype(float),axis=0)).mean(axis=(1,2,3))
        changing=int(np.count_nonzero(steps>.14))
        assert changing>=.85*len(steps),(cut,changing,len(steps))
        rows.append(dict(frames=[start,end],source_start=offset,source_end=finish,
                         maximum_full_source_frame_mean_error=round(float(mean.max()),5),changing_steps=changing))
    assert cursor==TOTAL
    return rows


def stamp(s):
    assert TIME.fullmatch(s)
    h,m,s,ms = map(int,re.split('[:,]',s))
    return (h*3600+m*60+s)*1000+ms


def captions():
    rows=[part.splitlines() for part in (HERE/'029-en-GB.srt').read_text().strip().split('\n\n')]
    expected=[cue for beat in json.loads((HERE/'story.json').read_text())['beats'] for cue in beat['groups']]
    assert [r[2] for r in rows]==expected
    previous=0
    low=float('inf')
    for i,(seq,bounds,txt) in enumerate(rows,1):
        start,end=map(stamp,bounds.split(' --> '))
        assert int(seq)==i and previous<=start<end<=TOTAL*1000/render.FPS
        assert txt==txt.upper() and len(txt.split())<=3
        previous=end
        low=min(low,end-start)
    return dict(count=len(rows),min_milliseconds=low)


def catalogue():
    sets=(('queue','v10/production/QUEUE.tsv','\t'),('legacy', 'v10/audit/legacy_stories.csv',','),
          ('public_snapshot','v10/audit/public_channel_metadata_20261201.jsonl','jsonl'),
          ('public_v10','publish/published_v10.json','json'),('v9','publish/published_v9_full.json','json'))
    out={}
    for key,path,mode in sets:
        with (ROOT/path).open() as stream:
            if mode=='jsonl':
                rows=[json.loads(line) for line in stream if line.strip()]
            elif mode=='json':
                rows=json.load(stream)
                if isinstance(rows,dict):
                    rows=[dict(index=k,value=value) for k,value in rows.items()]
            else:
                rows=list(csv.DictReader(stream,delimiter=mode))
        matches=[row for row in rows if COLLISIONS.search(json.dumps(row,ensure_ascii=False))]
        if key in {'queue', 'public_v10'}:
            assert all(str(row.get('id',row.get('number')))=='029' for row in matches),matches
        else:
            assert not matches,(path,matches)
        out[key]=dict(rows=len(rows),matches=len(matches))
    return out


def quote(edl):
    r=edl['verbatim_quote']
    start=r['first_frame']/render.FPS
    duration=(r['end_frame']-r['first_frame'])/render.FPS
    def audio(path,offset):
        cmd=['ffmpeg','-v','error','-ss',str(offset+.17),'-i',str(path),'-t',str(duration-.34),
             '-vn','-ar','44100','-ac','1','-f','f32le','-']
        return np.frombuffer(sp.check_output(cmd),dtype=np.float32)
    a,b=audio(render.SOURCE,r['source_begin']),audio(render.MASTER,start)
    n=min(len(a),len(b))
    score=float(np.corrcoef(a[:n],b[:n])[0,1]); assert score>.95,score
    return round(score,6)


def samples(edl):
    source=frames(render.MASTER,[],'scale=135:240',TOTAL,135,240)
    times=[0,.58,1.96,3.8,5.1,7.88,10.5,12.41,14.18,16.9,18.55,20.2,22.58,24.5,25.9,27.8,29.8,31.89,edl['clean_thumbnail_time'],(TOTAL-1)/render.FPS]
    canvas=Image.new('RGB',(149*5,268*4),'#111111')
    labels=ImageDraw.Draw(canvas)
    for i,sec in enumerate(times):
        render_frame=Image.fromarray(source[min(TOTAL-1,round(render.FPS*sec))])
        x,y=i%5*149,i//5*268
        canvas.paste(render_frame,(x+7,y+6))
        labels.text((x+10,y+249),f'{sec:.2f} s',fill='white')
    canvas.save(HERE/'qa'/'contact.jpg',quality=93)
    sp.run(['ffmpeg','-v','error','-y','-ss',str(edl['clean_thumbnail_time']),'-i',str(render.MASTER),
            '-frames:v','1',str(HERE/'qa'/'thumbnail.jpg')],check=True)


def main():
    global TOTAL
    edl=json.loads((HERE/'edl.json').read_text())
    TOTAL=edl['total_frames']
    args=['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(render.MASTER)]
    probe=json.loads(sp.check_output(args));v,a=probe['streams']
    assert (v['codec_name'],v['width'],v['height'],v['nb_frames'],v['r_frame_rate']) == ('h264',1080,1920,str(TOTAL),'24/1')
    assert v['avg_frame_rate']=='24/1' and float(v['duration'])==round(TOTAL/24,6)
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert Image.open(HERE/'poster.jpg').size==(1080,1920)
    assert Image.open(HERE/'poster-4k.jpg').size==(2160,3840)
    overlays=edl['art_overlay']['end_frame']-edl['art_overlay']['start_frame']
    assert len(list((HERE/'frames').glob('kick-*.png')))==overlays
    assert overlays < TOTAL*.1 and 28*24<=TOTAL<=36*24
    for name in sorted((HERE/'frames').glob('kick-*.png')):
        rgba=Image.open(name); box=rgba.getbbox()
        assert rgba.mode=='RGBA' and rgba.size==(1080,1920) and box[1]>render.CAM[1]+render.CAM[3]
    samples(edl)
    audio=sp.run(['ffmpeg','-hide_banner','-i',str(render.MASTER),'-af','ebur128=peak=true','-f','null','-'],
                 capture_output=True,text=True,check=True).stderr
    loudness=re.findall(r'\bI:\s*(-?[\d.]+) LUFS|\bPeak:\s*(-?[\d.]+) dBFS',audio)[-2:]
    out=dict(sha256=hashlib.sha256(render.MASTER.read_bytes()).hexdigest(),frames=TOTAL,seconds=TOTAL/24,
             original_moving_frame_count=TOTAL,generated_overlay_frame_count=overlays,
             pure_original_source_frames=TOTAL-overlays,still_only_frames=0,
             original_unmixed_percent=round(100*(TOTAL-overlays)/TOTAL,5),
             generated_visual_percent=round(100*overlays/TOTAL,5),
             quote_correlation=quote(edl),caption_check=captions(),
             duplicate_check=catalogue(),source_readback=pictures(edl),
             loudness=dict(integrated_lufs=loudness[0][0],peak_dbfs=loudness[1][1]))
    (HERE/'qa'/'verification.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    motion = runpy.run_path(str(render.PRODUCTION / 'check_motion_coverage.py'))['inspect']
    camera = [(window['start_frame'], window['end_frame']) for window in edl['camera_windows']]
    artwork = [(edl['art_overlay']['start_frame'], edl['art_overlay']['end_frame'])]
    coverage = motion(render.MASTER, camera, artwork)
    assert coverage['sha256'] == out['sha256'] and coverage['frames'] == TOTAL
    (HERE/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    (HERE/'029-pele-white-house.sha256').write_text(out['sha256']+'  '+render.MASTER.name+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='source_readback'},indent=2),flush=True)


if __name__=='__main__':
    main()
