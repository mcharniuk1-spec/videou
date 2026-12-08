#!/usr/bin/env python3
"""Verify the complete rendered package and image geometry for every source frame."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / 'export'
QA = HERE / 'qa'
MASTER = OUT / '173-master.mp4'
SOURCE = HERE / 'media' / 'cns-original-pVemUx1g6lg.mp4'


def call(args):
    return subprocess.check_output(args)


def milliseconds(text):
    h, m, s, ms = map(int, re.split('[:,]', text))
    return (h*3600 + m*60 + s)*1000 + ms


def verify_captions():
    text = (OUT / '173-en-GB.srt').read_text().strip()
    groups = [part.splitlines() for part in text.split('\n\n')]
    expected = json.loads((HERE / 'story.json').read_text())
    assert ' '.join(x['vo'].upper() for x in expected['beats']) == ' '.join(g[2] for g in groups)
    t = 0
    for n, (i, ts, subtitle) in enumerate(groups, 1):
        start, end = [milliseconds(x) for x in ts.split(' --> ')]
        assert int(i) == n and t <= start < end <= 33500 and subtitle == subtitle.upper()
        t = end
    return len(groups)


def initial_dedupe():
    match = re.compile(r'beijing|peking|pei-?ching|workers.{0,3}stadium|2023-06-15|15 june 2023|15\.06\.2023|пекин|пекін|pVemUx1g6lg', re.I)
    tables = [
        ('queue', 'v10/production/QUEUE.tsv', '\t'),
        ('legacy', 'v10/audit/legacy_stories.csv', ','),
        ('public', 'v10/audit/public_channel_metadata_20261201.jsonl', None),
    ]
    result = {}
    for key, path, delimiter in tables:
        with (ROOT / path).open() as f:
            entries = list(csv.DictReader(f, delimiter=delimiter)) if delimiter else [json.loads(x) for x in f if x.strip()]
        entries = [x for x in entries if key != 'queue' or x.get('id') != '173']
        hits = [x.get('id', x.get('number')) for x in entries if match.search(json.dumps(x, ensure_ascii=False))]
        result[key] = {'examined': len(entries) + (key == 'queue'), 'matches_excluding_current_slot': hits}
        assert not hits, (key, hits)
    return result


def frames(path, input_args, filters, n):
    argv = ['ffmpeg', '-v', 'error', *input_args, '-i', str(path), '-an', '-vf', filters,
            '-frames:v', str(n), '-threads', '1', '-fps_mode', 'passthrough',
            '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1']
    return np.frombuffer(call(argv), dtype=np.uint8).reshape((n, 61, 108, 3))


def verify_geometry(beats):
    results = []
    compare_rows = np.r_[0:28, 44:61]
    for b in beats:
        if b['image'] != 'crowd':
            continue
        start, end = b['start'], b['end']
        n = end-start
        source = frames(SOURCE, ['-ss', str(b['source'])],
                        'fps=24,scale=1080:608:flags=lanczos,setsar=1,scale=108:61', n)
        target = frames(MASTER, [], f'select=between(n\\,{start}\\,{end-1}),crop=1080:608:0:610,scale=108:61', n)
        delta = np.abs(source.astype(np.int16)-target.astype(np.int16))
        error = float(delta[:, compare_rows].mean())
        corner_error = float(delta[:, :10, :18].mean())
        assert error < 4 and corner_error < 4, (b, error, corner_error)
        results.append({'output_frames': [start, end-1], 'source_start_seconds': b['source'],
                        'mean_uncaptioned_region_delta': round(error, 3), 'mean_source_mark_region_delta': round(corner_error, 3)})
    return results


def main():
    probe = json.loads(call(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(MASTER)]))
    picture, sound = probe['streams']
    assert (picture['width'], picture['height'], picture['codec_name'], picture['r_frame_rate'], picture['avg_frame_rate'],
            picture['nb_frames'], picture['pix_fmt']) == (1080, 1920, 'h264', '24/1', '24/1', '804', 'yuv420p')
    assert (sound['codec_name'], sound['sample_rate'], sound['channels']) == ('aac', '44100', 2)
    assert float(probe['format']['duration']) == 33.5
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-xerror', '-i', str(MASTER), '-f', 'null', '-'], check=True)
    beats = json.loads((HERE / 'beats.json').read_text())
    counts = {}
    frame = 0
    for beat in beats:
        assert beat['start'] == frame < beat['end']
        frame = beat['end']
        key = beat['image']
        counts[key] = counts.get(key, 0) + beat['end'] - beat['start']
    assert frame == 804
    expected_cels = sorted((HERE / 'frames' / 'shot-diagram').glob('*.png'))
    assert [f.name for f in expected_cels] == [f'{n:04d}.png' for n in range(1, counts['diagram']+1)]
    assert all(Image.open(f).size == (1080,1920) for f in expected_cels)
    unique = len({hashlib.sha256(f.read_bytes()).digest() for f in expected_cels})
    assert unique >= 23
    poster1, poster2 = [Image.open(OUT / p) for p in ('poster-1080x1920.png', 'poster-2160x3840.jpg')]
    assert (poster1.size, poster2.size) == ((1080, 1920), (2160, 3840))
    meta = (OUT / '173-metadata.txt').read_text()
    assert meta.splitlines()[0] == meta.splitlines()[0].upper() and len(meta.splitlines()[0]) <= 100
    assert all(x in meta for x in ('pVemUx1g6lg', 'CC BY', 'CC BY-SA 4.0', 'https://aboutfootball.uk', '2–0', 'more than 50,000', 's648f12f7e4b042ca9e8dfd84'))
    audio = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(MASTER), '-vn', '-af',
                            'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
    loudness = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', audio)[-1])
    true_peak = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', audio)[-1])
    assert -15 <= loudness <= -13 and true_peak <= -1.0
    data = {'file': str(MASTER.relative_to(HERE)), 'sha256': hashlib.sha256(MASTER.read_bytes()).hexdigest(),
            'duration_s': 33.5, 'frames': counts, 'fully_decoded': True,
            'visual_source_geometry': verify_geometry(beats), 'srt_cues': verify_captions(),
            'dedupe': initial_dedupe(), 'loudness_lufs': loudness, 'true_peak_dbtp': true_peak,
            'diagram_png_count': len(expected_cels), 'diagram_unique_cells': unique}
    (QA / 'verification.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps({k:v for k,v in data.items() if k != 'visual_source_geometry'}))


if __name__ == '__main__':
    main()
