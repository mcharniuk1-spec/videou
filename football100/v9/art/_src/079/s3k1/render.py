"""Yang's curl from generated action cels and a separate illustrated ball."""
from pathlib import Path
import math
from PIL import Image, ImageOps

SRC = Path(__file__).parent
R = Image.Resampling.LANCZOS
B = Image.Resampling.BICUBIC
SIZE = 1080, 1920
MARKERS = (1, 7, 12, 17, 22, 27)


def trim(im):
    return im.crop(im.getchannel('A').point(lambda a: 255 if a > 130 else 0).getbbox())


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    ball = trim(Image.open(SRC.parent / 's1k2/ball.png').convert('RGBA'))
    strip = Image.open(SRC / 'poses.png').convert('RGBA')
    edges = [round(strip.width * i / 6) for i in range(7)]
    cels = [trim(strip.crop((a, 0, b, strip.height))) for a, b in zip(edges, edges[1:])]
    dest = SRC / 'review-frames'
    dest.mkdir(exist_ok=True)
    for f in range(1, 34):
        phase = sum(f >= i for i in MARKERS[1:])
        t = (f - 1) / 32
        im = plate.copy()
        cel = cels[phase]
        h = round(590 + 27 * t + 9 * math.sin(f * .7))
        cel = cel.resize((round(cel.width * h / cel.height), h), R)
        cel = cel.rotate(4 * math.sin(f * .3), B, expand=True)
        im.alpha_composite(cel, (round(410 - cel.width / 2 + 105 * t), 1440 - cel.height))
        if f < 18:
            x, y = 820 - 6 * f, 1400 - 4 * math.sin(f * .5)
            d = 86
        else:
            flight = (f - 18) / 15
            x, y = 712 + 273 * flight, 1400 - 525 * flight - 112 * math.sin(math.pi * flight)
            d = 86 - round(41 * flight)
        im.alpha_composite(ball.resize((d, d), R).rotate(f * 14, B),
                           (round(x - d / 2), round(y - d / 2)))
        if f <= 6:
            dx = round(190 * (1 - (f - 1) / 6)**2)
            im = im.transform(SIZE, Image.Transform.AFFINE,
                              (1, -.0009 * dx, -dx, 0, 1, 0), B)
            im.paste(im.crop((dx, 0, dx + 2, SIZE[1])).resize((dx, SIZE[1])), (0, 0))
        im.convert('RGB').save(dest / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
