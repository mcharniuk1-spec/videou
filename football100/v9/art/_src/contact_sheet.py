"""Create a midpoint contact sheet of a canonical V9 video."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parents[1]
PLAN = json.loads((ART.parent / 'plan.json').read_text())


def contact(vid):
    root = ART / vid
    shots = [s for c in PLAN[vid]['scenes'] for s in c['shots']]
    result = Image.new('RGB', (1260, ((len(shots)+6)//7)*348), '#172035')
    labels = ImageDraw.Draw(result)
    for k, s in enumerate(shots):
        x, y = k % 7 * 180, k // 7 * 348
        count, sid = s['frames'], s['id']
        with Image.open(root / sid / f'f{count//2+1:04d}.png') as cell:
            cell.thumbnail((176, 315))
            result.paste(cell, (x, y))
        labels.text((x+4, y+318), f'{sid} · {count} frames', fill='white')
    result.save(root / 'contact.png')


if __name__ == '__main__':
    for vid in sys.argv[1:]:
        contact(vid)
