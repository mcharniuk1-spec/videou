"""Make a vertical documentary edit of TribunaRola’s public street camera."""

from functools import lru_cache
import json
from math import ceil, pi, sin
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
OUT = HERE / 'export'
SOURCE = 'tribunarola-exterior.mp4'
SOURCE_OFFSET = 7
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/first-ticket.png'
GOLD, CREAM, BLUE = '#ffdb46', '#fffdf1', '#10294e'

# First frames and offsets into the downloaded public-street portion.
WINDOWS = [
    (0, None, 'Opening cover: actual pre-final vlog, crowd and dated Paredes portrait'),
    (10, 4.1, 'Flags rise through coloured smoke in Barranquilla'),
    (50, 27.1, 'The first-time reporter walks beside the crowd'),
    (92, 12.6, 'The crowd presses forward through smoke'),
    (147, 33.2, 'The vlog reporter turns as fans in Boca colours pass'),
    (204, 7.3, 'Flags thrust above phones in the crowd'),
    (249, 30.0, 'Vloggers keep walking into the match-day atmosphere'),
    (297, 15.6, 'Boca flags in the widening crowd'),
    (344, 36.3, 'Reporter turns towards the lens in daylight'),
    (395, 18.4, 'Flag colours rise in the crowd as the second goal is described'),
    (443, 39.0, 'Vlog reporter addresses the camera'),
    (499, 21.3, 'Fans raise their flags from the middle of the crowd'),
    (556, 42.0, 'Real reporter closes the approach shot'),
    (609, 24.2, 'Wide flags and smoke with the source’s transition excluded'),
    (650, 2.0, 'Flags and phones from the first new exterior angle'),
]
DISPLAY = [
    ('TWO COLOMBIAN FANS', 3), ('WENT TO THEIR', 3), ('FIRST BOCA GAME', 3),
    ('BOCA HAD WAITED', 3), ('18 YEARS', 2), ('FOR THIS', 2),
    ('THEY CAME TO', 3), ('BARRANQUILLA', 1), ('FOR THE', 2), ('SUDAMERICANA FINAL', 2),
    ('SANTIAGO ASCACÍBAR', 2), ('STRUCK FIRST', 2), ('AGAINST ATLÉTICO MINEIRO', 3),
    ('MIGUEL MERENTIEL', 2), ('MADE IT TWO', 3), ('AFTER THE BREAK', 3),
    ('2–0', 2), ('LEANDRO PAREDES', 2), ('CAPTAINED BOCA', 2), ('TO A THIRD', 3), ('SUDAMERICANA', 1),
    ('THE FANS', 2), ('HAD BEEN SINGING', 3), ('BEFORE KICK-OFF', 2),
    ('NOW THEY HAD', 3), ('AN INTERNATIONAL TROPHY', 3), ('AGAIN', 1),
]
EMPHASIS = {'FIRST BOCA GAME', '18 YEARS', 'SUDAMERICANA FINAL', '2–0', 'SUDAMERICANA', 'AGAIN'}


def load(name):
    return json.loads((HERE / name).read_text())


def backdrop(photo, size=(W, H)):
    return Image.blend(SOFT_BACKGROUND(photo, size), Image.new('RGB', size, BLUE), .40)


@lru_cache(maxsize=4)
def photo(name):
    with Image.open(HERE / 'media' / name) as original:
        return original.convert('RGB')


def fitted(picture, width, height, scale, center=(.5, .5)):
    return ImageOps.fit(picture, (width * scale, height * scale), Image.Resampling.LANCZOS, centering=center)


def cover(scale):
    crowd = photo('crowd-cover.jpg')
    reporter = photo('reporter-cover.jpg')
    second_reporter = photo('second-reporter-cover.jpg')
    player = photo('paredes-july.jpg')
    frame = backdrop(crowd, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 122), xy(1048, 77), xy(1048, 1026), xy(35, 1031)], fill='#d4a924')
    for i in range(9):
        draw.line([xy(923-i*18, 1040), xy(1056-i*16, 1361)], '#aa8c26', width=3*scale)
    hero = fitted(reporter.crop((295, 15, 1510, 1040)), 745, 831, scale, (.53, .42))
    frame.paste(hero, xy(40, 126))
    draw.rectangle((*xy(43, 864), *xy(691, 978)), fill='#0b2045')
    words('BARRANQUILLA', 332, 919, 55, 609)
    draw.rectangle((*xy(698, 126), *xy(1028, 382)), fill=GOLD)
    frame.paste(fitted(second_reporter.crop((1390, 292, 1920, 755)), 320, 246, scale, (.5, .88)), xy(703, 131))
    draw.rectangle((*xy(698, 400), *xy(1028, 939)), fill='#ffdb46')
    player = fitted(player.crop((112, 62, 825, 919)), 320, 455, scale, (.5, .27))
    frame.paste(player, xy(703, 405))
    draw.rectangle((*xy(703, 849), *xy(1023, 961)), fill='#0b2045')
    words('LEANDRO PAREDES', 863, 884, 37, 311)
    words('JULY 2026 ARCHIVE', 863, 932, 26, 309, GOLD)
    words('THEIR FIRST GAME', 529, 1055, 120, 990)
    words('18-YEAR WAIT ENDS', 529, 1182, 126, 990, GOLD)
    draw.rectangle((*xy(40, 1285), *xy(1041, 1705)), fill='#f8ca36')
    frame.paste(fitted(crowd, 991, 409, scale, (.50, .54)), xy(45, 1290))
    words('BOCA 2–0 ATLÉTICO MINEIRO', 532, 1640, 67, 962)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame


def motion(start, count):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(start), '-i', str(HERE / 'media' / SOURCE),
        '-an', '-vf', 'fps=24,scale=1080:608:flags=lanczos,format=rgb24', '-frames:v', str(count), '-f', 'rawvideo', '-'],
        stdout=subprocess.PIPE)
    frame_size = 1080 * 608 * 3
    for _ in range(count):
        pixels = ff.stdout.read(frame_size)
        if len(pixels) != frame_size:
            raise RuntimeError(f'Incomplete real camera window at {start}')
        image = Image.frombytes('RGB', (1080, 608), pixels)
        frame = backdrop(image)
        frame.paste(image, (0, 545))
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Decode failed at {start}')


@lru_cache(maxsize=1)
def ticket():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema() == (0, 255)
    return ImageOps.contain(item.crop(mask.getbbox()), (276, 170), Image.Resampling.LANCZOS)


def animate_ticket(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = ticket().rotate(-17 + 23 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    image.putalpha(image.getchannel('A').point(lambda value: round(value * alpha)))
    frame.paste(image, (821 - image.width // 2, int(1415 - 45 * sin(pi * phase)) - image.height // 2), image)


def nationality(frame):
    d = ImageDraw.Draw(frame)
    for left, colours in ((780, ('#f9d44f', '#103f9e', '#e34b47')), (924, ('#77b6ed', '#fbf7e7', '#77b6ed'))):
        d.rounded_rectangle((left, 1330, left + 110, 1422), radius=9, fill='#081628', outline=GOLD, width=3)
        for i, colour in enumerate(colours):
            d.rectangle((left + 9, 1341 + i * 23, left + 101, 1364 + i * 23), fill=colour)
    d.ellipse((970, 1370, 986, 1386), fill='#efae2f')


def captions(alignment):
    cues, cursor = [], 0
    for line, count in DISPLAY:
        tokens = alignment['words'][cursor:cursor + count]
        if len(tokens) != count or len({token['line'] for token in tokens}) != 1:
            raise ValueError(f'Spoken group mismatch at {line} near token {cursor}: {tokens}')
        cues.append((round(tokens[0]['s'] * FPS), round(tokens[-1]['e'] * FPS) + 3, line))
        cursor += count
    assert cursor == len(alignment['words']), (cursor, len(alignment['words']))
    return [(begin, min(end, cues[i + 1][0]) if i + 1 < len(cues) else min(end, frames_total()), line)
            for i, (begin, end, line) in enumerate(cues)]


def frames_total():
    return ceil(load('voice-beat-timing.json')['seconds'] * FPS)


def render():
    total = frames_total()
    assert 28 * FPS <= total <= 36 * FPS, total
    schedule = [window for window in WINDOWS if window[0] < total]
    cues = captions(load('voice-words.json'))
    art_in = next(begin for begin, _, line in cues if line == 'FIRST BOCA GAME')
    art = art_in, art_in + 21
    national_in = next(begin for begin, _, line in cues if line == 'BARRANQUILLA')
    flag = national_in, national_in + 17
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920',
        '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-threads', '5', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, start, context), (end, _, _) in zip(schedule, [*schedule[1:], (total, None, None)]):
        count = end - first
        assert 0 < count <= 84, (first, end)
        frames = motion(start, count) if start is not None else None
        for n in range(first, end):
            frame = next(frames) if frames is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if 10 <= n < 72:
                TITLE(ImageDraw.Draw(frame), 'BARRANQUILLA · BEFORE THE FINAL', 530, 486, 46, max_width=936, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                TITLE(ImageDraw.Draw(frame), words, 524, 1041, size, GOLD if highlight else CREAM, max_width=942)
            if art[0] <= n < art[1]:
                animate_ticket(frame, n, *art)
            if flag[0] <= n < flag[1]:
                nationality(frame)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=SOURCE if start is not None else None, source_in=start, source_out=end_source,
            live_in=None if start is None else SOURCE_OFFSET + start,
            live_out=None if start is None else SOURCE_OFFSET + end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '159-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='outside original camera rectangle'),
        'graphic_overlay': dict(first=flag[0], end=flag[1], asset='Colombia and Argentina flag illustrations'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
