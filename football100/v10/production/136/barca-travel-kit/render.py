"""Build an editorial short from the verified original Barça travelwear campaign camera."""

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
CLUB = 'amiri-original.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/travel-tie.png'
GOLD, CREAM, PLUM = '#f6c95f', '#fffdf5', '#231630'

# Original production windows from the confirmed brand campaign. Match material is absent.
TAKES = [
    (9.345, 27, 'Original monochrome close Yamal portrait looking forward'),
    (37.08, 35, 'Aitana Bonmatí sits in the original wardrobe photo set'),
    (12.66, 34, 'Alexia Putellas on the shoot in team-colour tie and suit'),
    (42.64, 29, 'Yamal looks down and steps into the monochrome studio camera'),
    (25.58, 17, 'Fitting the suit and tie for an original close camera'),
    (23.70, 20, 'Wide original pose in the jacket with tie'),
    (1.77, 18, 'The sleeve and player’s own hand moving the cuff'),
    (18.33, 16, 'Real designer draws on the sleeve detail in the studio'),
    (0.08, 37, 'Hands moving around team tie and rendering of the travelling jacket'),
    (6.99, 15, 'Medium formalwear studio pose with paper-white lamp'),
    (28.98, 12, 'Live camera follows designer pointing out suit detail in the studio'),
    (16.41, 19, 'Marcus Rashford turns towards the lens in the fitted jacket'),
    (21.56, 15, 'A club teammate turns and looks towards the real set camera'),
    (15.00, 30, 'Jules Koundé gestures while seated for the promotional shoot'),
    (11.69, 20, 'Hands close around the monochrome suit detail'),
    (3.59, 22, 'Hand and stylus refine the pinstripe jacket'),
    (45.73, 21, 'Two first-team footballers on the original video shoot'),
    (36.50, 13, 'Aitana Bonmatí adjusts her arm on the chair'),
    (26.42, 30, 'Monochrome native camera waistcoat and head pose'),
    (33.96, 27, 'A first-team footballer rises from the sofa in navy'),
    (19.92, 16, 'Frenkie de Jong in tie turns toward the original camera'),
    (31.34, 16, 'A player turns in navy against the wooden panelling'),
    (17.36, 20, 'A player turns the shoulder of the signed-off apparel in the studio'),
    (41.27, 29, 'Original side view of the navy overcoat as the player turns'),
    (10.60, 23, 'Close original camera sees a hand lifting the blue-and-garnet tie'),
    (24.66, 19, 'Real designer highlights the striped team-colour tie and tie clip'),
    (40.35, 19, 'Player takes the tie in hand and adjusts his lapel'),
    (8.40, 20, 'Hand lifts the pen over the original outfit design likeness'),
    (44.69, 22, 'First-team player in motion with the club colours visible in the suit'),
    (32.12, 19, 'Vicky López turns her head under the original warm light'),
    (30.39, 19, 'Raphinha in studio portrait with the patterned club pin'),
    (43.86, 17, 'Yamal lifts his eyes to close the original story'),
]
WINDOWS = [(0, None, None, 'Opening cover, two authentic media portraits')]
position = 10
for take_start, frames, context in TAKES:
    WINDOWS.append((position, CLUB, take_start, context))
    position += frames

DISPLAY = [
    ('LAMINE YAMAL', 2), ('AND AITANA BONMATÍ', 3), ('ALREADY HAD', 2), ('A BARCELONA KIT', 3), ('FOR EUROPE', 2), ('THEY GOT ANOTHER', 3),
    ('THIS ONE IS', 3), ('FOR THE JOURNEY', 3), ('IN NOVEMBER', 2), ('2025', 3), ('BARCELONA ANNOUNCED', 2), ('TAILORED OUTFITS', 2),
    ('FOR EUROPEAN TRIPS', 3), ('AND FINALS', 2), ('BOTH FIRST TEAMS', 3), ('FIVE SEASONS', 2), ('THE DEAL RUNS', 3), ('THROUGH THE', 2), ('2029/30 SEASON', 5),
    ('LOOK CLOSELY', 2), ('AT THE TIE', 3), ('BLUE AND GARNET', 3), ('SAME CLUB COLOURS', 3), ('BEFORE A BALL', 3), ('IS EVEN KICKED', 3),
]
EMPHASIS = {'LAMINE YAMAL', 'AND AITANA BONMATÍ', 'FOR EUROPE', 'FOR THE JOURNEY', 'AND FINALS', 'BOTH FIRST TEAMS', 'FIVE SEASONS', '2029/30 SEASON', 'BLUE AND GARNET'}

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
    yamal = photo('yamal-cover.jpg').crop((720, 0, 1580, 1079))
    aitana = photo('aitana-cover.jpg').crop((565, 50, 1260, 1050)).point(lambda level: round(255 * (level / 255) ** 0.83))
    tie = photo('tie-cover.jpg')
    frame = backdrop(tie, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(0, 325), xy(1080, 154), xy(1080, 1063), xy(0, 1330)], fill='#222747')
    draw.polygon([xy(835, 79), xy(1080, 20), xy(1080, 1369), xy(893, 1137)], fill='#792347')
    for i in range(10):
        draw.line([xy(822+i*20, 1096), xy(955+i*20, 1370)], '#ebb75e', width=3*scale)
    draw.rectangle((*xy(43, 171), *xy(526, 1064)), fill='#d8b866')
    draw.rectangle((*xy(553, 171), *xy(1037, 1064)), fill='#d8b866')
    frame.paste(fitted(yamal, 473, 883, scale, (.42, .22)), xy(48, 176))
    frame.paste(fitted(aitana, 474, 883, scale, (.49, .15)), xy(558, 176))
    words('LAMINE YAMAL', 284, 989, 63, 445)
    words('AITANA BONMATÍ', 793, 989, 62, 445)
    words('BARÇA’S SECOND KIT?', 540, 1241, 142, 986)
    words('FOR EUROPE', 540, 1438, 151, 922, GOLD)
    words('BOTH FIRST TEAMS   ·   FIVE SEASONS', 540, 1600, 72, 964, '#ebccde')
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
    art_in = next(begin for begin, _, line in cues if line == 'FOR THE JOURNEY')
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
            frame = next(frames) if frames is not None else poster.copy()
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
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
    (HERE / '136-travel-kit-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
