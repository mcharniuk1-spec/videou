"""Edit the verified Real Madrid farewell camera for a vertical Short."""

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
GOLD, CREAM = '#ffd053', '#fffefa'
SOURCE = 'real-madrid-farewell.mp4'
HOURGLASS = 'hourglass.png'
# The time in the first column is a final frame number. All footage is original camera.
CUTS = [
    (0, None, None, 'farewell cover with Ramos, Pérez, and actual trophy display'),
    (10, SOURCE, 803.85, 'Ramos beside a European Cup, filmed from table height'),
    (71, SOURCE, 790.15, 'camera pulls back to reveal the trophy display'),
    (135, SOURCE, 656.69, 'tight portrait of Ramos at the farewell'),
    (196, SOURCE, 765.30, 'Ramos walks beside the trophy table'),
    (266, SOURCE, 784.80, 'Ramos settles between the European Cups'),
    (338, SOURCE, 618.85, 'Pérez and Ramos show the badge box to photographers'),
    (407, SOURCE, 631.64, 'Pérez attaches the club badge to Ramos’s jacket'),
    (472, SOURCE, 777.10, 'camera tracks Ramos through the line of cups'),
    (532, SOURCE, 665.70, 'side-angle portrait of Ramos and Pérez during the farewell'),
    (598, SOURCE, 641.50, 'Ramos and Pérez stand next to each other'),
    (662, SOURCE, 796.02, 'wide trophy table before the last portrait'),
    (717, SOURCE, 808.66, 'Ramos smiles beside the silverware'),
]


def read(name):
    return json.loads((HERE / name).read_text())


def fit_crop(name, box, size):
    with Image.open(MEDIA / name) as image:
        photo = ImageOps.exif_transpose(image).convert('RGB')
    return photo.crop(box).resize(size, Image.Resampling.LANCZOS)


def cover(scale):
    w, h = W * scale, H * scale
    hero = fit_crop('face-at-farewell.jpg', (380, 0, 1530, 1010), (w, 948 * scale))
    out = soft_background(hero, (w, h))
    fade = Image.new('L', hero.size)
    fade_draw = ImageDraw.Draw(fade)
    for y in range(hero.height):
        alpha = min(255, max(0, round((945 * scale - y) * 255 / (228 * scale))))
        fade_draw.line((0, y, w, y), fill=alpha)
    out.paste(hero, (0, 0), fade)
    inset = fit_crop('ramos-perez.jpg', (405, 29, 1510, 944), (478 * scale, 397 * scale))
    trophies = fit_crop('trophy-wide.jpg', (280, 164, 1765, 944), (478 * scale, 251 * scale))
    out.paste('#ffcb58', (44 * scale, 1272 * scale, 530 * scale, 1677 * scale))
    out.paste(inset, (48 * scale, 1276 * scale))
    out.paste('#ffcb58', (552 * scale, 1272 * scale, 1038 * scale, 1531 * scale))
    out.paste(trophies, (556 * scale, 1276 * scale))
    draw = ImageDraw.Draw(out)
    title(draw, 'MADRID LINED UP', 525 * scale, 862 * scale, 97 * scale, max_width=936 * scale)
    title(draw, '22', 247 * scale, 1012 * scale, 231 * scale, GOLD, max_width=350 * scale)
    title(draw, 'TROPHIES', 693 * scale, 1026 * scale, 116 * scale, max_width=535 * scale)
    title(draw, 'FOR ONE GOODBYE', 526 * scale, 1172 * scale, 99 * scale, max_width=947 * scale)
    title(draw, 'SERGIO RAMOS', 800 * scale, 1595 * scale, 56 * scale, max_width=448 * scale)
    title(draw, 'JUNE 2021', 800 * scale, 1658 * scale, 38 * scale, max_width=445 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, (369 * scale, 1785 * scale), badge)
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
        frame = soft_background(panel)
        frame.paste(panel, (0, 615))
        yield frame
    decoder.stdout.close()
    if decoder.wait():
        raise RuntimeError(f'Original camera decode failed at {start}')


@lru_cache(maxsize=1)
def sprite():
    with Image.open(MEDIA / HOURGLASS) as image:
        rgba = image.convert('RGBA')
    alpha = rgba.getchannel('A')
    assert alpha.getextrema() == (0, 255)
    return ImageOps.contain(rgba.crop(alpha.getbbox()), (195, 234), Image.Resampling.LANCZOS)


def paint_hourglass(frame, n, first, end):
    p = (n - first) / (end - first - 1)
    bounce = math.sin(p * 6.6) * math.exp(-3.3 * p)
    item = sprite().rotate(-12 + 19 * p + 7 * bounce, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - first + 1) / 3, (end - n) / 4)
    if alpha < 1:
        item.putalpha(item.getchannel('A').point(lambda k: round(k * alpha)))
    frame.paste(item, (808 - item.width // 2, round(1489 - 60 * bounce) - item.height // 2), item)


def captions(alignment):
    # Use the approved spoken tokens with an intentional 1–3-word on-screen edit.
    display = [
        ('REAL MADRID', 2), ('LINED UP', 2), ('22 TROPHIES', 2), ('THEN THEIR CAPTAIN', 3), ('SAID GOODBYE', 2),
        ('SERGIO RAMOS', 2), ('ARRIVED AT 19', 3), ('16 SEASONS', 2), ('671 GAMES', 5), ('101 GOALS', 5),
        ('FLORENTINO PÉREZ', 2), ('GAVE HIM', 2), ("THE CLUB'S", 2), ('GOLD AND DIAMOND', 3), ('BADGE', 1),
        ('THEN CAME', 2), ('THE LAST PHOTO', 3), ('RAMOS LATER SAID', 3), ('HE ACCEPTED', 2),
        ("MADRID'S ONE-YEAR OFFER", 3), ('THE CLUB', 2), ('TOLD HIM', 2), ('IT HAD EXPIRED', 3),
        ('22 TROPHIES', 2), ('ONE GOODBYE', 2), ("HE HADN'T PLANNED", 3),
    ]
    start = 0
    cues = []
    for line, count in display:
        words = alignment['words'][start:start + count]
        assert len(words) == count
        begin, end = round(words[0]['s'] * FPS), round(words[-1]['e'] * FPS + 3)
        cues.append((begin, end, line))
        start += count
    assert start == len(alignment['words'])
    return cues


def render():
    timing, align = read('voice-beat-timing.json'), read('voice-words.json')
    total = max(math.ceil(timing['seconds'] * FPS), CUTS[-1][0] + 8)
    assert 28 * FPS <= total <= 36 * FPS
    cues = captions(align)
    trophy_start = next(start for start, _, line in cues if line == '22 TROPHIES')
    expired_start = next(start for start, _, line in cues if line == 'IT HAD EXPIRED')
    accent = (expired_start, expired_start + 22)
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
        assert 0 < count <= 85
        moving = documentary_frames(source, start, count) if source else None
        for n in range(first, end):
            frame = next(moving) if moving is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            if moving is not None and 10 <= n < 70:
                title(ImageDraw.Draw(frame), 'MADRID · 17 JUNE 2021', 523, 520, 47, max_width=805, stroke=5)
            if moving is not None and cue_start <= n < cue_end:
                impact = max(0, 4 - n + cue_start) * 2
                highlight = words in ('22 TROPHIES', '671 GAMES', '101 GOALS', 'IT HAD EXPIRED')
                title(ImageDraw.Draw(frame), words, 524, 1040, (149 if highlight else 116) + impact,
                      GOLD if highlight else CREAM, max_width=920)
            if accent[0] <= n < accent[1]:
                assert moving is not None
                paint_hourglass(frame, n, *accent)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected ceremony frame after selected source window')
        edits.append(dict(first=first, end=end, camera=source, source_in=start,
            source_out=None if start is None else round(start + count / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '143-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits,
        'trophy_pulse_first': trophy_start, 'generated_overlay': dict(first=accent[0], end=accent[1], asset=HOURGLASS,
        region='lower right margin, below complete original picture')}, indent=2) + '\n')


if __name__ == '__main__':
    render()
