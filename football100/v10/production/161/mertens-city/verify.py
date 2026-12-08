#!/usr/bin/env python3
"""Check the event camera, burn-in ranges, release format and all captions."""

import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
PRODUCTION=ROOT.parents[1]
MASTER=ROOT/'161-naples-called-him-ciro.mp4'
CHECK=runpy.run_path(str(PRODUCTION/'167/motion_first/verify.py'))
compare,ffmpeg,fingerprint=(CHECK[k] for k in ('compare','ffmpeg','fingerprint'))
measure=runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect']
ranges=runpy.run_path(str(PRODUCTION/'149/donnarumma-euro2020/verify.py'))['ranges']
MEDIA={
    'napoli-mertens-original.mp4':'37aae44edf8b635c32d8f1d08c29dea9134a08e83eb64e499ffd86799c4ff43a',
    'napoli-original-audio.m4a':'fa3268712df5d2e76c78562638265d4c8b3e7932ed0af23f2351884f8fe7ff55',
    'mertens-manfredi-2025-06-06.jpg':'46f1c07efe6d8334a4996f44cd6c09c14c2527a9a61e9309cea11e7926d38f8c',
    'mertens-manfredi-certificate-2025-06-06.jpg':'5004a69f0ea42c7c1ac8076e9d7c38c386f00d7037cb081583c7d1e5048c9335',
}


def pixels(w,h,vf):
    raw=ffmpeg('-i',str(MASTER),'-vf',vf,'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    return np.frombuffer(raw,dtype=np.uint8).reshape((-1,h,w,3))


def verify_picture(shots,overlays,total):
    picture=pixels(108,192,'scale=108:192:flags=area').astype(np.int16)
    expected={i:o['layer'] for o in overlays for i in range(o['first'],o['end'])}
    assert len(picture)==total and len(expected)==sum(o['end']-o['first'] for o in overlays)
    found,repeats={},[]
    for shot in shots:
        a,b=shot['first'],shot['end']
        neutral=next(i for i in range(a,b) if i not in expected)
        for i in range(a,b):
            delta=np.abs(picture[i]-picture[neutral])
            if delta[5:26,6:35].mean()>10:
                found[i]='cover'
            elif delta[119:125,48:60].mean()>15:
                found[i]='Belgium flag'
            elif delta[135:173,25:80].mean()>9:
                found[i]='neo-synthwave accent'
            if i>a and np.abs(picture[i,41:100]-picture[i-1,41:100]).mean()<=.04:
                repeats.append(i)
    assert expected==found,[(i,expected.get(i),found.get(i)) for i in sorted(set(expected)|set(found))
                            if expected.get(i)!=found.get(i)][:30]
    return found,[i for i in repeats if i not in found]


def contact(shots,overlays):
    frames=sorted({10,16,107,125,202,219,232,452,528,660,716,*[(s['first']+s['end'])//2 for s in shots]})
    w,h=230,409
    at='+'.join(f'eq(n,{i})' for i in frames)
    raw=ffmpeg('-i',str(MASTER),'-vf',f"select='{at}',scale={w}:{h}",'-fps_mode','passthrough',
               '-frames:v',str(len(frames)),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    size=w*h*3
    assert len(raw)==size*len(frames)
    sheet=Image.new('RGB',(4*w,((len(frames)+3)//4)*(h+18)),(12,18,28))
    draw=ImageDraw.Draw(sheet)
    for n,i in enumerate(frames):
        x,y=n%4*w,n//4*(h+18)
        sheet.paste(Image.frombytes('RGB',(w,h),raw[n*size:(n+1)*size]),(x,y))
        label=next((o['layer'] for o in overlays if o['first']<=i<o['end']),'Napoli WebTV')
        draw.text((x+5,y+h+3),f'{i/24:05.2f}s {label}',fill=(244,238,238))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def main():
    for path,digest in MEDIA.items():
        assert fingerprint(ROOT/'media'/path)==digest
    d=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    video,audio=d['streams']
    assert (video['codec_name'],video['width'],video['height'],video['pix_fmt'])==('h264',1080,1920,'yuv420p')
    assert video['r_frame_rate']==video['avg_frame_rate']=='24/1'
    assert (audio['codec_name'],audio['sample_rate'],audio['channels'])==('aac','44100',2)
    total,length=int(video['nb_frames']),float(video['duration'])
    assert total==717 and length==29.875 and abs(length-float(audio['duration']))<.03
    e=json.loads((ROOT/'161-edl.json').read_text())
    shots,overlays=e['shots'],e['active_overlays']
    assert e['frames']==total and e['fps']==24
    assert len(shots)==16 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    windows=sorted((r['source_in'],r['source_out']) for r in shots)
    assert all(5<a<b<305.24 for a,b in windows)
    assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    target=pixels(270,152,'crop=1080:608:0:400,format=rgb24,scale=270:152:flags=area')
    assert len(target)==total
    compare.__globals__['SOURCE']=ROOT/'media/napoli-mertens-original.mp4'
    proof=[compare(shot,target) for shot in shots]
    observed,repeats=verify_picture(shots,overlays,total)
    generated=[[x['first'],x['end']] for x in overlays if x['layer']=='neo-synthwave accent']
    excluded=set(observed)|set(repeats)
    release=measure(MASTER,ranges(i for i in range(total) if i not in excluded),generated)
    assert release['generated_frames']==33
    sections=(ROOT/'161.srt').read_text().strip().split('\n\n')
    cues=[row.splitlines() for row in sections]
    assert all(len(p)==3 and p[0]==str(i) and p[2]==p[2].upper() for i,p in enumerate(cues,1))
    times=[re.findall(r'[0-9:,]+',row[1]) for row in cues]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(x[1]<=y[0] for x,y in zip(times,times[1:])) and times[-1][-1]<'00:00:29,875'
    story=json.loads((ROOT/'story.json').read_text())
    assert ' '.join(x[2] for x in cues)==' '.join(b['vo'].upper() for b in story['beats'])
    for name,size in [('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as image:
            assert image.size==size
            image.load()
    with MASTER.open('rb') as f:
        head=f.read(1024*1024)
    assert 0<head.find(b'moov')<head.find(b'mdat')
    ffmpeg('-xerror','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-')
    loud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                 '-f','null','-'],capture_output=True,check=True,text=True).stderr
    lufs=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',loud)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',loud)[-1])
    assert -16<=lufs<=-12 and peak<=-1,(lufs,peak)
    extra=dict(duration_s=length,source_matched_frames=sum(x['compared_frames'] for x in proof),still_only_frames=0,
               shots=len(shots),overlay_frames=len(observed),near_identical_clean_frames=repeats,srt_cues=len(cues),
               thumbnail_frame=10,thumbnail_s=10/24,loudness_lufs=lufs,true_peak_dbfs=peak)
    report=release|extra|dict(media_sha256=MEDIA,camera_checks=proof)
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'motion-coverage.json').write_text(json.dumps(release,indent=2)+'\n')
    contact(shots,overlays)
    ffmpeg('-y','-i',str(MASTER),'-vf','select=eq(n\\,10)','-frames:v','1',str(ROOT/'qa/thumbnail-frame.jpg'))
    print(json.dumps(extra|{k:release[k] for k in ('real_motion_pct','generated_pct','sha256')},indent=2))


if __name__=='__main__':
    main()
