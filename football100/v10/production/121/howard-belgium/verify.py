"""Verify the exported 121 camera pixels, timeline, captions, audio and covers."""

import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT = HERE / 'export'
MASTER = EXPORT / '121-howard-belgium.mp4'


def main():
    shared = runpy.run_path(str(PRODUCTION / '170/messi-hong-kong/verify.py'))
    small_frames, timestamp = shared['small_frames'], shared['timestamp']
    entries = json.loads((HERE / '121-edl.json').read_text())
    total = entries['frames']
    x, y, width, height = entries['camera_area']
    encoded = small_frames(MASTER, f'crop={width}:{height}:{x}:{y}')
    assert len(encoded) == total == 682
    spans = []
    difference = []
    changed = 0
    for edit in entries['shots']:
        if not edit['camera']:
            continue
        start, end = edit['first'], edit['end']
        source = small_frames(HERE / 'media' / edit['camera'], f'fps=24,scale={width}:{height}:flags=lanczos',
                              ('-ss', str(edit['source_in'])), ('-frames:v', str(end - start)))
        assert len(source) == end - start
        difference.extend(np.abs(source - encoded[start:end]).mean(axis=(1, 2)).tolist())
        changed += int((np.abs(np.diff(source, axis=0)).mean(axis=(1, 2)) > .10).sum())
        spans.append((start, end))
    assert max(difference) < 6 and changed >= .90 * total
    overlays = [(entries[layer]['first'], entries[layer]['end']) for layer in ('generated_overlay',)]
    cameras = {edit['camera'] for edit in entries['shots'] if edit['camera']}
    assert len(cameras) == 3
    for camera in cameras:
        times = sorted((edit['source_in'], edit['source_out']) for edit in entries['shots'] if edit['camera'] == camera)
        assert all(previous[1] <= current[0] for previous, current in zip(times, times[1:]))
    motion = runpy.run_path(str(PRODUCTION / 'check_motion_coverage.py'))['inspect']
    coverage = motion(MASTER, spans, overlays)
    for size in ((1080, 1920), (2160, 3840)):
        with Image.open(EXPORT / ('poster-%dx%d.jpg' % size)) as poster:
            assert poster.size == size and poster.format == 'JPEG'
            poster.verify()
    cues = (EXPORT / '121-howard-belgium.srt').read_text().strip().split('\n\n')
    previous_end = 0
    for index, cue in enumerate(cues, 1):
        number, span, caption = cue.splitlines()
        first, end = map(timestamp, span.split(' --> '))
        assert int(number) == index and caption == caption.upper()
        assert previous_end <= first < end <= total * 1000 / 24
        previous_end = end
    assert len(cues) == 26 and len(spans) == 21
    audio = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                 'stream=codec_name,channels,sample_rate', '-of', 'json', str(MASTER)]))['streams']
    assert audio == [{'codec_name': 'aac', 'sample_rate': '44100', 'channels': 2}]
    subprocess.run(['ffmpeg', '-xerror', '-v', 'error', '-i', str(MASTER), '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'], check=True)
    verification = {'camera_frames_compared': len(difference), 'source_shot_count': len(spans),
                    'within_shot_transitions_over_0_1_luma': changed, 'mean_luma_error': round(float(np.mean(difference)), 4),
                    'max_luma_error': round(max(difference), 4), 'caps_srt_cues': len(cues), **coverage}
    (EXPORT / 'motion-coverage.json').write_text(json.dumps(coverage, indent=2) + '\n')
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(verification, indent=2) + '\n')
    print(json.dumps({key: value for key, value in verification.items() if not key.endswith('_ranges')}, indent=2))


if __name__ == '__main__':
    main()
