"""Edit independently filmed Berlin street footage around the 2014 World Cup final."""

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
LUISEN, MOABIT, NIGHT = 'InHPDMAjgEI.mp4', 'g4gphKer0NA.mp4', 'vQoPe6cRhxE.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/volley-boot.png'
GOLD, CREAM, PLUM = '#ffdb71', '#fffdf5', '#221821'

# Public-street angles. The two daylight originals are 15 July and the night original is 13 July.
WINDOWS = [
    (0, None, None, 'Opening cover: actual final photos of Götze and Schürrle'),
    (10, LUISEN, 146.26, '15 July: visibly close world champions waving from the truck on Luisenstraße'),
    (52, MOABIT, 243.30, '15 July: family and adult crowds along the public Moabit road just before the truck passes'),
    (88, LUISEN, 208.40, '15 July: team reacts to people leaning and waving by the Luisenstraße bus'),
    (121, MOABIT, 230.92, '15 July: parade escort passes a different public roadside audience'),
    (155, LUISEN, 116.60, '15 July: a front view of the parade bus through the city canyon'),
    (196, MOABIT, 253.18, '15 July: two sides of the street with the bus still approaching'),
    (228, LUISEN, 131.80, '15 July: supporters lift more cameras as the bus nears'),
    (253, MOABIT, 280.40, '15 July: stadium-free moment where the front of the bus passes supporters on an open road'),
    (280, LUISEN, 142.38, '15 July: open truck and team greet the public at close distance'),
    (313, MOABIT, 296.16, '15 July: players appear on the truck in the Moabit camera'),
    (347, LUISEN, 152.08, '15 July: players on the public-facing rail in direct sunshine'),
    (381, MOABIT, 305.50, '15 July: continuous view of players above the side of the bus'),
    (409, LUISEN, 158.65, '15 July: bus dates establish the fourth world title as actual 2014 match photo appears above'),
    (445, NIGHT, 39.05, '13 July: adult fans draped in German flags on Berlin’s Kurfürstendamm after the final'),
    (485, NIGHT, 58.55, '13 July: cars and walk-by crowds on Berlin’s Kurfürstendamm after the final'),
    (529, LUISEN, 162.14, '15 July: broader street-side view of the real 2014 champions on the truck again'),
    (566, MOABIT, 374.20, '15 July: Moabit close view of flags and the title years as the team passes'),
    (609, LUISEN, 217.02, '15 July: cheers from the pavement as the last part of the team bus passes'),
    (650, MOABIT, 384.56, '15 July: actual fans cheering as the championship display slides past'),
    (681, LUISEN, 222.04, '15 July: a final clear crowd view with the German flag and departing bus'),
]
DISPLAY = [
    ('MARIO GÖTZE', 2), ('NEEDED', 1), ('TWO TOUCHES', 2), ('TO WIN', 2), ('THE WORLD CUP', 3),
    ('THE FINAL', 2), ('AGAINST ARGENTINA', 2), ('WAS STILL GOALLESS', 3), ('WHEN HE', 2), ('CAME ON', 2), ('IN THE', 2), ('88′', 3),
    ('113′', 4), ('FELLOW SUBSTITUTE', 2), ('ANDRÉ SCHÜRRLE', 2), ('BROKE DOWN', 2), ('THE LEFT', 2), ('AND CROSSED', 2),
    ('CHEST', 1), ('LEFT FOOT', 2), ('1–0', 2), ('TWO SUBSTITUTES', 2), ('WON GERMANY', 2), ('ITS FOURTH', 2), ('WORLD CUP', 2),
    ('TWO DAYS LATER', 3), ('THE TEAM TOOK', 3), ('THE TROPHY', 2), ('THROUGH BERLIN', 2), ('AROUND 500,000', 4), ('FANS CAME OUT', 3), ('TO WELCOME THEM', 3),
]
EMPHASIS = {'MARIO GÖTZE', 'TWO TOUCHES', 'THE WORLD CUP', 'AGAINST ARGENTINA', '88′', '113′', 'ANDRÉ SCHÜRRLE', 'CHEST', 'LEFT FOOT', '1–0', 'TWO SUBSTITUTES', 'WORLD CUP', 'AROUND 500,000'}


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
    hero = photo('goal6.jpg').crop((138, 241, 1506, 998))
    andre = photo('schurrle-crop.jpg').crop((27, 24, 321, 415))
    crowd = photo('parade-cover.jpg')
    frame = backdrop(crowd, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 202), xy(1048, 118), xy(1048, 1130), xy(35, 1233)], fill='#4e2825')
    draw.polygon([xy(782, 76), xy(1079, 146), xy(1079, 1374), xy(938, 1274)], fill='#882f32')
    for i in range(10):
        draw.line([xy(845+i*18, 1100), xy(942+i*18, 1320)], '#ae6951', width=3*scale)
    draw.rectangle((*xy(43, 141), *xy(1039, 822)), fill=GOLD)
    frame.paste(fitted(hero, 986, 671, scale, (.24, .42)), xy(48, 146))
    words('MARIO GÖTZE', 294, 783, 75, 468)
    draw.rectangle((*xy(43, 839), *xy(419, 1146)), fill='#fff1bc')
    frame.paste(fitted(andre, 366, 297, scale, (.50, .15)), xy(48, 844))
    draw.rectangle((*xy(48, 1095), *xy(414, 1141)), fill='#331a1d')
    words('ANDRÉ SCHÜRRLE', 230, 1117, 42, 347)
    draw.rectangle((*xy(434, 839), *xy(1039, 1146)), fill='#fff1bc')
    frame.paste(fitted(crowd, 595, 297, scale, (.52, .45)), xy(439, 844))
    draw.rectangle((*xy(439, 1095), *xy(1034, 1141)), fill='#331a1d')
    words('15 JUL · BERLIN', 738, 1117, 41, 569)
    words('TWO TOUCHES', 537, 1252, 144, 982)
    words('WORLD CUP WON', 537, 1432, 144, 982, GOLD)
    words('GERMANY 1–0 ARGENTINA', 537, 1594, 88, 925, '#f4cfc5')
    words('13 JUL 2014 · 113′', 537, 1690, 54, 925)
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
def boot():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (248, 172), Image.Resampling.LANCZOS)


def animate_boot(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = boot().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    image.putalpha(image.getchannel('A').point(lambda value: round(value * alpha)))
    frame.paste(image, (821 - image.width // 2, int(1470 - 38 * sin(pi * phase)) - image.height // 2), image)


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
    art_in = next(begin for begin, _, line in cues if line == 'LEFT FOOT')
    art = art_in, art_in + 21
    archive_begin = next(begin for begin, _, line in cues if line == 'CHEST')
    archive_end = archive_begin + 42
    goal_photo = ImageOps.contain(photo('goal.jpg'), (490, 332), Image.Resampling.LANCZOS)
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
            if 10 <= n < 67 or 529 <= n < 578:
                TITLE(ImageDraw.Draw(frame), 'BERLIN HOMECOMING · 15 JUL 2014', 531, 477, 43, max_width=880, stroke=5)
            if 445 <= n < 497:
                TITLE(ImageDraw.Draw(frame), 'BERLIN · 13 JUL 2014', 531, 477, 46, max_width=880, stroke=5)
            if archive_begin <= n < min(archive_end, 445):
                frame.paste(goal_photo, ((W - goal_photo.width)//2, 106))
                TITLE(ImageDraw.Draw(frame), 'RIO FINAL · 13 JUL 2014', 531, 477, 45, max_width=880, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                caption_y = 1246
                TITLE(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=935)
            if art[0] <= n < art[1]:
                animate_boot(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '109-gotze-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'historic_photo_overlay': {'first': archive_begin, 'end': min(archive_end, 445), 'asset': 'goal.jpg',
                                   'region': 'upper margin, below camera position unchanged'},
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
