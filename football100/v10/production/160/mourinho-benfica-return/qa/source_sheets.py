"""Build source-frame sheets with timecodes and every corner visibly intact."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp
import sys

from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent.parent
name, *times = sys.argv[1:]
assert times
w, h = 320, 180


def grabs(t):
    data = sp.check_output(['ffmpeg', '-hide_banner', '-v', 'error', '-threads', '1', '-ss', t,
                            '-i', str(root / 'media' / (name + '.mp4')), '-vf', f'scale={w}:{h}',
                            '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    return t, Image.frombytes('RGB', (w, h), data)


sheet = Image.new('RGB', (w * 4, ((len(times) + 3) // 4) * (h + 19)), (14, 14, 21))
draw = ImageDraw.Draw(sheet)
with ThreadPoolExecutor(max_workers=4) as pool:
    for i, (t, frame) in enumerate(pool.map(grabs, times)):
        x, y = i % 4 * w, i // 4 * (h + 19)
        sheet.paste(frame, (x, y))
        draw.text((x + 8, y + h + 1), f'{name}  {t} s', fill='white')
sheet.save(root / 'qa' / f'{name}-{times[0]}-contact.jpg', quality=91)
