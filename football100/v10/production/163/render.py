"""Cut the first-hand Paris street film around a dated World Cup story."""

from functools import lru_cache
from pathlib import Path
import json
import math
import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
MEDIA = HERE / 'media'
OUT = HERE / 'export'
QA = HERE / 'qa'
BADGE = HERE.parents[2] / 'brand/portrait/aboutfootball_corner_badge.png'
FPS = 24
W, H = 1080, 1920
FONT = '/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf'
GOLD = '#ffd053'
CREAM = '#fffefa'
SOURCE = 'ouda-paris-2018.mp4'
PHOTO = {
    'hero': 'mbappe-trophy.jpg',
    'team': 'france-winners.jpg',
    'bus': 'paris-team-bus.jpg',
}
SHOTS = [
    (0.0, 'cover', None), (.625, 'hero', None), (1.875, 'street', 9.40),
    (4.0, 'street', 24.00), (6.2, 'street', 37.10), (8.5, 'hero', None),
    (10.8, 'street', 57.60), (13.05, 'street', 76.50), (15.35, 'team', None),
    (17.7, 'street', 91.70), (20.05, 'street', 121.90), (23.25, 'bus', None),
    (25.92, 'street', 145.90), (28.48, 'street', 182.00),
]


def read(name):
    return json.loads((HERE / name).read_text())


@lru_cache(maxsize=30)
def font(size):
    return ImageFont.truetype(FONT, size)


def title(draw, line, x, y, size, colour=CREAM, max_width=920, stroke=None):
    f = font(size)
    if f.getlength(line) > max_width:
        size = int(size * max_width / f.getlength(line))
        f = font(size)
    ink = stroke if stroke is not None else max(4, round(size / 14))
    draw.text((x, y + max(2, round(size / 23))), line, font=f, anchor='mm',
              fill='#080e18', stroke_width=ink + 3, stroke_fill='#080e18')
    draw.text((x, y), line, font=f, anchor='mm', fill=colour, stroke_width=ink, stroke_fill='#0b1017')


@lru_cache(maxsize=8)
def photo(name):
    with Image.open(MEDIA / PHOTO[name]) as source:
        return ImageOps.exif_transpose(source).convert('RGB')


def soft_background(source, size=(W, H)):
    small = ImageOps.fit(source, (180, 320), Image.Resampling.BICUBIC)
    soft = small.filter(ImageFilter.GaussianBlur(14))
    return ImageEnhance.Brightness(soft).enhance(.57).resize(size, Image.Resampling.BICUBIC)


def cover(scale):
    w, h = W * scale, H * scale
    hero = photo('hero')
    out = soft_background(hero, (w, h))
    hero_width = 1010 * scale
    panel = hero.resize((hero_width, round(hero_width * hero.height / hero.width)), Image.Resampling.LANCZOS)
    out.paste(panel, ((w - hero_width) // 2, -10 * scale))
    group = photo('team')
    group = group.resize((w, round(w * group.height / group.width)), Image.Resampling.LANCZOS)
    fade = Image.new('L', group.size)
    fd = ImageDraw.Draw(fade)
    for y in range(group.height):
        opacity = min(255, round(255 * y / (135 * scale)))
        fd.line((0, y, w, y), fill=opacity)
    out.paste(group, (0, h - group.height), fade)
    d = ImageDraw.Draw(out)
    title(d, 'MBAPPÉ WAS', 526 * scale, 925 * scale, 119 * scale, max_width=940 * scale)
    title(d, '19', 533 * scale, 1085 * scale, 222 * scale, GOLD, max_width=900 * scale)
    title(d, 'PARIS ERUPTED', 526 * scale, 1239 * scale, 93 * scale, max_width=935 * scale)
    with Image.open(BADGE) as brand:
        mark = brand.convert('RGBA').resize((360 * scale, 96 * scale), Image.Resampling.LANCZOS)
    out.paste(mark, ((w - mark.width) // 2, 1756 * scale), mark)
    return out


def paint_photo(kind, position):
    subject = photo(kind)
    if kind == 'hero':
        # Keep the face and the trophy together as the still pushes in.
        zoom = 1.0 + .11 * position
        radius_w, radius_h = subject.width / zoom, subject.height / zoom
        left, top = (subject.width - radius_w) * .43, (subject.height - radius_h) * .29
        current = subject.transform(subject.size, Image.Transform.EXTENT,
            (left, top, left + radius_w, top + radius_h), Image.Resampling.BICUBIC)
        scene = soft_background(current)
        panel = current.resize((W, round(W * current.height / current.width)), Image.Resampling.BICUBIC)
        scene.paste(panel, (0, 146))
        return scene
    scene = soft_background(subject)
    panel = subject.resize((W, round(W * subject.height / subject.width)), Image.Resampling.LANCZOS)
    scene.paste(panel, (0, round((H - panel.height) / 2 + 34 - 68 * position)))
    if kind == 'bus':
        title(ImageDraw.Draw(scene), '16 JULY 2018', 535, 486, 48, max_width=600, stroke=4)
    return scene


def street_frames(start, count):
    inverse = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(MEDIA / SOURCE),
        '-an', '-vf', 'fps=24,scale=1080:608,format=rgb24', '-frames:v', str(count),
        '-f', 'rawvideo', '-']
    process = subprocess.Popen(inverse, stdout=subprocess.PIPE)
    stride = 1080 * 608 * 3
    for _ in range(count):
        data = process.stdout.read(stride)
        if len(data) != stride:
            raise RuntimeError(f'Incomplete original camera interval at {start}')
        panel = Image.frombytes('RGB', (1080, 608), data)
        scene = soft_background(panel)
        scene.paste(panel, (0, 656))
        yield scene
    process.stdout.close()
    if process.wait():
        raise RuntimeError(f'Original camera decode failed at {start}')


def caption_words(alignment):
    words = []
    items = alignment['words']
    i = 0
    while i < len(items):
        item = items[i]
        word = item['w'].strip(' ,.!?…').upper()
        end = item['e']
        if word == 'FOUR' and i + 1 < len(items) and items[i + 1]['w'].strip(' ,.!?…').upper() == 'TWO':
            i += 1
            word, end = '4–2', items[i]['e']
        word = {'NINETEEN': '19', 'SIXTY-FIFTH': '65TH', 'TWENTY': '20'}.get(word, word)
        words.append((round(item['s'] * FPS), round(end * FPS), word))
        i += 1
    return words


def render():
    alignment = read('voice-words.json')
    frames = math.ceil(read('voice-beat-timing.json')['seconds'] * FPS)
    assert 29 * FPS <= frames <= 34 * FPS
    captions = caption_words(alignment)
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    picture = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '18', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)

    edits = []
    current = 0
    for (time, kind, source_in), (next_time, _, _) in zip(SHOTS, [*SHOTS[1:], (frames / FPS, None, None)]):
        first, end = round(time * FPS), round(next_time * FPS)
        count = end - first
        moving = street_frames(source_in, count) if kind == 'street' else None
        for frame_num in range(first, end):
            frame = poster if kind == 'cover' else next(moving) if moving is not None else paint_photo(kind, (frame_num - first) / count)
            while current + 1 < len(captions) and captions[current + 1][0] <= frame_num:
                current += 1
            start, finish, line = captions[current]
            if kind != 'cover' and start <= frame_num < max(start + 3, finish + 2):
                peak = max(0, 1 - (frame_num - start) / 3)
                size = round(113 + 9 * peak)
                title(ImageDraw.Draw(frame), line, W // 2, 1018, size,
                      GOLD if line in ('19', '65TH', 'PELÉ', '4–2', '20') else CREAM)
            picture.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected original camera frame after selected interval')
        edits.append({'first': first, 'end': end, 'visual': kind,
            'camera': SOURCE if kind == 'street' else PHOTO.get(kind),
            'source_in': source_in, 'source_out': None if source_in is None else round(source_in + count / FPS, 6)})
        print(first, end, kind, flush=True)
    picture.stdin.close()
    if picture.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '163-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'shots': edits}, indent=2) + '\n')


if __name__ == '__main__':
    render()
