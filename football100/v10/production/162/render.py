"""Amsterdam 2019 neo-synthwave episode, with documentary and explanatory picture tracks."""

from functools import lru_cache
import math
from pathlib import Path
import runpy
import sys

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / '025/render.py'))
OVER, SHADE, MARK, TEXT, BADGE = (BASE[k] for k in ('OVER', 'SHADE', 'MARK', 'TEXT', 'BADGE'))
W, H, FPS = 1080, 1920, 24
SIZE = W, H
INK, WHITE, CYAN, RED, AMBER = '#080f25', '#f8fcff', '#7ef5fa', '#ff547e', '#ffc647'
ART = {'heading', 'interference', 'review'}
PHOTOS = {
    'tagliafico': ('NICOLÁS TAGLIAFICO', '07 JUL 2026', (.49, .24)),
    'tadic': ('DUŠAN TADIĆ', '27 JUN 2018', (.55, .02)),
    'courtois-2026': ('THIBAUT COURTOIS', '06 JUL 2026', (.5, .075)),
}


@lru_cache(maxsize=25)
def asset(name):
    with Image.open(HERE / name) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


@lru_cache(maxsize=4)
def back(size, theme):
    canvas = ImageOps.fit(asset('art/stadium.png'), size, Image.Resampling.LANCZOS)
    OVER(canvas, SHADE(size, 235, 248, 92 if theme == 'art' else 53), (0, 0))
    return canvas


@lru_cache(maxsize=22)
def portrait(key, size):
    name, date, center = PHOTOS[key]
    return ImageOps.fit(asset('media/' + key + '.jpg'), size, Image.Resampling.LANCZOS, centering=center)


def tile(canvas, x, y, w, h, key, colour, scale=1):
    im = portrait(key, (w, h)).copy()
    OVER(im, SHADE((w, h), 0, 229, 0), (0, 0))
    OVER(canvas, im, (x, y))
    d = ImageDraw.Draw(canvas)
    s = lambda a: round(a * scale)
    d.rectangle((x, y, x + w, y + h), outline=colour, width=s(3))
    TEXT(d, x + s(12), y + h - s(81), PHOTOS[key][0], s(26), WHITE, w - s(24))
    TEXT(d, x + s(12), y + h - s(42), PHOTOS[key][1] + '  /  PHOTO', s(24), colour, w - s(24), True)


def poster(scale):
    s = lambda a: round(a * scale)
    canvas = back((s(W), s(H)), 'poster').copy()
    d = ImageDraw.Draw(canvas)
    MARK(canvas, s(54), s(185), s(75), s(32))
    TEXT(d, s(55), s(268), 'CHAMPIONS LEAGUE  /  13 FEB 2019', s(37), CYAN, s(894), True)
    TEXT(d, s(49), s(343), 'FIRST VAR.', s(120), WHITE, s(895))
    TEXT(d, s(49), s(481), 'GOAL GONE.', s(108), AMBER, s(894))
    tile(canvas, s(54), s(636), s(480), s(665), 'tagliafico', RED, scale)
    tile(canvas, s(560), s(636), s(392), s(325), 'tadic', RED, scale)
    tile(canvas, s(560), s(976), s(392), s(325), 'courtois-2026', CYAN, scale)
    for x, stat, label in ((54, '0–0', 'HALF-TIME'), (525, '1–2', 'FULL TIME')):
        d.rounded_rectangle((s(x), s(1350), s(x + 425), s(1460)), s(6),
                            fill=INK, outline=CYAN if x == 54 else RED, width=s(3))
        TEXT(d, s(x + 16), s(1366), stat, s(62), AMBER, s(183))
        TEXT(d, s(x + 190), s(1391), label, s(34), WHITE, s(217), True)
    TEXT(d, s(54), s(1496), 'AJAX  /  REAL MADRID', s(37), WHITE, s(900), True)
    return canvas.convert('RGB')


def layout(kind, time, art=False):
    im = back(SIZE, 'art' if art else 'document').copy()
    d = ImageDraw.Draw(im)
    MARK(im, 52, 181, 68, 31)
    TEXT(d, 52, 254, 'AMSTERDAM  /  CHAMPIONS LEAGUE', 34, CYAN, 906, True)
    BADGE(d, 54, 313, kind, CYAN, 26)
    d.line((54, 398, 954, 398), fill='#453956', width=2)
    d.line((54, 398, 54 + round(900 * min(time / 47.55, 1)), 398), fill=RED, width=4)
    return im, d


def footer(d, beat):
    d.rectangle((0, 1298, W, H), fill=INK)
    d.line((54, 1337, 950, 1337), fill=CYAN, width=3)
    TEXT(d, 53, 1371, beat['headline'], 58, WHITE, 920)
    TEXT(d, 54, 1459, beat['detail'], 31, AMBER, 916, True)


def graphic_shadow(size):
    return SHADE(size, 0, 229, 0)


def document_scene(kind, beat, p, time):
    if kind == 'cover':
        return poster_cached().convert('RGBA')
    if kind == 'benzema':
        im, d = layout('EXACT MATCH PHOTO', time)
        source = asset('media/benzema.jpg')
        # Preserve the club crest at the edge of the exact source photograph.
        item = ImageOps.contain(source, (992, 582), Image.Resampling.LANCZOS)
        x, y = 44, 599
        OVER(im, item, (x, y))
        d.rectangle((x - 3, y - 3, x + item.width + 3, y + item.height + 3), outline=AMBER, width=3)
        BADGE(d, 55, 496, 'BENZEMA SCORES  /  60 MIN', AMBER, 34)
        TEXT(d, 55, 1195, 'REAL MADRID C.F.  /  13 FEB 2019', 34, CYAN, 900, True)
    elif kind == 'result':
        im, d = layout('SECOND-HALF GOALS', time)
        for i, (minute, player, score) in enumerate((
            ('60', 'KARIM BENZEMA', '0–1'),
            ('75', 'HAKIM ZIYECH', '1–1'),
            ('87', 'MARCO ASENSIO', '1–2'),
        )):
            y = 500 + i * 223
            d.rounded_rectangle((55, y, 952, y + 173), 9, fill=INK, outline=CYAN if i % 2 == 0 else RED, width=3)
            TEXT(d, 74, y + 28, minute, 69, AMBER, 112)
            TEXT(d, 189, y + 69, 'MIN', 31, WHITE, 80, True)
            TEXT(d, 281, y + 60, player, 35, WHITE, 430)
            TEXT(d, 756, y + 47, score, 58, CYAN, 177)
        TEXT(d, 55, 1214, 'JOHAN CRUIJFF ARENA  /  13 FEB 2019', 35, CYAN, 897, True)
    else:
        im, d = layout('FILE PHOTOGRAPHS  /  DATES SHOWN' if kind == 'pair' else 'FILE PHOTOGRAPH  /  DATE SHOWN', time)
        if kind == 'pair':
            tile(im, 54, 459, 432, 758, 'tadic', RED)
            tile(im, 518, 459, 432, 758, 'courtois-2026', CYAN)
        else:
            tile(im, 221, 454, 628, 765, 'tagliafico' if kind == 'scorer' else 'courtois-2026',
                 RED if kind == 'scorer' else CYAN)
    footer(d, beat)
    return im


@lru_cache(maxsize=1)
def poster_cached():
    return poster(1)


def motion_frame(source, beat, time, label):
    im, d = layout('REAL MATCH-DAY FILM', time)
    x, y, w, h = BASE['SOURCE_BOX']
    d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=CYAN, width=3)
    OVER(im, source, (x, y))
    BADGE(d, 53, 500, label + '  /  13 FEB 2019', AMBER, 29)
    TEXT(d, 54, 1189, 'REAL MADRID C.F.  /  BEHIND THE SCENES', 37, CYAN, 909, True)
    footer(d, beat)
    return im


def extract():
    # Keep neighbouring hands and boots out of the selected pose crop.
    boxes = {
        'tagliafico': {
            'gather': (15, 190, 466, 1024),
            'header': (451, 0, 995, 890),
            'land': (996, 155, 1531, 1024),
        },
        'interference': {
            'tadic-braced': (16, 0, 579, 650),
            'tadic-step': (707, 0, 1253, 645),
            'keeper-reach': (66, 683, 550, 1199),
            'keeper-blocked': (649, 649, 1309, 1199),
        },
        'ball': {'ball': None},
        'monitor': {'monitor': None},
    }
    for source, names in boxes.items():
        sheet = asset(f'art/{source}.png')
        for name, box in names.items():
            raw = sheet.crop(box) if box else sheet.copy()
            alpha = raw.getchannel('A')
            # Retain soft edges while removing translucent template haze.
            crop = alpha.point(lambda a: 0 if a < 34 else min(255, round((a - 34) * 255 / 221)))
            raw.putalpha(crop)
            raw = raw.crop(crop.getbbox())
            raw.save(HERE / 'art/sprites' / f'{name}.png')


@lru_cache(maxsize=90)
def sprite(name, height):
    im = asset(f'art/sprites/{name}.png')
    return im.resize((round(height * im.width / im.height), height), Image.Resampling.BICUBIC)


def pose(canvas, name, height, x, y, angle=0):
    im = sprite(name, height)
    if angle:
        im = im.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    OVER(canvas, im, (x - im.width / 2, y - im.height / 2))


def animation(kind, beat, p, time):
    im, d = layout('AI ILLUSTRATION  /  SCHEMATIC', time, True)
    if kind == 'heading':
        BADGE(d, 54, 452, 'TAGLIAFICO  /  THE SECOND HEADER', AMBER, 30)
        frame = 'gather' if p < .30 else 'header' if p < .70 else 'land'
        pose(im, frame, 560, 355 + 88 * p, 961 - 100 * math.sin(math.pi * p))
        roll = max(0, min(1, (p - .27) * 2.0))
        points = ((575, 901), (346, 508), (604, 596), (879, 772))
        track = [BASE['CURVE'](points, max(0, roll - .044 * i)) for i in range(10, -1, -1)]
        if roll:
            d.line(track, fill=CYAN, width=8)
        x, y = track[-1]
        pose(im, 'ball', 61, x, y, -270 * p)
    elif kind == 'interference':
        BADGE(d, 54, 452, 'WHAT THE REFEREE JUDGED', AMBER, 31)
        px, py = 475 + 96 * p, 943
        pose(im, 'keeper-reach' if p < .55 else 'keeper-blocked', 454, 725 - 34 * p, 917 + 31 * p)
        d.line((777, 713, 285, 1146), fill=CYAN, width=6)
        d.ellipse((273, 1134, 296, 1157), fill=CYAN)
        d.ellipse((758, 694, 795, 731), outline=CYAN, width=4)
        pose(im, 'tadic-braced' if p < .58 else 'tadic-step', 496, px, py)
        BADGE(d, 64, 1130, 'TADIĆ  /  OFFSIDE POSITION', RED, 25)
        if p > .23:
            BADGE(d, 568, 1169, 'COURTOIS  /  PLAY IMPACTED', CYAN, 25)
        d.line((115, 1079, 328 + round(60 * p), 987), fill=RED, width=5)
    else:
        BADGE(d, 54, 451, 'PITCHSIDE REVIEW  /  DAMIR SKOMINA', AMBER, 30)
        pose(im, 'monitor', 625, 537 - 14 * p, 838 - 26 * p)
        if p < .48:
            BADGE(d, 492, 1092, 'CHECKING INTERFERENCE', CYAN, 27)
        else:
            d.rounded_rectangle((124, 1091, 946, 1199), 9, fill=INK, outline=RED, width=4)
            TEXT(d, 179, 1104, 'GOAL DISALLOWED', 58, RED, 718)
    d.line((54, 1260, 54 + round(900 * p), 1260), fill=RED, width=4)
    footer(d, beat)
    return im


def main():
    cover = poster_cached()
    cover.save(HERE / 'poster.png')
    poster(2).save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    if '--poster' in sys.argv:
        return
    extract()
    render = BASE['render']
    render.__globals__.update(HERE=HERE, ART=ART, document_scene=document_scene,
                              motion_frame=motion_frame, animation=animation)
    render(cover)
    # The shared encoder still writes episode 025's historical filename.
    import json
    from tempfile import NamedTemporaryFile

    old = HERE / '025-edl.json'
    book = json.loads(old.read_text())
    for shot in book['shots']:
        if shot['visual'] == 'result':
            shot['source_type'] = 'score_graphic'
    with NamedTemporaryFile(mode='w', dir=HERE, delete=False) as handle:
        json.dump(book, handle, indent=2)
        handle.write('\n')
    Path(handle.name).replace(HERE / '162-edl.json')
    old.unlink()


if __name__ == '__main__':
    main()
