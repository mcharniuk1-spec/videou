"""Ladder recoil, Pat catching the bottom rung and the shared prop wipe."""
from pathlib import Path
import math
from PIL import Image, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
R = Image.Resampling.LANCZOS
B = Image.Resampling.BICUBIC


def make_layers():
    strip = Image.open(SRC / 'props.png').convert('RGBA')
    edges = [round(strip.width * x) for x in (0, .239, .526, .776, 1)]
    for left, right in zip(edges, edges[1:]):
        cel = strip.crop((left, 0, right, strip.height))
        yield cel.crop(cel.getchannel('A').point(lambda a: 255 if a > 130 else 0).getbbox())


def prop_wipe(im, ladder, i):
    cel = ladder.resize((1180, 2550), R).rotate(-39, B, expand=True)
    im.alpha_composite(cel, (round(-2010 + i * 350), -560))


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    *pats, ladder = make_layers()
    tall = ladder.resize((round(ladder.width * 995 / ladder.height), 995), R)
    dest = SRC / 'review-frames'
    dest.mkdir(exist_ok=True)
    for f in range(1, 35):
        im = plate.copy()
        tremor = 0 if f < 9 else 9 * math.sin((f - 8) * .75) * math.exp(-(f - 8)/9)
        cel = tall.rotate(tremor, B, center=(tall.width * .32, tall.height * .98))
        im.alpha_composite(cel, (568, 454))
        phase = sum(f >= i for i in (12, 23))
        pat = pats[phase]
        h = round(500 + 5 * math.sin(f * .6))
        pat = pat.resize((round(pat.width * h / pat.height), h), R)
        x = round(42 + min(f, 23) * 15.1 + (0 if f < 23 else 4 * math.sin(f * .58)))
        im.alpha_composite(pat, (x, 1450 - h))
        if f >= 29:
            prop_wipe(im, ladder, f - 29)
        im.convert('RGB').save(dest / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
