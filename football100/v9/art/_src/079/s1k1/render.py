"""Render 079/s1k1 from the illustrated pitch, crowd and five drawn poses."""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
LANCZOS = Image.Resampling.LANCZOS


def cutout(name, width):
    layer = Image.open(SRC / name).convert('RGBA')
    layer = layer.crop(layer.getchannel('A').getbbox())
    return layer.resize((width, round(layer.height * width / layer.width)), LANCZOS)


def player_cels():
    strip = Image.open(SRC / 'poses.png').convert('RGBA')
    sections = [
        [(0, 0), (421, 0), (421, 724), (0, 724)],
        [(422, 0), (846, 0), (846, 724), (422, 724)],
        [(847, 0), (1325, 0), (1325, 724), (847, 724)],
        [(1326, 0), (1757, 0), (1757, 380), (1726, 486), (1726, 724), (1326, 724)],
        [(1758, 0), (2172, 0), (2172, 724), (1727, 724), (1727, 486), (1758, 380)],
    ]
    for section in sections:
        mask = Image.new('L', strip.size)
        ImageDraw.Draw(mask).polygon(section, fill=255)
        cel = strip.copy()
        cel.putalpha(ImageChops.multiply(strip.getchannel('A'), mask))
        yield cel.crop(cel.getchannel('A').getbbox())


def clamp(t):
    return min(1.0, max(0.0, t))


def frame_at(f, plate, fans, scarf, cels):
    shot = plate.copy()
    # Fan group bends toward the field on the final beat, behind the scorers.
    bend = clamp((f - 19) / 11)
    cheer = 3.2 * math.sin((f - 7) * math.tau / 11)
    crowd = fans.rotate(-bend * 5 + cheer, Image.Resampling.BICUBIC,
                        expand=True)
    shot.alpha_composite(crowd, (10 + round(18 * bend), 748 + round(30 * bend)))
    if f >= 4:
        shot.alpha_composite(scarf, (30, 690))
    # Registered keys move along a planted launch, airborne arc and landing.
    key = sum(f >= marker for marker in (9, 12, 21, 28))
    flight = math.sin(math.pi * clamp((f - 10) / 19))
    run = math.sin(f * math.pi / 4) * max(0.0, 1 - f / 9)
    settle = math.sin((f - 28) * .8) * (1 - clamp((f - 28) / 6)) if f >= 28 else 0
    move_x = int(217 + 5.2 * f + 11 * run)
    boot_y = int(1429 - 128 * flight + 12 * run + 8 * settle)
    heights = (550, 499, 613, 563, 500)
    base = cels[key]
    height = round(heights[key] * (1 + .022 * math.sin(f * .83)))
    width = round(base.width * height / base.height)
    players = base.resize((width, height), LANCZOS).rotate(
        3 * run - 4 * flight + 2 * settle, Image.Resampling.BICUBIC, expand=True)
    shot.alpha_composite(players, (move_x - players.width // 3, boot_y - players.height))
    return shot.convert('RGB')


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, LANCZOS)
    fans = cutout('crowd.png', 770)
    scarf = cutout('part-time.png', 520)
    cels = list(player_cels())
    output = SRC / 'review-frames'
    output.mkdir(exist_ok=True)
    for i in range(1, 34):
        frame_at(i, plate, fans, scarf, cels).save(output / f'f{i:04}.png', compress_level=2)


if __name__ == '__main__':
    main()
