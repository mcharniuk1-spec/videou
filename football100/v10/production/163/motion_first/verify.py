#!/usr/bin/env python3
"""Verify picture provenance for every frame and measure all visual overlay windows."""

from hashlib import sha256
import json,re,subprocess
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
PARENT=ROOT.parent
MASTER=ROOT/'163-motion-first.mp4'
SOURCE=PARENT/'media/ouda-paris-2018.mp4'
PRIOR=PARENT/'export/163-mbappe-paris.mp4'
FACTOR=10
MOTION_HASH='d9c1cc38910a9f5b7d4df584bcd711ec5b0ce1c14d0fda0d790d4e5ceb166bd8'
PRIOR_HASH='3fec10ae8f4b09c372d320baf901fcaf2893a364e24273ea5b4a5b272d850726'


def ffmpeg(*args):
    return subprocess.check_output(['ffmpeg','-hide_banner','-v','error',*args])


def compare(row):
    filters='[0:v]fps=24,scale=1080:608:flags=lanczos,format=yuv420p[s];[1:v]crop=1080:608:0:400,format=yuv420p[d];[s][d]ssim'
    n=row['end']-row['first']
    run=subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(row['source_in']),'-i',str(SOURCE),
        '-ss',str(row['first']/24),'-i',str(MASTER),'-filter_complex',filters,'-frames:v',str(n),
        '-an','-f','null','-'],capture_output=True,check=True,text=True)
    ssim=float(re.findall(r'All:([.0-9]+)',run.stderr)[-1])
    assert ssim>.965,(row,ssim)
    return dict(first=row['first'],end=row['end'],source_in=row['source_in'],source_out=row['source_out'],ssim=ssim)


def verify_overlays(rows,overlays,total):
    w,h=1080//FACTOR,1920//FACTOR
    raw=ffmpeg('-i',str(MASTER),'-vf',f'scale={w}:{h}:flags=area','-frames:v',str(total),
               '-pix_fmt','rgb24','-an','-f','rawvideo','-')
    reduced=np.frombuffer(raw,dtype=np.uint8).reshape((total,h,w,3)).astype(np.float32)
    expected={}
    for item in overlays:
        for index in range(item['first'],item['end']):
            assert index not in expected
            expected[index]=item['layer']
    observed={}
    distances={}
    for item in rows:
        a,b=item['first'],item['end']
        neutral=next(i for i in range(a,b) if i not in expected)
        for index in range(a,b):
            sample=reduced[index]
            delta=np.abs(sample-reduced[neutral])
            # Both regions are within the static source-derived blur. Captions and the preservation rectangle are excluded.
            top=float(delta[7:28,6:46].mean())
            bottom=float(delta[129:145,28:79].mean())
            distances[index]=max(top,bottom)
            if distances[index]>9:
                observed[index]='hero' if top>bottom else 'lower inset'
    assert set(observed)==set(expected),(len(observed),len(expected),[(i,distances[i]) for i in sorted(set(observed)^set(expected))[:12]])
    assert all((actual=='hero')==(expected[i]=='hero') for i,actual in observed.items())
    return len(observed)


def contact(rows,overlays):
    w,h=240,426
    ix=sorted({10,367,601,*[(s['first']+s['end'])//2 for s in rows]})
    expr='+'.join(f'eq(n,{i})' for i in ix)
    buf=ffmpeg('-i',str(MASTER),'-vf',f"select='{expr}',scale={w}:{h}",'-fps_mode','passthrough',
               '-frames:v',str(len(ix)),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    size=w*h*3
    assert len(buf)==size*len(ix)
    sheet=Image.new('RGB',(w*4,(h+24)*4),(9,14,24))
    draw=ImageDraw.Draw(sheet)
    for i,index in enumerate(ix):
        label=next((x['layer'] for x in overlays if x['first']<=index<x['end']),'Paris motion')
        x,y=(i%4)*w,(i//4)*(h+24)
        sheet.paste(Image.frombytes('RGB',(w,h),buf[i*size:(i+1)*size]),(x,y))
        draw.text((x+7,y+h+5),f'{index/24:.2f} s  {label}',fill=(246,244,238))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def main():
    assert sha256(SOURCE.read_bytes()).hexdigest()==MOTION_HASH
    assert sha256(PRIOR.read_bytes()).hexdigest()==PRIOR_HASH
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1080,1920,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    length=float(v['duration'])
    total=int(v['nb_frames'])
    assert 28<=length<=36 and total==741 and abs(length-float(a['duration']))<.03
    e=json.loads((ROOT/'163-edl.json').read_text())
    rows,overlays=e['shots'],e['active_overlays']
    assert len(rows)==13 and rows[0]['first']==0 and rows[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(rows,rows[1:]))
    assert all(0<=row['source_in']<row['source_out']<192.174 for row in rows)
    checks=[compare(row) for row in rows]
    distinct=sorted((r['source_in'],r['source_out']) for r in rows)
    assert all(a[1]<=b[0] for a,b in zip(distinct,distinct[1:]))
    tracked=verify_overlays(rows,overlays,total)
    generated=sum(x['end']-x['first'] for x in overlays if x['layer']=='comic')
    clean=total-tracked
    assert tracked==65 and generated==30 and clean/total>=.90
    assert ffmpeg('-i',str(PRIOR),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-')==ffmpeg('-i',str(MASTER),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-')
    srt=(ROOT/'163.srt').read_text()
    assert srt==(PARENT/'export/163.srt').read_text()
    assert all(p.splitlines()[-1]==p.splitlines()[-1].upper() for p in srt.strip().split('\n\n'))
    for name,size in [('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))]:
        assert (ROOT/name).read_bytes()==(PARENT/'export'/name).read_bytes()
        with Image.open(ROOT/name) as art:
            assert art.size==size
            art.load()
    raw=MASTER.read_bytes()
    assert 0<raw.find(b'moov')<raw.find(b'mdat')
    report=dict(duration_s=length, frame_count=total, cuts=len(rows), moving_source_frames=total,
                clean_motion_frames=clean, clean_motion_pct=round(100*clean/total,6),
                all_overlay_frames=tracked, all_overlay_pct=round(100*tracked/total,6),
                generated_overlay_frames=generated, generated_overlay_pct=round(100*generated/total,6),
                still_only_frames=0, aud_payload_identical=True, subtitle_cues=len(srt.strip().split('\n\n')),
                thumbnail_s=10/24, source_checks=checks, source_sha256=MOTION_HASH, master_sha256=sha256(raw).hexdigest())
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    contact(rows,overlays)
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-ss','0.416667','-i',str(MASTER),
                    '-frames:v','1',str(ROOT/'qa/thumbnail-frame.jpg')],check=True)
    print(json.dumps({k:v for k,v in report.items() if k!='source_checks'},indent=2))


if __name__=='__main__':
    main()
