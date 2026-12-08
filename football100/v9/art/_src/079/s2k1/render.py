"""Render Pat climbing the league ladder, continuing the incoming ball wipe."""
from pathlib import Path
import runpy
import math
from PIL import Image, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
RESIZE = Image.Resampling.LANCZOS
wipe = runpy.run_path(str(SRC.parent / 's1k3/render.py'))['transition_ball']


def sprites():
    strip = Image.open(SRC / 'poses.png').convert('RGBA')
    cuts = (0, .246, .494, .740, 1)
    for left, right in zip(cuts, cuts[1:]):
        cel = strip.crop((round(left * strip.width), 0, round(right * strip.width), strip.height))
        # ImageGen left low-opacity matte across transparent gutters.
        alpha = cel.getchannel('A').point(lambda a: round(max(0, a - 150) * 255 / 105))
        cel.putalpha(alpha)
        cel = cel.crop(alpha.getbbox())
        h = 621
        yield cel.resize((round(cel.width * h / cel.height), h), RESIZE)


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, RESIZE)
    ball = Image.open(SRC.parent / 's1k2/ball.png').convert('RGBA')
    ball = ball.crop(ball.getchannel('A').getbbox())
    cels = list(sprites())
    output = SRC / 'review-frames'
    output.mkdir(exist_ok=True)
    for f in range(1, 45):
        key = sum(f >= i for i in (12, 23, 34))
        amount = (f - 1) / 43
        lift = 50 * key + 46 * amount + 7 * math.sin(amount * 6 * math.pi)
        cel = cels[key].rotate(-1.3 * math.sin(f / 3), Image.Resampling.BICUBIC,
                              expand=True)
        im = plate.copy()
        im.alpha_composite(cel, (round(815 + 60 * amount - cel.width), round(1435 - lift - cel.height)))
        if f <= 6:
            sprite, point = wipe(f + 33, ball)
            im.alpha_composite(sprite, point)
        im.convert('RGB').save(output / f'f{f:04}.png', compress_level=2)


if __name__ == '__main__':
    main()
