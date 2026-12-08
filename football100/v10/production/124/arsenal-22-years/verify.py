#!/usr/bin/env python3
"""Verify each encoded frame, audio bounds, captions and source ownership."""

import json
from pathlib import Path
import re
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
MASTER = ROOT/'124-arsenal-22-years.mp4'
CHECK = runpy.run_path(str(PRODUCTION/'167/motion_first/verify.py'))
ffmpeg, fingerprint = (CHECK[k] for k in ('ffmpeg','fingerprint'))
measure_release = runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect']
MEDIA = {
    'wiRRrPBQyWs.mp4':'6dde79edf0a517be6957e64612dd4784bb8111dde09e69fd267a47c041c21c12',
    'I8teqaTVAeY.mp4':'85e32f4b2a9fb712b7f411cc8553885b55d3c135e27607ef193885b5d3b4aab9',
    'gVl-JOq49uw.mp4':'3895f52f7145df58ac00314ee027161df779a269bdb38cee3e22cba9d1a458a1',
    'myles-2025.jpg':'5c282dc60a02b99b544a785bea2e3067bfd094b073af977d443b1360563af68e',
    '1_arsenal_crystal_palace_epl_champions_2026.jpg':'1d29975e878053ff2ff9bf3d4448398c3f0c9da49292012ce6223c7d5aa7ddc8',
}
SOURCES = {'netty':('wiRRrPBQyWs',844.466,'20260531','UCmq-TjYtmJuNsfSVqxKgyhg'),
           'miki':('I8teqaTVAeY',1733.165,'20260601','UCRHQ-kjHHSvbm0NMYb0GUBQ'),
           'laquarn':('gVl-JOq49uw',669.133,'20260603','UCplufqffGL5c8lrSR4P07Eg')}
MATCH = 'fps=24,scale=1080:608:flags=lanczos,format=rgb24,scale=270:152:flags=area'


def compare(shot, target):
    total = shot['end']-shot['first']
    source = ROOT/'media'/f'{SOURCES[shot["camera"]][0]}.mp4'
    data = ffmpeg('-threads','3','-ss',str(shot['source_in']),'-i',str(source),'-vf',MATCH,
                  '-frames:v',str(total),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    expected = np.frombuffer(data,dtype=np.uint8).reshape((total,152,270,3))
    observed = target[shot['first']:shot['end']]
    error = np.abs(expected.astype(np.int16)-observed.astype(np.int16)).mean(axis=(1,2,3))
    assert len(error)==total and float(error.max())<4.2,(shot,error.tolist())
    return dict(**shot,compared_frames=total,max_mae_rgb=round(float(error.max()),5),
                mean_mae_rgb=round(float(error.mean()),5))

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
            if delta[10:34,9:100].mean() > 9:
                observed[i] = 'cover'
            elif delta[124:136,35:70].mean() > 40 and delta[125:163,79:96].mean() < 5:
                observed[i] = 'portrait'
            elif delta[138:170,8:95].mean() > 5:
                observed[i] = 'comic accent'
            if a < i and np.abs(picture[i,41:100]-picture[i-1,41:100]).mean() <= .04:
                repeats.append(i)
    assert observed == expected, [(i,expected.get(i),observed.get(i)) for i in sorted(set(observed)|set(expected))
                                  if expected.get(i)!=observed.get(i)][:30]
    return len(observed),[i for i in repeats if i not in expected]


def shot_label(i,shots):
    return next(s['camera'] for s in shots if s['first']<=i<s['end'])


def contact(shots,overlays):
    picks = sorted({9,14,39,329,339,356,357,504,505,521,523,714,*[(s['first']+s['end'])//2 for s in shots]})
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
        label = next((o['layer'] for o in overlays if o['first']<=i<o['end']),shot_label(i,shots))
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
    for asset,_,published,owner in SOURCES.values():
        record=json.loads((ROOT/'media'/f'{asset}.info.json').read_text())
        assert (record['id'],record['upload_date'],record['channel_id'])==(asset,published,owner)
        assert record['license']=='Creative Commons Attribution license (reuse allowed)'
    data = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a = data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'],v['avg_frame_rate'])==(
        'h264',1080,1920,'yuv420p','24/1','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    total,length = int(v['nb_frames']),float(v['duration'])
    assert total==718 and abs(length-718/24)<.000001 and abs(length-float(a['duration']))<.03
    e = json.loads((ROOT/'124-edl.json').read_text())
    shots,overlays = e['shots'],e['active_overlays']
    assert e['frames']==total and e['fps']==24
    assert len(shots)==19 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    for camera,(_,length_source,_,_) in SOURCES.items():
        windows = sorted((r['source_in'],r['source_out']) for r in shots if r['camera']==camera)
        assert windows and all(0<a<b<length_source for a,b in windows)
        assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    target = pixels(270,152,'crop=1080:608:0:400,format=rgb24,scale=270:152:flags=area')
    assert len(target)==total
    proof = []
    for shot in shots:
        proof.append(compare(shot,target))
    overlays_pixels,repeats = verify_picture(shots,overlays,total)
    generated = sum(x['end']-x['first'] for x in overlays if x['layer']=='comic accent')
    clean = total-overlays_pixels-len(repeats)
    assert clean/total>=.90 and generated==28
    entries = (ROOT/'124.srt').read_text().strip().split('\n\n')
    parsed = [row.splitlines() for row in entries]
    assert all(len(p)==3 and p[0]==str(i) and p[2]==p[2].upper() for i,p in enumerate(parsed,1))
    times = [re.findall(r'[0-9:,]+',row[1]) for row in parsed]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(x[1]<=y[0] for x,y in zip(times,times[1:])) and times[-1][-1]<'00:00:29,917'
    story = json.loads((ROOT/'story.json').read_text())
    def words(value):
        return re.findall(r"[\w]+(?:['’\-][\w]+)*", value.upper())
    spoken = ' '.join(beat['vo'] for beat in story['beats'])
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
    assert 'https://creativecommons.org/licenses/by/4.0/' in description
    assert 'https://creativecommons.org/licenses/by-sa/4.0/' in description
    with Image.open(ROOT/'art/arsenal-atlas.png') as im:
        assert im.mode=='RGBA' and im.getextrema()[-1]==(0,255)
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
