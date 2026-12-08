"""Frame rendering utilities for illustrated layers of football comic 091."""
from pathlib import Path
import math
from PIL import Image, ImageOps

SRC = Path(__file__).parent
SIZE = 1080, 1920
HQ = Image.Resampling.LANCZOS
ROTATE = Image.Resampling.BICUBIC


def plate(shot):
    return ImageOps.fit(Image.open(SRC / shot / 'plate.png').convert('RGBA'), SIZE, HQ)


def isolated(im):
    alpha = im.getchannel('A')
    box = alpha.point(lambda a: 255 if a > 148 else 0).getbbox()
    if not box:
        raise ValueError('Image contains no opaque sprite')
    im.putalpha(alpha.point(lambda a: 0 if a < 50 else a))
    return im.crop(box)


def load_cels(shot, name, cuts):
    strip = Image.open(SRC / shot / f'{name}.png').convert('RGBA')
    if strip.getchannel('A').getextrema()[0] == 255:
        raise ValueError(f'{shot}/{name} requires transparent sprites')
    return [
        isolated(strip.crop((round(strip.width * a), 0, round(strip.width * b), strip.height)))
        for a, b in zip(cuts, cuts[1:])
    ]


def motion(keys, frame):
    for (a, *left), (b, *right) in zip(keys, keys[1:]):
        if frame <= b:
            progress = max(0, (frame - a) / (b - a))
            eased = .5 - .5 * math.cos(progress * math.pi)
            return tuple(l + (r-l) * eased for l, r in zip(left, right))
    return tuple(keys[-1][1:])


def place(canvas, cel, position):
    x, y, width, angle = position
    w = max(1, round(width))
    sprite = cel.resize((w, max(1, round(w * cel.height / cel.width))), HQ)
    sprite = sprite.rotate(angle, ROTATE, expand=True)
    canvas.alpha_composite(sprite, (round(x - sprite.width/2), round(y - sprite.height/2)))


def render(shot, n, draw):
    bg = plate(shot)
    directory = SRC / shot / 'review-frames'
    directory.mkdir(exist_ok=True)
    for frame in range(1, n+1):
        scene = bg.copy()
        draw(scene, frame)
        scene.convert('RGB').save(directory / f'f{frame:04d}.png', compress_level=2)


def ball_wipe(canvas, f):
    """Continue the same cel trajectory across a six-frame cut on each side."""
    ball = isolated(Image.open(SRC / 'ball-wipe.png').convert('RGBA'))
    widths = (124, 220, 395, 665, 1128, 1660, 1660, 1128, 665, 395, 220, 124)
    place(canvas, ball, (859 - 58 * f, 1114 - 7 * f, widths[f], 21 * f))


def whip(canvas, f, travel=1):
    """Continue a fast lateral camera translation across both sides of a cut."""
    intensity = (10, 28, 57, 91, 128, 172, 172, 138, 96, 59, 29, 10)[f]
    direction = travel if f < 6 else -travel
    original = canvas.copy()

    def shifted(dx):
        result = original.copy()
        result.paste(original, (dx, 0))
        if dx > 0:
            result.paste(original.crop((0, 0, dx, SIZE[1])).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (0, 0))
        elif dx < 0:
            result.paste(original.crop((SIZE[0] + dx, 0, SIZE[0], SIZE[1])).transpose(Image.Transpose.FLIP_LEFT_RIGHT),
                         (SIZE[0]+dx, 0))
        return result

    base = shifted(direction * intensity)
    composite = Image.blend(base, shifted(direction * intensity + intensity//4), .31)
    composite = Image.blend(composite, shifted(direction * intensity - intensity//4), .31)
    canvas.paste(composite)


def whip_right(canvas, f):
    whip(canvas, f, 1)


def isolated_file(p):
    return isolated(Image.open(p).convert('RGBA'))
