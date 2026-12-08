#!/usr/bin/env python3
"""Render 029's poster and labelled picture layouts, with source layers kept separate."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLATE = HERE / 'art/wembley-plate.png'
ORBITRON = HERE / 'fonts/Orbitron.ttf'
RAJDHANI = HERE / 'fonts/Rajdhani-Bold.ttf'
BADGE = ROOT / 'brand/portrait/aboutfootball_corner_badge.png'
PAPER = '#fff4ea'
AMBER = '#ffc247'
CYAN = '#68eafa'
MUTED = '#bbd7e5'
DARK = '#061223'
MID = '#13283f'

ARCHIVES = {
    'kane-ghana.jpg': ('HARRY KANE', 'ARCHIVE  /  ENGLAND–GHANA  /  23 JUN 2026', (.49, .88)),
    'shilton-derby.png': ('PETER SHILTON', 'ARCHIVE  /  PRIDE PARK  /  20 DEC 2008', (.50, .40)),
    'wembley.jpg': ('WEMBLEY STADIUM', 'ARCHIVE  /  WEMBLEY EXTERIOR  /  25 AUG 2024', (.50, .36)),
    'rogers-ghana.jpg': ('MORGAN ROGERS', 'ARCHIVE  /  ENGLAND–GHANA  /  23 JUN 2026', (.50, .36)),
    'sucic-portugal.jpg': ('PETAR SUČIĆ', 'ARCHIVE  /  CROATIA–PORTUGAL  /  2 JUL 2026', (.50, .37)),
    'kane-panama-a.jpg': ('HARRY KANE', 'ARCHIVE  /  ENGLAND–PANAMA  /  27 JUN 2026', (.50, .10)),
    'kane-panama-b.jpg': ('HARRY KANE', 'ARCHIVE  /  ENGLAND–PANAMA  /  27 JUN 2026', (.50, .33)),
}


@lru_cache(maxsize=60)
def font(size, display):
    f = ImageFont.truetype(ORBITRON if display else RAJDHANI, size)
    if display:
        f.set_variation_by_axes([860])
    return f


@lru_cache(maxsize=2)
def background(scale):
    with Image.open(PLATE) as source:
        base = ImageOps.fit(source.convert('RGB'), (1080*scale, 1920*scale), Image.Resampling.LANCZOS)
    return Image.blend(base, Image.new('RGB', base.size, DARK), .18)


def p(size, scale):
    return tuple(s * scale for s in size)


def text(draw, at, words, size, colour, *, scale=1, display=False, width=900, anchor='lt'):
    while True:
        f = font(size*scale, display)
        if draw.textlength(words, font=f) <= width*scale:
            break
        size -= 1
    at = p(at, scale)
    inside = draw.textbbox(at, words, font=f, anchor=anchor)
    assert 52*scale <= inside[0] and inside[2] <= 1024*scale, (words, inside)
    assert 224*scale <= inside[1] and inside[3] <= 1600*scale, (words, inside)
    draw.text(at, words, fill=colour, font=f, anchor=anchor)


def photo(base, name, bounds, *, scale=1, focus=None, crop=None):
    x, y, w, h = bounds
    with Image.open(HERE / 'archive' / name) as source:
        original = ImageOps.exif_transpose(source).convert('RGB')
        if crop:
            original = original.crop(crop)
        rendered = ImageOps.fit(original, p((w, h), scale), Image.Resampling.LANCZOS, centering=focus or ARCHIVES[name][2])
        base.paste(rendered, p((x, y), scale))


def box(draw, bounds, c, scale=1):
    draw.rectangle(p(bounds, scale), fill=c)


def line(draw, y, scale=1):
    box(draw, (73, y, 1007, y+3), CYAN, scale)
    box(draw, (73, y, 277, y+3), AMBER, scale)


def badge(base, scale):
    with Image.open(BADGE) as logo:
        resized = logo.convert('RGBA').resize(p((255, 68), scale), Image.Resampling.LANCZOS)
    base.paste(resized, p((70, 231), scale), resized)


def poster(scale):
    base = background(scale).copy()
    draw = ImageDraw.Draw(base)
    badge(base, scale)
    text(draw, (1004, 250), '12 NOV 2026  /  WEMBLEY', 30, MUTED, scale=scale, anchor='rt')
    line(draw, 314, scale)
    text(draw, (72, 350), 'KANE PASSES', 106, PAPER, scale=scale, display=True)
    text(draw, (70, 478), 'SHILTON', 143, AMBER, scale=scale, display=True)
    use_panama = (HERE / 'archive/kane-panama-a.jpg').is_file()
    entries = [
        ('kane-panama-a.jpg' if use_panama else 'kane-ghana.jpg', (77, 641, 527, 522), 'HARRY KANE', 'ARCHIVE  /  JUN 2026', AMBER),
        ('shilton-derby.png', (633, 706, 360, 457), 'PETER SHILTON', 'ARCHIVE  /  DEC 2008', CYAN),
    ]
    for name, bounds, subject, date, colour in entries:
        x,y,w,h = bounds
        box(draw, (x-4,y-4,x+w+4,y+h+89), colour, scale)
        source_region = (1420, 590, 3930, 3080) if name=='kane-ghana.jpg' else None
        photo(base, name, bounds, scale=scale, crop=source_region)
        box(draw, (x,y+h,x+w,y+h+85), MID, scale)
        text(draw, (x+12,y+h+10), subject, 38, PAPER, width=w-24, scale=scale, display=True)
        text(draw, (x+13,y+h+51), date, 28, colour, width=w-24, scale=scale)
    box(draw, (76, 1270, 993, 1394), DARK, scale)
    text(draw, (94, 1285), '125 TO 126', 88, AMBER, scale=scale, display=True, width=869)
    text(draw, (82, 1416), "ENGLAND 2–1 CROATIA  /  WINNER 64'", 39, PAPER, scale=scale)
    text(draw, (82, 1477), 'ILLUSTRATED STADIUM SETTING', 27, MUTED, scale=scale)
    return base


def titles(draw, shot):
    small = shot.get('eyebrow', 'ENGLAND  •  NATIONS LEAGUE')
    text(draw, (77, 237), small, 34, CYAN)
    line(draw, 302)
    overlay = shot['overlay'].replace('→', 'TO').replace('′', "'")
    detail = shot['detail'].replace('→', 'TO').replace('′', "'")
    text(draw, (76, 339), overlay, 102, PAPER, display=True, width=929)
    text(draw, (77, 496), detail, 40, AMBER, width=927)


def photo_frame(name, shot, part):
    base = background(1).copy()
    draw = ImageDraw.Draw(base)
    titles(draw, shot)
    bounds = (78, 585, 918, 712)
    crop = None
    if name == 'kane-ghana.jpg':
        crop = (1490, 620, 4140, 2676) if part%2 else (1120, 500, 4210, 2897)
    if name == 'wembley.jpg' and part%2:
        crop = (120, 0, 4745, 2770)
    box(draw, (72, 579, 1002, 1303), CYAN if part%2 else AMBER)
    photo(base, name, bounds, crop=crop)
    subject, credit, _ = ARCHIVES[name]
    box(draw, (77, 1297, 998, 1400), DARK)
    text(draw, (94, 1310), subject, 38, PAPER)
    text(draw, (94, 1361), credit, 31, MUTED)
    return base


def illustration(cell, shot):
    base = background(1).copy()
    draw = ImageDraw.Draw(base)
    titles(draw, shot)
    art = ImageOps.fit(cell, (918, 732), Image.Resampling.LANCZOS)
    box(draw, (72, 579, 1002, 1323), CYAN)
    base.paste(art, (78, 585))
    box(draw, (77, 1319, 998, 1400), DARK)
    text(draw, (94, 1343), 'AI ILLUSTRATION  /  EXPLANATORY INSERT', 31, MUTED)
    return base


if __name__ == '__main__':
    exif = Image.Exif()
    exif[270] = ('Harry Kane archive: Bryan Berlin / WikiPortraits, CC BY-SA 4.0. Peter Shilton archive: Nicholas Graham Hodder / Joebloggsy, CC BY-SA 3.0. See archive/credits.json for exact files. Photos cropped and resized. Illustrated stadium by OpenAI ImageGen.')
    for scale in (1, 2):
        poster(scale).save(HERE/'export'/f'poster-{1080*scale}x{1920*scale}.jpg', quality=94, subsampling=0, optimize=True, exif=exif)
