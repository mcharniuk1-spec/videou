#!/usr/bin/env python3
"""Check every encoded frame against the corresponding Télam camera window."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MASTER = HERE / '169-messi-iran-90-plus-1.mp4'
SRT = HERE / '169-en-GB.srt'
TIME = re.compile(r'\d\d:\d\d:\d\d,\d\d\d')


def milliseconds(text):
    assert TIME.fullmatch(text)
    h, m, s, ms = map(int, re.split('[:,]', text))
    return (h*3600 + m*60 + s)*1000 + ms


def captions():
    groups = [part.splitlines() for part in SRT.read_text().strip().split('\n\n')]
    expected = json.loads((HERE / 'story.json').read_text())
    assert ' '.join(x['vo'].upper() for x in expected['beats']) == ' '.join(g[2] for g in groups)
    previous = 0
    for i, (n, duration, words) in enumerate(groups, 1):
        start, end = [milliseconds(k) for k in duration.split(' --> ')]
        assert int(n) == i and previous <= start < end <= 32_000
        assert words.upper() == words and len(words.split()) <= 3
        previous = end
    return len(groups)


def catalogue():
    match = re.compile(r'2014-06-21|S0M6DieLD2M|iran.{0,30}messi|messi.{0,30}iran|be[lł]o horizonte|mineir[ãa]o', re.I)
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
        hits = [x.get('id', x.get('number')) for x in rows if match.search(json.dumps(x, ensure_ascii=False))]
        assert hits == (['169'] if label == 'queue' else []), (label, hits)
        results[label] = {'examined': len(rows), 'matching_rows': hits}
    return results


def frames(path, extra, vf, count):
    cmd = ['ffmpeg', '-v', 'error', *extra, '-i', str(path), '-an', '-vf', vf, '-frames:v', str(count),
           '-threads', '1', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return np.frombuffer(sp.check_output(cmd), dtype=np.uint8).reshape((count, 61, 108, 3))


def samples(path, begin, length):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(begin), '-i', str(path), '-t', str(length), '-vn', '-ac', '1',
           '-ar', '44100', '-f', 'f32le', '-']
    return np.frombuffer(sp.check_output(cmd), dtype=np.float32)


def pictures(edl):
    width, height = edl['source_rectangle'][2:]
    filters = f'crop={width}:{height}:0:{edl["source_rectangle"][1]},scale=108:61'
    master = frames(MASTER, [], filters, 768)
    assert len(master) == 768
    cursor, rows = 0, []
    used = []
    for cut in edl['camera_windows']:
        start, end = cut['start_frame'], cut['end_frame']
        assert cursor == start < end and start < 768
        cursor = end
        offset, source_end = cut['source_start_seconds'], cut['source_end_seconds']
        assert source_end <= 141.595 and all(min(source_end,b) <= max(offset,a) for a,b in used)
        used.append((offset, source_end))
        source = frames(HERE / edl['source'], ['-ss', str(offset)],
                        f'fps=24,scale={width}:{height}:flags=lanczos,scale=108:61', end-start)
        target = master[start:end]
        delta = np.abs(source.astype(float) - target.astype(float))
        logo_delta = delta[:, 7:19, 88:100].mean(axis=(1,2,3))
        untouched = delta[:, :39].mean(axis=(1,2,3))
        assert logo_delta.max() < 4 and untouched.max() < 4, (cut, logo_delta.max(), untouched.max())
        steps = np.abs(np.diff(source.astype(float),axis=0)).mean(axis=(1,2,3))
        assert np.count_nonzero(steps > .35) >= .9 * len(steps), (cut, steps.min())
        rows.append({'window': [start, end], 'source_start_seconds': offset,
                     'max_mark_mean_delta': round(float(logo_delta.max()), 4),
                     'max_uncaptioned_mean_delta': round(float(untouched.max()), 4),
                     'visibly_different_internal_step_count': int(np.count_nonzero(steps > .35))})
    assert cursor == 768
    return rows


def main():
    probe = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]))
    v, a = probe['streams']
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'],v['r_frame_rate'],v['nb_frames']) == (
        1080,1920,'h264','yuv420p','24/1','24/1','768')
    assert (a['codec_name'],a['sample_rate'],a['channels']) == ('aac','44100',2)
    assert float(probe['format']['duration']) == 32
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(MASTER), '-f', 'null', '-'], check=True)
    for f, dims in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(HERE / f) as im:
            assert im.size == dims
    edl = json.loads((HERE / 'edl.json').read_text())
    art = set(range(*edl['illustration_overlay']))
    photo = {f for a,b,_ in edl['photo_overlays'] for f in range(a,b)}
    safe = set(range(768)) - art - photo
    assert len(safe) == 698 and len(photo) == 46 and len(art) == 24 and not art & photo
    assert len(list((HERE / 'frames' / 'curve').glob('*.png'))) == len(art)
    clean = len(safe) / 768
    assert clean >= .9 and len(safe)/24 >= 27
    crowd = samples(MASTER, 29.7, 2.07)
    original = samples(HERE / edl['source'], 119.70 + (29.7 - 705/24), 2.07)
    assert len(crowd) == len(original)
    correlation = float(np.corrcoef(crowd,original)[0,1])
    assert correlation > .97, correlation
    output = {'master_sha256': hashlib.sha256(MASTER.read_bytes()).hexdigest(),
              'source_sha256': hashlib.sha256((HERE / edl['source']).read_bytes()).hexdigest(),
              'duration': 32, 'frames_at_24fps': 768, 'full_decoded': True, 'caps_caption_count': captions(),
              'uncaptioned_source_rectangle_verified': pictures(edl), 'dedupe': catalogue(),
              'native_motion_frames': 768, 'clean_native_motion_frames': len(safe),
              'clean_native_motion_percent': round(100*clean, 4), 'native_motion_seconds_without_overlays': round(len(safe)/24, 6),
              'photo_overlay_frames': len(photo), 'illustration_overlay_frames': len(art),
              'photo_or_illustration_percent': round(100*(len(photo)+len(art))/768, 4),
              'closing_atmosphere_source_correlation': round(correlation, 5), 'poster_sizes': [[1080,1920],[2160,3840]]}
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(output, indent=2, ensure_ascii=False) + '\n')
    print(output['master_sha256'], output['clean_native_motion_percent'], output['caps_caption_count'], output['closing_atmosphere_source_correlation'])


if __name__ == '__main__':
    main()
