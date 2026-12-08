"""Edit the Mexican federation’s original interview, team celebration and pre-match training."""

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
INTERVIEW, TEAM, TRAINING = 'fans-goal.mp4', 'celebration-short.mp4', 'training.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/two-tickets.png'
GOLD, CREAM, PLUM = '#ffdb69', '#fffdf2', '#142c26'

# Start at the actual athlete, then alternate preparation, outcome and first-hand reaction.
# Every selected window is outside the match feed and the stadium interior.
WINDOWS = [
    (0, None, None, 'Opening cover: actual campaign interview portrait of Ovalle, credited archive of Ordóñez and FMF hotel reaction'),
    (10, INTERVIEW, 21.30, 'First-party close portrait of Jacqueline Ovalle in the non-stadium interview'),
    (49, TRAINING, 103.40, 'Pre-travel CAR camp, original federation passing exercise'),
    (92, TRAINING, 152.80, 'Training camera follows the ball at the goal behind the net, pre-match'),
    (125, TEAM, 6.95, 'Team celebrates at its own reception and opens the Brazil qualification shirts'),
    (166, TRAINING, 118.30, 'Original short touch-and-run exercise before the team travelled to Texas'),
    (192, INTERVIEW, 23.05, 'Ovalle reacts to the match in the same postgame exclusive interview'),
    (219, TRAINING, 97.4, 'Neutral moving wide of the ball and several teammates for the narration naming Ordóñez'),
    (253, TRAINING, 122.60, 'Original federation session at CAR, movement between drills'),
    (294, TRAINING, 126.60, 'Original training angle shows a close control drill before travel'),
    (338, INTERVIEW, 39.05, 'Ovalle speaks to her federation in its own interview, no stadium feed'),
    (382, TRAINING, 151.0, 'Original pre-travel federation training action, green field'),
    (424, TEAM, 1.65, 'A teammate turns to the hotel camera and reacts to a shirt'),
    (470, INTERVIEW, 61.20, 'The same federation interview returns to an unspent source window'),
    (520, TEAM, 9.10, 'Close hotel-camera sequence: players display the shirt'),
    (572, TRAINING, 64.40, 'Original federation goalkeeping drill at the pre-travel session'),
    (625, TEAM, 4.65, 'Team staff and players display the shirts at the private gathering'),
    (677, TEAM, 11.60, 'Original candid hugs inside the team hotel'),
    (730, TEAM, 0.06, 'Original candid moment in the team hotel as players receive the qualification shirt'),
]
DISPLAY = [
    ('LIZBETH OVALLE', 2), ('SCORED FROM', 2), ('34.4 METRES', 5), ('TWO TICKETS', 2), ('ONE GAME', 2),
    ('AGAINST HAITI', 2), ('HER CROSS', 2), ('SET UP', 2), ('DIANA ORDÓÑEZ', 2),
    ('THEN THAT', 2), ('LONG SHOT', 2), ('PUT MEXICO AHEAD', 3),
    ('SHE MADE IT', 3), ('4–2', 2), ('WITH A', 2), ('FREE KICK', 2), ('TWO GOALS', 2), ('ONE ASSIST', 2),
    ('MEXICO ARE BACK', 3), ('AT THE', 2), ('WOMEN’S WORLD CUP', 3), ('FOR THE', 2), ('FIRST TIME', 2), ('SINCE 2015', 3),
    ('AND THEY’VE REACHED', 3), ('THEIR FIRST OLYMPICS', 3), ('SINCE ATHENS', 2), ('BRAZIL 2027', 3),
    ('LOS ANGELES 2028', 4),
]
EMPHASIS = {'LIZBETH OVALLE', '34.4 METRES', 'TWO TICKETS', 'AGAINST HAITI', 'DIANA ORDÓÑEZ', '4–2', 'TWO GOALS',
            'ONE ASSIST', 'WOMEN’S WORLD CUP', 'SINCE 2015', 'THEIR FIRST OLYMPICS', 'BRAZIL 2027', 'LOS ANGELES 2028'}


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
    hero = photo('ovallex22.0.jpg').crop((62, 188, 557, 659))
    diana = photo('ordonez-archive.jpg').crop((88, 30, 610, 700))
    reception = photo('hotel-cover.jpg')
    frame = backdrop(reception, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 222), xy(1048, 118), xy(1048, 1040), xy(35, 1143)], fill='#277a60')
    draw.polygon([xy(836, 93), xy(1079, 146), xy(1079, 1314), xy(961, 1264)], fill='#8e2c47')
    for i in range(10):
        draw.line([xy(1015-i*16, 1040), xy(1069-i*18, 1317)], '#e9b64c', width=3*scale)
    draw.rectangle((*xy(43, 153), *xy(654, 1070)), fill=GOLD)
    frame.paste(fitted(hero, 601, 880, scale, (.57, .33)), xy(48, 158))
    draw.rectangle((*xy(662, 156), *xy(1039, 759)), fill='#a4ecc5')
    frame.paste(fitted(diana, 367, 560, scale, (.52, .10)), xy(667, 161))
    draw.rectangle((*xy(667, 711), *xy(1034, 755)), fill='#17312a')
    words('ORDÓÑEZ · ARCHIVE', 848, 734, 36, 345)
    draw.rectangle((*xy(662, 780), *xy(1039, 1070)), fill='#faf0a2')
    frame.paste(fitted(reception, 367, 280, scale, (.52, .61)), xy(667, 785))
    words('LIZBETH OVALLE', 342, 985, 75, 574)
    words('34.4 METRES', 537, 1172, 170, 982, GOLD)
    words('TWO TICKETS', 537, 1317, 147, 982)
    words('ONE GAME', 537, 1440, 130, 982)
    words('MEXICO 4–2 HAITI', 537, 1605, 95, 925, '#b8f7d4')
    words('28 NOV 2026', 537, 1696, 48, 925)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame


def motion(camera, start, count):
    portrait = camera != TRAINING
    row_height = H if portrait else 608
    scaling = ('scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2'
               if portrait else 'scale=1080:608:flags=lanczos')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(start), '-i', str(HERE / 'media' / camera),
        '-an', '-vf', f'fps=24,{scaling},format=rgb24', '-frames:v', str(count), '-f', 'rawvideo', '-'],
        stdout=subprocess.PIPE)
    frame_size = 1080 * row_height * 3
    for _ in range(count):
        pixels = ff.stdout.read(frame_size)
        if len(pixels) != frame_size:
            raise RuntimeError(f'Incomplete real camera window at {start}')
        image = Image.frombytes('RGB', (1080, row_height), pixels)
        if portrait:
            yield image
            continue
        frame = backdrop(image)
        frame.paste(image, (0, 540))
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Decode failed at {start}')


@lru_cache(maxsize=1)
def tickets():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (248, 172), Image.Resampling.LANCZOS)


def animate_tickets(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = tickets().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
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
    art_in = next(begin for begin, _, line in cues if line == 'TWO TICKETS')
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
            if 10 <= n < 48:
                TITLE(ImageDraw.Draw(frame), 'AFTER THE HAITI MATCH', 531, 360, 43, max_width=880, stroke=5)
            if 49 <= n < 88 or 253 <= n < 285:
                TITLE(ImageDraw.Draw(frame), 'PRE-MATCH TRAINING', 530, 475, 45, max_width=880, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                caption_y = 1255 if camera == TRAINING else (1050 if camera == INTERVIEW else 1240)
                TITLE(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=935)
            if art[0] <= n < art[1]:
                animate_tickets(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '174-ovalle-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='upper right over continuing original motion, clear of native caption and logo'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
