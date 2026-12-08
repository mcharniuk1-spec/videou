#!/usr/bin/env python3
"""Validate the complete frame mapping, audio, captions and collision check."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MASTER = HERE / '142-ochoa-sixth-world-cup.mp4'
FPS, TOTAL = 24, 774
TIME = re.compile(r'\d\d:\d\d:\d\d,\d\d\d')
COLLISIONS = re.compile(r'guillermo.{0,14}ochoa|memo.{0,9}ochoa|gilberto.{0,9}mora|YAs5EpMgb_s|'
                        r'2026-06-08-guillermo|world.cup.{0,40}ochoa|ochoa.{0,40}world.cup', re.I)


def milliseconds(text):
    assert TIME.fullmatch(text)
    h, m, s, ms = map(int, re.split('[:,]', text))
    return (h*3600 + m*60 + s)*1000 + ms


def captions():
    groups = [part.splitlines() for part in (HERE / '142-en-GB.srt').read_text().strip().split('\n\n')]
    story = json.loads((HERE / 'story.json').read_text())
    assert ' '.join(x['vo'].upper() for x in story['beats']) == ' '.join(g[2] for g in groups)
    previous = 0
    for i, (n, duration, words) in enumerate(groups, 1):
        start, end = [milliseconds(k) for k in duration.split(' --> ')]
        assert int(n) == i and previous <= start < end <= 32_250
        assert words.upper() == words and len(words.split()) <= 3
        previous = end
    return len(groups)


def catalogue():
    sources = (
        ('queue', 'v10/production/QUEUE.tsv', '\t'),
        ('legacy', 'v10/audit/legacy_stories.csv', ','),
        ('public channel snapshot', 'v10/audit/public_channel_metadata_20261201.jsonl', 'jsonl'),
        ('release ledger', 'publish/published_v10.json', 'json'),
    )
    results = {}
    for label, path, mode in sources:
        with (ROOT / path).open() as stream:
            if mode == 'jsonl':
                rows = [json.loads(x) for x in stream if x.strip()]
            elif mode == 'json':
                rows = json.load(stream)
            else:
                rows = list(csv.DictReader(stream, delimiter=mode))
        hits = [x.get('id', x.get('number')) for x in rows if COLLISIONS.search(json.dumps(x, ensure_ascii=False))]
        if label == 'queue':
            assert all(str(hit) == '142' for hit in hits), (label, hits)
        else:
            assert hits == [], (label, hits)
        results[label] = {'examined': len(rows), 'matching_rows': hits}
    return results


def frames(path, extra, vf, count):
    cmd = ['ffmpeg', '-v', 'error', *extra, '-i', str(path), '-an', '-vf', vf, '-frames:v', str(count),
           '-threads', '1', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return np.frombuffer(sp.check_output(cmd), dtype=np.uint8).reshape((count, 192, 108, 3))


def pictures(edl):
    master = frames(MASTER, [], 'scale=108:192', TOTAL)
    cursor, rows, used = 0, [], []
    mask = np.ones((192,108), bool)
    mask[86:117, :] = False
    art_mask = mask.copy()
    x, y, x1, y1 = [n//10 for n in edl['illustration_box']]
    art_mask[y:y1+1, x:x1+1] = False
    art_first, art_end = edl['illustration_overlay']
    for cut in edl['camera_windows']:
        start, end = cut['start_frame'], cut['end_frame']
        assert cursor == start < end and start < TOTAL
        cursor = end
        offset, source_end = cut['source_start_seconds'], cut['source_end_seconds']
        assert source_end <= 92.4 and all(min(source_end,b) <= max(offset,a) for a,b in used)
        used.append((offset, source_end))
        source = frames(HERE / edl['source'], ['-ss', str(offset)], 'fps=24,scale=108:192', end-start)
        target = master[start:end]
        delta = np.abs(source.astype(float) - target.astype(float))
        unchanged = [f[art_mask if art_first <= i < art_end else mask].mean() for i,f in enumerate(delta,start)]
        assert max(unchanged) < 3.2, (cut, max(unchanged))
        steps = np.abs(np.diff(source.astype(float),axis=0)).mean(axis=(1,2,3))
        assert float(np.mean(steps > .14)) > .90, (cut, steps.min(), np.mean(steps > .14))
        rows.append({'window': [start, end], 'source_start_seconds': offset,
                     'max_native_uncaptioned_mean_delta': round(float(max(unchanged)), 4),
                     'visibly_different_internal_step_count': int(np.count_nonzero(steps > .14))})
    assert cursor == TOTAL
    return rows, master


def thumbnails(master):
    stamps = [0,.416667,1.67,3.8,5.25,7.68,8.48,10.55,11.98,13.2,14.58,16.33,17.4,18.3,
              19.9,21.88,23.92,25.79,27.75,29.9,31.9,32.20]
    cols, width, row = 8, 126, 247
    canvas = Image.new('RGB',(width*cols,row*3),'#111111')
    label = ImageDraw.Draw(canvas)
    for i, t in enumerate(stamps):
        idx = min(TOTAL-1, round(t*FPS))
        x,y = i%cols*width, i//cols*row
        canvas.paste(Image.fromarray(master[idx]).resize((126,224), Image.Resampling.BICUBIC), (x,y))
        label.text((x+5,y+226),f'{t:.3f}s',fill='white')
    canvas.save(HERE / 'qa' / 'contact.jpg',quality=92)
    for t,name in ((0,'first-frame'),(.416667,'thumbnail-0.417'),(7.958333,'intact-handover'),
                   (17.416667,'comic-accent'),(31.916667,'closing-real')):
        sp.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(MASTER),'-frames:v','1','-q:v','2',
                str(HERE / 'qa' / f'{name}.jpg')],check=True)


def main():
    probe = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]))
    v, a = probe['streams']
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'],v['r_frame_rate'],v['nb_frames']) == (
        1080,1920,'h264','yuv420p','24/1','24/1',str(TOTAL))
    assert (a['codec_name'],a['sample_rate'],a['channels']) == ('aac','44100',2)
    assert float(probe['format']['duration']) == TOTAL/FPS
    with MASTER.open('rb') as stream:
        header = stream.read(1024*1024)
    assert 0 < header.index(b'moov') < header.index(b'mdat')
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MASTER), '-f', 'null', '-'], check=True)
    for f, dims in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(HERE / f) as im:
            assert im.size == dims
    edl = json.loads((HERE / 'edl.json').read_text())
    assert edl['source_rectangle'] == [0,0,1080,1920] and edl['photo_overlays'] == []
    art = set(range(*edl['illustration_overlay']))
    assert len(art) == len(list((HERE / 'frames').glob('*.png'))) == 24
    for i in range(len(art)):
        with Image.open(HERE / 'frames' / f'{i:03d}.png') as im:
            assert im.size == (1080,1920) and im.mode == 'RGBA' and im.getbbox()
    clean = TOTAL - len(art)
    assert clean/FPS >= 27 and clean/TOTAL >= .90
    mappings, master = pictures(edl)
    thumbnails(master)
    output = {'master_sha256': hashlib.sha256(MASTER.read_bytes()).hexdigest(),
              'source_sha256': hashlib.sha256((HERE / edl['source']).read_bytes()).hexdigest(),
              'duration': TOTAL/FPS, 'frames_at_24fps': TOTAL, 'native_motion_frames': TOTAL,
              'full_decoded': True, 'fast_start': True, 'caps_caption_count': captions(),
              'camera_windows_verified': mappings, 'dedupe': catalogue(),
              'clean_native_motion_frames': clean, 'clean_native_motion_percent': round(100*clean/TOTAL,4),
              'native_motion_seconds_without_illustration': clean/FPS,
              'photo_overlay_frames': 0, 'illustration_overlay_frames': len(art),
              'illustration_percent': round(100*len(art)/TOTAL,4), 'poster_sizes': [[1080,1920],[2160,3840]]}
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(output, indent=2, ensure_ascii=False) + '\n')
    print(output['master_sha256'], output['clean_native_motion_percent'], output['caps_caption_count'])


if __name__ == '__main__':
    main()
