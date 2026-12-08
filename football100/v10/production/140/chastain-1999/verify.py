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
MASTER=ROOT/'140-chastain-other-foot.mp4'
LOCKER='whtv-1999-rose-bowl-locker.mp4'
MEETING='whtv-1999-white-house-meeting.mp4'
LAWN='whtv-1999-world-cup-reception.webm'
MEDIA={
    LOCKER:'3702540ab604f4635a3f5f174befd33905dff9dbbf296e4a85df35d6992274a3',
    MEETING:'68ca9f1afbddcff567e6951753dd26714a948c87d12b53f61c3b0dd71974f2cc',
    LAWN:'9f479ab943efe9b11b257eba134204ef33d762aabea31debe15bdce3834125ec',
    'P74327-29-original.jpg':'1af696b082d88ce433d2fa49fab74cdfd291f1044ba4ba2eff852a5f25bbdd69',
    'P74327-35-original.jpg':'848de344fdf84b277e9ccd394d8bfc79ed853952b39c926824ee11053b86c63e',
    'P74337-20-original.jpg':'29a5fc550d1ce25034e99137b99518b9cf442bf7df323b421888bbc5f10cfe28',
}
SOURCES={'locker':(LOCKER,352.251900),'meeting':(MEETING,1754.886467),'lawn':(LAWN,2241.201)}
source_check=runpy.run_path(str(ROOT.parents[1]/'167/motion_first/verify.py'))
ffmpeg=source_check['ffmpeg']
fingerprint=source_check['fingerprint']


def compare(shot,target):
    total=shot['end']-shot['first']
    src=ROOT/'media'/SOURCES[shot['camera']][0]
    content=ffmpeg('-threads','3','-ss',str(shot['source_in']),'-i',str(src),'-vf',
                   'fps=24,scale=1080:810:flags=lanczos,format=rgb24,scale=270:202:flags=area',
                   '-frames:v',str(total),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    reference=np.frombuffer(content,dtype=np.uint8).reshape((total,202,270,3))
    frame=target[shot['first']:shot['end']]
    mae=np.abs(reference.astype(np.int16)-frame.astype(np.int16)).mean(axis=(1,2,3))
    assert len(mae)==total and float(mae.max())<4.2,(shot,mae.tolist())
    return dict(**shot,compared_frames=total,max_mae_rgb=round(float(mae.max()),5),
                mean_mae_rgb=round(float(mae.mean()),5))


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
            portrait=delta[3:22,4:36].mean()
            context=delta[26:29,16:90].mean()
            comic=delta[141:174,19:90].mean()
            if portrait>9:
                measured[i]='cover'
            elif comic>9:
                measured[i]='comic accent'
            elif context>6:
                measured[i]='white house context' if shot['camera']=='meeting' else 'locker context'
            if i>a:
                change=np.abs(sample[31:109]-reduced[i-1,31:109]).mean()
                if change<=.04:
                    repeats.append(i)
    assert measured==expected,(len(measured),len(expected),[(i,measured.get(i),expected.get(i))
                                       for i in sorted(set(measured)|set(expected)) if measured.get(i)!=expected.get(i)][:30])
    assert len(reduced)==total
    return len(measured),repeats,sum(i not in expected for i in repeats)


def contact(shots,overlays):
    picks=sorted({10,17,110,378,444,547,563,588,704,764,*( (s['first']+s['end'])//2 for s in shots)})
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
        label=next((x['layer'] for x in overlays if x['first']<=i<x['end']),'WHTV camera')
        sheet.paste(Image.frombytes('RGB',(w,h),buf[k*size:(k+1)*size]),(x,y))
        draw.text((x+5,y+h+3),f'{i/24:05.2f}s {label}',fill=(245,239,226))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def main():
    for path,digest in MEDIA.items():
        assert fingerprint(ROOT/'media'/path)==digest
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'])==('h264',1080,1920,'yuv420p','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    total,length=int(v['nb_frames']),float(v['duration'])
    assert total==768 and 28<=length<=36 and abs(length-float(a['duration']))<.03
    e=json.loads((ROOT/'140-edl.json').read_text())
    shots,overlays=e['shots'],e['active_overlays']
    assert len(shots)==16 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    for name,source_length in ((k,v[1]) for k,v in SOURCES.items()):
        windows=sorted((r['source_in'],r['source_out']) for r in shots if r['camera']==name)
        assert all(0<a<b<source_length for a,b in windows)
        assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    target=frames(270,202,'crop=1080:810:0:300,format=rgb24,scale=270:202:flags=area')
    assert len(target)==total
    proof=[]
    for shot in shots:
        proof.append(compare(shot,target))
    overhead,repeats,clean_repeats=validate_layers(shots,overlays,total)
    generated=sum(l['end']-l['first'] for l in overlays if l['layer']=='comic accent')
    clean=total-overhead
    assert (clean-clean_repeats)/total>=.90 and generated==28
    entries=(ROOT/'140.srt').read_text().strip().split('\n\n')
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
