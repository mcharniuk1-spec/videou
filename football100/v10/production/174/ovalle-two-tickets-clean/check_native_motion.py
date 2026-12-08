"""Compare each rendered camera interval with its selected source frames."""

import json
from pathlib import Path
import subprocess

import numpy as np

root = Path(__file__).resolve().parent
edit = json.loads((root / '174-ovalle-edl.json').read_text())
movie = root / 'export/174-ovalle-two-tickets.mp4'


def luma(path, filters, shape, seek=None, count=None):
    command = ['ffmpeg', '-v', 'error']
    if seek is not None:
        command.extend(['-ss', str(seek)])
    command.extend(['-i', str(path), '-an', '-vf', filters])
    if count is not None:
        command.extend(['-frames:v', str(count)])
    command.extend(['-f', 'rawvideo', '-'])
    buffer = subprocess.check_output(command)
    return np.frombuffer(buffer, np.uint8).reshape(-1, *shape).astype(np.int16)


panels = {}
reads = []
for shot in edit['shots']:
    if shot['camera'] is None:
        continue
    x, y, width, height = shot['native_band']
    first, end = shot['first'], shot['end']
    portrait = height == 1920
    target = (96, 54) if portrait else (54, 96)
    sample = f'scale={target[1]}:{target[0]},format=gray'
    box = x, y, width, height
    if box not in panels:
        panels[box] = luma(movie, f'crop={width}:{height}:{x}:{y},{sample}', target)
        assert len(panels[box]) == edit['frames']
    panel = panels[box][first:end]
    diffs = np.abs(np.diff(panel, axis=0))
    mean_motion = float(diffs.mean())
    active = int(np.sum(np.max(diffs, axis=(1, 2)) > 2))
    assert mean_motion > .05 and active >= len(diffs) * .64, (shot, mean_motion, active)
    source = root / 'media' / shot['camera']
    geometry = ('scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2'
                if portrait else 'scale=1080:608:flags=lanczos')
    reference = luma(source, f'fps=24,{geometry},format=rgb24,{sample}', target, shot['source_in'], end-first)
    assert len(reference) == len(panel)
    match_error = float(np.abs(panel - reference).mean())
    assert match_error < 12.0, (shot, match_error)
    reads.append(dict(first=first, end=end, camera=shot['camera'], mean_luma_change=round(mean_motion, 3),
                      visibly_active_frame_pairs=active, within_shot_pairs=len(diffs),
                      source_match_mean_luma_error=round(match_error, 3)))
(root / 'qa/native-panel-motion.json').write_text(json.dumps(reads, indent=2) + '\n')
assert len(reads) == 19
print(f'{len(reads)} verified advancing source windows. Minimum luma change {min(row["mean_luma_change"] for row in reads)}.')
