"""Verify every encoded Hong Kong camera frame against the source edit list."""

import json
from pathlib import Path
import re
import runpy
import subprocess

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT = HERE / 'export'
MASTER = EXPORT / '170-messi-hong-kong.mp4'
FRAME_WIDTH, FRAME_HEIGHT = 64, 36


def small_frames(movie, filters, args=(), limit=()):
    raw = subprocess.check_output(['ffmpeg', '-xerror', '-v', 'error', *args, '-i', str(movie), '-an',
        '-vf', f'{filters},scale={FRAME_WIDTH}:{FRAME_HEIGHT}:flags=area', *limit,
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-threads', '1', '-'])
    frames = np.frombuffer(raw, dtype=np.uint8).reshape((-1, FRAME_HEIGHT, FRAME_WIDTH, 3))
    return frames.astype(np.float32).mean(axis=-1)


def timestamp(value):
    hours, minutes, seconds, millis = (int(part) for part in re.split('[:,]', value))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def main():
    entries = json.loads((HERE / '170-edl.json').read_text())
    total = entries['frames']
    x, y, width, height = entries['camera_area']
    encoded = small_frames(MASTER, f'crop={width}:{height}:{x}:{y}')
    assert len(encoded) == total
    camera_ranges, difference = [], []
    changed = 0
    for edit in entries['shots']:
        if edit['camera'] is None:
            continue
        first, end, source = edit['first'], edit['end'], HERE / 'media' / edit['camera']
        match = small_frames(source, f'fps=24,scale={width}:{height}:flags=lanczos',
            ('-ss', str(edit['source_in'])), ('-frames:v', str(end - first)))
        assert len(match) == end - first
        difference.extend(np.abs(match - encoded[first:end]).mean(axis=(1, 2)).tolist())
        changed += int((np.abs(np.diff(match, axis=0)).mean(axis=(1, 2)) > .10).sum())
        camera_ranges.append((first, end))
    assert max(difference) < 6
    assert changed >= .90 * total
    generated_ranges = [(entries[layer]['first'], entries[layer]['end'])
                        for layer in ('generated_overlay', 'graphic_overlay')]
    motion = runpy.run_path(str(PRODUCTION / 'check_motion_coverage.py'))['inspect']
    coverage = motion(MASTER, camera_ranges, generated_ranges)

    for dimensions in ((1080, 1920), (2160, 3840)):
        with Image.open(EXPORT / ('poster-%dx%d.jpg' % dimensions)) as poster:
            assert poster.size == dimensions and poster.format == 'JPEG'
            poster.verify()
    cues = (EXPORT / '170.srt').read_text().strip().split('\n\n')
    previous_end = 0
    for index, cue in enumerate(cues, 1):
        number, span, caption = cue.splitlines()
        start, end = map(timestamp, span.split(' --> '))
        assert int(number) == index and caption == caption.upper()
        assert previous_end <= start < end <= total * 1000 / 24
        previous_end = end
    assert len(cues) == 29
    subprocess.run(['ffmpeg', '-xerror', '-v', 'error', '-i', str(MASTER), '-map', '0:v:0',
                    '-map', '0:a:0', '-f', 'null', '-'], check=True)
    verification = {'exact_camera_frames': len(difference), 'source_shot_count': len(camera_ranges),
                    'source_transitions_over_0_1_luma': changed, 'mean_luma_error': round(float(np.mean(difference)), 4),
                    'max_luma_error': round(max(difference), 4), 'caps_srt_cues': len(cues), **coverage}
    (EXPORT / 'motion-coverage.json').write_text(json.dumps(coverage, indent=2) + '\n')
    (HERE / 'qa' / 'verification.json').write_text(json.dumps(verification, indent=2) + '\n')
    print(json.dumps({key: value for key, value in verification.items() if not key.endswith('_ranges')}, indent=2))


if __name__ == '__main__':
    main()
