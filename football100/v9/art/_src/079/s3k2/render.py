"""Goal from behind the net, with pose cels and independent ball and mesh."""
import math
from pathlib import Path
import runpy
from PIL import Image, ImageChops, ImageDraw, ImageOps

SRC = Path(__file__).parent
P = runpy.run_path(str(SRC.parent / 's3k1/render.py'))
R, B, SIZE, trim = (P[x] for x in ('R', 'B', 'SIZE', 'trim'))


def keeper_cels():
    strip = Image.open(SRC / 'keeper.png').convert('RGBA')
    contours = [
        [(0, 0), (156, 0), (156, 300), (0, 300)],
        [(156, 0), (296, 0), (296, 182), (319, 250), (319, 300), (156, 300)],
        [(296, 0), (543, 0), (543, 300), (319, 300), (319, 250), (296, 182)],
        [(543, 0), (750, 0), (750, 300), (543, 300)],
        [(750, 0), (900, 0), (900, 300), (750, 300)],
    ]
    for contour in contours:
        cel = strip.copy()
        mask = Image.new('L', cel.size)
        ImageDraw.Draw(mask).polygon([(round(x * cel.width / 900),
                                       round(y * cel.height / 300)) for x, y in contour], fill=255)
        cel.putalpha(ImageChops.multiply(cel.getchannel('A'), mask))
        yield trim(cel)


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    ball = trim(Image.open(SRC.parent / 's1k2/ball.png').convert('RGBA'))
    yang = Image.open(SRC.parent / 's3k1/poses.png').convert('RGBA')
    runners = [trim(yang.crop((round(yang.width * i / 6), 0,
                               round(yang.width * (i+1) / 6), yang.height))) for i in (0, 1, 5)]
    cels = list(keeper_cels())
    dest = SRC / 'review-frames'
    dest.mkdir(exist_ok=True)
    for f in range(1, 45):
        im = plate.copy()
        p = sum(f >= i for i in (7, 12, 23, 34))
        air = math.sin(math.pi * max(0, min((f - 6) / 29, 1)))
        if f >= 23:
            shock = round(12 * math.sin((f - 22) * .63) * math.exp(-(f - 22) / 10))
            mesh = plate.crop((924, 650, 1080, 1420))
            mesh = mesh.transform(mesh.size, Image.Transform.AFFINE,
                                  (1, shock / 650, 0, 0, 1, 0), B, fillcolor='#224026')
            im.alpha_composite(mesh, (924, 650))
        runner = runners[(f // 5) % 3]
        runner = runner.resize((round(runner.width * 205 / runner.height), 205), R)
        im.alpha_composite(runner, (252 - max(0, f - 15) * 5, 958 + (f % 5) * 2))
        cel = cels[p]
        height = round((540, 572, 449, 537, 504)[p] + 8 * math.sin(f * .42))
        cel = cel.resize((round(cel.width * height / cel.height), height), R)
        im.alpha_composite(cel, (round(818 - cel.width / 2 - 95 * air), round(1370 - height - 90 * air)))
        t = min(1, (f-1) / 22)
        x = 440 + 540 * t
        y = 1100 - 312 * t - 150 * math.sin(math.pi * t)
        if f >= 23:
            x += 2.8 * (f - 23)
            y += 14 * (f - 23)
        d = round(46 + 18 * t)
        im.alpha_composite(ball.resize((d, d), R).rotate(f * 18, B), (round(x-d/2), round(y-d/2)))
        im.convert('RGB').save(dest / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
