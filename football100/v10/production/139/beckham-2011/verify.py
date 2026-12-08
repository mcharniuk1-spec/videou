#!/usr/bin/env python3
"""Check all encoded frames against the government camera and measure overlay ranges."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'139-beckham-first-mls-cup.mp4'
MEDIA={
    'white-house-2012-ceremony-original.mp4':'07f5992a733fefac3cc414247a92b8834c2d97b761c861c5a88bd335935dbcd3',
    'white-house-2012-clinic-excerpt.mp4':'8c613dd553cdd495abf9a8cdbf1ef67e33f6049e5053ae9cb88073d1c1a4edbd',
    'beckham-2012-kunal-shah-original.jpg':'98223d234f297121970fa6b4d3e7e554b3afe29b069ae16c71682d2d050b86c3',
    'white-house-2012-chuck-kennedy-original.jpg':'e94ad925c9df6a86f89a02eb61eeec034a7a738f922099455a504589ab8b71cc',
}
SOURCES={'ceremony':'white-house-2012-ceremony-original.mp4','clinic':'white-house-2012-clinic-excerpt.mp4'}
source_check=runpy.run_path(str(ROOT.parents[1]/'167/motion_first/verify.py'))
compare=source_check['compare']
ffmpeg=source_check['ffmpeg']


def frames(width, height, filter_=None):
    filter_=filter_ or f'scale={width}:{height}:flags=area'
    raw=ffmpeg('-i',str(MASTER),'-vf',filter_,'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    return np.frombuffer(raw,dtype=np.uint8).reshape((-1,height,width,3))


def validate_layers(shots,overlays,total):
    reduced=frames(108,192).astype(np.int16)
    expected={i:o['layer'] for o in overlays for i in range(o['first'],o['end'])}
    assert len(expected)==sum(o['end']-o['first'] for o in overlays)
    measured={}
    repeats=[]
    for shot in shots:
        a,b=shot['first'],shot['end']
        neutral=next(i for i in range(a,b) if i not in expected)
        for i in range(a,b):
            sample=reduced[i]
            delta=np.abs(sample-reduced[neutral])
            portrait=delta[5:28,5:45].mean()
            context=delta[34:39,30:77].mean()
            comic=delta[132:164,24:84].mean()
            if portrait>9:
                measured[i]='cover'
            elif comic>9:
                measured[i]='comic accent'
            elif context>6:
                measured[i]='reception context'
            if i>a:
                change=np.abs(sample[41:100]-reduced[i-1,41:100]).mean()
                if change<=.04:
                    repeats.append(i)
    assert measured==expected,(len(measured),len(expected),[(i,measured.get(i),expected.get(i))
                                       for i in sorted(set(measured)|set(expected)) if measured.get(i)!=expected.get(i)][:30])
    assert len(reduced)==total
    return len(measured),repeats,sum(i not in expected for i in repeats)


def contact(shots,overlays):
    picks=sorted({10,24,243,303,322,414,764,*( (s['first']+s['end'])//2 for s in shots)})
    w,h=230,409
    expr='+'.join(f'eq(n,{i})' for i in picks)
    buf=ffmpeg('-i',str(MASTER),'-vf',f"select='{expr}',scale={w}:{h}",'-fps_mode','passthrough',
               '-frames:v',str(len(picks)),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    size=w*h*3
    assert len(buf)==size*len(picks)
    sheet=Image.new('RGB',(4*w,((len(picks)+3)//4)*(h+18)),(12,18,28))
    draw=ImageDraw.Draw(sheet)
    for k,i in enumerate(picks):
        x,y=k%4*w,k//4*(h+18)
        label=next((x['layer'] for x in overlays if x['first']<=i<x['end']),'White House camera')
        sheet.paste(Image.frombytes('RGB',(w,h),buf[k*size:(k+1)*size]),(x,y))
        draw.text((x+5,y+h+3),f'{i/24:05.2f}s {label}',fill=(245,239,226))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def main():
    for path,digest in MEDIA.items():
        assert sha256((ROOT/'media'/path).read_bytes()).hexdigest()==digest
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'])==('h264',1080,1920,'yuv420p','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    total,length=int(v['nb_frames']),float(v['duration'])
    assert total==768 and 28<=length<=36 and abs(length-float(a['duration']))<.03
    e=json.loads((ROOT/'139-edl.json').read_text())
    shots,overlays=e['shots'],e['active_overlays']
    assert len(shots)==16 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    for name,source_length in [('ceremony',377.810767),('clinic',65.13)]:
        windows=sorted((r['source_in'],r['source_out']) for r in shots if r['camera']==name)
        assert all(0<a<b<source_length for a,b in windows)
        assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    target=frames(270,152,'crop=1080:608:0:400,format=rgb24,scale=270:152:flags=area')
    assert len(target)==total
    proof=[]
    for shot in shots:
        compare.__globals__['SOURCE']=ROOT/'media'/SOURCES[shot['camera']]
        proof.append(compare(shot,target))
    overhead,repeats,clean_repeats=validate_layers(shots,overlays,total)
    generated=sum(l['end']-l['first'] for l in overlays if l['layer']=='comic accent')
    clean=total-overhead
    assert (clean-clean_repeats)/total>=.90 and generated==40
    entries=(ROOT/'139.srt').read_text().strip().split('\n\n')
    assert all(len(entry.splitlines())==3 and entry.splitlines()[2]==entry.splitlines()[2].upper() for entry in entries)
    times=[re.findall(r'[0-9:,]+',entry.splitlines()[1]) for entry in entries]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(x[1]<=y[0] for x,y in zip(times,times[1:]))
    for name,size in [('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as im:
            assert im.size==size
            im.load()
    raw=MASTER.read_bytes()
    assert 0<raw.find(b'moov')<raw.find(b'mdat')
    ffmpeg('-xerror','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-')
    loud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                  '-f','null','-'],capture_output=True,check=True,text=True).stderr
    lufs=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',loud)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',loud)[-1])
    assert -16<=lufs<=-12 and peak<=-1,(lufs,peak)
    report=dict(duration_s=length,total_frames=total,cuts=len(shots),moving_source_frames=total,still_only_frames=0,
                all_overlay_frames=overhead,all_overlay_pct=100*overhead/total,
                generated_overlay_frames=generated,generated_overlay_pct=100*generated/total,
                clean_motion_frames=clean,clean_motion_pct=100*clean/total,
                near_identical_source_frames=repeats,strictly_changed_clean_pct=100*(clean-clean_repeats)/total,
                srt_cues=len(entries),thumbnail_frame=10,thumbnail_s=10/24,loudness_lufs=lufs,true_peak_dbfs=peak,
                media_sha256=MEDIA,master_sha256=sha256(raw).hexdigest(),
                camera_frame_checks=proof)
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    contact(shots,overlays)
    ffmpeg('-y','-i',str(MASTER),'-vf','select=eq(n\\,10)','-frames:v','1',str(ROOT/'qa/thumbnail-frame.jpg'))
    print(json.dumps({k:v for k,v in report.items() if k!='camera_frame_checks'},indent=2))


if __name__=='__main__':
    main()
