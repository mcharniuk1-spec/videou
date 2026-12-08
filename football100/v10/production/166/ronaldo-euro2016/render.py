"""Edit the exact Lisbon EURO 2016 material filmed by Agência LUSA."""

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
BELEM, YEAR, FANS = 'lusa-belem.mp4', 'lusa-year.webm', 'lusa-campeoes.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/stadium-clock.png'
GOLD, CREAM, PLUM = '#ffd36e', '#fffdf2', '#331b20'

# Original Lisbon camera ranges, without sports screens or broadcaster footage.
WINDOWS = [
    (0, None, None, 'Opening cover with genuine Ronaldo and Éder photos from matches earlier in this EURO'),
    (10, YEAR, 43.09, '11 July: recognisable Ronaldo in sunglasses waves beside the cup on the actual Lisbon bus'),
    (34, BELEM, 18.0, '11 July: original roadside camera captures the champions bus and the trophy'),
    (80, BELEM, 26.50, '11 July: street-side angle shows Ronaldo waving red fabric beside teammate'),
    (125, YEAR, 47.40, '11 July: wide original crowd on the Lisbon route'),
    (166, FANS, 5.2, '10 July: Lisbon Praça do Comércio original crowd before the result'),
    (216, FANS, 10.25, '10 July: tighter street camera of attentive supporters, no screen'),
    (268, FANS, 8.19, '10 July: separate short source window of Portuguese flags and supporters'),
    (310, FANS, 25.8, '10 July: actual post-final night celebrations in Porto, no screen'),
    (354, YEAR, 38.0, '10 July: Lisbon Praça do Comércio fans cheer at night, original archive camera'),
    (408, YEAR, 31.88, '10 July: original Portuguese fan shots, flags and night-time celebrations, no screen'),
    (446, BELEM, 104.5, '11 July: the champions on the bus arrive in front of a dense crowd'),
    (505, BELEM, 11.8, '11 July: crowd waves green and red flags to the returning team'),
    (576, YEAR, 40.37, '11 July: the team plane arrives under the flag-colour water salute'),
    (620, BELEM, 5.0, '11 July: open-top CAMPEÕES bus nears the palace'),
    (646, YEAR, 46.0, '11 July: alternate street-level parade-bus angle with waving players'),
    (669, BELEM, 20.25, '11 July: real cup rises from the bus, face names are not asserted'),
]
DISPLAY = [
    ('RONALDO', 1), ('WENT OFF', 2), ('25′', 4), ('PORTUGAL', 1), ('WON IT', 2), ('109′', 5),
    ('AGAINST THE HOSTS', 3), ('FRANCE', 1), ('THE FINAL', 2), ('WAS STILL', 2), ('0–0', 2),
    ('WHEN THEIR CAPTAIN', 3), ('WENT DOWN', 2),
    ('ÉDER', 1), ('CAME OFF', 2), ('THE BENCH', 2), ('79′', 3),
    ('THIRTY MATCH MINUTES', 3), ('LATER', 1), ('HIS SHOT BEAT', 3), ('THE FRENCH KEEPER', 3),
    ('1–0', 2), ('TO PORTUGAL', 2), ('THEIR FIRST', 2), ('MAJOR TITLE', 2),
    ('THE NEXT DAY', 3), ('IN LISBON', 2), ('THE CAPTAIN', 2), ('AND THE TROPHY', 3), ('CAME HOME TOGETHER', 3),
]
EMPHASIS = {'RONALDO', '25′', '109′', 'FRANCE', '0–0', 'ÉDER', '79′', '1–0', 'MAJOR TITLE'}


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
    crowd = photo('lisbon-crowd.jpg')
    cup = photo('lisbon-cup.jpg')
    ronaldo = photo('ronaldo-quarterfinal.jpg').crop((615, 760, 2130, 2570))
    eder = photo('eder-round-of16.jpg').crop((78, 40, 850, 1390))
    eder = eder.point([round(value + 17 * sin(pi * value / 255)) for value in range(256)] * 3)
    frame = backdrop(crowd, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 229), xy(1048, 118), xy(1048, 1079), xy(35, 1142)], fill='#9c3d3f')
    draw.polygon([xy(792, 110), xy(1080, 171), xy(1080, 1365), xy(955, 1337)], fill='#1d5945')
    for i in range(10):
        draw.line([xy(1009-i*18, 990), xy(1069-i*16, 1307)], '#b37843', width=3*scale)
    draw.rectangle((*xy(43, 183), *xy(617, 1031)), fill=GOLD)
    frame.paste(fitted(ronaldo, 565, 837, scale, (.57, .15)), xy(48, 188))
    draw.rectangle((*xy(622, 155), *xy(1039, 1000)), fill='#70c9a0')
    frame.paste(fitted(eder, 407, 835, scale, (.57, .20)), xy(627, 160))
    words('EARLIER AT EURO 2016', 513, 105, 50, 947)
    words('25′', 316, 950, 154, 485, GOLD)
    words('109′', 824, 922, 152, 378, '#aaffd0')
    words('RONALDO OFF.', 530, 1128, 148, 982)
    words('ÉDER WINS IT.', 530, 1253, 150, 982, GOLD)
    draw.rectangle((*xy(43, 1358), *xy(1037, 1720)), fill=GOLD)
    frame.paste(fitted(cup, 984, 352, scale, (.5, .15)), xy(48, 1363))
    words('LISBON · 11 JUL 2016', 535, 1658, 69, 950)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame


def motion(camera, start, count):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(start), '-i', str(HERE / 'media' / camera),
        '-an', '-vf', 'fps=24,scale=1080:594:flags=lanczos,format=rgb24', '-frames:v', str(count), '-f', 'rawvideo', '-'],
        stdout=subprocess.PIPE)
    frame_size = 1080 * 594 * 3
    for _ in range(count):
        pixels = ff.stdout.read(frame_size)
        if len(pixels) != frame_size:
            raise RuntimeError(f'Incomplete real camera window at {start}')
        image = Image.frombytes('RGB', (1080, 594), pixels)
        frame = backdrop(image)
        frame.paste(image, (0, 568))
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Decode failed at {start}')


@lru_cache(maxsize=1)
def clock():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (248, 215), Image.Resampling.LANCZOS)


def animate_clock(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = clock().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - start + 1) / 3, (end - n) / 4)
    image.putalpha(image.getchannel('A').point(lambda value: round(value * alpha)))
    frame.paste(image, (821 - image.width // 2, int(1415 - 45 * sin(pi * phase)) - image.height // 2), image)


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
    art_in = next(begin for begin, _, line in cues if line == '109′')
    art = art_in, art_in + 24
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
            if 10 <= n < 81:
                TITLE(ImageDraw.Draw(frame), 'LISBON · 11 JUL 2016', 530, 492, 52, max_width=880, stroke=5)
            if 166 <= n < 224:
                TITLE(ImageDraw.Draw(frame), 'LISBON · FINAL NIGHT', 530, 492, 52, max_width=880, stroke=5)
            if 446 <= n < 501:
                TITLE(ImageDraw.Draw(frame), 'LISBON · THE NEXT DAY', 530, 492, 52, max_width=880, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                TITLE(ImageDraw.Draw(frame), words, 524, 1041, size, GOLD if highlight else CREAM, max_width=942)
            if art[0] <= n < art[1]:
                animate_clock(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '166-ronaldo-eder-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='outside original camera rectangle'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
