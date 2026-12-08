"""Render available illustrated assets without changing canonical shot folders."""
from concurrent.futures import ProcessPoolExecutor
import sys
from render import SRC, SHOTS, main


def available():
    for shot, (expected, _, _) in SHOTS.items():
        d = SRC / shot
        output = d / 'review-frames'
        if ((d/'plate.png').is_file() and (d/'poses.png').is_file()
            and not (output/f'f{expected:04d}.png').is_file()
            and not (SRC.parents[1]/'069'/shot/f'f{expected:04d}.png').is_file()):
            yield shot


if __name__ == '__main__':
    ready = sys.argv[1:] or list(available())
    with ProcessPoolExecutor(max_workers=4) as pool:
        for shot, _ in zip(ready, pool.map(main, ready)):
            print('rendered', shot, flush=True)
