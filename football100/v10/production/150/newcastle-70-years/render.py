"""Give an original Newcastle street film a frame-locked vertical edit."""

from functools import lru_cache
import json
from math import ceil, sin, pi
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
MEDIA, OUT = HERE / 'media', HERE / 'export'
reference = runpy.run_path(str(PRODUCTION / '163/render.py'))
title, soft_background = reference['title'], reference['soft_background']
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
W, H, FPS = 1080, 1920, 24
SOURCE = 'fotofree-1080.webm'
ART = 'art/calendar.png'
GOLD, CREAM = '#ffd36e', '#fffdf8'
WINDOWS = [
    (0, None, 'Opening cover with real Isak, Burn and Cup photographs'),
    (10, 80.6, 'Alexander Isak and teammates on the first bus'),
    (83, 53.75, 'Fans raise their scarves as the team bus comes into view'),
    (149, 65.7, 'The winners’ bus comes past St James’ Park'),
    (204, 94.2, 'The winning squad waves from the back of the first bus'),
    (261, 38.8, 'Fans lift black-and-white scarves by the closed public road'),
    (316, 116.9, 'More members of the parade on the second open-top bus'),
    (382, 83.8, 'Isak’s section of the first bus passes the foreground'),
    (446, 62.23, 'Carabao Cup Winners appears on the bus front'),
    (485, 120.8, 'The second bus acknowledges supporters'),
    (550, 69.8, 'The first bus draws alongside the spectators'),
    (611, 88.0, 'Gordon, the flag and Howe on the first bus'),
    (671, 136.0, 'The bus drives away through the city centre'),
]
DISPLAY = [
    ('THIS BUS', 2), ('WAS', 1), ('70 YEARS', 2), ('IN THE MAKING', 3),
    ('NEWCASTLE’S', 1), ('FIRST MAJOR', 2), ('DOMESTIC TROPHY', 2), ('SINCE', 1), ('1955', 2),
    ('THE BOYHOOD FAN', 3), ('THEY LET GO', 3), ('AT 11', 2), ('PUT THEM AHEAD', 3), ('AT WEMBLEY', 2),
    ('DAN BURN', 2), ('A HEADER', 2), ('JUST BEFORE', 2), ('HALF-TIME', 1),
    ('THEN', 1), ('ALEXANDER ISAK', 2), ('MADE IT TWO', 3), ('IN THE', 2), ('52ND MINUTE', 2),
    ('LIVERPOOL', 1), ('GOT ONE BACK', 3), ('NEWCASTLE', 1), ('HELD ON', 2),
    ('13 DAYS LATER', 3), ('THE CUP', 2), ('CAME HOME', 2), ('AND THE STREETS', 3), ('TURNED', 1), ('BLACK AND WHITE', 3),
]
EMPHASIS = {'70 YEARS', '1955', 'AT 11', 'DAN BURN', 'ALEXANDER ISAK', '52ND MINUTE', 'HELD ON', 'BLACK AND WHITE'}


def read(name):
    return json.loads((HERE / name).read_text())


def fit(source, size):
    return ImageOps.fit(source, size, Image.Resampling.LANCZOS)


def background(panel, size=(W, H)):
    return Image.blend(soft_background(panel, size), Image.new('RGB', size, '#090e18'), .47)


@lru_cache(maxsize=3)
def photo(name):
    with Image.open(HERE / name) as image:
        return image.convert('RGB')


def burn(size):
    archive = photo('media/dan-burn-newcastle-2026.jpg')
    return fit(archive.crop((70, 38, 435, 451)), size)


def cup(size):
    event = photo('media/anthony-foster-same-day.jpg')
    return fit(event.crop((496, 265, 907, 450)), size)


def cover(scale):
    source = photo('qa/player-82.jpg')
    size = W * scale, H * scale
    hero = ImageEnhance.Brightness(source.crop((702, 205, 1320, 762))).enhance(1.09)
    out = background(source, size)
    draw = ImageDraw.Draw(out)

    def box(coords):
        return tuple(v * scale for v in coords)

    def words(text, x, y, font_size, max_width, colour=CREAM):
        title(draw, text, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    for left in (38, 89, 140):
        draw.polygon([box((left, 1534)), box((left + 11, 1534)), box((left + 222, 1890)), box((left + 211, 1890))], fill='#343b48')
    draw.rectangle(box((34, 152, 1045, 1018)), fill=GOLD)
    out.paste(fit(hero, (999 * scale, 854 * scale)), box((40, 158)))
    words('ALEXANDER ISAK', 270, 956, 36, 380)
    draw.rectangle(box((43, 1287, 686, 1570)), fill='#e8dfce')
    out.paste(cup((633 * scale, 273 * scale)), box((48, 1292)))
    draw.rectangle(box((710, 1287, 1031, 1570)), fill=GOLD)
    out.paste(burn((311 * scale, 273 * scale)), box((715, 1292)))
    words('70 YEARS', 531, 1128, 201, 990, GOLD)
    words('ONE CUP', 533, 1238, 100, 990)
    words('LIVERPOOL 1–2 NEWCASTLE', 365, 1624, 45, 645)
    words('DAN BURN', 869, 1604, 38, 305)
    words('2026 ARCHIVE', 869, 1652, 29, 305)
    words('2025 CARABAO CUP', 366, 1705, 43, 564, GOLD)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, box((372, 1790)), badge)
    return out


def moving_frames(start, count):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(start), '-i', str(MEDIA / SOURCE),
        '-an', '-vf', 'fps=24,scale=1080:608:flags=lanczos,format=rgb24', '-frames:v', str(count),
        '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    size = 1080 * 608 * 3
    for _ in range(count):
        pixels = ff.stdout.read(size)
        if len(pixels) != size:
            raise RuntimeError(f'Incomplete real camera window at {start}')
        shot = Image.frombytes('RGB', (1080, 608), pixels)
        frame = background(shot)
        frame.paste(shot, (0, 578))
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Decode failed at {start}')


@lru_cache(maxsize=1)
def calendar():
    with Image.open(HERE / ART) as source:
        art = source.convert('RGBA')
    alpha = art.getchannel('A')
    if alpha.getextrema()[0] != 0 or alpha.getextrema()[1] < 250:
        raise ValueError('Calendar artwork requires separate transparency')
    return ImageOps.contain(art.crop(alpha.getbbox()), (260, 182), Image.Resampling.LANCZOS)


def paint_calendar(frame, n, start, end):
    p = (n - start) / (end - start - 1)
    overlay = calendar().copy()
    text = ImageDraw.Draw(overlay)
    year = '1955' if p < .55 else '2025'
    title(text, year, int(overlay.width * .53), int(overlay.height * .44), 44, '#241c17', max_width=120, stroke=0)
    overlay = overlay.rotate(-12 + 19 * p, Image.Resampling.BICUBIC, expand=True)
    opacity = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    overlay.putalpha(overlay.getchannel('A').point(lambda alpha: round(opacity * alpha)))
    frame.paste(overlay, (775 - overlay.width // 2, int(1485 - 42 * sin(pi * p)) - overlay.height // 2), overlay)


def overlay_photo(frame, image, x, y, text=None):
    draw = ImageDraw.Draw(frame)
    draw.rounded_rectangle((x - 5, y - 5, x + image.width + 5, y + image.height + 5), radius=5, fill=GOLD)
    frame.paste(image, (x, y))
    if text:
        title(draw, text, x + image.width // 2, y + image.height + 42, 37, max_width=308, stroke=4)


def captions(alignment):
    cursor = 0
    cues = []
    for line, count in DISPLAY:
        tokens = alignment['words'][cursor:cursor + count]
        if len(tokens) != count or len({token['line'] for token in tokens}) != 1:
            raise ValueError(f'Spoken group mismatch at {line} near token {cursor}')
        cues.append((round(tokens[0]['s'] * FPS), round(tokens[-1]['e'] * FPS) + 3, line))
        cursor += count
    assert cursor == len(alignment['words'])
    return [(begin, min(end, cues[i + 1][0]) if i + 1 < len(cues) else end, line)
            for i, (begin, end, line) in enumerate(cues)]


def render():
    total = ceil(read('voice-beat-timing.json')['seconds'] * FPS)
    assert 28 * FPS <= total <= 36 * FPS
    cues = captions(read('voice-words.json'))
    art_in = next(begin for begin, _, line in cues if line == '70 YEARS')
    art = art_in, art_in + 23
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    photo_burn, photo_cup = burn((200, 202)), cup((398, 173))
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', '-movflags', '+faststart', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, start, context), (end, _, _) in zip(WINDOWS, [*WINDOWS[1:], (total, None, None)]):
        count = end - first
        assert 0 < count <= 84, (first, end)
        frames = moving_frames(start, count) if start is not None else None
        for n in range(first, end):
            frame = next(frames) if frames is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if 10 <= n < 82:
                title(ImageDraw.Draw(frame), 'NEWCASTLE PARADE · 29 MAR 2025', 518, 501, 44, max_width=942, stroke=5)
            if begin <= n < stop and frames is not None:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                title(ImageDraw.Draw(frame), words, 524, 1052, size, GOLD if highlight else CREAM, max_width=930)
            if 305 <= n < 354:
                overlay_photo(frame, photo_burn, 704, 1297, 'BURN · 2026 ARCHIVE')
            if 601 <= n < 645:
                overlay_photo(frame, photo_cup, 337, 1285)
            if art[0] <= n < art[1]:
                paint_calendar(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        edits.append(dict(first=first, end=end, camera=SOURCE if start is not None else None, source_in=start,
            source_out=None if start is None else round(start + count / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '150-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower-right outside original picture'),
        'photo_overlays': [dict(first=305, end=354, asset='dan-burn-newcastle-2026.jpg'),
                           dict(first=601, end=645, asset='anthony-foster-same-day.jpg')],
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
