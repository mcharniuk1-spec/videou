"""Blackwell's card gesture with independently drawn close-up cels."""
import math
from pathlib import Path
import runpy
from PIL import Image, ImageOps

SRC = Path(__file__).parent
PREV = runpy.run_path(str(SRC.parent / 's3k3/render.py'))
R, B, SIZE = (PREV[x] for x in ('R', 'B', 'SIZE'))


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    art = Image.open(SRC / 'poses.png').convert('RGBA')
    poses = []
    for i in range(4):
        cel = art.crop((round(i * art.width / 4), 0, round((i+1) * art.width / 4), art.height))
        poses.append(cel.crop(cel.getchannel('A').point(lambda a: 255 if a > 130 else 0).getbbox()))
    ladder = list(PREV['make_layers']())[-1]
    parapet = Image.open(SRC / 'parapet.png').convert('RGBA')
    parapet = parapet.crop(parapet.getchannel('A').point(lambda a: 255 if a > 130 else 0).getbbox())
    parapet = parapet.resize((1120, 605), R)
    out = SRC / 'review-frames'
    out.mkdir(exist_ok=True)
    for f in range(1, 45):
        im = plate.copy()
        p = sum(f >= i for i in (12, 23, 34))
        sprite = poses[p]
        w = round(490 + 55 * f / 44)
        h = round(sprite.height * w / sprite.width)
        sprite = sprite.resize((w, h), R).rotate(2.6 * math.sin(f*.27), B, expand=True)
        im.alpha_composite(sprite, (round(802 - sprite.width/2 + 5 * math.sin(f*.38)), 865))
        im.alpha_composite(parapet, (-20, 1337))
        if f <= 6:
            PREV['prop_wipe'](im, ladder, f + 5)
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
