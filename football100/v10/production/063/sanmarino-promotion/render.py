"""Edit the promotion through Golinucci’s original first-hand interview and credited match photos."""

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
CLUB = '2024-golinucci-interview.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/three-goals.png'
GOLD, CREAM, PLUM = '#8ee9ff', '#fffdfa', '#101e37'

# Original studio cameras credited to Luca Zucchi. Neither angle nor date is presented as match video.
WINDOWS = [
    (0, None, None, 'Opening cover contains exact first-hand Golinucci and FSGC Vaduz photography'),
    (10, CLUB, 91.56, 'Golinucci close camera as he recounts the first away win'),
    (43, CLUB, 72.62, 'Two camera subjects, the host gestures to the scorer'),
    (72, CLUB, 80.32, 'Guest begins his exact account of the trip to Liechtenstein'),
    (103, CLUB, 75.54, 'Two-shot catches Golinucci turning to answer the host'),
    (132, CLUB, 124.42, 'The host’s close camera listens then gestures'),
    (153, CLUB, 94.24, 'Golinucci enumerates what had never happened before'),
    (185, CLUB, 111.22, 'The scorer smiles before the host follows up'),
    (218, CLUB, 117.18, 'Returning to both chairs for the account of the opening comeback'),
    (250, CLUB, 97.85, 'Golinucci describes the unprecedented three goals'),
    (282, CLUB, 132.60, 'Close host angle on the argument about the team’s approach'),
    (305, None, None, '©FSGC original San Marino huddle in Vaduz, 18 November 2024'),
    (330, CLUB, 108.24, 'Golinucci raises his head and addresses the host'),
    (361, CLUB, 67.32, 'Both in the room preparing to discuss the historic game'),
    (390, CLUB, 99.46, 'Golinucci on the club’s sporting achievement and progression'),
    (420, CLUB, 102.95, 'Scorer places emphasis on promotion in the Nations League'),
    (449, CLUB, 54.45, 'Two-shot conversation briefly resets ahead of his original audio'),
    (467, CLUB, 87.14, 'Synchronous original Italian line: una storica vittoria per tre a uno'),
    (527, CLUB, 115.01, 'Two camera subjects react after his account of the historic win'),
    (559, CLUB, 104.82, 'Golinucci gesturing as he talks about the promotion of San Marino'),
    (591, CLUB, 119.85, 'Wider interview angle with Golinucci and the host'),
    (625, CLUB, 109.60, 'Golinucci smiling mid-sentence after the account'),
    (657, None, None, '©FSGC actual post-match celebration at Rheinpark, Vaduz'),
]
DISPLAY = [
    ('SAN MARINO', 2), ('HAD NEVER', 2), ('WON AWAY', 2), ('IN VADUZ', 2), ('THEY WERE', 2), ('1–0 DOWN', 3), ('AT HALF-TIME', 3),
    ('THEN CAME', 2), ('THREE GOALS', 2), ('LORENZO LAZZARI', 2), ('LEVELLED', 1), ('IN THE', 2), ('FIRST MINUTE', 2), ('AFTER THE BREAK', 3),
    ('NICOLA NANNI', 2), ('SCORED A PENALTY', 3), ('ALESSANDRO GOLINUCCI', 2), ('MET A CUTBACK', 3), ('FIRST TIME', 2), ('AND MADE IT', 3), ('THREE', 1),
    ('A HISTORIC WIN', 2), ('3–1', 3), ('THEIR FIRST', 2), ('AWAY WIN', 2), ('THE FIRST TIME', 3), ('THEY’D SCORED THREE', 3),
    ('AND PROMOTION', 2), ('TO NATIONS', 2), ('LEAGUE C', 2),
]
EMPHASIS = {'SAN MARINO', 'WON AWAY', '1–0 DOWN', 'THREE GOALS', 'LORENZO LAZZARI', 'NICOLA NANNI', 'ALESSANDRO GOLINUCCI', 'THREE', '3–1', 'AWAY WIN', 'LEAGUE C'}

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
    hero = photo('golinucci-cover.jpg').crop((534, 48, 1136, 1040)).point(lambda level: round(255 * (level / 255) ** 0.79))
    show = photo('fsgc-vaduz-2024.jpg').crop((0, 49, 1200, 621))
    huddle = photo('fsgc-vaduz-huddle.jpg')
    frame = backdrop(show, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 183), xy(1048, 118), xy(1048, 1170), xy(35, 1270)], fill='#254962')
    draw.polygon([xy(944, 450), xy(1079, 316), xy(1079, 1440), xy(944, 1294)], fill='#18608e')
    for i in range(10):
        draw.line([xy(825+i*20, 1072), xy(934+i*20, 1428)], '#8ddeed', width=3*scale)
    draw.rectangle((*xy(43, 141), *xy(655, 1143)), fill=GOLD)
    frame.paste(fitted(hero, 602, 992, scale, (.55, .20)), xy(48, 146))
    words('ALESSANDRO', 350, 958, 91, 535)
    words('GOLINUCCI', 350, 1054, 97, 535)
    draw.rectangle((*xy(669, 141), *xy(1039, 630)), fill='#d7f0f3')
    frame.paste(fitted(show, 360, 479, scale, (.52, .48)), xy(674, 146))
    words('THE CELEBRATION', 850, 577, 56, 345)
    draw.rectangle((*xy(669, 649), *xy(1039, 1143)), fill='#d7f0f3')
    frame.paste(fitted(huddle, 360, 484, scale, (.53, .45)), xy(674, 654))
    words('©FSGC · VADUZ 2024', 850, 1094, 49, 346)
    words('DOWN AT HALF-TIME', 537, 1255, 120, 990)
    words('THREE AFTER IT', 537, 1420, 149, 981, GOLD)
    words('SAN MARINO   ·   3–1', 537, 1595, 88, 974, '#cdeeff')
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame


def match_photo(name):
    source = photo(name)
    if name == 'fsgc-vaduz-2024.jpg':
        source = source.crop((0, 50, 1200, 620))
    image = ImageOps.contain(source, (1080, 650), Image.Resampling.LANCZOS)
    frame = backdrop(image)
    frame.paste(image, ((1080 - image.width) // 2, 540))
    draw = ImageDraw.Draw(frame)
    TITLE(draw, 'VADUZ · 18 NOV 2024', 498, 487, 48, max_width=886, stroke=5)
    TITLE(draw, '©FSGC', 918, 487, 41, max_width=200, stroke=5)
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
    native = round(load('voice-beat-timing.json')['beats'][3]['start'] * FPS)
    cues = [(native, native + 37, label) if label == 'A HISTORIC WIN' else (native + 37, native + 60, label) if (label == '3–1') else (lo, hi, label) for lo, hi, label in cues]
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
    art_in = next(begin for begin, _, line in cues if line == 'THREE GOALS')
    art = art_in, art_in + 22
    huddle = match_photo('fsgc-vaduz-huddle.jpg')
    proof_photo = match_photo('fsgc-vaduz-2024.jpg')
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
            frame = next(frames) if frames is not None else poster.copy() if first == 0 else huddle.copy() if first == 305 else proof_photo.copy()
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if 10 <= n < 64 or 467 <= n < 527:
                TITLE(ImageDraw.Draw(frame), 'GOLINUCCI · NOV 2024 INTERVIEW', 531, 477, 42, max_width=880, stroke=5)
            if 228 <= n < 272 or 321 <= n < 361 or 425 <= n < 466:
                score = '46′  ·  1–1' if n < 300 else '66′  ·  1–2' if n < 400 else '76′  ·  1–3'
                TITLE(ImageDraw.Draw(frame), score, 525, 1539, 111, GOLD, max_width=934)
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
    (HERE / '063-sanmarino-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'original_audio': [dict(first=467, end=527, camera=CLUB, source_in=87.14, source_out=89.62)]}, indent=2) + '\n')


if __name__ == '__main__':
    render()
