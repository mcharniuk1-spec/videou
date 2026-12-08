"""Animate the coach calling three independently composited substitutes."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
R = Image.Resampling.LANCZOS
B = Image.Resampling.BICUBIC


def slices(name, cuts, matte=False):
    strip = Image.open(SRC / name).convert('RGBA')
    for start, end in zip(cuts, cuts[1:]):
        x0, x1 = round(start * strip.width), round(end * strip.width)
        y0, y1 = (round(.20 * strip.height), round(.90 * strip.height)) if matte else (0, strip.height)
        part = strip.crop((x0, y0, x1, y1))
        if matte:
            data = np.asarray(part)
            rgb = data[:, :, :3].astype(int)
            field = ((rgb.max(axis=2) - rgb.min(axis=2) < 33) & (rgb.min(axis=2) > 172))
            alpha = np.where(field, 0, data[:, :, 3]).astype('uint8')
            part.putalpha(Image.fromarray(alpha))
        yield part.crop(part.getchannel('A').point(lambda a: 255 if a > 130 else 0).getbbox())


def resized(pic, h):
    return pic.resize((round(pic.width * h / pic.height), h), R)


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    coach = [resized(c, 610) for c in slices('coach.png', (0,.232,.458,.718,1))]
    team = [resized(c, 503) for c in slices('players.png', (.010,.192,.438,.687,.993), matte=True)]
    dest = SRC / 'review-frames'
    dest.mkdir(exist_ok=True)
    for f in range(1, 56):
        im = plate.copy()
        p = sum(f >= i for i in (12, 23, 38))
        q = sum(f >= i for i in (25, 34, 45))
        shift = max(0, f - 25)
        group = team[q].rotate(1.7 * math.sin(f*.72), B, expand=True)
        im.alpha_composite(group, (530 + 15*shift, round(1419-group.height+5*math.sin(f*.48))))
        cel = coach[p].rotate(1.9 * math.sin(f*.33), B, expand=True)
        im.alpha_composite(cel, (round(312+33*math.sin(f*.08)), 1450-cel.height))
        im.convert('RGB').save(dest / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
