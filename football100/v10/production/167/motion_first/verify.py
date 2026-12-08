#!/usr/bin/env python3
"""Verify every ceremony frame, visible overlay boundary and shared-source clearance."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
MASTER = ROOT / '167-motion-first.mp4'
SOURCE = PARENT / 'media/white-house-ceremony-480p.webm'
SOURCE_SHA = 'bf2e526c92798cf2ea89865a988ee5671dc8d8d405b46b9a8f2577ca62984179'
PRIOR_SHA = 'ea77ebcdb29a27036df1b6492751bc7c34427e7a889e18aed87d17eb407ca13b'


def ffmpeg(*args):
    return sp.check_output(['ffmpeg', '-hide_banner', '-v', 'error', *args])


def fingerprint(path):
    with path.open('rb') as file:
        h = sha256()
        for block in iter(lambda: file.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def compare(shot, target):
    total = shot['end']-shot['first']
    report = ffmpeg('-threads','3','-ss',str(shot['source_in']),'-i',str(SOURCE),'-vf',
                    'fps=24,scale=1080:608:flags=lanczos,format=rgb24,scale=270:152:flags=area',
                    '-frames:v',str(total),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    expected = np.frombuffer(report,dtype=np.uint8).reshape((total,152,270,3))
    observed = target[shot['first']:shot['end']]
    error = np.abs(expected.astype(np.int16)-observed.astype(np.int16)).mean(axis=(1,2,3))
    assert len(error)==total and float(error.max())<4.2, (shot, error.tolist())
    return dict(**shot, compared_frames=total, max_mae_rgb=round(float(error.max()),5),
                mean_mae_rgb=round(float(error.mean()),5))


def verify_picture(shots, overlays, total):
    f = 10
    w, h = 1080//f, 1920//f
    raw = ffmpeg('-i', str(MASTER), '-vf', f'scale={w}:{h}:flags=area', '-frames:v', str(total),
                 '-pix_fmt', 'rgb24', '-an', '-f', 'rawvideo', '-')
    frames = np.frombuffer(raw, dtype=np.uint8).reshape((total, h, w, 3)).astype(np.int16)
    expected = {i: row['layer'] for row in overlays for i in range(row['first'], row['end'])}
    assert len(expected) == sum(row['end']-row['first'] for row in overlays)
    measured = {}
    movement = []
    for shot in shots:
        a, b = shot['first'], shot['end']
        neutral = next(i for i in range(a,b) if i not in expected)
        for i in range(a,b):
            sample = frames[i]
            delta = np.abs(sample - frames[neutral])
            portrait = delta[3:31, 4:47].mean()
            context = delta[31:36, 34:71].mean()
            comic = delta[140:166, 25:82].mean()
            if portrait > 10:
                measured[i] = 'cover'
            elif comic > 10:
                measured[i] = 'illustrated finish'
            elif context > 7:
                measured[i] = 'ceremony context'
            if i>a:
                movement.append((i,float(np.abs(sample[41:100] - frames[i-1,41:100]).mean())))
    assert measured == expected, (len(expected), len(measured),
           [(i,expected.get(i),measured.get(i)) for i in sorted(set(expected)|set(measured)) if expected.get(i)!=measured.get(i)][:20])
    assert len(movement) == total-len(shots)
    repeats = [i for i, delta in movement if delta <= .04]
    return dict(measured_overlay_frames=len(measured), checked_motion_transitions=len(movement),
                near_identical_source_frames=repeats, clean_native_repeat_frames=sum(i not in expected for i in repeats))


def make_contact(shots, overlays):
    frames = sorted({10, 23, 475, 494, 507, 738, *[(s['first']+s['end'])//2 for s in shots]})
    w,h = 228,405
    expr = '+'.join(f'eq(n,{i})' for i in frames)
    buf = ffmpeg('-i', str(MASTER), '-vf', f"select='{expr}',scale={w}:{h}", '-fps_mode', 'passthrough',
                 '-frames:v',str(len(frames)), '-pix_fmt','rgb24', '-an','-f','rawvideo','-')
    size = w*h*3
    assert len(buf) == size*len(frames)
    cols = 4
    sheet = Image.new('RGB',(w*cols,(h+20)*((len(frames)+cols-1)//cols)),(12,18,28))
    draw = ImageDraw.Draw(sheet)
    for n, i in enumerate(frames):
        x,y = (n%cols)*w,(n//cols)*(h+20)
        label = next((o['layer'] for o in overlays if o['first']<=i<o['end']), 'ceremony')
        sheet.paste(Image.frombytes('RGB',(w,h),buf[n*size:(n+1)*size]),(x,y))
        draw.text((x+5,y+h+3), f'{i/24:05.2f}s {label}', fill=(242,240,235))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def main():
    assert fingerprint(SOURCE) == SOURCE_SHA
    assert fingerprint(PARENT/'167-upload.mp4') == PRIOR_SHA
    data = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a = data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate']) == ('h264',1080,1920,'yuv420p','24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels']) == ('aac','44100',2)
    total, length = int(v['nb_frames']), float(v['duration'])
    assert total == 739 and 28 <= length <= 36 and abs(length-float(a['duration'])) < .03
    e = json.loads((ROOT/'167-edl.json').read_text())
    shots, overlays = e['shots'], e['active_overlays']
    assert len(shots) == 11 and shots[0]['first']==0 and shots[-1]['end']==total
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    other = ROOT.parents[1]/'081'
    shared=[]
    for path in (other/'081-edl.json',other/'reel/edl.json'):
        prior = json.loads(path.read_text())
        shared += [(s['source_in'], s['source_out']) for s in prior['shots'] if s.get('source_in') is not None]
    windows = sorted((s['source_in'],s['source_out']) for s in shots)
    assert all(540 <= a < b < 1077.5 for a,b in windows)
    assert all(a[1]<=b[0] for a,b in zip(windows,windows[1:]))
    assert all(a[1]+.034<=b[0] or b[1]+.034<=a[0] for a in windows for b in shared)
    raw = ffmpeg('-i',str(MASTER),'-vf','crop=1080:608:0:400,format=rgb24,scale=270:152:flags=area',
                 '-frames:v',str(total),'-pix_fmt','rgb24','-an','-f','rawvideo','-')
    target = np.frombuffer(raw,dtype=np.uint8).reshape((total,152,270,3))
    proven = [compare(row,target) for row in shots]
    actual = verify_picture(shots,overlays,total)
    generated = sum(x['end']-x['first'] for x in overlays if x['layer']=='illustrated finish')
    overlay_frames = actual['measured_overlay_frames']
    clean = total-overlay_frames
    assert (clean-actual['clean_native_repeat_frames'])/total >= .90 and generated == 40
    entries = (ROOT/'167.srt').read_text().strip().split('\n\n')
    assert all(len(p.splitlines())==3 and p.splitlines()[2] == p.splitlines()[2].upper() for p in entries)
    times = [re.findall(r'[0-9:,]+',p.splitlines()[1]) for p in entries]
    assert all(len(t)==2 and t[0]<t[1] for t in times)
    assert all(a[1]<=b[0] for a,b in zip(times,times[1:]))
    assert times[-1][-1]<'00:00:31,000'
    for new, old, size in [('poster-1080x1920.jpg','poster.jpg',(1080,1920)),('poster-2160x3840.jpg','poster-4k.jpg',(2160,3840))]:
        assert fingerprint(ROOT/new)==fingerprint(PARENT/old)
        with Image.open(ROOT/new) as im:
            assert im.size==size
            im.load()
    with MASTER.open('rb') as m:
        start=m.read(1024*1024)
    assert 0<start.find(b'moov')<start.find(b'mdat')
    ffmpeg('-xerror','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-')
    sound = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(MASTER), '-vn', '-af','ebur128=peak=true',
                    '-f','null','-'],capture_output=True,check=True,text=True).stderr
    lufs=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',sound)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',sound)[-1])
    assert -16 <= lufs <= -12 and peak <= -1.0, (lufs,peak)
    report = dict(duration_s=length, frame_count=total, cuts=len(proven), moving_source_frames=total,
                  clean_motion_frames=clean, clean_motion_pct=round(100*clean/total,6), strictly_changed_clean_pct=round(100*(clean-actual['clean_native_repeat_frames'])/total,6), all_overlay_frames=overlay_frames,
                  all_overlay_pct=round(100*overlay_frames/total,6), generated_overlay_frames=generated,
                  generated_overlay_pct=round(100*generated/total,6), still_only_frames=0, srt_cues=len(entries),
                  thumbnail_frame=10, thumbnail_s=10/24, compared_081_windows=len(shared), overlaps=0,
                  integrated_lufs=lufs, true_peak_dbfs=peak, source_sha256=SOURCE_SHA, prior_sha256=PRIOR_SHA,
                  master_sha256=fingerprint(MASTER), **actual, camera_frame_checks=proven)
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    make_contact(shots, overlays)
    ffmpeg('-y','-i',str(MASTER),'-vf','select=eq(n\\,10)','-frames:v','1',str(ROOT/'qa/thumbnail-frame.jpg'))
    print(json.dumps({k:v for k,v in report.items() if k!='camera_frame_checks'},indent=2))


if __name__ == '__main__':
    main()
