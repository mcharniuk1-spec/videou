#!/usr/bin/env python3
"""Make labelled editorial contact sheets for the original moving source."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
W, H = 260, 146


def thumbnail(source, seconds):
    result = subprocess.check_output(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', str(seconds),
                                      '-i', str(source), '-frames:v', '1', '-vf', f'scale={W}:{H}',
                                      '-f', 'image2pipe', '-vcodec', 'mjpeg', '-'])
    return Image.open(BytesIO(result)).convert('RGB')


def main(source, name, seconds):
    with ThreadPoolExecutor(max_workers=5) as pool:
        frames = list(pool.map(lambda time: thumbnail(source, time), seconds))
    cols = min(5, len(frames))
    sheet = Image.new('RGB', (cols*W, (H+18)*((len(frames)+cols-1)//cols)), (14, 23, 35))
    draw = ImageDraw.Draw(sheet)
    for i, (frame, time) in enumerate(zip(frames, seconds)):
        x, y = (i % cols)*W, (i // cols)*(H+18)
        sheet.paste(frame, (x, y))
        draw.text((x+4, y+H+1), f'{int(time//60)}m {time%60:05.2f}s ({time:.2f}s)', fill='white')
    sheet.save(ROOT/'qa'/name, quality=91)


if __name__ == '__main__':
    main(ROOT/'media'/sys.argv[1], sys.argv[2], [float(time) for time in sys.argv[3:]])
