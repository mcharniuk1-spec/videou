"""Deflection insert with three drawn leg poses and a spinning match ball."""
import math
from pathlib import Path
import runpy
from PIL import Image, ImageOps

SRC = Path(__file__).parent
P = runpy.run_path(str(SRC.parent / 's3k1/render.py'))
R, B, SIZE, trim = (P[x] for x in ('R', 'B', 'SIZE', 'trim'))


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    art = Image.open(SRC / 'poses.png').convert('RGBA')
    edges = [round(art.width * i / 3) for i in range(4)]
    cels = [trim(art.crop((a, 0, b, art.height))) for a, b in zip(edges, edges[1:])]
    ball = trim(Image.open(SRC.parent / 's1k2/ball.png').convert('RGBA'))
    out = SRC / 'review-frames'
    out.mkdir(exist_ok=True)
    for f in range(1, 34):
        im = plate.copy()
        p = sum(f >= i for i in (12, 23))
        cel = cels[p]
        height = round(1530+18*math.sin(f*.38))
        cel = cel.resize((round(cel.width*height/cel.height), height), R)
        cel = cel.rotate(2.5*math.sin(f*.41), B, expand=True)
        im.alpha_composite(cel, (round(1110-cel.width*.5), 1502-cel.height))
        if f <= 16:
            x, y = 158+34*f, 1314-4*f
        else:
            x, y = 702+23*(f-16), 1250+9*(f-16)
        d = 127 if f !=16 else 113
        sprite = ball.resize((d, d), R).rotate(f*25, B)
        im.alpha_composite(sprite, (round(x-d/2), round(y-d/2)))
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
