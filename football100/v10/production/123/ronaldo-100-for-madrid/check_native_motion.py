"""Read the final camera panel for authentic movement at every planned cut."""

import json
from pathlib import Path
import subprocess

import numpy as np

root = Path(__file__).resolve().parent
edit = json.loads((root / '123-ronaldo-100-for-madrid-edl.json').read_text())
movie = root / 'export/123-ronaldo-100-for-madrid.mp4'
def native_band_from_master(box):
    x, y, width, height = box
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(movie), '-vf',
        f'crop={width}:{height}:{x}:{y},scale=96:54,format=gray', '-f', 'rawvideo', '-'])
    luma = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(np.int16)
    assert len(luma) == edit['frames']
    return luma


luma = {box: native_band_from_master(box) for box in {tuple(shot['native_band']) for shot in edit['shots'] if shot['camera']}}
reads = []
for shot in edit['shots']:
    if not shot['camera']:
        continue
    start, stop = shot['first'], shot['end']
    panel = luma[tuple(shot['native_band'])][start:stop]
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
