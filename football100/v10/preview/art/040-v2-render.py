#!/usr/bin/env python3
"""Lay out the 040 two-player poster without altering documentary photo pixels."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
NAVY = "#0d1b32"
INK = "#070f20"
AMBER = "#ffc247"
PAPER = "#fff4de"
MUTED = "#d8dfe9"
BARLOW = ROOT / "v8/brand/Barlow.woff2"
INTER = ROOT / "v8/brand/Inter.woff2"
BRAND = ROOT / "brand/portrait/aboutfootball_corner_badge.png"
STADIUM = OUT / "040-stadium.png"
YAMAL = ROOT / "v9/art/inserts/067/wm/w02.jpg"
RAPHINHA = OUT / "040-raphinha-original.jpg"
YAMAL_URL = "https://commons.wikimedia.org/wiki/File:Lamine_Yamal_in_2025.jpg"
RAPHINHA_URL = "https://commons.wikimedia.org/wiki/File:Raphinha_Brazil_V_Morocco_13_June_2026-151.jpg"
RAPHINHA_LICENCE = "https://creativecommons.org/licenses/by-sa/4.0/"
YAMAL_CROP = (1040, 378, 1742, 1146)
RAPHINHA_CROP = (1235, 463, 2485, 1920)


def portrait(source, crop, size):
    with Image.open(source) as image:
        return ImageOps.fit(image.convert("RGB").crop(crop), size, Image.Resampling.LANCZOS)


def compose(scale):
    with Image.open(STADIUM) as stadium:
        canvas = ImageOps.fit(stadium.convert("RGB"), (1080 * scale, 1920 * scale))
    draw = ImageDraw.Draw(canvas)

    def px(box):
        return tuple(v * scale for v in box)

    def text(at, value, size, colour, *, display=False, anchor="lt", max_width=None):
        font_path = BARLOW if display else INTER
        font = ImageFont.truetype(font_path, size * scale)
        if max_width:
            while draw.textlength(value, font=font) > max_width * scale:
                size -= 1
                font = ImageFont.truetype(font_path, size * scale)
        draw.text(px(at), value, fill=colour, font=font, anchor=anchor)

    def box(bounds, colour):
        draw.rectangle(px(bounds), fill=colour)

    def line(coords, colour, width=1):
        draw.line(px(coords), fill=colour, width=width * scale)

    with Image.open(BRAND) as badge_source:
        badge = badge_source.convert("RGBA").resize(px((266, 71)), Image.Resampling.LANCZOS)
    canvas.paste(badge, px((67, 230)), badge)
    text((1004, 246), "3 NOV 2026", 28, PAPER, anchor="rt")
    line((72, 320, 1004, 320), AMBER, 2)
    text((69, 355), "VILLA HADN’T TRAILED.", 113, PAPER, display=True, max_width=936)
    text((69, 469), "THEN CAME YAMAL.", 126, AMBER, display=True, max_width=936)
    text((73, 590), "CHAMPIONS LEAGUE • 2026/27", 30, MUTED)

    box((72, 647, 593, 1297), AMBER)
    box((610, 647, 1005, 1297), AMBER)
    yamal = portrait(YAMAL, YAMAL_CROP, px((513, 461)))
    raphinha = portrait(RAPHINHA, RAPHINHA_CROP, px((387, 461)))
    canvas.paste(yamal, px((76, 651)))
    canvas.paste(raphinha, px((614, 651)))
    box((76, 1112, 589, 1293), INK)
    box((614, 1112, 1001, 1293), INK)
    text((94, 1132), "LAMINE YAMAL", 52, PAPER, display=True, max_width=392)
    text((572, 1132), "7′", 53, AMBER, display=True, anchor="rt")
    text((629, 1132), "RAPHINHA", 52, PAPER, display=True, max_width=203)
    text((987, 1140), "52′ / 64′", 40, AMBER, display=True, anchor="rt", max_width=146)
    line((94, 1196, 572, 1196), "#53647b")
    line((629, 1196, 987, 1196), "#53647b")
    text((94, 1210), "SPAIN ARCHIVE • 4 SEP 2025", 25, PAPER, max_width=475)
    text((94, 1244), "BISO / COMMONS / CC BY 4.0", 22, MUTED, max_width=475)
    text((629, 1210), "BRAZIL ARCHIVE • 13 JUN 2026", 25, PAPER, max_width=358)
    text((629, 1241), "BRYAN BERLIN / WIKIPORTRAITS", 21, MUTED, max_width=358)
    text((629, 1268), "COMMONS / CC BY-SA 4.0", 19, MUTED, max_width=358)

    box((463, 1320, 1005, 1497), INK)
    box((463, 1320, 470, 1497), AMBER)
    text((493, 1341), "3–0", 156, PAPER, display=True, max_width=233)
    text((729, 1347), "BARCELONA", 46, PAPER, display=True, max_width=256)
    text((729, 1400), "ASTON VILLA", 46, PAPER, display=True, max_width=256)
    text((730, 1455), "FULL TIME", 21, AMBER)
    box((641, 1510, 1005, 1550), INK)
    text((989, 1520), "AI STADIUM ILLUSTRATION", 23, PAPER, anchor="rt", max_width=331)
    return canvas, raphinha


if __name__ == "__main__":
    small, _ = compose(1)
    small.save(OUT / "040-v2-poster-1080x1920.png", optimize=True)
    big, adapted_photo = compose(2)
    exif = Image.Exif()
    exif[270] = (
        '040 cover preview. Left: Biso, Spain archive photo dated 2025-09-04, CC BY 4.0, '
        f'{YAMAL_URL}. Right: Bryan Berlin / WikiPortraits, Brazil archive photo dated 2026-06-13, '
        f'CC BY-SA 4.0, {RAPHINHA_URL}. Photographs cropped and rescaled. The Raphinha panel crop is released '
        f'under CC BY-SA 4.0, {RAPHINHA_LICENCE}. The illustrated stadium is made with OpenAI ImageGen.'
    )
    big.save(OUT / "040-v2-poster-2160x3840.jpg", quality=94, subsampling=0, optimize=True, exif=exif)
    photo_exif = Image.Exif()
    photo_exif[270] = (
        'Raphinha during Brazil v Morocco, 13 June 2026. Bryan Berlin / WikiPortraits. '
        f'About Football cropped and scaled this derivative photo panel. CC BY-SA 4.0, {RAPHINHA_LICENCE}. '
        f'Source {RAPHINHA_URL}.'
    )
    adapted_photo.save(OUT / "040-v2-raphinha-panel.png", optimize=True, exif=photo_exif)
