#!/usr/bin/env python3
"""Draw contact sheets from every native cut boundary and midpoint."""
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
EDL = json.loads((ROOT / '103-edl.json').read_text())
MASTER = ROOT / 'export/103-romero-two-saves-exterior.mp4'
WIDTH, HEIGHT = 243, 432
PICKS = sorted({9, EDL['frames'] - 1, *[x['first'] for x in EDL['cuts']],
                *[round((x['first'] + x['end']) / 2) for x in EDL['cuts']]})
selector = '+'.join(f'eq(n,{i})' for i in PICKS)
pixels = subprocess.check_output(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(MASTER),
                                  '-vf', f"select='{selector}',scale={WIDTH}:{HEIGHT}",
                                  '-fps_mode', 'passthrough', '-an', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
stride = WIDTH * HEIGHT * 3
assert len(pixels) == stride * len(PICKS)
for i in range(0, len(PICKS), 20):
    group = PICKS[i:i + 20]
    sheet = Image.new('RGB', (5 * WIDTH, ((len(group) + 4) // 5) * (HEIGHT + 18)), (12, 14, 18))
    draw = ImageDraw.Draw(sheet)
    for k, frame in enumerate(group):
        start = (i + k) * stride
        x, y = (k % 5) * WIDTH, (k // 5) * (HEIGHT + 18)
        sheet.paste(Image.frombytes('RGB', (WIDTH, HEIGHT), pixels[start:start + stride]), (x, y))
        draw.text((x + 4, y + HEIGHT + 2), f'{frame}  {frame / 24:.2f} s', fill=(255, 255, 255))
    sheet.save(ROOT / 'qa' / f'encoded-{i // 20 + 1}.jpg', quality=92)
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(MASTER), '-vf',
                'select=eq(n\\,9)', '-frames:v', '1', '-qscale:v', '2', str(ROOT / 'qa/thumbnail-frame.jpg')], check=True)
