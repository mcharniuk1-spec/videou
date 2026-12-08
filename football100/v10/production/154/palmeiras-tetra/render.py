"""Give the Palmeiras homecoming camera a frame-locked vertical edit."""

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
ART = 'art/prediction-phone.png'
GOLD, CREAM = '#ffe175', '#fdfbf4'
WINDOWS = [
    (0, None, None, 'Opening cover with genuine Sosa and Gómez photo panels and the real trophy'),
    (10, 5530, 7.3, 'Ramón Sosa beside the trophy in the white bucket hat'),
    (71, 5409, .3, 'Fans raise their flags from the street'),
    (111, 5861, 6.7, 'Wide view from the wet public street'),
    (150, 5581, .0, 'Squad and trophy on the decorated truck'),
    (197, 5861, 12.5, 'Street flag reveals the footballers and truck'),
    (253, 5530, 17.1, 'Champions and the Libertadores trophy in changing light'),
    (297, 5581, 11.6, 'Palmeiras medal winners gather with the cup'),
    (347, 5803, 5.1, 'Team celebrates on the truck as the crowd cheers'),
    (388, 5861, 15.1, 'Close flags and the team behind them'),
    (440, 4625, 5.6, 'Green and white fireworks over the street'),
    (509, 5409, 6.2, 'The same camera holds on the late-night fans'),
    (548, 780, 9.0, 'Supporters keep their umbrellas up waiting for the team'),
    (586, 6009, 6.9, 'Moving celebration from fans’ eye level'),
    (628, 5530, 38.7, 'Players take turns with the physical Libertadores trophy'),
]
DISPLAY = [
    ('RAMÓN SOSA', 2), ('SAYS HIS DAD', 3), ('TOLD HIM', 2), ('HE’D SCORE', 2),
    ('HIS PARENTS', 2), ('WERE WATCHING', 2), ('BACK IN PARAGUAY', 3),
    ('HE DIDN’T', 2), ('EVEN KNOW', 2), ('HE’D START', 2), ('THE FINAL', 2),
    ('6 MINUTES', 2), ('AFTER THE BREAK', 3), ('JHON ARIAS', 2), ('FLICKED ON', 2),
    ('A HEADER', 2), ('SOSA FINISHED', 2), ('1–0', 1), ('AGAINST ESTUDIANTES', 2),
    ('ONE YEAR AFTER', 3), ('LOSING THE FINAL', 3), ('PALMEIRAS HAD', 2), ('A FOURTH LIBERTADORES', 3),
    ('BACK IN', 2), ('SÃO PAULO', 2), ('FANS WAITED', 2), ('THROUGH THE RAIN', 3),
    ('BEFORE SUNRISE', 2), ('THE TEAM', 2), ('BROUGHT THEM', 2), ('THE CUP', 2),
]
EMPHASIS = {'HE’D SCORE', 'RAMÓN SOSA', '6 MINUTES', 'SOSA FINISHED', '1–0', 'A FOURTH LIBERTADORES', 'THE CUP'}


def read(name):
    return json.loads((HERE / name).read_text())


def fit(source, size):
    return ImageOps.fit(source, size, Image.Resampling.LANCZOS)


def background(panel, size=(W, H)):
    return Image.blend(soft_background(panel, size), Image.new('RGB', size, '#001d16'), .47)


@lru_cache(maxsize=3)
def photo(name):
    with Image.open(HERE / name) as image:
        return image.convert('RGB')


def sosa(size):
    return fit(photo('media/ramon-sosa-apr26.jpg').crop((63, 24, 921, 932)), size)


def captain(size):
    return fit(photo('media/gustavo-gomez-may26.jpg').crop((227, 42, 700, 603)), size)


def trophy(size):
    return fit(photo('media/sosa-with-cup.jpg').crop((45, 196, 1246, 735)), size)


def cover(scale):
    street = photo('media/sosa-with-cup.jpg')
    size = W * scale, H * scale
    out = background(street, size)
    draw = ImageDraw.Draw(out)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        title(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    for offset in range(0, 185, 26):
        draw.line([xy(986-offset, 1510), xy(534-offset, 1862)], '#2b775a', width=3*scale)
    draw.polygon([xy(24, 164), xy(1048, 118), xy(1048, 1033), xy(24, 1033)], fill='#298c5e')
    out.paste(sosa((805 * scale, 786 * scale)), xy(35, 185))
    draw.rectangle((*xy(43, 865), *xy(717, 1018)), fill='#062e22')
    words('RAMÓN SOSA', 309, 916, 59, 550)
    words('APR 2026 ARCHIVE', 309, 975, 34, 550, GOLD)
    draw.rectangle((*xy(704, 651), *xy(1031, 1002)), fill=GOLD)
    out.paste(captain((317 * scale, 341 * scale)), xy(709, 656))
    words('GUSTAVO GÓMEZ', 865, 1036, 36, 333)
    words('MAY 2026 ARCHIVE', 865, 1082, 27, 337)
    words('DAD CALLED IT', 524, 1196, 143, 990, GOLD)
    words('PALMEIRAS 1–0 ESTUDIANTES', 524, 1306, 63, 984)
    draw.rectangle((*xy(43, 1387), *xy(1030, 1733)), fill='#46a273')
    out.paste(trophy((977 * scale, 336 * scale)), xy(48, 1392))
    words('FOURTH LIBERTADORES', 524, 1688, 54, 930)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, xy(372, 1790), badge)
    return out


def moving_frames(camera, start, count):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(start), '-i', str(MEDIA / camera),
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
def phone():
    with Image.open(HERE / ART) as source:
        art = source.convert('RGBA')
    mask = art.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(art.crop(mask.getbbox()), (212, 219), Image.Resampling.LANCZOS)


def paint_phone(frame, n, start, end):
    position = (n - start) / (end - start - 1)
    item = phone().rotate(-8 + 14 * sin(position * 5 * pi) * (1 - position),
                          Image.Resampling.BICUBIC, expand=True)
    opacity = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    item.putalpha(item.getchannel('A').point(lambda alpha: round(opacity * alpha)))
    frame.paste(item, (864 - item.width // 2, int(1458 - 37 * sin(pi * position)) - item.height // 2), item)


def overlay_photo(frame, image):
    draw = ImageDraw.Draw(frame)
    draw.rounded_rectangle((76, 1260, 320, 1491), radius=5, fill=GOLD)
    frame.paste(image, (81, 1265))
    title(draw, 'SOSA · APR 2026', 198, 1528, 37, max_width=300, stroke=4)


def supporter_icon(frame):
    draw = ImageDraw.Draw(frame)
    draw.rounded_rectangle((785, 1365, 946, 1480), radius=13, fill='#081c14', outline='#ffdd74', width=3)
    x0, x1 = 801, 930
    draw.rectangle((x0, 1381, x1, 1408), fill='#d74340')
    draw.rectangle((x0, 1409, x1, 1435), fill='#fffdf2')
    draw.rectangle((x0, 1436, x1, 1463), fill='#21498e')
    draw.ellipse((859, 1416, 871, 1428), outline='#263f37', width=2)
    draw.regular_polygon((865, 1422, 4), 5, fill='#deb946')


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
    art_in = next(begin for begin, _, line in cues if line == 'SAYS HIS DAD')
    art = art_in, art_in + 22
    flag_in = next(begin for begin, _, line in cues if line == 'BACK IN PARAGUAY')
    flag = flag_in, flag_in + 18
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    photo_sosa = sosa((234, 221))
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', '-movflags', '+faststart', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, origin, start, context), (end, _, _, _) in zip(WINDOWS, [*WINDOWS[1:], (total, None, None, None)]):
        count = end - first
        assert 0 < count <= 84, (first, end)
        camera = f'street-{origin:04d}.mp4' if origin is not None else None
        frames = moving_frames(camera, start, count) if camera else None
        for n in range(first, end):
            frame = next(frames) if frames is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if 10 <= n < 59:
                title(ImageDraw.Draw(frame), 'SÃO PAULO · 29 NOV 2026', 518, 501, 44, max_width=942, stroke=5)
            if begin <= n < stop and frames is not None:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                title(ImageDraw.Draw(frame), words, 524, 1052, size, GOLD if highlight else CREAM, max_width=930)
            if 10 <= n < 86:
                overlay_photo(frame, photo_sosa)
            if art[0] <= n < art[1]:
                paint_phone(frame, n, *art)
            if flag[0] <= n < flag[1]:
                supporter_icon(frame)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, live_in=None if start is None else round(origin + start, 6),
            source_out=None if start is None else round(start + count / FPS, 6),
            live_out=None if start is None else round(origin + start + count / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '154-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower-right outside original picture'),
        'graphic_overlay': dict(first=flag[0], end=flag[1], asset='original polygon Paraguay flag artwork'),
        'photo_overlays': [dict(first=10, end=86, asset='ramon-sosa-apr26.jpg')],
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
