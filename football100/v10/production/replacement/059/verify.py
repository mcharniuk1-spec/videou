#!/usr/bin/env python3
"""Verify runtime media, caption coverage, preserved source picture and poster dimensions."""

from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / '059-upload.mp4'
SOURCE = ROOT / 'media/whitehouse-cwc.webm'


def probe(path):
    p = sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)])
    return json.loads(p)


def millis(stamp):
    h, m, s, ms = map(int, re.split('[:,]', stamp))
    return (h*3600+m*60+s)*1000+ms


def samples(path, start, filter_, count):
    raw = sp.check_output(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-threads', '3', '-ss', str(start), '-i', str(path),
                           '-map', '0:v:0', '-an', '-vf', filter_, '-frames:v', str(count),
                           '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    frame = np.frombuffer(raw, dtype=np.uint8).reshape((-1, 132, 236, 3))
    assert len(frame) == count
    return frame.astype(np.float32)


def main():
    assert sha1(SOURCE.read_bytes()).hexdigest() == 'baefb0a7775b081ad26ce2888a111f22acd4820b'
    assert sha1((ROOT/'media/joao-pedro-13jul2025.jpg').read_bytes()).hexdigest() == '53fe57e9644d25cb1582b85e76d90c0c4f9a5e92'
    mux = probe(MASTER)
    video, audio = mux['streams']
    assert (video['codec_name'], video['width'], video['height'], video['r_frame_rate'], video['pix_fmt']) == ('h264', 1080, 1920, '24/1', 'yuv420p')
    assert (audio['codec_name'], audio['sample_rate'], audio['channels']) == ('aac', '44100', 2)
    length = float(video['duration'])
    assert 45<=length<=58 and abs(length-float(audio['duration']))<.03
    edl = json.loads((ROOT/'059-edit-timeline.json').read_text())
    shots = edl['shots']
    fps = edl['fps']
    assert len(shots)==16 and fps==24 and shots[0]['start_frame']==0
    first = shots[0]
    assert (first['static_frames'], first['transition_frames'], first['end_frame']) == (14, 8, 22)
    opening = samples(MASTER, 0, 'scale=236:132:flags=area', 23)
    fixed_delta = np.abs(opening[:14]-opening[0]).mean(axis=(1,2,3))
    wipe_delta = np.abs(opening[14:22]-opening[0]).mean(axis=(1,2,3))
    assert float(fixed_delta.max()) < 2.0 and float(wipe_delta[0]) > float(fixed_delta.max())+1.0
    target_delta = np.abs(opening[14:22]-opening[22]).mean(axis=(1,2,3))
    assert np.all(np.diff(target_delta) < 0) and float(target_delta[-1]) < 2.0
    assert shots[-1]['end_frame'] == int(video['nb_frames'])
    assert all(a['end_frame']==b['start_frame'] for a,b in zip(shots, shots[1:]))
    counts = Counter()
    comparison = []
    for i, shot in enumerate(shots, 1):
        start, end = shot['start_frame'], shot['end_frame']
        kind = shot['scene']
        count = end-start
        counts[kind] += count
        assert count>0
        if kind == 'archive':
            rate, src_start, src_end = (shot[x] for x in ('rate','source_in','source_out'))
            assert 0<=src_start<src_end<34.00 and (src_end<=20.21 or src_start>=21.62)
            sampling = f'setpts=(PTS-STARTPTS)/{rate},fps={fps},scale=944:531:flags=lanczos,format=rgb24,scale=236:132:flags=area'
            expected = samples(SOURCE, src_start, sampling, count)
            actual = samples(MASTER, start/fps, 'format=rgb24,crop=944:531:62:510,scale=236:132:flags=area', count)
            diff = np.abs(actual-expected).mean(axis=(1,2,3))
            assert float(diff.max())<4.2, (i, diff.max())
            comparison.append(dict(shot=i, played_frames=count, source_start=src_start, source_end=src_end,
                                   playback_rate=rate, max_rgb_error=round(float(diff.max()),4)))
        elif kind in {'first','second','assist'}:
            paths = sorted((ROOT/'frames'/f'{i:02}-{kind}').glob('*.png'))
            assert [x.name for x in paths] == [f'{n:04}.png' for n in range(count)]
            assert len({sha256(x.read_bytes()).hexdigest() for x in paths}) == count
            for path in paths:
                with Image.open(path) as frame:
                    assert frame.size==(540,960)
                    frame.load()
    srt = (ROOT/'059.srt').read_text().strip().split('\n\n')
    previous = 0
    words = []
    for i, row in enumerate(srt, 1):
        number, stamps, phrase = row.splitlines()
        first, last = map(millis, stamps.split(' --> '))
        assert number==str(i) and previous<=first<last<=length*1000
        assert phrase==phrase.upper()
        words += phrase.split()
        previous = last
    timing = json.loads((ROOT/'059-voice-timing.json').read_text())
    expected = ' '.join(x['word'].upper() for b in timing['beats'] for x in b['words']).split()
    assert words == expected
    assert len(srt) == 37
    for name,size in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as art:
            assert art.size==size
            art.load()
    for path in (ROOT/'art/cels').glob('*.png'):
        with Image.open(path) as cel:
            assert cel.mode=='RGBA' and cel.getchannel('A').getextrema()==(0,255)
    assert len(list((ROOT/'art/cels').glob('*.png')))==7
    title = (ROOT/'metadata.txt').read_text().splitlines()[0]
    assert title==title.upper() and len(title)<=100 and 'TRUMP STAYED' in title
    master_bytes = MASTER.read_bytes()
    assert 0<master_bytes.find(b'moov')<master_bytes.find(b'mdat')
    assert counts['archive']>sum(counts.values())/2
    coverage = dict(duration_s=length, frame_count=int(video['nb_frames']), cuts=len(shots), picture_frame_counts=dict(counts),
                    opening_fixed_frames=14, opening_transition_frames=8, cover_frame_s=.416667,
                    real_motion_screen_s=round(counts['archive']/fps,6), caption_cues=len(srt), caption_words=len(words),
                    audio_hz=int(audio['sample_rate']), source_motion_pixel_checks=comparison,
                    source_sha1=sha1(SOURCE.read_bytes()).hexdigest(), master_sha256=sha256(master_bytes).hexdigest())
    (ROOT/'qa/ffprobe.json').write_text(json.dumps(mux,indent=2)+'\n')
    (ROOT/'qa/verification.json').write_text(json.dumps(coverage,indent=2)+'\n')
    print(json.dumps({k:v for k,v in coverage.items() if k!='source_motion_pixel_checks'}, indent=2))
    montage = Image.new('RGB',(1080,1920),(10,22,50))
    for i, shot in enumerate(shots):
        mid = (shot['start_frame']+shot['end_frame'])//2
        with Image.open(ROOT/'qa'/f'{i+1:02}-{shot["scene"]}-{mid:04}.jpg') as frame:
            montage.paste(frame, ((i%4)*270,(i//4)*480))
    montage.save(ROOT/'qa/final-contact.jpg',quality=92)


if __name__=='__main__':
    main()
