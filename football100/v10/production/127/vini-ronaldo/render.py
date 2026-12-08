"""Edit Vinícius Júnior’s Madrid introduction with match-report fact graphics."""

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
CLUB = 'vini-official.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/one-touch.png'
GOLD, CREAM, PLUM = '#ffdb71', '#fffdf5', '#16152d'

# Every camera window is first-hand Real Madrid footage of the 20 July 2018 unveiling.
WINDOWS = [
    (0, None, None, 'Opening cover combines genuine 2018 Vinícius, Ronaldo and stadium audience'),
    (10, CLUB, 50.85, 'Ronaldo Nazário and Vinícius side by side on the Bernabéu pitch'),
    (51, CLUB, 69.64, 'Vinícius looks across the stadium and smiles'),
    (89, CLUB, 4.12, 'Vinícius walks through and poses at the club medical checkpoint in dark training gear'),
    (125, CLUB, 52.56, 'Ronaldo Nazário walks with his arm around Vinícius'),
    (155, CLUB, 11.87, 'Vinícius holds up the shirt with Florentino Pérez'),
    (200, CLUB, 43.20, 'Wide native pitch camera on unveiling day'),
    (233, CLUB, 45.50, 'Vinícius waves to the crowd in the white shirt'),
    (268, CLUB, 61.62, 'Vinícius juggles the ball as the stadium looks on'),
    (302, CLUB, 90.62, 'Actual 2018 supporters cheer as Vinícius walks toward them'),
    (330, CLUB, 142.10, 'Club camera shows a young Vinícius alongside the European Cups in 2018'),
    (351, CLUB, 118.35, 'Vinícius turns and applauds the fans at his unveiling'),
    (383, CLUB, 100.12, 'Vinícius speaks in a suit at the 2018 press conference'),
    (420, CLUB, 14.01, 'Personalised kit presented at the Bernabéu in 2018'),
    (447, CLUB, 111.05, '2018 archive back view, Vinícius applauds the stands'),
    (483, CLUB, 66.62, '2018 archive smiling close-up on unveiling day'),
    (518, CLUB, 116.63, '2018 archive pitch-side perspective on the applause'),
    (548, CLUB, 125.40, '2018 archive Vinícius speaks about joining Madrid'),
    (575, CLUB, 72.16, '2018 archive badge kiss during unveiling'),
    (612, CLUB, 94.05, '2018 archive Vinícius walks out to the supporters'),
    (649, CLUB, 109.50, '2018 archive Vinícius turns and lifts his hands to the stands'),
    (686, None, None, 'Genuine dated still of the team with its fourteenth European Cup the day after the 2022 final'),
]
DISPLAY = [
    ('RONALDO NAZÁRIO', 1), ('WELCOMED HIM', 2), ('TO MADRID', 2), ('VINÍCIUS', 1), ('WAS 18', 2),
    ('THE BRAZILIAN LEGEND', 3), ('PUT HIS ARM', 3), ('AROUND HIM', 2), ('AT THE BERNABÉU', 3),
    ('THEN THE TEENAGER', 3), ('STEPPED OUT', 2), ('IN WHITE', 2), ('JUGGLING A BALL', 3), ('IN FRONT OF', 3), ('THE FANS', 2),
    ('FOUR SEASONS LATER', 3), ('IT WAS A', 3), ('CHAMPIONS LEAGUE FINAL', 3), ('AGAINST LIVERPOOL', 2),
    ('VALVERDE DROVE', 2), ('THE BALL', 2), ('ACROSS GOAL', 2), ('VINÍCIUS ARRIVED', 2), ('AT THE', 2), ('FAR POST', 2),
    ('ONE TOUCH', 2), ('1–0', 2), ('IT WAS THE', 3), ('ONLY GOAL', 2), ('OF THE FINAL', 3),
    ('MADRID HAD THEIR', 3), ('14TH EUROPEAN CUP', 3),
]
EMPHASIS = {'RONALDO NAZÁRIO', 'VINÍCIUS', 'WAS 18', 'CHAMPIONS LEAGUE FINAL', 'AGAINST LIVERPOOL', 'FAR POST', 'ONE TOUCH', '1–0', 'ONLY GOAL', '14TH EUROPEAN CUP'}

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
    hero = photo('vini-cover.jpg').crop((80, 44, 1060, 1004)).point(lambda level: round(255 * (level / 255) ** 0.83))
    ron = photo('ronaldo-cover.jpg').crop((600, 90, 1040, 747))
    crowd = photo('crowd-cover.jpg')
    final = photo('vini-2022-celebration.jpg').crop((1960, 630, 4780, 3790))
    frame = backdrop(crowd, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 183), xy(1048, 118), xy(1048, 1170), xy(35, 1270)], fill='#453864')
    draw.polygon([xy(935, 455), xy(1079, 316), xy(1079, 1491), xy(947, 1294)], fill='#ac7d39')
    for i in range(10):
        draw.line([xy(825+i*20, 1072), xy(934+i*20, 1428)], '#f0ce84', width=3*scale)
    draw.rectangle((*xy(43, 141), *xy(655, 1143)), fill=GOLD)
    frame.paste(fitted(hero, 602, 992, scale, (.38, .20)), xy(48, 146))
    words('VINÍCIUS JR', 350, 1050, 94, 550)
    draw.rectangle((*xy(669, 141), *xy(1039, 685)), fill='#fff1bc')
    frame.paste(fitted(ron, 360, 534, scale, (.48, .06)), xy(674, 146))
    words('RONALDO NAZÁRIO', 853, 629, 69, 342)
    draw.rectangle((*xy(669, 704), *xy(1039, 1143)), fill='#fff1bc')
    frame.paste(fitted(final, 360, 429, scale), xy(674, 709))
    words('2022 CELEBRATION', 851, 1100, 52, 342)
    words('RONALDO WELCOMED HIM', 537, 1241, 112, 988)
    words('VINÍCIUS WON IT', 537, 1423, 153, 982, GOLD)
    words('59′  ·  MADRID 1–0 LIVERPOOL', 537, 1606, 82, 984, '#e6d6f4')
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame


def celebration():
    image = photo('vini-2022-celebration.jpg').resize((1080, 720), Image.Resampling.LANCZOS)
    frame = backdrop(image)
    frame.paste(image, (0, 471))
    draw = ImageDraw.Draw(frame)
    TITLE(draw, 'MADRID CELEBRATES · 29 MAY 2022', 530, 400, 47, max_width=918, stroke=5)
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
def football():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (248, 172), Image.Resampling.LANCZOS)


def animate_football(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = football().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    image.putalpha(image.getchannel('A').point(lambda value: round(value * alpha)))
    frame.paste(image, (821 - image.width // 2, int(1427 - 22 * sin(pi * phase)) - image.height // 2), image)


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
    art_in = next(begin for begin, _, line in cues if line == 'ONE TOUCH')
    art = art_in, art_in + 22
    proof_photo = celebration()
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
            frame = next(frames) if frames is not None else poster.copy() if first == 0 else proof_photo.copy()
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if 10 <= n < 62 or 323 <= n < 686:
                TITLE(ImageDraw.Draw(frame), 'BERNABÉU UNVEILING · JULY 2018', 531, 477, 45, max_width=880, stroke=5)
            if 383 <= n < 437:
                TITLE(ImageDraw.Draw(frame), '2022 FINAL   ·   MADRID 1–0 LIVERPOOL', 525, 1538, 88, GOLD, max_width=974)
            if 552 <= n < 612:
                TITLE(ImageDraw.Draw(frame), '59′', 530, 1703, 118, GOLD, max_width=440)
            if first != 0 and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                caption_y = 1246
                TITLE(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=935)
            if art[0] <= n < art[1]:
                animate_football(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '127-vini-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
