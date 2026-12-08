"""Render fully staged 072 shots into review directories."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
import sys

SRC = Path(__file__).parent
ART = SRC.parents[1] / '072'


def ready(shot):
    out = shot / 'frames'
    spec = json.loads((shot / 'motion.json').read_text())
    if (ART / shot.name).exists() or len(list(out.glob('f*.png'))) == spec['frames']:
        return False
    files = [shot / spec.get('plate', 'plate.png'),
             *(shot / track['image'] for track in spec['tracks'])]
    if spec.get('prop_wipe'):
        files.append(SRC / 'boots.png')
    if spec.get('ball'):
        files.append(SRC / 'ball.png')
    return all(f.exists() for f in files)


def render(shot):
    subprocess.run([sys.executable, str(SRC / 'compose.py'), shot.name], check=True)
    print(shot.name, flush=True)


if __name__ == '__main__':
    chosen = set(sys.argv[1:])
    shots = sorted(p.parent for p in SRC.glob('s*/motion.json')
                   if (not chosen or p.parent.name in chosen) and ready(p.parent))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(render, shots))
