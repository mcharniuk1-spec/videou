#!/usr/bin/env python3
"""Assemble the 040 cover preview from independent illustration and photo layers."""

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
PHOTO = ROOT / "v9/art/inserts/067/wm/w02.jpg"
STADIUM = OUT / "040-stadium.png"
SOURCE_CROP = (1072, 386, 1690, 1184)
PHOTO_URL = "https://commons.wikimedia.org/wiki/File:Lamine_Yamal_in_2025.jpg"
LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"


def compose(scale):
    canvas = ImageOps.fit(Image.open(STADIUM).convert("RGB"), (1080 * scale, 1920 * scale))
    draw = ImageDraw.Draw(canvas)

    def px(box):
        return tuple(v * scale for v in box)

    def text(at, value, size, colour, *, display=False, anchor="lt", max_width=None):
        font = ImageFont.truetype(BARLOW if display else INTER, size * scale)
        if max_width:
            while draw.textlength(value, font=font) > max_width * scale:
                size -= 1
                font = ImageFont.truetype(BARLOW if display else INTER, size * scale)
        draw.text(px(at), value, fill=colour, font=font, anchor=anchor)

    def box(bounds, colour):
        draw.rectangle(px(bounds), fill=colour)

    def line(coords, colour, width=1):
        draw.line(px(coords), fill=colour, width=width * scale)

    brand = Image.open(BRAND).convert("RGBA").resize((266 * scale, 71 * scale), Image.Resampling.LANCZOS)
    canvas.paste(brand, px((67, 230)), brand)
    text((1004, 238), "3 NOV 2026", 24, PAPER, anchor="rt")
    text((1004, 276), "CHAMPIONS LEAGUE", 24, MUTED, anchor="rt")
    line((72, 321, 1004, 321), AMBER, 2)

    text((68, 355), "LAMINE YAMAL", 139, PAPER, display=True, max_width=936)
    text((69, 485), "STRUCK FIRST.", 127, AMBER, display=True, max_width=936)

    box((69, 643, 434, 1221), INK)
    box((69, 643, 75, 1221), AMBER)
    text((95, 681), "FULL TIME", 29, MUTED)
    text((95, 731), "3–0", 226, PAPER, display=True, max_width=313)
    text((97, 938), "BARCELONA", 47, PAPER, display=True, max_width=304)
    text((97, 997), "ASTON VILLA", 47, PAPER, display=True, max_width=304)
    line((97, 1073, 409, 1073), "#53647b", 1)
    text((98, 1098), "YAMAL 7′", 34, AMBER, display=True)
    text((98, 1152), "RAPHINHA 2 GOALS", 34, MUTED, display=True, max_width=301)

    box((438, 643, 1006, 1418), AMBER)
    portrait = Image.open(PHOTO).convert("RGB").crop(SOURCE_CROP)
    portrait = ImageOps.fit(portrait, (560 * scale, 705 * scale), Image.Resampling.LANCZOS)
    canvas.paste(portrait, px((442, 647)))
    box((442, 1352, 1002, 1414), NAVY)
    text((459, 1361), "SPAIN ARCHIVE • 4 SEP 2025", 23, PAPER, max_width=521)
    text((459, 1388), "BISO / WIKIMEDIA COMMONS / CC BY 4.0", 23, PAPER, max_width=521)
    box((642, 1432, 1003, 1473), INK)
    text((991, 1443), "AI STADIUM ILLUSTRATION", 23, PAPER, anchor="rt", max_width=324)
    return canvas


if __name__ == "__main__":
    small = compose(1)
    small.save(OUT / "040-poster.png", optimize=True)
    big = compose(2)
    exif = Image.Exif()
    exif[270] = ("About Football editorial preview. Spain archive portrait by Biso, 4 September 2025; "
                 f"crop and layout by About Football. Photo source: {PHOTO_URL} Licence: {LICENCE_URL} "
                 "Illustrated stadium generated with OpenAI ImageGen. Match: Barcelona 3-0 Aston Villa, 3 November 2026.")
    big.save(OUT / "040-poster-4k.jpg", quality=94, subsampling=0, optimize=True, exif=exif)
