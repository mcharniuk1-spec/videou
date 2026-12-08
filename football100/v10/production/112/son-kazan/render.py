"""Build an editorial short from the verified first-hand Korea homecoming cameras and match photos."""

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
RETURN = 'airport-1-720.webm'
TALK = 'airport-2.webm'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/empty-net.png'
GOLD, CREAM, PLUM = '#ffcf62', '#fffdf5', '#101c2c'

# Boundaries in output frames and native camera time in seconds. First-person creator originals.
WINDOWS = [
 (0, None, None, 'Opening genuine editorial cover with Son and Neuer, both from the match'),
 (10, TALK, 1.0, 'Son holding the microphone as supporters line the stage at Incheon on 29 June'),
 (45, RETURN, 55.0, 'Supporters raise their phones as the footballers approach the stage'),
 (77, RETURN, 265.8, 'South Korea players lined up for the airport welcome'),
 (119, RETURN, 31.7, 'Press and fans wait along the concourse before the ceremony'),
 (147, RETURN, 136.6, 'Wide team line-up set against the national association stage'),
 (175, RETURN, 402.3, 'Squad from the uncut arrival camera, flashes light up the team line'),
 (213, TALK, 32.8, 'Original press appearance after Son’s turn'),
 (249, RETURN, 220.9, 'Flags and scarves visible as the crowd records the South Korean team'),
 (289, TALK, 10.7, 'Attendee camera picks up the player leaving the microphone'),
 (328, RETURN, 352.2, 'The returning squad in red scarves as real match photo appears above'),
 (359, TALK, 47.8, 'Player approaches the microphones, foreground clear'),
 (393, RETURN, 539.1, 'Supporters raise banners around the South Korea line-up'),
 (416, TALK, 4.3, 'Son in the pre-transition interview setup, 29 June'),
 (458, RETURN, 71.9, 'Handheld cameras and flag in the crowd before the team pose'),
 (490, RETURN, 186.6, 'Original widely framed team line as the other Group F result is told'),
 (519, RETURN, 489.0, 'Flashes and players turn in the formal team photograph'),
 (550, RETURN, 88.8, 'Attendees lift several phones and turn towards the national team'),
 (582, RETURN, 578.8, 'Crowd turns and lifts phones as footballers leave the KFA stage'),
 (604, RETURN, 310.3, 'The Korean line-up facing their home supporters'),
 (643, RETURN, 541.6, 'South Korea players turn towards home supporters before leaving the stage'),
 (681, RETURN, 446.1, 'Airport crowd cheers and photographers fire flashes'),
 (716, RETURN, 121.1, 'Supporters and players share the final frame of the homecoming'),
]

DISPLAY = [
 ('SON HEUNG-MIN',2), ('SCORED INTO',2), ('AN EMPTY NET',3), ('MEXICO',1), ('WENT THROUGH',2),
 ('IN KAZAN',2), ('THE DEFENDING CHAMPIONS',3), ('STILL NEEDED',2), ('A GOAL',2),
 ('WHEN KIM YOUNG-GWON',3), ('STRUCK AFTER',2), ('90+3′',3),
 ('AT 90+6′',4), ('MANUEL NEUER',2), ('HAD GONE FORWARD',3), ('KOREA SENT IT',3), ('LONG',1),
 ('SON HAD',2), ('AN OPEN GOAL',3), ('IN THE OTHER',3), ('GAME',1), ('MEXICO LOST',2),
 ('3–0',2), ('TO SWEDEN',2), ('MEANWHILE',1), ('MEXICO’S FANS',2), ('CELEBRATED',1),
 ('SOUTH KOREA WON',3), ('THE GAME',2), ('AND WENT HOME',3), ('MEXICO GOT',2),
 ('THE TICKET',2), ('TO THE',2), ('LAST 16',2),
]
EMPHASIS = {'SON HEUNG-MIN','AN EMPTY NET','MEXICO','90+3′','AT 90+6′','MANUEL NEUER',
 'AN OPEN GOAL','3–0','SOUTH KOREA WON','AND WENT HOME','LAST 16'}
FACTS = [(10, 112, 'INCHEON · 29 JUN 2018'), (548, 621, 'KOREA HOMECOMING · 29 JUN')] 
# In-match stills, displayed in the top margin over a fully visible moving camera.
PHOTOGRAPHS = [(251, 272, 'match-40.jpg'), (328, 350, 'match-48.jpg')]
# Major framing changes retain the complete native image in the top companion panel.
PORTRAIT_CROPS = {
    10: (392, 156, 818, 608),        # Son holding the microphone
    45: (277, 153, 710, 608),        # Supporters lifting phones while players arrive
    77: (540, 151, 977, 608),        # Two rows of returning Korean players
    119: (163, 153, 611, 608),       # Press cameras and motion on the arrivals concourse
    147: (395, 181, 828, 608),       # Athletes turn in the formal welcome line
    175: (553, 181, 995, 608),       # Scarf detail on a second cluster of athletes
    213: (153, 172, 590, 608),       # Player crossing the carpet after Son’s turn
    289: (328, 154, 766, 608),       # Interview close companion to the 90+6 pulse
    393: (425, 164, 868, 608),       # Homecoming team, scarves and waving fans
    416: (269, 159, 705, 608),       # Son turns away holding a microphone
    550: (327, 177, 769, 608),       # The labelled Korean homecoming crowd
    604: (411, 147, 850, 608),       # Homecoming team reacting to fans
    643: (548, 168, 982, 608),       # At the far end of the line, players move past the press
}
WIDE_BAND = (0, 540, 1080, 608)
COMPANION_BAND = (172, 68, 736, 414)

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
    son = photo('match-17.jpg').crop((990, 175, 2060, 1550))
    neuer = photo('match-10.jpg').crop((1390, 430, 2160, 1750))
    stadium = photo('match-48.jpg')
    frame = backdrop(stadium, (W * scale, H * scale))
    draw = ImageDraw.Draw(frame)

    def xy(x, y):
        return x * scale, y * scale

    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(draw, value, x * scale, y * scale, font_size * scale, colour, max_width=max_width * scale)

    draw.polygon([xy(0, 488), xy(1080, 215), xy(1080, 1112), xy(0, 1360)], fill='#9a162b')
    draw.polygon([xy(920, 156), xy(1080, 60), xy(1080, 1510), xy(892, 1170)], fill='#127357')
    draw.rectangle((*xy(43, 210), *xy(656, 1115)), fill='#ffcb5b')
    draw.rectangle((*xy(680, 352), *xy(1035, 1115)), fill='#ffcb5b')
    frame.paste(fitted(son, 603, 895, scale, (.38, .12)), xy(48, 215))
    frame.paste(fitted(neuer, 345, 753, scale, (.46, .06)), xy(685, 357))
    words('SON HEUNG-MIN', 351, 1019, 78, 550)
    words('MANUEL NEUER', 856, 1015, 60, 315)
    words('2–0 IN KAZAN', 540, 1241, 180, 1010, GOLD)
    words('SON SCORED.', 540, 1438, 151, 922)
    words('MEXICO WENT THROUGH.', 540, 1600, 96, 970, '#d4fce4')
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    frame.paste(badge, xy(372, 1790), badge)
    return frame

def motion(camera, start, count, portrait_crop=None):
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
        if portrait_crop is None:
            frame.paste(image, WIDE_BAND[:2])
        else:
            close = ImageOps.fit(image.crop(portrait_crop), (1080, 1160), Image.Resampling.LANCZOS)
            frame.paste(close, (0, 550))
            x, y, width, height = COMPANION_BAND
            companion = image.resize((width, height), Image.Resampling.LANCZOS)
            frame.paste(companion, (x, y))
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
    return ImageOps.contain(item.crop(mask.getbbox()), (323, 190), Image.Resampling.LANCZOS)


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


@lru_cache(maxsize=3)
def match_still(name):
    frame = ImageOps.contain(photo(name), (591, 380), Image.Resampling.LANCZOS)
    return frame.convert('RGB')


def render():
    total = frames_total()
    assert 28 * FPS <= total <= 36 * FPS, total
    schedule = [window for window in WINDOWS if window[0] < total]
    cues = captions(load('voice-words.json'))
    art_in = next(begin for begin, _, line in cues if line == 'AN OPEN GOAL')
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
        portrait_crop = PORTRAIT_CROPS.get(first)
        frames = motion(camera, start, count, portrait_crop) if camera else None
        for n in range(first, end):
            frame = next(frames) if frames is not None else poster.copy()
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            begin, stop, words = cues[active]
            if first != 0 and begin <= n < stop:
                highlight = words in EMPHASIS
                size = (148 if highlight else 115) + max(0, 4 - n + begin) * 2
                caption_y = 1334 if portrait_crop else 1227
                TITLE(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=935)
            for label_in, label_out, caption in FACTS:
                if label_in <= n < label_out:
                    TITLE(ImageDraw.Draw(frame), caption, 540, 512 if portrait_crop else 479, 50, '#e8ecf1', max_width=920)
            for photo_in, photo_out, name in PHOTOGRAPHS:
                if photo_in <= n < photo_out:
                    still = match_still(name)
                    x, y = (W - still.width) // 2, 482 - still.height
                    ImageDraw.Draw(frame).rectangle((x-3, y-3, x+still.width+3, y+still.height+3), outline=GOLD, width=3)
                    frame.paste(still, (x, y))
                    TITLE(ImageDraw.Draw(frame), 'KAZAN · MATCH PHOTO', 540, 501, 44, '#e8ecf1', max_width=920)
            if art[0] <= n < art[1]:
                animate_football(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        end_source = None if start is None else round(start + count / FPS, 7)
        edits.append(dict(first=first, end=end, camera=camera, source_in=start, source_out=end_source, context=context, native_band=list(COMPANION_BAND if portrait_crop else WIDE_BAND) if camera else None))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '112-son-kazan-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits, 'caption_pulses': cues,
        'generated_overlay': dict(first=art[0], end=art[1], asset=ART, region='lower right over continuing original motion, clear of camera panel and subtitles'),
        'original_audio': [], 'confirmed_context_cues': FACTS, 'match_stills_overlay': PHOTOGRAPHS, 'main_moving_portrait_crops': PORTRAIT_CROPS}, indent=2) + '\n')


if __name__ == '__main__':
    render()
