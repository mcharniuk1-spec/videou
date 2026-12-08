#!/usr/bin/env python3
"""Lay out two documentary archive photographs over an original illustration."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
INK = '#071323'
NAVY = '#102339'
PAPER = '#fff4df'
AMBER = '#ffc65a'
MUTED = '#d1dce8'
BARLOW = ROOT / 'v8/brand/Barlow.woff2'
INTER = ROOT / 'v8/brand/Inter.woff2'
BADGE = ROOT / 'brand/portrait/aboutfootball_corner_badge.png'
PLATE = OUT / '112-stadium-generated.png'
MADDISON = OUT / '112-maddison-archive-2024.jpg'
ROEFS = OUT / '112-roefs-archive-2026.jpg'
MADDISON_CROP = (265, 13, 1184, 1019)
ROEFS_CROP = (380, 15, 2250, 2450)


def compose(scale):
    with Image.open(PLATE) as source:
        canvas = ImageOps.fit(source.convert('RGB'), (1080 * scale, 1920 * scale), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(canvas)

    def px(values):
        return tuple(v * scale for v in values)

    def box(bounds, fill):
        draw.rectangle(px(bounds), fill=fill)

    def text(at, value, size, colour, *, display=False, weight=600, anchor='lt', width=None):
        while True:
            font = ImageFont.truetype(BARLOW if display else INTER, size * scale)
            if not display:
                font.set_variation_by_axes([weight, 0])
            if width is None or draw.textlength(value, font=font) <= width * scale:
                break
            size -= 1
        draw.text(px(at), value, font=font, anchor=anchor, fill=colour)
        glyph_box = draw.textbbox(px(at), value, font=font, anchor=anchor)
        assert 68 * scale <= glyph_box[0] < glyph_box[2] <= 1010 * scale
        assert 208 * scale <= glyph_box[1] < glyph_box[3] <= 1575 * scale

    def portrait(source, crop, x, y, width, height, subject, date, credit, lead=False):
        border = 4 if lead else 3
        footer = 111
        box((x-9, y-9, x+width+9, y+height+footer+9), INK)
        box((x-border, y-border, x+width+border, y+height+footer+border), AMBER if lead else '#92a9ba')
        with Image.open(source) as image:
            original = ImageOps.exif_transpose(image).convert('RGB')
            panel = ImageOps.fit(original.crop(crop), px((width, height)), Image.Resampling.LANCZOS)
        canvas.paste(panel, px((x, y)))
        box((x, y+height, x+width, y+height+footer), NAVY)
        text((x+15, y+height+11), subject, 47 if lead else 39, PAPER, display=True, width=width-29)
        text((x+15, y+height+57), date, 21, AMBER if lead else PAPER, width=width-28)
        text((x+15, y+height+82), credit, 19, MUTED, width=width-28)

    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize(px((254, 68)), Image.Resampling.LANCZOS)
    canvas.paste(badge, px((72, 218)), badge)
    box((745, 229, 998, 269), INK)
    text((983, 238), '29 NOV 2026', 25, PAPER, anchor='rt', width=229)
    box((76, 306, 991, 308), AMBER)
    text((71, 330), 'STRAIGHT FROM', 145, PAPER, display=True, width=923)
    text((71, 457), 'THE CORNER', 153, AMBER, display=True, width=919)
    portrait(MADDISON, MADDISON_CROP, 79, 605, 468, 489, 'JAMES MADDISON', 'ARCHIVE / 12 DEC 2024', 'JIM EASTON / CC0', lead=True)
    portrait(ROEFS, ROEFS_CROP, 569, 667, 287, 374, 'ROBIN ROEFS', 'ARCHIVE / 5 SEP 2026', 'TIMMY96 / CC0')

    box((76, 1241, 773, 1394), INK)
    box((76, 1241, 83, 1394), AMBER)
    text((99, 1255), '70′', 139, AMBER, display=True, width=179)
    text((278, 1277), '/', 78, AMBER, display=True, width=38)
    text((337, 1289), 'NO OTHER TOUCH', 56, PAPER, display=True, width=408)
    box((76, 1407, 773, 1483), INK)
    text((99, 1421), 'SUNDERLAND 0–2 TOTTENHAM', 58, PAPER, display=True, width=646)
    box((76, 1510, 419, 1547), INK)
    text((91, 1519), 'ILLUSTRATED STADIUM SETTING', 19, MUTED, width=312)
    return canvas


if __name__ == '__main__':
    exif = Image.Exif()
    exif[270] = (
        'About Football 112 editorial preview. James Maddison archive photo by Jim Easton, CC0, 12 December 2024, '
        'https://commons.wikimedia.org/wiki/File:Rangers_v_Tottenham_Hotspur_(James_Maddison).jpg. '
        'Robin Roefs archive photo by Timmy96, CC0, 5 September 2026, '
        'https://commons.wikimedia.org/wiki/File:Robin_Roefs_05092026_(9).jpg. Photos cropped and resized. '
        'Fictional stadium illustration made using OpenAI ImageGen.'
    )
    for scale in (1, 2):
        size = f'{1080 * scale}x{1920 * scale}'
        compose(scale).save(OUT / f'112-poster-{size}.jpg', quality=94, subsampling=0, optimize=True, exif=exif)
