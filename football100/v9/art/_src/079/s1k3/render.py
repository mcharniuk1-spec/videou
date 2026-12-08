"""Render Pat pointing to the ladder before the ball wipe."""
from pathlib import Path
import math
from PIL import Image, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
RESIZE = Image.Resampling.LANCZOS


def isolate(sprite_sheet, index):
    gutters = (0, .185, .36, .595, .805, 1)
    bounds = (round(gutters[index] * sprite_sheet.width), 0,
              round(gutters[index + 1] * sprite_sheet.width), sprite_sheet.height)
    sprite = sprite_sheet.crop(bounds)
    return sprite.crop(sprite.getchannel('A').getbbox())


def transition_ball(frame, ball):
    """Continue this path in s2k1 with frame indices 34 through 39."""
    sizes = (130, 228, 410, 710, 1140, 1540, 1540, 1140, 710, 410, 228, 130)
    i = frame - 28
    size = sizes[i]
    sprite = ball.resize((size, size), RESIZE).rotate(i * 19, Image.Resampling.BICUBIC)
    cx = round(930 - i * 69)
    cy = round(1070 - 20 * math.sin(i * math.pi / 12))
    return sprite, (cx - size // 2, cy - size // 2)


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, RESIZE)
    cels = Image.open(SRC / 'poses.png').convert('RGBA')
    sprites = [isolate(cels, i) for i in range(5)]
    ball = Image.open(SRC.parent / 's1k2/ball.png').convert('RGBA')
    ball = ball.crop(ball.getchannel('A').getbbox())
    out_dir = SRC / 'review-frames'
    out_dir.mkdir(exist_ok=True)
    for frame in range(1, 34):
        phase = sum(frame >= cut for cut in (8, 12, 19, 23))
        jump = math.sin(math.pi * max(0, min((frame - 7) / 13, 1)))
        bob = math.sin(frame * .37)
        layer = sprites[phase]
        target_h = round((676, 648, 780, 710, 778)[phase] + 8 * bob)
        layer = layer.resize((round(layer.width * target_h / layer.height), target_h), RESIZE)
        layer = layer.rotate(3 * bob + 4 * jump, Image.Resampling.BICUBIC, expand=True)
        im = plate.copy()
        im.alpha_composite(layer, (round(585 - layer.width / 2 + frame * 3),
                                   round(1510 - layer.height - 100 * jump)))
        if frame >= 28:
            sprite, point = transition_ball(frame, ball)
            im.alpha_composite(sprite, point)
        im.convert('RGB').save(out_dir / f'f{frame:04}.png', compress_level=2)


if __name__ == '__main__':
    main()
