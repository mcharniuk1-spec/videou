"""Read the final camera panel for authentic movement at every planned cut."""

import json
from pathlib import Path
import subprocess

import numpy as np

root = Path(__file__).resolve().parent
edit = json.loads((root / '063-sanmarino-edl.json').read_text())
movie = root / 'export/063-sanmarino-promotion.mp4'
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(movie), '-vf',
    'crop=1080:608:0:540,scale=96:54,format=gray', '-f', 'rawvideo', '-'])
luma = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(np.int16)
assert len(luma) == edit['frames']
reads = []
for shot in edit['shots']:
    if not shot['camera']:
        continue
    start, stop = shot['first'], shot['end']
    panel = luma[start:stop]
    diff = np.abs(np.diff(panel, axis=0))
    mean_changes = np.mean(diff, axis=(1, 2))
    active = int(np.sum(np.max(diff, axis=(1, 2)) > 2))
    assert np.mean(mean_changes) > .05 and active >= len(diff) * .64, (shot, mean_changes, active)
    source = root / 'media' / shot['camera']
    native = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(shot['source_in']), '-i', str(source), '-vf',
        'fps=24,scale=1080:608:flags=lanczos,format=rgb24,scale=96:54,format=gray', '-frames:v', str(stop-start), '-f', 'rawvideo', '-'])
    reference = np.frombuffer(native, np.uint8).reshape(-1, 54, 96).astype(np.int16)
    assert len(reference) == len(panel)
    match_error = np.abs(panel - reference).mean()
    assert match_error < 12.0, (shot, match_error)
    reads.append(dict(first=start, end=stop, mean_luma_change=round(float(np.mean(mean_changes)), 3),
                      visibly_active_frame_pairs=active, within_shot_pairs=len(mean_changes),
                      source_match_mean_luma_error=round(float(match_error), 3)))
(root / 'qa/native-panel-motion.json').write_text(json.dumps(reads, indent=2) + '\n')
print(f'{len(reads)} decoded camera windows; minimum mean luma change {min(row["mean_luma_change"] for row in reads)}')
