"""Edit Real Madrid’s original club camera of Eden Hazard’s 2019 presentation."""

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
CLUB = 'rqAa451HNxM.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/stadium-ticket.png'
GOLD, CREAM, PLUM = '#ffdb71', '#fffdf5', '#16152d'

# First-hand Real Madrid footage only. The video frames all come from the same 13 June 2019 presentation.
WINDOWS = [
    (0, None, None, 'Opening cover: actual Hazard smiling on the Bernabéu pitch, kissing the badge and the same crowd'),
    (10, CLUB, 162.28, 'Hazard smiles and puts his hand by the badge in the actual white kit'),
    (47, CLUB, 149.63, 'Wide native camera of a packed Bernabéu at the unveiling'),
    (85, CLUB, 130.64, 'Hazard raises his phone and looks up at the supporters'),
    (124, CLUB, 17.45, 'Pitch-side close Hazard profile with match balls and a wall of watching supporters'),
    (165, CLUB, 125.95, 'Hazard steps out of the original stadium tunnel with a ball'),
    (204, CLUB, 27.01, 'Hazard walks on the pitch holding a ball before his official debut'),
    (245, CLUB, 6.42, 'Static corridor viewpoint as the player in white walks toward the camera'),
    (282, CLUB, 115.70, 'He walks down the club tunnel holding two presentation balls'),
    (312, CLUB, 134.22, 'Club camera follows Hazard lifting his phone to record the crowd'),
    (346, CLUB, 153.20, 'Hazard bends to kiss the Real Madrid crest on his shirt in front of the stands'),
    (379, CLUB, 75.22, 'He juggles the ball at his feet on the presentation pitch'),
    (408, CLUB, 10.77, 'Hazard sends a presentation ball away from his foot'),
    (447, CLUB, 168.80, 'Hazard name on his clean presentation shirt above crowd and photographers'),
    (483, CLUB, 120.42, 'Backstage angle of Hazard walking through the tunnel on the presentation day'),
    (519, CLUB, 173.92, 'Hazard walks through the centre of the Bernabéu while the audience cheers'),
    (548, CLUB, 164.08, 'A different close angle behind the goal catches Hazard smiling'),
    (586, CLUB, 65.16, 'Full sunny wide shot of the occupied stands and pitch'),
    (624, CLUB, 176.50, 'A real club camera operator and Hazard walk the green touchline'),
    (664, CLUB, 82.02, 'Hazard and the crowd from a second pitch-side ball presentation angle'),
    (704, CLUB, 138.02, 'Hazard captures the crowd with his phone at the 2019 unveiling'),
    (735, CLUB, 186.67, 'Fans and a wide native view of Hazard on the pitch conclude the unveiling story'),
]
DISPLAY = [
    ('50,000 FANS', 3), ('SHOWED UP', 2), ('TO SEE', 2), ('EDEN HAZARD', 2), ('BEFORE HE’D', 2), ('PLAYED A GAME', 3), ('FOR MADRID', 2),
    ('HE ARRIVED WITH', 3), ('110', 4), ('CHELSEA GOALS', 2), ('REAL MADRID', 2), ('WAS HIS', 2), ('CHILDHOOD DREAM', 2),
    ('AT THE BERNABÉU', 3), ('HE KISSED', 2), ('THE BADGE', 2), ('JUGGLED THE BALL', 3), ('AND KICKED IT', 3), ('INTO THE STANDS', 3),
    ('INJURIES INTERRUPTED', 2), ('HIS RUN', 2), ('MADRID’S RECORD', 2), ('AFTER FOUR SEASONS', 3), ('76 APPEARANCES', 3),
    ('HE LEFT', 2), ('THAT SUMMER', 2), ('AND RETIRED', 2), ('AT 32', 3), ('THIS WAS', 2), ('THE NIGHT', 2), ('MADRID WELCOMED HIM', 3),
]
EMPHASIS = {'50,000 FANS', 'EDEN HAZARD', '110', 'REAL MADRID', 'CHILDHOOD DREAM', 'THE BADGE', '76 APPEARANCES', 'AT 32'}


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
    hero = photo('hazard-cover.jpg').crop((650, 63, 1300, 803))
    crest = photo('kiss-cover.jpg')
    crowd = photo('crowd-cover.jpg')
    frame = backdrop(crowd, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 202), xy(1048, 118), xy(1048, 1130), xy(35, 1233)], fill='#31316a')
    draw.polygon([xy(782, 76), xy(1079, 146), xy(1079, 1374), xy(938, 1274)], fill='#8a712e')
    for i in range(10):
        draw.line([xy(845+i*18, 1100), xy(942+i*18, 1320)], '#e9c574', width=3*scale)
    draw.rectangle((*xy(43, 141), *xy(652, 1139)), fill=GOLD)
    frame.paste(fitted(hero, 599, 988, scale, (.57, .20)), xy(48, 146))
    words('EDEN HAZARD', 347, 1067, 76, 550)
    draw.rectangle((*xy(666, 141), *xy(1039, 650)), fill='#fff1bc')
    frame.paste(fitted(crest, 363, 499, scale, (.53, .58)), xy(671, 146))
    draw.rectangle((*xy(666, 669), *xy(1039, 1139)), fill='#fff1bc')
    frame.paste(fitted(crowd, 363, 460, scale, (.57, .63)), xy(671, 674))
    words('50,000 FANS', 537, 1257, 148, 982)
    words('76 GAMES', 537, 1432, 170, 982, GOLD)
    words('REAL MADRID', 537, 1600, 96, 925, '#e0cef5')
    words('UNVEILING · 13 JUN 2019', 537, 1690, 51, 925)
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
def ticket():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (248, 172), Image.Resampling.LANCZOS)


def animate_ticket(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = ticket().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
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
    art_in = next(begin for begin, _, line in cues if line == '50,000 FANS')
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
            if 10 <= n < 60:
                TITLE(ImageDraw.Draw(frame), 'BERNABÉU · 13 JUN 2019', 531, 477, 47, max_width=880, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                caption_y = 1246
                TITLE(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=935)
            if art[0] <= n < art[1]:
                animate_ticket(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '115-hazard-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
