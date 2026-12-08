"""Animate the ladder sign from illustrated cels, with an outgoing whip."""
from pathlib import Path
import math
from PIL import Image, ImageOps
import numpy as np

SRC = Path(__file__).parent
R = Image.Resampling.LANCZOS


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), (1080, 1920), R)
    art = Image.open(SRC / 'sign.png').convert('RGBA')
    sprites = []
    for i in range(3):
        part = art.crop((round(i * art.width / 3), 0, round((i+1) * art.width / 3), art.height))
        rgba = np.asarray(part)
        rgb = rgba[:, :, :3].astype(int)
        pale = ((rgb.max(axis=2) - rgb.min(axis=2) < 27) & (rgb.min(axis=2) > 176))
        mask = Image.fromarray(np.where(pale, 0, rgba[:, :, 3]).astype('uint8'))
        part.putalpha(mask)
        sprites.append(part.crop(mask.getbbox()))
    out = SRC / 'review-frames'
    out.mkdir(exist_ok=True)
    for f in range(1, 46):
        if f < 13:
            key, width = 0, 554 - 22 * f
        elif f < 19:
            key, width = 1, 66 + 5 * (f - 16)**2
        else:
            key, width = 2, min(578, 340 + 47 * (f - 19))
        cel = sprites[key].resize((width, 235), R)
        hinge = (cel.width / 2, 8)
        swing = 15 * math.sin(f * .29) * math.exp(-f / 35) + .28 * (f - 19)
        cel = cel.rotate(swing, Image.Resampling.BICUBIC, center=hinge)
        im = plate.copy()
        im.alpha_composite(cel, (540 - cel.width // 2, 920))
        if f >= 40:
            dx = (f - 39)**2 * 6
            im = im.transform(im.size, Image.Transform.AFFINE,
                              (1, -.0009 * dx, -dx, 0, 1, 0),
                              Image.Resampling.BICUBIC)
            im.paste(im.crop((dx, 0, dx + 2, 1920)).resize((dx, 1920)), (0, 0))
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
