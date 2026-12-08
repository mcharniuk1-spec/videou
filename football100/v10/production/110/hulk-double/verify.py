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
MASTER = ROOT/'110-hulk-double.mp4'
CHECK = runpy.run_path(str(PRODUCTION/'167/motion_first/verify.py'))
ffmpeg, fingerprint = (CHECK[k] for k in ('ffmpeg','fingerprint'))
measure_release = runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect']
BASE = runpy.run_path(str(PRODUCTION/'178/render.py'))['backdrop']
SOURCES={'ceremony':('EBDGpD1lJf8',2011.939410)}
CAMERAS={'ceremony':'almg-hulk-original.mp4'}
SOURCE_RGB = 'fps=24,scale=1080:608:flags=lanczos'


def verify_picture(shots,overlays,total):
    payload=ffmpeg('-i',str(MASTER),'-vf','scale=108:192:flags=area','-pix_fmt','rgb24',
                   '-an','-f','rawvideo','-')
    frames=np.frombuffer(payload,dtype=np.uint8).reshape((-1,192,108,3)).astype(np.int16)
    expected={i:r['layer'] for r in overlays for i in range(r['first'],r['end'])}
    assert len(frames)==total and len(expected)==sum(o['end']-o['first'] for o in overlays)
    observed,repeats,proof={},[],[]
    sprite_strength={}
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
        x0,y0,x1,y1=crop
        assert x0==0 and y0==0
        base=None
        pic_errors,mark_errors=[],[]
        for i in range(a,b):
            raw=Image.frombytes('RGB',(1080,608),data[(i-a)*step:(i-a+1)*step])
            if base is None:
                base=BASE(raw)
            scene=raw.crop(crop).resize((w,h),Image.Resampling.LANCZOS)
            canvas=base.copy()
            canvas.paste(scene,(x,y))
            neutral=np.asarray(canvas.resize((108,192),Image.Resampling.BOX),dtype=np.int16)
            delta=np.abs(frames[i]-neutral)
            pic_errors.append(float(delta[(y+60)//10:min((y+h-20)//10,96),2:106].mean()))
            # Institutional source mark is the original upper-left red corner.
            scale=w/(x1-x0)
            u0=round((x+1*scale)/10)
            u1=round((x+235*scale)/10)
            v0=round((y+1*scale)/10)
            v1=round((y+63*scale)/10)
            mark_errors.append(float(delta[v0:v1,u0:u1].mean()))
            if delta[9:15,9:91].mean()>10 and delta[22:28,7:93].mean()>10:
                observed[i]='hook'
            else:
                strength=float(delta[146:162,6:26].mean())
                sprite_strength[i]=strength
                if strength>7.5:
                    observed[i]='comic accent'
            if a<i and np.abs(frames[i,46:94]-frames[i-1,46:94]).mean()<=.04:
                repeats.append(i)
        assert max(pic_errors)<11 and max(mark_errors)<19,(shot,max(pic_errors),max(mark_errors))
        proof.append(dict(**shot,compared_frames=b-a,max_mae_rgb=round(max(pic_errors),5),
                          max_original_mark_mae_rgb=round(max(mark_errors),5)))
    generated_scores=[x for i,x in sprite_strength.items() if expected.get(i)=='comic accent']
    neutral_scores=[x for i,x in sprite_strength.items() if i not in expected]
    print(f'Comic signal minimum {min(generated_scores):.2f}; neutral maximum {max(neutral_scores):.2f}.')
    assert observed==expected,[(i,expected.get(i),observed.get(i)) for i in sorted(set(observed)|set(expected))
                               if expected.get(i)!=observed.get(i)][:30]
    return len(observed),[i for i in repeats if i not in expected],proof


def contact(shots,overlays):
    picks=sorted({10,14,352,368,383,384,690,744,755,
                  *[(s['first']+s['end'])//2 for s in shots]})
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
        label = next((o['layer'] for o in overlays if o['first']<=i<o['end']),next(s['camera'] for s in shots if s['first']<=i<s['end']))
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


def main():
    with (ROOT/'media/licence-evidence.tsv').open() as evidence:
        rows=list(csv.DictReader(evidence,delimiter='\t'))
    assert len(rows)==3 and len({r['id'] for r in rows})==3
    media={r['file']:r['sha256'] for r in rows}
    assert all(fingerprint(ROOT/'media'/f)==sha for f,sha in media.items())
    assert rows[0]['id']=='EBDGpD1lJf8' and rows[0]['owner']=='TV Assembleia / Assembleia Legislativa de Minas Gerais'
    assert rows[0]['licence']=='ALMG portal original-content reuse with attribution'
    assert [(r['file'],r['licence']) for r in rows[1:]]==[('hulk-and-plaque-2022.jpg','CC BY 2.0'),('keno-2018.jpg','CC BY 2.0')]
    data = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a = data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],v['avg_frame_rate'])==(
        'h264',1080,1920,'yuv420p','24/1','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    total,length = int(v['nb_frames']),float(v['duration'])
    assert total==756 and abs(length-756/24)<.000001 and abs(length-float(a['duration']))<.03
    e = json.loads((ROOT/'110-edl.json').read_text())
    shots,overlays = e['shots'],e['active_overlays']
    assert e['frames']==total and e['fps']==24
    assert len(shots)==24 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    for camera,(_,length_source) in SOURCES.items():
        windows = sorted((r['source_in'],r['source_out']) for r in shots if r['camera']==camera)
        assert windows and all(0<a<b<length_source for a,b in windows)
        assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    close_count=sum(shot['native_crop']!=[0,0,1080,608] for shot in shots)
    assert close_count>=8
    overlays_pixels,repeats,proof=verify_picture(shots,overlays,total)
    generated = sum(x['end']-x['first'] for x in overlays if x['layer']=='comic accent')
    clean = total-overlays_pixels-len(repeats)
    photo=sum(r['end']-r['first'] for r in overlays if r['layer']=='photo')
    assert clean/total>=.90 and generated==32 and photo==0
    entries = (ROOT/'110.srt').read_text().strip().split('\n\n')
    parsed = [row.splitlines() for row in entries]
    assert all(len(p)==3 and p[0]==str(i) and p[2]==p[2].upper() for i,p in enumerate(parsed,1))
    times = [re.findall(r'[0-9:,]+',row[1]) for row in parsed]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(x[1]<=y[0] for x,y in zip(times,times[1:])) and times[-1][-1]<'00:00:31,500'
    story = json.loads((ROOT/'story.json').read_text())
    def words(value):
        return re.findall(r"[\w]+(?:['’\-][\w]+)*", value.upper())
    spoken=' '.join(beat['vo'] for beat in story['beats'])
    assert words(' '.join(x[2] for x in parsed[:-2])) == words(spoken)
    assert [x[2] for x in parsed[-2:]]==['RIGHT.','HERE WE GO.']
    assert {x['camera'] for x in shots} == set(SOURCES)
    for name,size in [('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as im:
            assert im.size==size
            im.load()
    title,description=(ROOT/'metadata.txt').read_text().split('\n\n',1)
    assert title==story['title'] and len(description)<5000
    assert 'https://www.youtube.com/watch?v=EBDGpD1lJf8' in description
    assert 'https://aboutfootball.uk/' in description and 'CC BY 2.0' in description
    assert 'TV Assembleia' in description and 'Renato Gizzi' in description
    assert data['format']['tags']['title']==title
    with Image.open(ROOT/'art/hulk-dual-atlas.png') as im:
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
    speech_range=['-t','1.5','-vn','-af','highpass=f=180','-ac','1','-ar','8000','-f','f32le','-']
    def speech_sample(path,offset):
        return np.frombuffer(ffmpeg('-ss',offset,'-i',str(path),*speech_range),dtype=np.float32)
    extracted=speech_sample(ROOT/'110-native-speech.wav','0.00')
    master_speech=speech_sample(MASTER,'28.75')
    assert len(extracted)==len(master_speech)==12000
    scores=[]
    for delay in range(-48,49):
        a=max(0,delay)
        b=min(len(extracted),len(extracted)+delay)
        scores.append(float(np.corrcoef(extracted[a:b],master_speech[a-delay:b-delay])[0,1]))
    sync_match=max(scores)
    assert sync_match>.85,sync_match
    report = dict(duration_s=length,total_frames=total,cuts=len(shots),closer_native_windows=close_count,source_matched_frames=sum(x['compared_frames'] for x in proof),
                  still_only_frames=0,all_overlay_frames=overlays_pixels,authentic_photo_overlay_frames=photo,clean_moving_frames=clean,
                  clean_moving_percent=100*clean/total,generated_overlay_frames=generated,
                  generated_overlay_percent=100*generated/total,near_identical_clean_frames=repeats,
                  srt_cues=len(parsed),native_speech_correlation=round(sync_match,4),thumbnail_frame=10,thumbnail_s=10/24,loudness_lufs=lufs,true_peak_dbfs=true_peak,
                  media_sha256=media,master_sha256=fingerprint(MASTER),camera_checks=proof)
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    assert all((ROOT/'art'/f'{name}.png').is_file() for name in ('hulk-player','hulk-at-honour','football','silver-cup','gold-cup','stadium-illustration'))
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
