"""Build an editorial short from the verified 2017 Everton production cameras."""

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
CLUB = 'TJ5ESbJ0-YQ.mp4'
MATCH_DAY = '4-ZHfBIaNDQ.mp4'
ASSIST = 'iYe9MN-SISk.mp4'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/milestone-balls.png'
GOLD, CREAM, PLUM = '#ffcf62', '#fffdf5', '#071127'

# Boundaries in output frames and native camera time in seconds. All sources are club-made.
WINDOWS = [
    (0, None, None, 'Opening cover with real Wayne Rooney and Dominic Calvert-Lewin'),
    (10, CLUB, 112.2, 'Rooney lifts the pen towards the Everton camera'),
    (46, CLUB, 518.1, 'Tight original August 2017 interview Rooney turning towards the interviewer'),
    (80, CLUB, 510.7, 'Medium close Rooney in Everton blue, August interview'),
    (113, CLUB, 543.65, 'Oblique face close-up as Rooney speaks'),
    (152, CLUB, 550.9, 'Original straight-on Everton studio shot'),
    (178, CLUB, 568.0, 'Rooney raises his eyes in original studio close-up'),
    (216, CLUB, 581.1, 'Original wider chest-up studio angle, visible Everton crest'),
    (245, CLUB, 572.4, 'Rooney looks toward the interviewer in tight profile'),
    (282, CLUB, 114.0, 'Rooney finishes signing the glass for the club camera'),
    (318, CLUB, 556.75, 'Rooney looks up during Everton homecoming conversation'),
    (353, CLUB, 598.15, 'Rooney close-up in original returning-player conversation'),
    (381, CLUB, 605.2, 'Medium shot of Rooney in Everton blue after his July move'),
    (424, MATCH_DAY, 752.45, 'Everton squad emerges from the Etihad tunnel, matchday 21 August 2017'),
    (452, ASSIST, 20.57, 'Calvert-Lewin in original October 2017 interview at Everton training ground'),
    (491, MATCH_DAY, 746.0, 'Original club pitchside view at the Etihad, Michael Keane and blue stands'),
    (520, MATCH_DAY, 754.79, 'Etihad players step into view before the match, original Everton camera'),
    (551, CLUB, 1003.7, 'Rooney smiles in the August club interview, editorial return at milestone'),
    (579, CLUB, 1016.4, 'Rooney reacts from the medium Everton interview angle'),
    (610, CLUB, 626.6, 'Rooney in tight side-view as Shearer comparison concludes'),
    (644, CLUB, 1026.95, 'Rooney glances down and smiles as the Short concludes'),
]

DISPLAY = [
    ('WAYNE ROONEY’S', 2), ('50TH', 1), ('PREMIER LEAGUE GOAL', 3), ('MANCHESTER CITY', 2),
    ('HIS 150TH', 4), ('SAME OPPONENT', 2), ('SAME DATE', 2), ('EXACTLY SIX', 2), ('YEARS LATER', 2),
    ('BOTH FOR', 2), ('MANCHESTER UNITED', 2), ('THEN HE WENT', 3), ('BACK TO EVERTON', 3),
    ('AFTER 13 YEARS', 3), ('AWAY', 1), ('TWO SHORT OF', 3), ('200', 2),
    ('AT THE ETIHAD', 3), ('DOMINIC CALVERT-LEWIN', 2), ('FOUND HIM', 2), ('IN THE BOX', 3),
    ('35 MINUTES', 3), ('GOAL 200', 3), ('CITY AGAIN', 2),
    ('ONLY ALAN SHEARER', 3), ('HAD REACHED IT', 3), ('BEFORE HIM', 2),
]
EMPHASIS = {'50TH', 'HIS 150TH', 'SAME DATE', 'MANCHESTER CITY', 'MANCHESTER UNITED', 'BACK TO EVERTON', '35 MINUTES', 'GOAL 200', 'CITY AGAIN'}
FACTS = [
    (10, 59, 'EVERTON ARCHIVE · 2017'), (60, 110, '09 DEC 2006'),
    (113, 174, '09 DEC 2012'), (178, 230, '09 DEC 2006 / 09 DEC 2012'),
    (295, 418, 'RETURNED TO EVERTON · JUL 2017'),
    (424, 452, 'ETIHAD · 21 AUG 2017'), (452, 491, 'CALVERT-LEWIN · OCT 2017'),
    (491, 551, 'ETIHAD · 21 AUG 2017'),
]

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
    rooney = photo('rooney-cover.jpg').crop((335, 24, 1260, 1080))
    calvert = photo('calvert-cover.jpg').crop((610, 30, 1330, 1080)).point(lambda level: round(255 * (level / 255) ** 0.79))
    stadium = photo('etihad-cover.jpg')
    frame = backdrop(stadium, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(0, 510), xy(1080, 180), xy(1080, 1151), xy(0, 1370)], fill='#17428a')
    draw.polygon([xy(865, 82), xy(1080, 12), xy(1080, 1305), xy(883, 1186)], fill='#9a242f')
    draw.rectangle((*xy(43, 210), *xy(656, 1115)), fill='#ffcb5b')
    draw.rectangle((*xy(680, 352), *xy(1035, 1115)), fill='#ffcb5b')
    frame.paste(fitted(rooney, 603, 895, scale, (.49, .15)), xy(48, 215))
    frame.paste(fitted(calvert, 345, 753, scale, (.18, .23)), xy(685, 357))
    words('WAYNE ROONEY', 351, 1019, 78, 550)
    words('DOMINIC', 856, 975, 64, 307)
    words('CALVERT-LEWIN', 856, 1035, 60, 315)
    words('50  /  150  /  200', 540, 1241, 180, 1010, GOLD)
    words('SAME OPPONENT', 540, 1441, 146, 964)
    words('TWO CLUB SHIRTS', 540, 1595, 81, 934, '#c2daff')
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
    frame.paste(image, (821 - image.width // 2, int(1498 - 22 * sin(pi * phase)) - image.height // 2), image)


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
    art_in = next(begin for begin, _, line in cues if line == 'GOAL 200')
    art = art_in, art_in + 22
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
            for label_in, label_out, caption in FACTS:
                if label_in <= n < label_out:
                    TITLE(ImageDraw.Draw(frame), caption, 540, 470, 48, '#dbebff', max_width=920)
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
    (HERE / '132-rooney-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'original_audio': [], 'confirmed_context_cues': FACTS}, indent=2) + '\n')


if __name__ == '__main__':
    render()
