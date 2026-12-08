"""Frame the July source accurately and tell the separate November Golden Boy story."""

from functools import lru_cache
import json
import math
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / '025/render.py'))
OVER, SHADE, MARK, TEXT, BADGE = (BASE[k] for k in ('OVER', 'SHADE', 'MARK', 'TEXT', 'BADGE'))
W, H, FPS = 1080, 1920, 24
SIZE = W, H
INK, WHITE, CYAN, COPPER, GOLD = '#091221', '#fdfbf4', '#63eff5', '#f17b58', '#ffc64a'
ART = {'defending', 'ballotcount', 'defenders'}
PHOTOS = {
    'cubarsi': ('PAU CUBARSÍ', '19 JUL 2026', (.5, .15)),
    'cubarsi-award': ('FIFA BEST YOUNG PLAYER', '19 JUL 2026', (.5, .08)),
    'de-ligt': ('MATTHIJS DE LIGT', '23 OCT 2019', (.54, .12)),
    'yamal': ('LAMINE YAMAL', '19 JUL 2026', (.50, .14)),
}
# Keep the entire 854×480 source rectangle at a nearly exact 16:9 size.
BOX = 44, 616, 996, 560


@lru_cache(maxsize=30)
def asset(name):
    with Image.open(HERE / name) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


@lru_cache(maxsize=4)
def back(size):
    canvas = ImageOps.fit(asset('art/stadium.png'), size, Image.Resampling.LANCZOS)
    OVER(canvas, SHADE(size, 222, 243, 47), (0, 0))
    return canvas


@lru_cache(maxsize=22)
def portrait(key, size):
    source = asset('media/' + key + '.jpg')
    if key == 'de-ligt':
        source = source.crop((168, 0, 558, 497))
    if key == 'yamal':
        # The real 2026 final portrait has the face left of the photo centre.
        w, h = source.size
        source = source.crop((round(w*.24), 0, round(w*.68), round(h*.84)))
    return ImageOps.fit(source, size, Image.Resampling.LANCZOS, centering=PHOTOS[key][2])


def tile(canvas, x, y, w, h, key, colour, scale=1, custom=None, zoom=1):
    im = portrait(key, (w, h)).copy()
    if zoom > 1:
        cw, ch = w / zoom, h / zoom
        left, top = (w - cw) / 2, (h - ch) * .28
        im = im.transform((w, h), Image.Transform.EXTENT, (left, top, left + cw, top + ch),
                          Image.Resampling.BICUBIC)
    OVER(im, SHADE((w, h), 0, 233, 0), (0, 0))
    OVER(canvas, im, (x, y))
    d = ImageDraw.Draw(canvas)
    s = lambda a: round(a * scale)
    d.rectangle((x, y, x + w, y + h), outline=colour, width=s(3))
    TEXT(d, x + s(12), y + h - s(81), PHOTOS[key][0], s(26), WHITE, w - s(24))
    line = custom or PHOTOS[key][1] + '  /  PHOTO'
    TEXT(d, x + s(12), y + h - s(39), line, s(22), colour, w - s(24), True)


def poster(scale):
    s = lambda a: round(a * scale)
    im = back((s(W), s(H))).copy()
    d = ImageDraw.Draw(im)
    MARK(im, s(55), s(175), s(74), s(32))
    TEXT(d, s(54), s(262), '09 NOV 2026  /  TUTTOSPORT GOLDEN BOY', s(37), CYAN, s(899), True)
    TEXT(d, s(49), s(337), '475 / 500.', s(142), GOLD, s(907))
    TEXT(d, s(49), s(500), 'A CENTRE-BACK.', s(80), WHITE, s(901))
    tile(im, s(54), s(638), s(483), s(663), 'cubarsi', GOLD, scale)
    tile(im, s(561), s(638), s(400), s(325), 'de-ligt', COPPER, scale)
    tile(im, s(561), s(976), s(400), s(325), 'yamal', CYAN, scale)
    d.rounded_rectangle((s(54), s(1345), s(963), s(1468)), s(9), fill=INK, outline=COPPER, width=s(3))
    TEXT(d, s(73), s(1365), '2', s(76), GOLD, s(120))
    TEXT(d, s(150), s(1380), 'DEFENDERS HAVE WON GOLDEN BOY', s(37), WHITE, s(775), True)
    TEXT(d, s(54), s(1505), '2018 DE LIGT  /  2026 CUBARSÍ', s(37), CYAN, s(890), True)
    return im.convert('RGB')


def layout(kind, time, november=False):
    im = back(SIZE).copy()
    d = ImageDraw.Draw(im)
    MARK(im, 52, 181, 68, 31)
    TEXT(d, 52, 254, 'NOVEMBER  /  GOLDEN BOY' if november else 'JULY  /  FIFA WORLD CUP',
         36, GOLD if november else CYAN, 906, True)
    BADGE(d, 54, 313, kind, CYAN, 26)
    d.line((54, 398, 954, 398), fill='#573d50', width=2)
    d.line((54, 398, 54 + round(900 * min(time / 46.55, 1)), 398), fill=COPPER, width=4)
    return im, d


def footer(d, beat):
    d.rectangle((0, 1314, W, H), fill=INK)
    d.line((54, 1341, 954, 1341), fill=CYAN, width=3)
    TEXT(d, 53, 1374, beat['headline'], 58, WHITE, 920)
    TEXT(d, 54, 1463, beat['detail'], 31, GOLD, 916, True)


@lru_cache(maxsize=1)
def cover():
    return poster(1)


def document_scene(kind, beat, p, time):
    if kind == 'cover':
        return cover().convert('RGBA')
    if kind == 'photo-intro':
        im, d = layout('TUTTOSPORT RESULT  /  09 NOV 2026', time, True)
        eased = p * p * (3 - 2 * p)
        tile(im, 54, 493, 592, 755, 'cubarsi', GOLD, zoom=1 + .21 * eased)
        d.rounded_rectangle((668, 493, 959, 1248), 11, fill=INK, outline=COPPER, width=3)
        TEXT(d, 689, 570, 'JURY POINTS', 35, CYAN, 246, True)
        TEXT(d, 686, 697, '475', 122, GOLD, 244)
        TEXT(d, 689, 847, 'OUT OF 500', 40, WHITE, 246, True)
        d.rectangle((692, 936, 930, 960), fill='#26354e')
        d.rectangle((692, 936, 692 + round(238 * .95 * eased), 960), fill=GOLD)
        TEXT(d, 689, 1019, '95% OF MAX', 36, CYAN, 246, True)
        footer(d, {'headline': 'A CENTRE-BACK.', 'detail': beat['detail']})
        return im
    if kind == 'vote':
        im, d = layout('TUTTOSPORT VOTING RESULT  /  09 NOV 2026', time, True)
        d.rounded_rectangle((55, 474, 959, 1172), 14, fill=INK, outline=COPPER, width=4)
        TEXT(d, 80, 532, '475', 188, GOLD, 482)
        TEXT(d, 546, 613, '/ 500', 91, WHITE, 331)
        d.rectangle((85, 816, 919, 856), fill='#26354e')
        d.rectangle((85, 816, 85 + round(834 * .95), 856), fill=GOLD)
        TEXT(d, 85, 911, '95% OF AVAILABLE POINTS', 43, CYAN, 812, True)
        TEXT(d, 85, 1031, '50 JOURNALISTS', 45, WHITE, 796, True)
    elif kind in ('pair', 'club'):
        im, d = layout('GOLDEN BOY WINNERS  /  DATED FILE PHOTOS', time, True)
        secondary = 'de-ligt' if kind == 'pair' else 'yamal'
        tile(im, 54, 456, 442, 716, 'cubarsi', GOLD)
        tile(im, 521, 456, 440, 716, secondary, CYAN)
        TEXT(d, 55, 1214, 'CUBARSÍ 2026 / DE LIGT 2018' if kind == 'pair' else 'CUBARSÍ 2026 / YAMAL 2024',
             42, GOLD, 905, True)
    else:
        im, d = layout('FIFA WORLD CUP ARCHIVE PHOTO  /  19 JUL 2026', time)
        tile(im, 211, 454, 620, 809, 'cubarsi-award' if kind == 'awardphoto' else 'cubarsi', GOLD)
    footer(d, beat)
    return im


def motion_frame(source, beat, time, label):
    im, d = layout('REAL WORLD CUP CEREMONY  /  19 JUL 2026', time)
    x, y, w, h = BOX
    d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=CYAN, width=3)
    OVER(im, source, (x, y))
    BADGE(d, 54, 511, label, GOLD, 32)
    TEXT(d, 54, 1215, 'WHITE HOUSE CAMERA  /  EAST RUTHERFORD', 34, CYAN, 900, True)
    footer(d, beat)
    return im


def extract():
    mappings = {
        'cubarsi': {
            'stance': ((3, 31, 401, 995), None),
            'block': ((412, 178, 1137, 995), (1101, 0, 1536, 813)),
            'turn': ((1101, 34, 1535, 930), (0, 813, 1145, 1024)),
        },
        'ball': {'ball': (None, None)},
        'ballot': {'ballot': (None, None)},
        'shield': {'shield': (None, None)},
    }
    for key, names in mappings.items():
        sheet = asset(f'art/{key}.png')
        for name, (box, exclude) in names.items():
            raw = sheet.copy()
            alpha = raw.getchannel('A')
            if exclude:
                ImageDraw.Draw(alpha).rectangle(exclude, fill=0)
            raw.putalpha(alpha)
            im = raw.crop(box) if box else raw
            alpha = im.getchannel('A').point(lambda a: 0 if a < 29 else min(255, round((a - 29) * 255 / 226)))
            im.putalpha(alpha)
            im.crop(alpha.getbbox()).save(HERE / 'art/sprites' / f'{name}.png')


@lru_cache(maxsize=95)
def sprite(name, height):
    im = asset(f'art/sprites/{name}.png')
    return im.resize((round(height * im.width / im.height), height), Image.Resampling.BICUBIC)


def pose(canvas, name, height, x, y, angle=0):
    im = sprite(name, height)
    if angle:
        im = im.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    OVER(canvas, im, (x - im.width / 2, y - im.height / 2))


def animation(kind, beat, p, time):
    im, d = layout('AI ILLUSTRATION  /  ANALYSIS', time, kind != 'defending')
    if kind == 'defending':
        BADGE(d, 54, 459, 'ILLUSTRATED DEFENDING MOVEMENT', GOLD, 31)
        frame = 'stance' if p < .33 else 'block' if p < .69 else 'turn'
        pose(im, frame, 560, 400 + 120 * p, 961 - 33 * math.sin(math.pi * p))
        x = 225 + 384 * min(1, p * 1.65) + 52 * max(0, p-.53)
        y = 1162 - 85 * min(1, p * 1.52) - 62 * max(0, p-.56)
        d.line((max(135, x - 116), y + 23, x, y), fill=CYAN, width=6)
        pose(im, 'ball', 61, x, y, -401 * p)
        TEXT(d, 727, 814, '8', 120, GOLD, 236)
        TEXT(d, 728, 967, 'STARTS', 39, CYAN, 215, True)
    elif kind == 'ballotcount':
        BADGE(d, 54, 455, 'TUTTOSPORT  /  JURY POINTS', GOLD, 31)
        pose(im, 'ballot', 463, 744, 960 - round(69 * math.sin(math.pi * p)))
        fraction = .95 * min(1, max(0, (p-.10)/.60))
        score = round(500 * fraction)
        TEXT(d, 72, 627, str(score).rjust(3, '0'), 124, GOLD, 470)
        TEXT(d, 75, 792, 'OF 500 POINTS', 45, WHITE, 399, True)
        d.rectangle((75, 1026, 510, 1060), fill='#24334e')
        d.rectangle((75, 1026, 75 + round(435 * fraction), 1060), fill=GOLD)
        if p > .76:
            TEXT(d, 76, 1104, '95% OF MAXIMUM', 37, CYAN, 470, True)
    else:
        BADGE(d, 54, 455, 'GOLDEN BOY  /  DEFENDERS', GOLD, 30)
        pose(im, 'shield', 503, 535, 916 - round(37 * math.sin(math.pi * p)))
        TEXT(d, 63, 726, '2018', 67, GOLD, 298)
        TEXT(d, 64, 835, 'DE LIGT', 46, CYAN, 305, True)
        if p > .29:
            TEXT(d, 737, 726, '2026', 67, GOLD, 296)
            TEXT(d, 737, 835, 'CUBARSÍ', 44, CYAN, 285, True)
    d.line((54, 1272, 54 + round(900 * p), 1272), fill=COPPER, width=5)
    footer(d, beat)
    return im


def main():
    cover().save(HERE / 'poster.png')
    poster(2).save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    extract()
    render = BASE['render']
    render.__globals__.update(HERE=HERE, ART=ART, document_scene=document_scene,
                              motion_frame=motion_frame, animation=animation, SOURCE_BOX=BOX)
    render(cover())
    old = HERE / '025-edl.json'
    book = json.loads(old.read_text())
    for shot in book['shots']:
        if shot['visual'] == 'vote':
            shot['source_type'] = 'vote_graphic'
    out = HERE / '081-edl.json'
    out.write_text(json.dumps(book, indent=2) + '\n')
    old.unlink()


if __name__ == '__main__':
    main()
