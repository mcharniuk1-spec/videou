"""Edit the Laureus organisers’ exact ceremony and press footage."""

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
AWARD, PRESS = 'award-original.mp4', 'press-original.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/two-awards.png'
GOLD, CREAM, PLUM = '#ffce6b', '#fffdf1', '#26152f'

# First output frames and original press-camera offsets.
WINDOWS = [
    (0, None, None, 'Opening cover with genuine Yamal, Cafu and Ruud Gullit frames'),
    (10, AWARD, 79.0, 'Actual Yamal in denim holds the physical Laureus statuette close'),
    (55, AWARD, 98.0, 'The three footballers wait on the stage beside the award'),
    (101, PRESS, 43.1, 'Yamal takes his press-room seat beside the current prize'),
    (148, PRESS, 104.1, 'Offset to the same-night press answer as the 2025 award is recalled'),
    (201, AWARD, 12.2, 'Camera follows Yamal as he rises from the audience'),
    (238, AWARD, 17.5, 'Full denim jacket visible as he moves through listeners'),
    (274, AWARD, 6.25, 'Cafu and Ruud Gullit wait with the trophy'),
    (304, AWARD, 26.4, 'Yamal walks to the two presenters and greets them'),
    (350, AWARD, 29.4, 'The Laureus camera records the handoff in its current session'),
    (395, AWARD, 39.05, 'Winner and presenters with the first Young Sportsperson statuette'),
    (443, PRESS, 36.9, 'A second camera captures Yamal’s press-room entrance'),
    (489, AWARD, 117.1, 'The original camera cuts wide to the room'),
    (539, AWARD, 134.2, 'A genuine backstage handshake follows the award'),
    (581, AWARD, 94.2, 'Yamal and Cafu embrace on the stage'),
    (632, AWARD, 75.4, 'VNR close of Yamal addressing the room while narration gives his translated words'),
]
DISPLAY = [
    ('YAMAL WAS', 2), ('18', 1), ('HE ALREADY HAD', 3), ('TWO LAUREUS AWARDS', 3),
    ('A YEAR EARLIER', 3), ('HE ACCEPTED HIS', 3), ('BREAKTHROUGH AWARD', 2), ('BY VIDEO', 2),
    ('THIS TIME', 2), ('IN MADRID', 2), ('HE WALKED UP', 3), ('IN DENIM', 2),
    ('CAFU', 1), ('AND RUUD GULLIT', 3), ('HANDED HIM', 2), ('A BRAND-NEW PRIZE', 3),
    ('THE FIRST LAUREUS', 3), ('WORLD YOUNG SPORTSPERSON', 3), ('OF THE YEAR', 3),
    ('BARCELONA SAY', 2), ('HE’S THE', 2), ('YOUNGEST ATHLETE', 2), ('TO WIN', 2), ('TWO LAUREUS AWARDS', 3),
    ('HERE’S WHAT', 2), ('HE TOLD', 2), ('THE LEGENDS WATCHING', 3),
    ('“I HOPE', 2), ('I CAN FOLLOW', 3), ('IN YOUR FOOTSTEPS.”', 3),
]
EMPHASIS = {'18', 'TWO LAUREUS AWARDS', 'BY VIDEO', 'IN DENIM', 'CAFU', 'AND RUUD GULLIT',
            'YOUNGEST ATHLETE', 'IN YOUR FOOTSTEPS.”'}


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
    stage = photo('stage-cover.jpg')
    yama = photo('yamal-cover.jpg')
    presenters = photo('presenters-cover.jpg')
    frame = backdrop(stage, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(35, 155), xy(1048, 92), xy(1048, 990), xy(35, 1045)], fill='#981f54')
    for i in range(10):
        draw.line([xy(1009-i*18, 990), xy(1069-i*16, 1307)], '#b37843', width=3*scale)
    hero = fitted(yama.crop((480, 25, 1365, 1075)), 690, 870, scale, (.53, .42))
    draw.rectangle((*xy(43, 156), *xy(743, 1037)), fill=GOLD)
    frame.paste(hero, xy(48, 161))
    for top, target, region, name in (
        (155, 330, (180, 118, 738, 741), 'CAFU'),
        (556, 330, (1090, 52, 1621, 675), 'RUUD GULLIT'),
    ):
        draw.rectangle((*xy(709, top), *xy(1041, top+376)), fill=GOLD)
        frame.paste(fitted(presenters.crop(region), 322, target, scale, (.47, .28)), xy(714, top+5))
        draw.rectangle((*xy(714, top+319), *xy(1036, top+371)), fill='#29132c')
        words(name, 873, top+346, 42, 304)
    words('YAMAL WAS 18', 525, 1112, 138, 990)
    words('TWO LAUREUS AWARDS', 525, 1241, 127, 990, GOLD)
    draw.rectangle((*xy(43, 1340), *xy(1037, 1720)), fill=GOLD)
    frame.paste(fitted(stage, 984, 370, scale, (.5, .29)), xy(48, 1345))
    words('LAUREUS · MADRID 2026', 528, 1662, 66, 950)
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
        frame.paste(image, (0, 545))
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Decode failed at {start}')


@lru_cache(maxsize=1)
def trophies():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (276, 170), Image.Resampling.LANCZOS)


def animate_trophies(frame, n, start, end):
    phase = (n - start) / max(1, end - start - 1)
    image = trophies().rotate(-13 + 19 * sin(phase * pi), Image.Resampling.BICUBIC, expand=True)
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
    art_in = next(begin for begin, _, line in cues if line == 'TWO LAUREUS AWARDS')
    art = art_in, art_in + 23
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
            if 10 <= n < 65:
                TITLE(ImageDraw.Draw(frame), 'LAUREUS · MADRID 2026', 530, 475, 45, max_width=880, stroke=5)
            if 101 <= n < 148:
                TITLE(ImageDraw.Draw(frame), 'MADRID · APRIL 2026', 530, 475, 45, max_width=880, stroke=5)
            if frames is not None and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                TITLE(ImageDraw.Draw(frame), words, 524, 1041, size, GOLD if highlight else CREAM, max_width=942)
            if art[0] <= n < art[1]:
                animate_trophies(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '040-laureus-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='outside original camera rectangle'),
        'original_audio': []}, indent=2) + '\n')


if __name__ == '__main__':
    render()
