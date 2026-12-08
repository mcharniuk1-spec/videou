"""Cut Real Madrid's original Kyiv cameras with a dark neo-synthwave treatment."""

from functools import lru_cache
import json
import math
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
MEDIA, OUT = HERE / 'media', HERE / 'export'
PRODUCTION = HERE.parents[1]
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
title, soft_background = REFERENCE['title'], REFERENCE['soft_background']
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
W, H, FPS = 1080, 1920, 24
CYAN, PINK, WHITE = '#81f3ff', '#ea96ff', '#fffefa'
FILM = 'real-madrid-Se_I2WYUEvw.mp4'
LOCKER = 'real-madrid-WHhiath5fC8.mp4'
STOPWATCH = 'stopwatch.png'
# Each cut starts at an output frame boundary. No broadcast or game action is used.
CUTS = [
    (0, None, None, 'Cover with Bale and Zidane from Kyiv'),
    (10, FILM, 632.65, 'Post-match: Casemiro greets Bale in the No. 11 shirt'),
    (83, FILM, 179.1, 'Before kick-off: Real Madrid dressing-room preparations'),
    (147, FILM, 306.15, 'Before kick-off: Zidane addresses the team'),
    (212, FILM, 399.55, 'Before kick-off: the team huddles'),
    (275, LOCKER, 17.38, 'After the final: Marcelo congratulates Ramos in the dressing room'),
    (340, LOCKER, 4.25, 'After the final: Isco congratulates Ramos beside the trophy'),
    (407, FILM, 716.00, 'After the final: a smiling Bale holds his phone'),
    (476, LOCKER, .88, 'After the final: Ramos brings the trophy round the dressing room'),
    (539, FILM, 743.30, 'After the final: Isco smiles as he accepts congratulations'),
    (604, FILM, 719.88, 'After the final: Varane calls Gareth Bale an alien'),
    (671, LOCKER, 48.80, 'After the final: players sing in the dressing room'),
    (738, FILM, 839.85, 'After the final: the trophy is carried out'),
]


def read(name):
    return json.loads((HERE / name).read_text())


def night_background(panel, size=(W, H)):
    return Image.blend(soft_background(panel, size), Image.new('RGB', size, '#100b2e'), .50)


def cover(scale):
    w, h = W * scale, H * scale
    with Image.open(MEDIA / 'kyiv-873594.jpg') as photo:
        hero = photo.convert('RGB')
    out = night_background(hero, (w, h))
    hero = hero.resize((w, 720 * scale), Image.Resampling.LANCZOS)
    out.paste(hero, (0, 160 * scale))
    with Image.open(MEDIA / 'zidane-kyiv.jpg') as photo:
        coach = ImageOps.fit(photo.convert('RGB'), (318 * scale, 370 * scale),
                            Image.Resampling.LANCZOS, centering=(.5, .15))
    draw = ImageDraw.Draw(out)
    draw.rounded_rectangle((627 * scale, 1267 * scale, 953 * scale, 1645 * scale), radius=13 * scale, fill=CYAN)
    out.paste(coach, (631 * scale, 1271 * scale))
    title(draw, 'BALE STARTED', 526 * scale, 971 * scale, 103 * scale, max_width=895 * scale)
    title(draw, 'ON THE BENCH', 526 * scale, 1094 * scale, 109 * scale, max_width=930 * scale)
    title(draw, '2 GOALS', 321 * scale, 1361 * scale, 125 * scale, CYAN, max_width=487 * scale)
    title(draw, 'IN THE FINAL', 321 * scale, 1491 * scale, 66 * scale, max_width=500 * scale)
    title(draw, 'KYIV · 2018', 321 * scale, 1587 * scale, 46 * scale, PINK, max_width=430 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, (369 * scale, 1755 * scale), badge)
    return out


def documentary_frames(source, start, count):
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(MEDIA / source),
        '-an', '-vf', 'fps=24,scale=1080:608:flags=lanczos,format=rgb24', '-frames:v', str(count),
        '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    stride = 1080 * 608 * 3
    for _ in range(count):
        pixels = decoder.stdout.read(stride)
        if len(pixels) != stride:
            raise RuntimeError(f'Incomplete original camera interval at {start}')
        panel = Image.frombytes('RGB', (1080, 608), pixels)
        frame = night_background(panel)
        frame.paste(panel, (0, 615))
        yield frame
    decoder.stdout.close()
    if decoder.wait():
        raise RuntimeError(f'Original camera decode failed at {start}')


@lru_cache(maxsize=1)
def sprite():
    with Image.open(MEDIA / STOPWATCH) as image:
        rgba = image.convert('RGBA')
    alpha = rgba.getchannel('A')
    assert alpha.getextrema() == (0, 255)
    return ImageOps.contain(rgba.crop(alpha.getbbox()), (226, 258), Image.Resampling.LANCZOS)


def paint_stopwatch(frame, n, first, end):
    p = (n - first) / (end - first - 1)
    bounce = math.sin(p * 7.3) * math.exp(-3.3 * p)
    item = sprite().rotate(-12 + 19 * p + 7 * bounce, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - first + 1) / 3, (end - n) / 4)
    if alpha < 1:
        item.putalpha(item.getchannel('A').point(lambda k: round(k * alpha)))
    frame.paste(item, (810 - item.width // 2, round(1409 - 60 * bounce) - item.height // 2), item)


def captions(alignment):
    display = [
        ('GARETH BALE', 2), ('STARTED', 1), ('THE FINAL', 2), ('ON THE BENCH', 3),
        ('BENZEMA', 1), ('PUT MADRID AHEAD', 3), ('MANÉ', 1), ('PULLED LIVERPOOL LEVEL', 3),
        ('IN THE', 2), ('61ST MINUTE', 2), ('ZIDANE SENT', 2), ('BALE ON', 2), ('FOR ISCO', 2),
        ('THREE MINUTES LATER', 3), ('BALE MET', 2), ("MARCELO’S CROSS", 2), ('WITH AN', 2), ('OVERHEAD KICK', 2),
        ('2–1 MADRID', 3), ('HE SCORED AGAIN', 3), ('IN THE', 2), ('83RD', 1),
        ('THE FIRST', 2), ('EUROPEAN CUP FINAL', 3), ('SUBSTITUTE', 1), ('TO SCORE TWICE', 3),
        ('IN THE', 2), ('DRESSING ROOM', 2), ('VARANE CALLED BALE', 3), ('AN ALIEN', 2),
        ('MADRID BEAT LIVERPOOL', 3), ('3–1', 2), ('THREE CHAMPIONS LEAGUES', 3), ('IN A ROW', 3),
    ]
    start = 0
    cues = []
    for line, count in display:
        words = alignment['words'][start:start + count]
        if len(words) != count:
            raise ValueError(f'Incomplete caption group {line!r} near spoken token {start}')
        begin, end = round(words[0]['s'] * FPS), round(words[-1]['e'] * FPS + 3)
        cues.append((begin, end, line))
        start += count
    assert start == len(alignment['words']), (start, len(alignment['words']))
    return cues


def render():
    timing, align = read('voice-beat-timing.json'), read('voice-words.json')
    total = max(math.ceil(timing['seconds'] * FPS), CUTS[-1][0] + 8)
    assert 28 * FPS <= total <= 36 * FPS
    cues = captions(align)
    three_min = next(start for start, _, line in cues if line == 'THREE MINUTES LATER')
    accent_first = max(275, three_min)
    accent = (accent_first, accent_first + 21)
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '17', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, source, start, context), (end, _, _, _) in zip(CUTS, [*CUTS[1:], (total, None, None, None)]):
        count = end - first
        assert 0 < count <= 85, (first, end)
        moving = documentary_frames(source, start, count) if source else None
        for n in range(first, end):
            frame = next(moving) if moving is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            label = None
            if 10 <= n < 60:
                label = 'KYIV · AFTER THE FINAL'
            elif 83 <= n < 132:
                label = 'BEFORE KICK-OFF'
            elif 275 <= n < 322:
                label = 'AFTER THE FINAL'
            if label:
                title(ImageDraw.Draw(frame), label, 523, 545, 45, max_width=825, stroke=5)
            if moving is not None and cue_start <= n < cue_end:
                impact = max(0, 4 - n + cue_start) * 2
                highlight = words in ('61ST MINUTE', '2–1 MADRID', '83RD', '3–1')
                size = (146 if highlight else 115) + impact
                if source == FILM and first in (407, 604):
                    # Respect the documentary's own captions near the bottom of these shots.
                    y = 1062
                else:
                    y = 1040
                title(ImageDraw.Draw(frame), words, 524, y, size, CYAN if highlight else WHITE, max_width=920)
            if accent[0] <= n < accent[1]:
                assert moving is not None
                paint_stopwatch(frame, n, *accent)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected original frame after selected source window')
        edits.append(dict(first=first, end=end, camera=source, source_in=start,
            source_out=None if start is None else round(start + count / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '158-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits,
        'caption_pulses': cues, 'generated_overlay': dict(first=accent[0], end=accent[1], asset=STOPWATCH,
        region='lower right margin, below complete original picture')}, indent=2) + '\n')


if __name__ == '__main__':
    render()
