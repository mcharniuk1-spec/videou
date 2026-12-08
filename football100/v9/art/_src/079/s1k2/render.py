"""Render Mannone lowering his gloves and looking toward the stand."""

from pathlib import Path

from PIL import Image, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
LANCZOS = Image.Resampling.LANCZOS


def bending_cel(cel, bend):
    """Shift the upper body while keeping the boots anchored in place."""
    w, h = cel.size
    mesh = []
    step = h / 20
    for i in range(20):
        y0, y1 = round(i * step), round((i + 1) * step)
        dx0 = bend * (1 - y0 / h) ** 2
        dx1 = bend * (1 - y1 / h) ** 2
        mesh.append(((0, y0, w, y1), (-dx0, y0, -dx1, y1, w - dx1, y1, w - dx0, y0)))
    return cel.transform(cel.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


def cutouts():
    strip = Image.open(SRC / 'poses.png').convert('RGBA')
    for index in range(4):
        left = round(index * strip.width / 4)
        right = round((index + 1) * strip.width / 4)
        pose = strip.crop((left, 0, right, strip.height))
        pose = pose.crop(pose.getchannel('A').getbbox())
        h = (938, 933, 925, 892)[index]
        pose = pose.resize((round(pose.width * h / pose.height), h), LANCZOS)
        padded = Image.new('RGBA', (pose.width + 90, h))
        padded.alpha_composite(pose, (45, 0))
        yield padded


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, LANCZOS)
    ball = Image.open(SRC / 'ball.png').convert('RGBA')
    ball = ball.crop(ball.getchannel('A').getbbox())
    ball.thumbnail((112, 112), LANCZOS)
    cels = list(cutouts())
    output = SRC / 'review-frames'
    output.mkdir(exist_ok=True)
    for f in range(1, 46):
        k = sum(f >= i for i in (12, 23, 34))
        out = plate.copy()
        rotation = -1.6 * min(f, 16)
        out.alpha_composite(ball.rotate(rotation, Image.Resampling.BICUBIC),
                            (850 + min(f, 16), 1322))
        shift = 15 - 3.4 * (f - (1, 12, 23, 34)[k])
        body = bending_cel(cels[k], shift)
        out.alpha_composite(body, (738 - body.width // 2, 1575 - body.height))
        out.convert('RGB').save(output / f'f{f:04}.png', compress_level=2)


if __name__ == '__main__':
    main()
