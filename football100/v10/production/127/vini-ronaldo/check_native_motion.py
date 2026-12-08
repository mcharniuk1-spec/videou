"""Read the final camera panel for authentic movement at every planned cut."""

import json
from pathlib import Path
import subprocess

import numpy as np

root = Path(__file__).resolve().parent
edit = json.loads((root / '127-vini-edl.json').read_text())
movie = root / 'export/127-vini-ronaldo.mp4'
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
    mean_changes = np.mean(np.abs(np.diff(panel, axis=0)), axis=(1, 2))
    active = int(np.sum(mean_changes > .30))
    assert np.mean(mean_changes) > .6, (shot, mean_changes)
    reads.append(dict(first=start, end=stop, mean_luma_change=round(float(np.mean(mean_changes)), 3),
                      transitions_over_0_3=active, within_shot_pairs=len(mean_changes)))
(root / 'qa/native-panel-motion.json').write_text(json.dumps(reads, indent=2) + '\n')
print(f'{len(reads)} decoded camera windows; minimum mean luma change {min(row["mean_luma_change"] for row in reads)}')
