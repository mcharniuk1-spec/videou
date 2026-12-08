"""Check every encoded frame against the original camera and confirm the release package."""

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
WIDTH,HEIGHT=108,192
TIME=re.compile(r'\d\d:\d\d:\d\d,\d\d\d')
COLLISIONS=re.compile(r'5NZU3qOYaEg|2025-07-27-womens-euro-final-hampton-kelly-shootout-homecoming|(?=.*hampton)(?=.*chloe.{0,3}kelly)(?=.*(2025|shoot.out))',re.I)


def frames(path,filters,count,width,height):
    cmd=['ffmpeg','-v','error','-i',str(path),'-an','-vf',filters,'-frames:v',str(count),
         '-threads','1','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(cmd),dtype=np.uint8).reshape((count,height,width,3))


def camera_readback(edl):
    assert tuple(edl['source_rectangle'])==render.CAM
    x,y,width,height=render.CAM
    total=edl['total_frames']
    actual=frames(render.MASTER,f'scale={WIDTH}:{HEIGHT}',total,WIDTH,HEIGHT)
    mask=np.ones((HEIGHT,WIDTH),dtype=bool)
    mask[10:56,:43]=False
    mask[120:145]=False
    mask[146:160]=False
    mask[147:183,7:99]=False
    art_first=edl['art_overlay']['start_frame']
    art_end=edl['art_overlay']['end_frame']
    cursor=0
    rows=[]
    source_ranges=[]
    active=0
    checks=0
    for cut in edl['camera_windows']:
        start,end=cut['start_frame'],cut['end_frame']
        assert cursor==start<end
        cursor=end
        a,b=cut['source_start_seconds'],cut['source_end_seconds']
        assert cut['source_id']==render.SOURCE_ID and 7<a<b<65 and -180<=cut['yaw']<=180
        assert all(min(b,y)<=max(a,x) for x,y in source_ranges)
        source_ranges.append((a,b))
        src=np.stack([np.asarray(image.resize((WIDTH,HEIGHT)))
                      for image in render.native_picture(a,end-start,cut['yaw'],cut['pitch'],cut['hfov'])])
        diff=np.abs(actual[start:end].astype('float32')-src.astype('float32'))
        err=diff[:,mask].mean(axis=(1,2))
        crest_error=diff[:,:112,42:69].mean(axis=(1,2,3)) if cut['yaw']==0 else err
        assert max(err.max(),crest_error.max())<9.0,(cut,float(err.max()),float(crest_error.max()))
        delta=np.abs(np.diff(src.astype('float32'),axis=0)).mean(axis=(1,2,3))
        natural=mask.copy()
        if end<=art_first or start>=art_end:
            natural[160:183]=True
        equivalent=np.abs(np.diff(actual[start:end,natural].astype('float32'),axis=0)).mean(axis=(1,2))
        good=int(np.count_nonzero(delta>.14))
        decoded=int(np.count_nonzero(equivalent>.14))
        active+=decoded
        checks+=len(delta)
        rows.append(dict(frames=[start,end],source_seconds=[a,b],reference_maximum_mean_error=round(float(err.max()),5),
                         crest_maximum_mean_error=round(float(crest_error.max()),5),
                         varying_source_steps=good,varying_master_steps=decoded,adjacent_steps=len(delta)))
    assert cursor==total and active>=.90*checks,(active,checks,[(r['frames'],r['varying_source_steps'],r['varying_master_steps'],r['adjacent_steps']) for r in rows])
    return rows,active,checks


def to_ms(value):
    assert TIME.fullmatch(value)
    h,m,s,ms=map(int,re.split('[:,]',value))
    return (h*3600+m*60+s)*1000+ms


def caption_report(total):
    expected=[cue for beat in json.loads((HERE/'story.json').read_text())['beats'] for cue in beat['groups']]
    rows=[part.splitlines() for part in (HERE/'032-en-GB.srt').read_text().strip().split('\n\n')]
    assert [r[2] for r in rows]==expected
    previous=0
    min_ms=10000
    for i,(seq,bounds,txt) in enumerate(rows,1):
        start,end=map(to_ms,bounds.split(' --> '))
        assert int(seq)==i and previous<=start<end<=total*1000/render.FPS
        assert txt==txt.upper() and len(txt.split())<=3
        previous=end
        min_ms=min(min_ms,end-start)
    return dict(count=len(rows),min_milliseconds=min_ms,last_cue_seconds=previous/1000)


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
        if key in {'queue','public_v10'}:
            assert all(str(row.get('id',row.get('number',row.get('index')))) in {'032','32'} for row in matches),matches
        else:
            assert not matches,(path,matches)
        out[key]=dict(rows=len(rows),same_event_matches=len(matches))
    return out


def contact(edl,actual):
    windows=edl['camera_windows']
    times=[0]+[(r['start_frame']+r['end_frame'])//2 for r in windows]+[round(edl['clean_thumbnail_time']*24),len(actual)-1]
    canvas=Image.new('RGB',(126*7,220*3),'#111111')
    labels=ImageDraw.Draw(canvas)
    for i,index in enumerate(times):
        x,y=i%7*126,i//7*220
        canvas.paste(Image.fromarray(actual[index]),(x+8,y+6))
        labels.text((x+10,y+198),f'{index/24:.2f} s',fill='white')
    canvas.save(HERE/'qa'/'contact.jpg',quality=93)
    sp.run(['ffmpeg','-v','error','-y','-ss',str(edl['clean_thumbnail_time']),'-i',str(render.MASTER),
            '-frames:v','1',str(HERE/'qa'/'thumbnail.jpg')],check=True)


def main():
    edl=json.loads((HERE/'edl.json').read_text())
    story=json.loads((HERE/'story.json').read_text())
    total=edl['total_frames']
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(render.MASTER)]))
    v,a=probe['streams']
    assert (v['codec_name'],v['width'],v['height'],v['nb_frames'],v['r_frame_rate'])==('h264',1080,1920,str(total),'24/1')
    assert v['avg_frame_rate']=='24/1' and float(v['duration'])==round(total/24,6)
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert Image.open(HERE/'poster.jpg').size==(1080,1920)
    assert Image.open(HERE/'poster-4k.jpg').size==(2160,3840)
    art=edl['art_overlay']
    overlay_count=art['end_frame']-art['start_frame']
    names=sorted((HERE/'frames').glob('penalty-*.png'))
    assert [p.name for p in names]==[f'penalty-{i:03d}.png' for i in range(overlay_count)]
    photo=edl['photo_inset']
    photo_count=photo['end_frame']-photo['start_frame']
    assert photo['end_frame']<art['start_frame'] and (overlay_count+photo_count)<=total*.1 and 28*24<=total<=36*24
    for name in names:
        rgba=Image.open(name); box=rgba.getbbox()
        x,y,x1,y1=art['box']
        assert rgba.mode=='RGBA' and rgba.size==(1080,1920) and box and x<=box[0]<box[2]<=x1 and y<=box[1]<box[3]<=y1
    camera,varying,evaluated=camera_readback(edl)
    contact(edl,frames(render.MASTER,'scale=108:192',total,108,192))
    loud=sp.run(['ffmpeg','-hide_banner','-i',str(render.MASTER),'-af','ebur128=peak=true','-f','null','-'],
                capture_output=True,text=True,check=True).stderr
    integrated,peak=re.findall(r'\bI:\s*(-?[\d.]+) LUFS|\bPeak:\s*(-?[\d.]+) dBFS',loud)[-2:]
    digest=hashlib.sha256(render.MASTER.read_bytes()).hexdigest()
    coverage=runpy.run_path(str(render.PRODUCTION/'check_motion_coverage.py'))['inspect'](
        render.MASTER, [(0,total)], [(art['start_frame'],art['end_frame'])])
    assert coverage['sha256']==digest
    (HERE/'motion-coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    report=dict(sha256=digest,event_key=story['event_key'],event_key_sha256=hashlib.sha256(story['event_key'].encode()).hexdigest(),
                frames=total,seconds=total/24,source_readback=camera,normalized_moving_steps=varying,
                normalized_adjacent_steps=evaluated,normalized_camera_motion_pct=round(100*varying/evaluated,5),
                original_frames=coverage['real_motion_frames'],original_without_generated=total-overlay_count,
                original_without_generated_percent=round(100*(total-overlay_count)/total,5),
                generated_overlay_frames=overlay_count,still_only_frames=0,static_photo_concurrent_frames=photo_count,
                concurrent_art_and_photo_pct=round(100*(overlay_count+photo_count)/total,5),
                clean_thumbnail_time=edl['clean_thumbnail_time'],
                captions=caption_report(total),duplicates=catalogue(),integrated_lufs=integrated[0],peak_dbfs=peak[1])
    (HERE/'qa'/'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    (HERE/'032-hampton-kelly-lionesses.sha256').write_text(digest+'  '+render.MASTER.name+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='source_readback'},ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
