"""Make labelled sampling contact sheets for the verified club camera."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def contact(path, start, step, count, label):
    canvas = Image.new('RGB', (240 * 7, 152 * ((count + 6) // 7)), '#0a0a13')
    text = ImageDraw.Draw(canvas)
    width, height = 240, 135
    times = [start + i * step for i in range(count)]

    def grab(time):
        data = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', str(time), '-i', str(path),
            '-vf', 'scale=240:135,format=rgb24', '-frames:v', '1', '-f', 'rawvideo', '-'],
            check=False, capture_output=True).stdout
        return data

    with ThreadPoolExecutor(5) as pool:
        for i, (time, pixels) in enumerate(zip(times, pool.map(grab, times))):
            x, y = (i % 7) * width, (i // 7) * 152
            if len(pixels) == width * height * 3:
                canvas.paste(Image.frombytes('RGB', (width, height), pixels), (x, y + 16))
            text.text((x + 5, y + 2), f'{time:06.1f}s')
    canvas.save(HERE / 'qa' / (label + '.jpg'), quality=94)


if __name__ == '__main__':
    f, start, step, count, label = sys.argv[1:]
    contact(HERE / 'media' / f, float(start), float(step), int(count), label)
