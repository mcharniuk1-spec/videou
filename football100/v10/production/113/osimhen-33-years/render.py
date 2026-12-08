"""Edit two Naples municipality street cameras around the 2023 league title."""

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
TOWN, AFTER = 'M6xoEZqLG_M.mp4', 'rj32i8XpgtE.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/scarf-and-ball.png'
GOLD, CREAM, PLUM = '#8ceaff', '#fffdf2', '#071d36'

# First-hand moving street coverage only. No match feed, sports bars, city screens or wall art.
WINDOWS = [
    (0, None, None, 'Opening cover: actual 2023 Napoli-era Osimhen and a portrait of Maradona dated 1989'),
    (10, TOWN, 89.08, 'Napoli fans raise their arms in a packed street'),
    (52, TOWN, 6.03, 'Fan lifts a blue scarf by the shopfront'),
    (91, TOWN, 108.95, 'Street-level close angle on flag-waving fans amid smoke'),
    (128, TOWN, 9.12, 'Blue-lit street and a municipal vehicle at night'),
    (165, TOWN, 44.80, 'Fans raise their flags from the road'),
    (200, TOWN, 25.95, 'High angle over the crowd moving through the street'),
    (235, TOWN, 16.02, 'Jubilant supporters walk through the city'),
    (266, TOWN, 41.50, 'Side angle through a group of adult fans carrying flags'),
    (305, AFTER, 7.31, 'Second city dispatch: supporters hold up their phones among the red flares'),
    (342, TOWN, 96.26, 'Fireworks appear over the city as supporters cheer'),
    (378, TOWN, 46.32, 'Close flags and scarves lifted over the crowd'),
    (414, TOWN, 19.33, 'Wide street crowd beneath green lights and fireworks'),
    (452, TOWN, 69.35, 'Celebrants enter a street with waving blue banners'),
    (490, TOWN, 73.61, 'Another street crowd cheers and walks past the photographer'),
    (526, TOWN, 61.35, 'Adult people dance together in the street'),
    (569, TOWN, 71.16, 'Blue-and-white flags sweep past camera'),
    (604, TOWN, 92.15, 'A supporter holds an oversized flag as the crowd dances'),
    (638, TOWN, 127.65, 'Final look up at real celebratory fireworks'),
]
DISPLAY = [
    ('ONE', 1), ('VICTOR OSIMHEN', 2), ('GOAL', 1), ('33 YEARS', 3), ('OF WAITING', 2), ('OVER', 1),
    ('NAPOLI WERE', 2), ('A GOAL DOWN', 3), ('IN UDINE', 2), ('A POINT', 2), ('WOULD MAKE THEM', 3), ('CHAMPIONS', 1),
    ('IN THE', 2), ('52′', 3), ('OSIMHEN HIT', 2), ('THE EQUALISER', 2), ('1–1', 2),
    ('THE TITLE', 2), ('WAS THEIRS', 2), ('THEIR FIRST', 2), ('SINCE 1990', 3), ('WHEN DIEGO MARADONA', 3), ('PLAYED FOR NAPOLI', 3),
    ('BACK IN NAPLES', 3), ('PEOPLE DANCED', 2), ('IN THE STREETS', 3), ('FLAGS FILLED', 2), ('THE SQUARES', 2),
    ('AND LOOK', 2), ('AT THAT SKY', 3),
]
EMPHASIS = {'VICTOR OSIMHEN', '33 YEARS', 'A GOAL DOWN', 'CHAMPIONS', '52′', '1–1', 'SINCE 1990', 'PEOPLE DANCED', 'AT THAT SKY'}


def load(name):
    return json.loads((HERE / name).read_text())


def backdrop(photo, size=(W, H)):
    return Image.blend(SOFT_BACKGROUND(photo, size), Image.new('RGB', size, PLUM), .40)


@lru_cache(maxsize=4)
def photo(name):
    with Image.open(HERE / 'media' / name) as original:
        return original.convert('RGB')


def fitted(picture, width, height, scale, center=(.5, .5)):
    return ImageOps.fit(picture, (width * scale, height * scale), Image.Resampling.LANCZOS, centering=center)


def cover(scale):
    hero = photo('osimhen-napoli.png').crop((289, 41, 813, 850))
    diego = photo('maradona-1989.jpg').crop((52, 200, 257, 505))
    crowd = photo('crowd-cover.jpg')
    frame = backdrop(crowd, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 202), xy(1048, 118), xy(1048, 1130), xy(35, 1233)], fill='#134d81')
    draw.polygon([xy(790, 76), xy(1079, 146), xy(1079, 1374), xy(938, 1274)], fill='#186ba8')
    for i in range(10):
        draw.line([xy(845+i*18, 1100), xy(942+i*18, 1320)], '#63caf2', width=3*scale)
    draw.rectangle((*xy(43, 141), *xy(652, 1139)), fill=GOLD)
    frame.paste(fitted(hero, 599, 988, scale, (.50, .33)), xy(48, 146))
    draw.rectangle((*xy(666, 141), *xy(1039, 759)), fill='#cff4ff')
    frame.paste(fitted(diego, 363, 608, scale, (.50, .12)), xy(671, 146))
    draw.rectangle((*xy(671, 702), *xy(1034, 754)), fill='#102132')
    words('MARADONA · 1989', 853, 727, 41, 345)
    draw.rectangle((*xy(666, 779), *xy(1039, 1139)), fill='#cff4ff')
    frame.paste(fitted(crowd, 363, 350, scale, (.40, .52)), xy(671, 784))
    words('VICTOR OSIMHEN', 340, 1072, 75, 574)
    words('ONE GOAL', 537, 1252, 148, 982)
    words('33 YEARS', 537, 1415, 176, 982, GOLD)
    words('UDINESE 1–1 NAPOLI', 537, 1594, 88, 925, '#b8e4ff')
    words('4 MAY 2023', 537, 1690, 54, 925)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame


def motion(camera, start, count):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(start), '-i', str(HERE / 'media' / camera),
        '-an', '-vf', 'fps=24,scale=1080:608:flags=lanczos,format=rgb24', '-frames:v', str(count), '-f', 'rawvideo', '-'],
        stdout=subprocess.PIPE)
    frame_size = 1080 * 608 * 3
    for _ in range(count):
        pixels = ff.stdout.read(frame_size)
        if len(pixels) != frame_size:
            raise RuntimeError(f'Incomplete real camera window at {start}')
        image = Image.frombytes('RGB', (1080, 608), pixels)
        frame = backdrop(image)
        frame.paste(image, (0, 540))
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Decode failed at {start}')


@lru_cache(maxsize=1)
def scarf():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (248, 172), Image.Resampling.LANCZOS)


def animate_scarf(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = scarf().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    image.putalpha(image.getchannel('A').point(lambda value: round(value * alpha)))
    frame.paste(image, (821 - image.width // 2, int(344 - 38 * sin(pi * phase)) - image.height // 2), image)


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
    art_in = next(begin for begin, _, line in cues if line == '33 YEARS')
    art = art_in, art_in + 21
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920',
        '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-threads', '5', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, camera, start, context), (end, _, _, _) in zip(schedule, [*schedule[1:], (total, None, None, None)]):
        count = end - first
        assert 0 < count <= 84, (first, end)
        frames = motion(camera, start, count) if camera else None
        for n in range(first, end):
            frame = next(frames) if frames is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if 10 <= n < 50:
                TITLE(ImageDraw.Draw(frame), 'NAPLES · 4 MAY 2023', 531, 477, 48, max_width=880, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                caption_y = 1246
                TITLE(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=935)
            if art[0] <= n < art[1]:
                animate_scarf(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '113-osimhen-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='upper right over continuing original motion, clear of native caption and logo'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
