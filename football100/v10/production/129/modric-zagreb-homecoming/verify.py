"""Check every edited source-camera panel, visibility, caption and delivery stream."""

import hashlib
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT = HERE / 'export'
MASTER = EXPORT / '129-modric-zagreb-homecoming.mp4'


def main():
    data = json.loads((HERE / '129-edl.json').read_text())
    frames, cuts = data['frames'], data['cuts']
    assert cuts[0]['first'] == data['cover'][0][1] and cuts[-1]['end'] == frames
    assert all(previous['end'] == current['first'] for previous, current in zip(cuts, cuts[1:]))
    sample = runpy.run_path(str(PRODUCTION / '170/messi-hong-kong/verify.py'))
    ranges, changes, worst = {}, 0, 0
    for cut in cuts:
        start, end = cut['first'], cut['end']
        x, y, w, h = cut['area']
        left, top, right, bottom = cut['crop']
        source = HERE / 'media' / f"{cut['camera']}.mp4"
        pane = sample['small_frames'](MASTER, f"select='between(n,{start},{end-1})',crop={w}:{h}:{x}:{y}:exact=1", (),
                                      ('-fps_mode', 'passthrough', '-frames:v', str(end-start)))
        original = sample['small_frames'](source, f'fps=24,scale=1280:720,crop={right-left}:{bottom-top}:{left}:{top}:exact=1,scale={w}:{h}:flags=bicubic',
                                          ('-ss', str(cut['source_in'])), ('-frames:v', str(end-start)))
        assert len(pane) == len(original) == end-start
        error = float(np.abs(pane-original).mean(axis=(1, 2)).max())
        assert error < 6, (start, error)
        worst = max(worst, error)
        changes += int((np.abs(np.diff(original, axis=0)).mean(axis=(1, 2)) > .10).sum())
        ranges.setdefault(cut['camera'], []).append((cut['source_in'], cut['source_out'], start, end))
    possible = frames-data['cover'][0][1]-len(cuts)
    assert changes >= possible*.90, (changes, possible)
    for intervals in ranges.values():
        ordered = sorted(intervals)
        assert all(previous[1] <= current[0] for previous, current in zip(ordered, ordered[1:])), ordered
    assert set(ranges) == {'pHqS_oem-EE'}
    native_meta=json.loads((HERE / 'media/pHqS_oem-EE.info.json').read_text())
    assert native_meta['channel'] == "Mashin' the Beauty" and native_meta['license'] == 'Creative Commons Attribution license (reuse allowed)'
    assert all(120 <= start < end <= 212 for start, end, _, _ in ranges['pHqS_oem-EE'])
    helper = runpy.run_path(str(PRODUCTION / 'check_motion_coverage.py'))
    camera = helper['remaining_ranges']([(cut['first'], cut['end']) for cut in cuts], data['generated'] + data['genuine_stills'])
    coverage = helper['inspect'](MASTER, camera, data['generated'])
    assert coverage['frames'] == frames and coverage['generated_frames'] == 32
    cel_dir = HERE / 'art' / 'cel-sequence'
    expected = [cel_dir / f'{n:04d}.png' for start, end in data['generated'] for n in range(start, end)]
    assert set(expected) == set(cel_dir.glob('*.png'))
    assert len({hashlib.sha256(cel.read_bytes()).hexdigest() for cel in expected}) == len(expected)
    for cel in expected:
        with Image.open(cel) as image:
            assert image.mode == 'RGBA' and image.getchannel('A').getbbox()
    cues = MASTER.with_suffix('.srt').read_text().strip().split('\n\n')
    previous = 0
    for n, cue in enumerate(cues, 1):
        index, timing, title = cue.splitlines()
        start, end = map(sample['timestamp'], timing.split(' --> '))
        assert int(index) == n and previous <= start < end < 1000*frames/24 and title == title.upper()
        previous = end
    for width, height in ((1080, 1920), (2160, 3840)):
        with Image.open(EXPORT / f'poster-{width}x{height}.jpg') as photo:
            assert photo.size == (width, height) and photo.format == 'JPEG'
            photo.verify()
    codec = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_name,width,height,avg_frame_rate,channels,sample_rate', '-of', 'json', str(MASTER)]))['streams']
    assert codec == [{'codec_name': 'h264', 'width': 1080, 'height': 1920, 'avg_frame_rate': '24/1'},
                     {'codec_name': 'aac', 'sample_rate': '44100', 'channels': 2, 'avg_frame_rate': '0/0'}]
    sp.run(['ffmpeg', '-xerror', '-v', 'error', '-i', str(MASTER), '-f', 'null', '-'], check=True)
    loudness = sp.run(['ffmpeg', '-hide_banner', '-i', str(MASTER), '-vn', '-af', 'ebur128=peak=true',
                       '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr.rsplit('Summary:', 1)[-1]
    assets = sorted([MASTER, MASTER.with_suffix('.srt'), *EXPORT.glob('poster-*.jpg')])
    hashes = {asset.name: hashlib.sha256(asset.read_bytes()).hexdigest() for asset in assets}
    assert hashes[MASTER.name] == coverage['sha256']
    report = dict(cuts=len(cuts), source_frames={key: sum(end-start for _, _, start, end in spans) for key, spans in ranges.items()},
                  possible_change_steps=possible, change_steps=changes, maximum_picture_error=round(worst, 4),
                  caps_cues=len(cues), loudness=loudness.strip(), digests=hashes, **coverage)
    (EXPORT / 'motion-coverage.json').write_text(json.dumps(coverage, indent=2)+'\n')
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(report, indent=2)+'\n')
    (EXPORT / 'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name, digest in hashes.items()))
    print({key: value for key, value in report.items() if not key.endswith('_ranges')})


if __name__ == '__main__':
    main()
