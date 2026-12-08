"""Compose 165 with intact match-night interview frames and labelled neo-synthwave art."""

from functools import lru_cache
import json
import math
from pathlib import Path
import runpy
import sys

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / '025/render.py'))
OVER, SHADE, MARK, TEXT, BADGE = (BASE[key] for key in ('OVER', 'SHADE', 'MARK', 'TEXT', 'BADGE'))
SIZE = 1080, 1920
AMBER, CYAN, WHITE, PINK, INK = '#ffc547', '#79f3ed', '#f9f9ff', '#ff64a5', '#101226'
ART = {'kick', 'ovation'}
PHOTOS = {
    'buffon': ('GIANLUIGI BUFFON', '23 DEC 2016', (.49, .10)),
    'carvajal': ('DANI CARVAJAL', '12 JUN 2013', (.49, .10)),
}


@lru_cache(maxsize=12)
def asset(path):
    with Image.open(HERE / path) as picture:
        return ImageOps.exif_transpose(picture).convert('RGBA')


@lru_cache(maxsize=6)
def background(size):
    picture = ImageOps.fit(asset('art/turin-stadium.png'), size, Image.Resampling.LANCZOS)
    OVER(picture, SHADE(size, 220, 220, 46), (0, 0))
    return picture


@lru_cache(maxsize=9)
def portrait(name, size):
    return ImageOps.fit(asset(f'media/{name}.jpg'), size, Image.Resampling.LANCZOS, centering=PHOTOS[name][2])


def box(draw, bounds, colour, scale=1):
    draw.rounded_rectangle(bounds, radius=6 * scale, outline=colour, width=3 * scale)


def photo_panel(canvas, key, left, top, width, height, colour, scale=1):
    size = width * scale, height * scale
    point = left * scale, top * scale
    picture = portrait(key, size).copy()
    OVER(picture, SHADE(size, 0, 225, 0), (0, 0))
    OVER(canvas, picture, point)
    draw = ImageDraw.Draw(canvas)
    box(draw, (*point, point[0] + size[0], point[1] + size[1]), colour, scale)
    name, date, _ = PHOTOS[key]
    TEXT(draw, point[0] + 14 * scale, point[1] + size[1] - 71 * scale, name, 32 * scale, WHITE, size[0] - 28 * scale)
    TEXT(draw, point[0] + 14 * scale, point[1] + size[1] - 34 * scale, f'ARCHIVE / {date}', 21 * scale, colour, size[0] - 28 * scale, True)


@lru_cache(maxsize=2)
def poster(scale):
    canvas = background(tuple(x * scale for x in SIZE)).copy()
    draw = ImageDraw.Draw(canvas)
    def text(x, y, wording, size, colour, width=905, secondary=False):
        TEXT(draw, x * scale, y * scale, wording, size * scale, colour, width * scale, secondary)
    MARK(canvas, 55 * scale, 162 * scale, 72 * scale, 31 * scale)
    text(55, 246, 'TURIN  /  CHAMPIONS LEAGUE  /  3 APR 2018', 33, CYAN, secondary=True)
    text(49, 310, 'HE SCORED.', 98, WHITE)
    text(49, 425, 'THEY APPLAUDED.', 85, AMBER)
    main = asset('media/ronaldo-interview.png').resize((900 * scale, 506 * scale), Image.Resampling.LANCZOS)
    OVER(canvas, main, (54 * scale, 560 * scale))
    box(draw, tuple(x * scale for x in (54, 560, 954, 1066)), CYAN, scale)
    text(59, 1082, 'CRISTIANO RONALDO  /  MATCH-NIGHT FILM', 26, CYAN, secondary=True)
    photo_panel(canvas, 'buffon', 54, 1143, 433, 300, CYAN, scale)
    photo_panel(canvas, 'carvajal', 521, 1143, 433, 300, PINK, scale)
    text(53, 1473, '64 MIN', 59, AMBER, 284)
    text(387, 1483, 'JUVENTUS 0–3 REAL MADRID  /  FT', 41, WHITE, 563)
    return canvas.convert('RGB')


def panel(tag, time, picture=None):
    canvas = (picture or background(SIZE)).copy()
    if picture is not None:
        OVER(canvas, SHADE(SIZE, 235, 239, 30), (0, 0))
    draw = ImageDraw.Draw(canvas)
    MARK(canvas, 52, 164, 71, 31)
    TEXT(draw, 52, 248, 'TURIN  /  3 APRIL 2018', 37, CYAN, 907, True)
    BADGE(draw, 53, 313, tag, CYAN, 28)
    draw.line((55, 389, 954, 389), fill='#61375e', width=2)
    draw.line((55, 389, 55 + round(899 * min(1.0, time / 53)), 389), fill=PINK, width=4)
    return canvas, draw


def footer(draw, beat):
    draw.rectangle((0, 1268, 1080, 1920), fill=INK)
    draw.line((54, 1314, 954, 1314), fill=CYAN, width=3)
    TEXT(draw, 53, 1341, beat['headline'], 58, WHITE, 901)
    TEXT(draw, 54, 1433, beat['detail'], 31, AMBER, 895, True)


def motion_frame(source, beat, time, label):
    canvas, draw = panel('REAL MATCH-NIGHT INTERVIEW', time)
    BADGE(draw, 54, 484, label, AMBER, size=27)
    x, y, width, height = BASE['SOURCE_BOX']
    OVER(canvas, source, (x, y))
    box(draw, (x - 3, y - 3, x + width + 3, y + height + 3), CYAN)
    TEXT(draw, 54, 1170, 'REAL MADRID C.F. / ORIGINAL CAPTIONS RETAINED', 31, CYAN, 930, True)
    footer(draw, beat)
    return canvas


def document_scene(kind, beat, phase, time):
    if kind == 'cover':
        return poster(1).convert('RGBA')
    canvas, draw = panel('ARCHIVE PHOTOGRAPHY / DATES SHOWN', time)
    if kind in PHOTOS:
        photo_panel(canvas, kind, 237 + round(12 * phase), 443, 586, 786, CYAN)
    else:
        raise ValueError(f'Unknown documentary layer {kind}.')
    footer(draw, beat)
    return canvas


@lru_cache(maxsize=3)
def sprite(name):
    picture = asset(f'art/{name}.png').copy()
    alpha = picture.getchannel('A').point(lambda value: max(0, min(255, round((value - 51) * 255 / 204))))
    picture.putalpha(alpha)
    return picture.crop(alpha.getbbox())


def put_sprite(canvas, name, height, point, angle):
    source = sprite(name)
    item = source.resize((round(height * source.width / source.height), height), Image.Resampling.BICUBIC)
    item = item.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    OVER(canvas, item, (point[0] - item.width / 2, point[1] - item.height / 2))


def animation(kind, beat, p, time):
    if kind == 'ovation':
        crowd = asset('art/turin-stands.png')
        crop = ImageOps.fit(crowd, (round(1080 * 1.06), round(1920 * 1.06)), Image.Resampling.LANCZOS)
        x = round(63 * p)
        canvas, draw = panel('AI ILLUSTRATION / TURIN CROWD', time, crop.crop((x, 30, x + 1080, 1950)))
        draw.line((58, 1220, 58 + round(883 * p), 1220), fill=AMBER, width=4)
    else:
        canvas, draw = panel('AI ILLUSTRATION / TACTICAL RECONSTRUCTION', time)
        BADGE(draw, 54, 474, '64 MIN  /  THE OVERHEAD KICK', AMBER, 27)
        lift = math.sin(p * math.pi)
        put_sprite(canvas, 'ronaldo-kick', 514, (547 + 27 * p, 950 - 130 * lift), -13 + 19 * p)
        hit = .50
        if p < hit:
            path = ((909, 810), (547, 666), (304, 547), (231, 643))
            position = p / hit
        else:
            path = ((231, 643), (169, 614), (98, 669), (57, 709))
            position = (p - hit) / (1.0 - hit)
        curve = BASE['CURVE']
        trail = [curve(path, max(0.0, position - i * .041)) for i in range(10, -1, -1)]
        draw.line(trail, fill=CYAN, width=6)
        put_sprite(canvas, 'football-prop', 62, trail[-1], -270 * p)
        if abs(p - hit) < .14:
            radius = round(28 + abs(p - hit) * 105)
            bx, by = trail[-1]
            draw.ellipse((bx - radius, by - radius, bx + radius, by + radius), outline=AMBER, width=4)
    footer(draw, beat)
    return canvas


def main():
    poster(1).save(HERE / 'poster.jpg', quality=95, subsampling=0)
    poster(2).save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    if '--poster' in sys.argv:
        return
    render = BASE['render']
    render.__globals__.update(HERE=HERE, ART=ART, document_scene=document_scene,
                              motion_frame=motion_frame, animation=animation)
    render(poster(1))
    (HERE / '025-edl.json').replace(HERE / '165-edl.json')


if __name__ == '__main__':
    main()
