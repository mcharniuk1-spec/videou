#!/usr/bin/env python3
"""Cut the Beijing documentary Short and compose the two still-poster sizes."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
MEDIA = HERE / 'media'
OUT = HERE / 'export'
WIDTH, HEIGHT, FPS = 1080, 1920, 24
ASPECT_SIZE = (1080, 608)
SCREEN = (WIDTH, HEIGHT)
SOURCE = MEDIA / 'cns-original-pVemUx1g6lg.mp4'
ART = HERE / 'art' / 'beijing-digital-gouache.png'
BRAND = HERE.parents[2] / 'brand' / 'portrait' / 'aboutfootball_corner_badge.png'
FONT_DIR = Path('/System/Library/Fonts/Supplemental')
PHOTOS = {
    'messi': ('messi-arg-mex-20221126.jpg', 'MESSI · QATAR 2022'),
    'ryan': ('mat-ryan-aus-usa-20260619.jpg', 'MAT RYAN · WORLD CUP 2026'),
}


@lru_cache(maxsize=128)
def font(size, italic=True):
    name = 'Arial Bold Italic.ttf' if italic else 'Arial Bold.ttf'
    return ImageFont.truetype(str(FONT_DIR / name), max(1, size))


def centred(draw, text, xy, size, fill='white', outline=7, limit=900, italic=True):
    face = font(size, italic)
    width = draw.textlength(text, font=face)
    if width > limit:
        face = font(int(size * limit / width), italic)
    x, y = xy
    if outline:
        draw.text((x+3, y+5), text, font=face, anchor='mm', fill='#11151c',
                  stroke_width=outline+2, stroke_fill='#11151c')
    draw.text((x, y), text, font=face, anchor='mm', fill=fill,
              stroke_width=outline, stroke_fill='#0b1017')


def cover():
    s = 2
    canvas = ImageOps.fit(Image.open(ART).convert('RGB'), (WIDTH*s, HEIGHT*s))
    canvas = ImageEnhance.Brightness(canvas).enhance(.58)
    main = Image.open(MEDIA / PHOTOS['messi'][0]).convert('RGB').crop((136, 14, 410, 450))
    keeper = Image.open(MEDIA / PHOTOS['ryan'][0]).convert('RGB').crop((145, 155, 2930, 3910))
    main = ImageOps.fit(main, (675*s, 1090*s), centering=(.5, .15))
    keeper = ImageOps.fit(keeper, (351*s, 503*s), centering=(.5, .2))
    canvas.paste(main, (74*s, 375*s))
    canvas.paste(keeper, (653*s, 634*s))
    d = ImageDraw.Draw(canvas)
    d.rectangle((652*s, 634*s, 1004*s, 1137*s), outline='#c4dbe8', width=3*s)
    centred(d, 'BEIJING, 2023', (540*s, 239*s), 52*s, outline=3*s, italic=False)
    centred(d, 'MESSI · 2022', (234*s, 1182*s), 25*s, outline=3*s, italic=False)
    centred(d, 'MAT RYAN · 2026', (822*s, 1167*s), 25*s, outline=3*s, italic=False)
    centred(d, 'MESSI SCORED', (540*s, 1387*s), 105*s, outline=8*s, limit=932*s)
    centred(d, '<2 MINUTES', (540*s, 1520*s), 134*s, fill='#ffdf86', outline=8*s, limit=960*s)
    logo = Image.open(BRAND).convert('RGBA')
    logo = ImageOps.contain(logo, (278*s, 96*s), Image.Resampling.LANCZOS)
    canvas.paste(logo, ((WIDTH*s-logo.width)//2, 1632*s), logo)
    canvas.save(OUT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    canvas.resize(SCREEN, Image.Resampling.LANCZOS).save(OUT / 'poster-1080x1920.png', compress_level=4)


@lru_cache(maxsize=12)
def backdrop(picture_bytes):
    small = Image.frombytes('RGB', ASPECT_SIZE, picture_bytes)
    small = ImageOps.fit(small, (135, 240), Image.Resampling.BILINEAR)
    small = ImageEnhance.Brightness(small.filter(ImageFilter.GaussianBlur(12))).enhance(.54)
    return small.resize(SCREEN, Image.Resampling.BILINEAR)


def crowd_images(start, count):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(SOURCE), '-an',
           '-vf', 'fps=24,scale=1080:608:flags=lanczos,setsar=1', '-frames:v', str(count),
           '-threads', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1']
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    frame_length = ASPECT_SIZE[0] * ASPECT_SIZE[1] * 3
    backing = None
    for _ in range(count):
        data = process.stdout.read(frame_length)
        if len(data) != frame_length:
            raise RuntimeError(f'The source at {start} ended early.')
        if backing is None:
            backing = backdrop(data)
        image = backing.copy()
        image.paste(Image.frombytes('RGB', ASPECT_SIZE, data), (0, 610))
        yield image
    process.stdout.close()
    if process.wait():
        raise RuntimeError(f'Could not decode the source at {start}.')


def archive_image(name, progress, opening):
    filename, date = PHOTOS[name]
    source = Image.open(MEDIA / filename).convert('RGB')
    if name == 'messi' and opening:
        source = source.crop((99, 2, 467, 665))
    if name == 'messi' and not opening:
        source = source.crop((48, 0, 498, 768))
    if name == 'ryan':
        source = source.crop((160, 1, 3210, 4620))
    width, height = source.size
    scale = .012 * progress
    source = source.crop((width*scale, height*scale, width*(1-scale), height*(1-scale)))
    image = ImageOps.fit(source, SCREEN, Image.Resampling.BICUBIC, centering=(.5, 0))
    d = ImageDraw.Draw(image)
    centred(d, date, (540, 1337), 27, outline=3, italic=False)
    return image


def diagram(progress):
    image = Image.new('RGB', SCREEN, '#1e322d')
    d = ImageDraw.Draw(image)
    light = '#c9dbce'
    d.rounded_rectangle((62, 507, 1018, 1377), radius=16, outline=light, width=4)
    d.rectangle((235, 507, 845, 891), outline=light, width=5)
    d.rectangle((414, 507, 666, 660), outline=light, width=5)
    d.line(((407, 506), (407, 477), (673, 477), (673, 506)), fill='white', width=8)
    d.arc((422, 790, 658, 986), start=0, end=180, fill=light, width=4)
    path = [(690*(1-t)**3 + 682*3*t*(1-t)**2 + 492*3*t*t*(1-t) + 451*t**3,
             1068*(1-t)**3 + 840*3*t*(1-t)**2 + 569*3*t*t*(1-t) + 501*t**3)
            for i in range(41) for t in (i / 40,)]
    shown = path[:max(2, round(7 + min(1.0, progress*1.6)*34))]
    d.line(shown, fill='#ffdc78', width=14, joint='curve')
    x, y = shown[-1]
    d.ellipse((x-17, y-17, x+17, y+17), fill='white', outline='#141c22', width=4)
    centred(d, 'SHOT DIAGRAM', (540, 1356), 30, outline=2, italic=False)
    return image


def captions(timings):
    accents = {
        'beijing', 'packed', 'stadium', 'messi', 'scored', 'hours', 'kick-off',
        'plaza', 'sea', 'argentina', 'shirts', 'world', 'champions', 'abroad',
        'qatar', 'enzo', 'outside', 'box', 'left-footed', 'curl', 'ryan',
        'fastest', 'career', 'goal', 'pezzella', 'two-nil', 'thousand',
        'friendly', 'home', 'game',
    }
    frames = []
    highlight = {'two': '<2 MINUTES', 'two-nil': '2–0', 'thousand': '50,000+'}
    for beat in timings:
        for word in beat['words']:
            original = word['word'].strip(' ,.!?’').lower()
            if original not in accents and not (original == 'two' and beat['id'] == 1):
                continue
            label = highlight.get(original, word['word'].strip(' ,.!?').upper())
            end = word['end']
            if original == 'two' and beat['id'] == 1:
                end = beat['end'] - .045
            frames.append((round(word['start']*FPS), max(round(end*FPS), round(word['start']*FPS)+4), label,
                           original in highlight))
    return frames


def render():
    beats = json.loads((HERE / 'beats.json').read_text())
    words = json.loads((HERE / '173-voice-timing.json').read_text())['beats']
    type_map = captions(words)
    starts = [item[0] for item in type_map]
    picture_count = beats[-1]['end']
    outfile = OUT / '173-master.mp4'
    scratch = OUT / '173-master.rendering.mp4'
    command = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', '1080x1920', '-r', '24', '-i', 'pipe:0', '-i', str(MEDIA / 'final-mix.wav'),
               '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-threads', '6',
               '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
               '-ar', '44100', '-b:a', '192k', '-movflags', '+faststart',
               '-t', f'{picture_count/FPS:.6f}', str(scratch)]
    OUT.mkdir(exist_ok=True)
    animation = HERE / 'frames' / 'shot-diagram'
    animation.mkdir(parents=True, exist_ok=True)
    writer = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for span in beats:
            first, final, kind = span['start'], span['end'], span['image']
            count = final - first
            if kind == 'crowd':
                images = crowd_images(span['source'], count)
            elif kind == 'diagram':
                images = (diagram(index / count) for index in range(count))
            else:
                images = (archive_image(kind, index / count, first < 100) for index in range(count))
            for number, image in enumerate(images, start=first):
                if kind == 'diagram':
                    image.save(animation / f'{number-first+1:04d}.png', compress_level=2)
                idx = bisect_right(starts, number) - 1
                if idx >= 0:
                    start, end, label, is_number = type_map[idx]
                    if start <= number < end:
                        pop = .93 + .07 * min(1.0, (number - start) / 3)
                        centred(ImageDraw.Draw(image), label, (540, 957), round(118*pop),
                                fill='#ffdb74' if is_number else 'white', outline=8)
                writer.stdin.write(image.tobytes())
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError('The video encoder failed.')
    finally:
        if writer.poll() is None:
            writer.terminate()
            writer.wait()
    scratch.replace(outfile)


def main():
    cover()
    render()
    text = (HERE / '173.srt').read_text().upper()
    (OUT / '173-en-GB.srt').write_text(text)


if __name__ == '__main__':
    main()
