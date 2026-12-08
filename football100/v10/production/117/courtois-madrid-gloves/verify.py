#!/usr/bin/env python3
"""Verify each encoded frame, audio bounds, captions and source ownership."""

import csv
import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
MASTER = ROOT/'117-courtois-madrid-gloves.mp4'
CHECK = runpy.run_path(str(PRODUCTION/'167/motion_first/verify.py'))
ffmpeg, fingerprint = (CHECK[k] for k in ('ffmpeg','fingerprint'))
measure_release = runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect']
BASE = runpy.run_path(str(PRODUCTION/'178/render.py'))['backdrop']
MEDIA = {'9xt17i6APTY.mp4': '9c537788eb54ea127cb828f689a0fff8e7df8785c5356ea97ea988af27097956', 'BBWIPL66Fpc.mp4': 'baaa708f2fea9033d51d8b61d700c508edb49b202451dbb2397fd24b21d0f448', 'LPDjS8fs9H0.mp4': '7b180c85178b7a361b180be0eef974f966e59a18a4d8d6ab5360706900e4744d', 'archimadrid-lmillan-2022-19.jpg': '34648c79ce8a7a5f0254d49e14703790a5a60ae0c8877f2d587bb1cf71326809', 'archimadrid-lmillan-2022-50.jpg': '08e8993c6a4b1e0121204809be90a14302e80da606e780cd89d4ca47a887fd62', '9xt17i6APTY-audio.m4a': '8daa13ab258dc2594fde0ff0bb4148a80de834727afb569308f61ec2482bba31'}
SOURCES = {'training':('LPDjS8fs9H0',203.56,'20200917'),
           'unveiling':('9xt17i6APTY',180.12,'20180809'),
           'interview':('BBWIPL66Fpc',305.56,'20180810')}
CAMERAS={key:value[0]+'.mp4' for key,value in SOURCES.items()}
SOURCE_RGB = 'fps=24,scale=1080:608:flags=lanczos'


def verify_picture(shots,overlays,total):
    payload=ffmpeg('-i',str(MASTER),'-vf','scale=108:192:flags=area','-pix_fmt','rgb24',
                   '-an','-f','rawvideo','-')
    frames=np.frombuffer(payload,dtype=np.uint8).reshape((-1,192,108,3)).astype(np.int16)
    expected={i:r['layer'] for r in overlays for i in range(r['first'],r['end'])}
    assert len(frames)==total and len(expected)==sum(o['end']-o['first'] for o in overlays)
    observed,repeats,proof={},[],[]
    for shot in shots:
        a,b=shot['first'],shot['end']
        data=ffmpeg('-threads','3','-ss',str(shot['source_in']),'-i',str(ROOT/'media'/CAMERAS[shot['camera']]),
                    '-vf',SOURCE_RGB,'-map','0:v:0','-frames:v',str(b-a),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
        step=1080*608*3
        assert len(data)==(b-a)*step
        crop=shot['native_crop']; x,y,w,h=shot['picture_window']
        assert 0<=crop[0]<crop[2]<=1080 and 0<=crop[1]<crop[3]<=608
        assert abs(h-w*(crop[3]-crop[1])/(crop[2]-crop[0]))<=2
        assert y+h<=1920
        mark=shot.get('original_mark_box')
        base=None
        pic_errors,mark_errors=[],[]
        for i in range(a,b):
            raw=Image.frombytes('RGB',(1080,608),data[(i-a)*step:(i-a+1)*step])
            if base is None:
                base=BASE(raw)
            scene=raw.crop(crop).resize((w,h),Image.Resampling.LANCZOS)
            canvas=base.copy()
            canvas.paste(scene,(x,y))
            if mark:
                mx,my=shot['original_mark_position']
                canvas.paste(raw.crop(mark),(mx,my))
                mark_region=np.s_[1:11,96:106]
            else:
                mark_region=np.s_[42:52,94:105]
            neutral=np.asarray(canvas.resize((108,192),Image.Resampling.BOX),dtype=np.int16)
            delta=np.abs(frames[i]-neutral)
            pic_errors.append(float(delta[46:94,2:106].mean()))
            luma=np.array([.2126,.7152,.0722])
            stamp_delta=(frames[i][mark_region]-neutral[mark_region]) @ luma
            mark_errors.append(float(np.abs(stamp_delta).mean()))
            if delta[28:36,12:97].mean()>10:
                observed[i]='cover'
            elif delta[126:136,24:84].mean()>13:
                observed[i]='photo'
            elif delta[139:173,9:92].mean()>4:
                observed[i]='comic accent'
            if a<i and np.abs(frames[i,46:94]-frames[i-1,46:94]).mean()<=.04:
                repeats.append(i)
        assert max(pic_errors)<5.4 and max(mark_errors)<7.2,(shot,max(pic_errors),max(mark_errors))
        proof.append(dict(**shot,compared_frames=b-a,max_mae_rgb=round(max(pic_errors),5),
                          max_original_mark_mae_luma=round(max(mark_errors),5)))
    assert observed==expected,[(i,expected.get(i),observed.get(i)) for i in sorted(set(observed)|set(expected))
                               if expected.get(i)!=observed.get(i)][:30]
    return len(observed),[i for i in repeats if i not in expected],proof


def contact(shots,overlays):
    picks = sorted({10,14,42,161,498,499,517,534,535,536,551,566,567,749,*[(s['first']+s['end'])//2 for s in shots]})
    w,h = 230,409
    at = '+'.join(f'eq(n,{i})' for i in picks)
    buf = ffmpeg('-i',str(MASTER),'-vf',f"select='{at}',scale={w}:{h}",'-fps_mode','passthrough',
                 '-frames:v',str(len(picks)),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    size = w*h*3
    assert len(buf)==size*len(picks)
    sheet = Image.new('RGB',(4*w,((len(picks)+3)//4)*(h+18)),(12,18,28))
    draw = ImageDraw.Draw(sheet)
    for n,i in enumerate(picks):
        x,y = n%4*w,n//4*(h+18)
        sheet.paste(Image.frombytes('RGB',(w,h),buf[n*size:(n+1)*size]),(x,y))
        label = next((o['layer'] for o in overlays if o['first']<=i<o['end']),'Real Madrid original')
        draw.text((x+5,y+h+3),f'{i/24:05.2f}s {label}',fill=(245,239,226))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def ranges(frames):
    result = []
    for frame in frames:
        if result and result[-1][1] == frame:
            result[-1][1] += 1
        else:
            result.append([frame,frame+1])
    return result


def verify_quote():
    sample_rate=8000
    def audio(path,offset):
        data=ffmpeg('-ss',str(offset),'-i',str(path),'-vn','-t','1.76','-ac','1','-ar',str(sample_rate),
                    '-af','highpass=f=110,lowpass=f=3700','-f','f32le','-')
        return np.frombuffer(data,dtype=np.float32)
    original=audio(ROOT/'media/9xt17i6APTY-audio.m4a',58.34)
    encoded=audio(MASTER,0)
    sample=original[600:-600]
    score=[]
    for shift in range(-400,405,4):
        got=encoded[600+shift:len(original)-600+shift]
        score.append(float(np.dot(sample,got)/(np.linalg.norm(sample)*np.linalg.norm(got))))
    best=max(score)
    assert best>.76,best
    return round(best,5)


def main():
    for path,digest in MEDIA.items():
        assert fingerprint(ROOT/'media'/path)==digest
    with (ROOT/'media/licence-evidence.tsv').open() as evidence:
        rows=list(csv.DictReader(evidence,delimiter='\t'))
    assert len(rows)==len(SOURCES)+2 and {r['id'] for r in rows[:3]}=={v[0] for v in SOURCES.values()}
    assert {r['id'] for r in rows[3:]}=={'52108254662','52109789010'}
    for row,number in zip(rows[3:],(19,50)):
        assert row['licence']=='CC BY 2.0' and row['sha256']==MEDIA[f'archimadrid-lmillan-2022-{number}.jpg']
    for row in rows[:3]:
        assert row['owner']=='Real Madrid' and row['channel_id']=='UCWV3obpZVGgJ3j9FVhEjF2Q'
        assert row['licence']=='CC BY 3.0' and row['live_licence_field']=='Creative Commons Attribution license (reuse allowed)'
        assert row['sha256']==MEDIA[row['id']+'.mp4']
        assert any(row['id']==v[0] and row['published']==v[2] for v in SOURCES.values())
    data = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a = data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],v['avg_frame_rate'])==(
        'h264',1080,1920,'yuv420p','24/1','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    total,length = int(v['nb_frames']),float(v['duration'])
    assert total==750 and abs(length-750/24)<.000001 and abs(length-float(a['duration']))<.03
    e = json.loads((ROOT/'117-edl.json').read_text())
    shots,overlays = e['shots'],e['active_overlays']
    assert e['frames']==total and e['fps']==24
    assert len(shots)==24 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    for camera,(_,length_source,_) in SOURCES.items():
        windows = sorted((r['source_in'],r['source_out']) for r in shots if r['camera']==camera)
        assert windows and all(0<a<b<length_source for a,b in windows)
        assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    close_count=sum('original_mark_box' in shot for shot in shots)
    assert close_count>=8
    overlays_pixels,repeats,proof=verify_picture(shots,overlays,total)
    generated = sum(x['end']-x['first'] for x in overlays if x['layer']=='comic accent')
    clean = total-overlays_pixels-len(repeats)
    photo=sum(r['end']-r['first'] for r in overlays if r['layer']=='photo')
    assert clean/total>=.90 and generated==37 and photo==16
    entries = (ROOT/'117.srt').read_text().strip().split('\n\n')
    parsed = [row.splitlines() for row in entries]
    assert all(len(p)==3 and p[0]==str(i) and p[2]==p[2].upper() for i,p in enumerate(parsed,1))
    times = [re.findall(r'[0-9:,]+',row[1]) for row in parsed]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(x[1]<=y[0] for x,y in zip(times,times[1:])) and times[-1][-1]<'00:00:31,250'
    story = json.loads((ROOT/'story.json').read_text())
    def words(value):
        return re.findall(r"[\w]+(?:['’\-][\w]+)*", value.upper())
    spoken = e['spoken_archive']['translation']+' '+' '.join(beat['vo'] for beat in story['beats'])
    assert words(' '.join(x[2] for x in parsed)) == words(spoken)
    assert {x['camera'] for x in shots} == set(SOURCES)
    for name,size in [('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as im:
            assert im.size==size
            im.load()
    title,description=(ROOT/'metadata.txt').read_text().split('\n\n',1)
    assert title==story['title'] and len(description)<5000
    assert all(f'https://www.youtube.com/watch?v={SOURCES[c][0]}' in description for c in SOURCES)
    assert 'https://aboutfootball.uk/' in description
    assert all(f'https://creativecommons.org/licenses/by/{version}/' in description for version in ('3.0','2.0'))
    assert e['spoken_archive']['source_in']==58.34 and e['spoken_archive']['source_out']==60.055
    assert e['spoken_archive']['spoken']=='Hoy soy uno de los vuestros.'
    readback=json.loads((ROOT/'qa/quote-readback.json').read_text())
    assert len(readback['transcript'])==1 and readback['transcript'][0]['text']==e['spoken_archive']['spoken']
    quote_match=verify_quote()
    with Image.open(ROOT/'art/football-atlas.png') as im:
        assert im.mode=='RGBA' and im.getextrema()[-1][0]==0 and im.getextrema()[-1][1]>=250
    with MASTER.open('rb') as f:
        head = f.read(1024*1024)
    assert 0<head.find(b'moov')<head.find(b'mdat')
    ffmpeg('-xerror','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-')
    loud = sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                   '-f','null','-'],capture_output=True,check=True,text=True).stderr
    lufs = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',loud)[-1])
    true_peak = float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',loud)[-1])
    assert -16<=lufs<=-12 and true_peak<=-1,(lufs,true_peak)
    report = dict(duration_s=length,total_frames=total,cuts=len(shots),closer_native_windows=close_count,source_matched_frames=sum(x['compared_frames'] for x in proof),
                  still_only_frames=0,all_overlay_frames=overlays_pixels,authentic_photo_overlay_frames=photo,clean_moving_frames=clean,
                  original_quote_correlation=quote_match,
                  clean_moving_percent=100*clean/total,generated_overlay_frames=generated,
                  generated_overlay_percent=100*generated/total,near_identical_clean_frames=repeats,
                  srt_cues=len(parsed),thumbnail_frame=10,thumbnail_s=10/24,loudness_lufs=lufs,true_peak_dbfs=true_peak,
                  media_sha256=MEDIA,master_sha256=fingerprint(MASTER),camera_checks=proof)
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    assert all((ROOT/'art'/f'{name}.png').is_file() for name in ('courtois-dive','courtois-gloves','ball','gloves','tally','tunnel'))
    assert len(list((ROOT/'art/frames').glob('*.png')))==generated
    excluded = set(repeats) | {i for x in overlays for i in range(x['first'],x['end'])}
    clean_ranges = ranges(i for i in range(total) if i not in excluded)
    generated_ranges = [[x['first'],x['end']] for x in overlays if x['layer']=='comic accent']
    release = measure_release(MASTER,clean_ranges,generated_ranges)
    assert release['real_motion_frames'] == clean and release['generated_frames'] == generated
    (ROOT/'motion-coverage.json').write_text(json.dumps(release,indent=2)+'\n')
    contact(shots,overlays)
    ffmpeg('-y','-i',str(MASTER),'-vf','select=eq(n\\,10)','-frames:v','1',str(ROOT/'qa/thumbnail-frame.jpg'))
    print(json.dumps({k:v for k,v in report.items() if k not in ('media_sha256','camera_checks')},indent=2))


if __name__=='__main__':
    main()
