#!/usr/bin/env python3
"""Verify each encoded frame, audio bounds, captions and first-party club picture attribution."""

import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
MASTER = ROOT/'160-mourinho-benfica-25-years.mp4'
CHECK = runpy.run_path(str(PRODUCTION/'167/motion_first/verify.py'))
compare, ffmpeg, fingerprint = (CHECK[k] for k in ('compare','ffmpeg','fingerprint'))
measure_release = runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect']
MEDIA = {
    'benfica-press.mp4':'d7ec985c9e46da0685a1fe4a7c48cf92703363ffe86bc010cc03d39b84dcc542',
    'benfica-training.mp4':'dae13e3692b44bbe03a04f03502ed63c9ef7e239d733113da169a8cefcb32c70',
    'lusa-press.mp4':'66e25601aa3502ba62fbc8d5b7f488976a592bca367a79282be1e79443020319',
    'mourinho-benfica-scarf-2025-09-18.jpg':'d7e0efa1e617a7cbb88762020d81d41ca5eb60d616e40578f77dfc56199f888b',
    'mourinho-rui-costa-2025-09-18.jpg':'6d23a76eaf5b341b758eff456ae99490db8ef410424c3701869ad20f926eb4f6',
    'mourinho-training-2025-09-18.jpg':'1f47a39efb461d12122d2738164da0d9f0a840f41dfb914de7cf88a0b2621aa9',
}
SOURCES = {'benfica-press': ('benfica-press.mp4',2826), 'benfica-training': ('benfica-training.mp4',186.2)}
LICENCES = {'benfica-press':('f5KM8MPxpmU','UC8zrah5cNf2c3jKKeD_Z3fw','20250918'),
            'benfica-training':('znIONQ3L9yY','UC8zrah5cNf2c3jKKeD_Z3fw','20250918'),
            'lusa-press':('5vaT0vTxzpc','UCpV5iRaliVVQywggMVrs-fA','20250920')}


def pixels(width,height,filter_=None):
    vf = filter_ or f'scale={width}:{height}:flags=area'
    raw = ffmpeg('-i',str(MASTER),'-vf',vf,'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    return np.frombuffer(raw,dtype=np.uint8).reshape((-1,height,width,3))


def verify_picture(shots,overlays,total):
    picture = pixels(108,192).astype(np.int16)
    expected = {i:x['layer'] for x in overlays for i in range(x['first'],x['end'])}
    assert len(picture) == total and len(expected) == sum(x['end']-x['first'] for x in overlays)
    observed, repeats = {}, []
    for shot in shots:
        a,b = shot['first'],shot['end']
        neutral = next(i for i in range(a,b) if i not in expected)
        for i in range(a,b):
            delta = np.abs(picture[i]-picture[neutral])
            if delta[6:32,11:99].mean() > 9:
                observed[i] = 'cover'
            elif delta[140:172,27:88].mean() > 5:
                observed[i] = 'comic accent'
            if a < i and np.abs(picture[i,41:100]-picture[i-1,41:100]).mean() <= .04:
                repeats.append(i)
    assert observed == expected, [(i,expected.get(i),observed.get(i)) for i in sorted(set(observed)|set(expected))
                                  if expected.get(i)!=observed.get(i)][:30]
    return len(observed),[i for i in repeats if i not in expected]


def contact(shots,overlays):
    picks = sorted({9,14,147,404,420,436,437,611,662,760,*[(s['first']+s['end'])//2 for s in shots]})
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
        label = next((o['layer'] for o in overlays if o['first']<=i<o['end']),'Benfica original')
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
    for path,digest in MEDIA.items():
        assert fingerprint(ROOT/'media'/path)==digest
    for name,expected in LICENCES.items():
        evidence=json.loads((ROOT/'media'/f'{name}.info.json').read_text())
        assert tuple(evidence[k] for k in ('id','channel_id','upload_date'))==expected
        assert evidence['license']=='Creative Commons Attribution license (reuse allowed)'
    data = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a = data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],v['avg_frame_rate'])==(
        'h264',1080,1920,'yuv420p','24/1','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    total,length = int(v['nb_frames']),float(v['duration'])
    assert total==761 and abs(length-761/24)<.000001 and abs(length-float(a['duration']))<.03
    e = json.loads((ROOT/'160-edl.json').read_text())
    shots,overlays = e['shots'],e['active_overlays']
    assert e['frames']==total and e['fps']==24
    assert len(shots)==18 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    for camera,(_,length_source) in SOURCES.items():
        windows = sorted((r['source_in'],r['source_out']) for r in shots if r['camera']==camera)
        assert windows and all(0<a<b<length_source for a,b in windows)
        assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    target = pixels(270,152,'crop=1080:608:0:400,format=rgb24,scale=270:152:flags=area')
    assert len(target)==total
    proof = []
    for shot in shots:
        compare.__globals__['SOURCE'] = ROOT/'media'/SOURCES[shot['camera']][0]
        proof.append(compare(shot,target))
    overlays_pixels,repeats = verify_picture(shots,overlays,total)
    generated = sum(x['end']-x['first'] for x in overlays if x['layer']=='comic accent')
    clean = total-overlays_pixels-len(repeats)
    assert clean/total>=.90 and generated==32
    entries = (ROOT/'160.srt').read_text().strip().split('\n\n')
    parsed = [row.splitlines() for row in entries]
    assert all(len(p)==3 and p[0]==str(i) and p[2]==p[2].upper() for i,p in enumerate(parsed,1))
    times = [re.findall(r'[0-9:,]+',row[1]) for row in parsed]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(x[1]<=y[0] for x,y in zip(times,times[1:])) and times[-1][-1]<'00:00:31,708'
    story = json.loads((ROOT/'story.json').read_text())
    assert ' '.join(x[2] for x in parsed)==' '.join(beat['vo'].upper() for beat in story['beats'])
    for name,size in [('poster-1080x1920.jpg',(1080,1920)),('poster-2160x3840.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as im:
            assert im.size==size
            im.load()
    title,description=(ROOT/'metadata.txt').read_text().split('\n\n',1)
    assert title==story['title'] and len(description)<5000
    assert all(f'https://www.youtube.com/watch?v={LICENCES[c][0]}' in description for c in SOURCES)
    assert 'https://aboutfootball.uk/' in description
    with MASTER.open('rb') as f:
        head = f.read(1024*1024)
    assert 0<head.find(b'moov')<head.find(b'mdat')
    ffmpeg('-xerror','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-')
    loud = sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                   '-f','null','-'],capture_output=True,check=True,text=True).stderr
    lufs = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',loud)[-1])
    true_peak = float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',loud)[-1])
    assert -16<=lufs<=-12 and true_peak<=-1,(lufs,true_peak)
    report = dict(duration_s=length,total_frames=total,cuts=len(shots),source_matched_frames=sum(x['compared_frames'] for x in proof),
                  still_only_frames=0,all_overlay_frames=overlays_pixels,clean_moving_frames=clean,
                  clean_moving_percent=100*clean/total,generated_overlay_frames=generated,
                  generated_overlay_percent=100*generated/total,near_identical_clean_frames=repeats,
                  srt_cues=len(parsed),thumbnail_frame=10,thumbnail_s=10/24,loudness_lufs=lufs,true_peak_dbfs=true_peak,
                  media_sha256=MEDIA,master_sha256=fingerprint(MASTER),camera_checks=proof)
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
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
