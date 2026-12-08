"""Edit verified original Madrid reception footage as a vertical football Short."""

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
RECEPTION = 'moncloa-reception.mp4'
HD_RECAP = 'moncloa-hd-WyamseH8SLg.mp4'
CANDLE = 'birthday-candle-17.png'
# The time in the first column is a final frame number. Sources are all Madrid, 15 July.
CUTS = [
    (0, None, None, 'cover photo of Yamal and captain Morata'),
    (10, RECEPTION, 172.53, 'close profile of Yamal beside coach Luis de la Fuente'),
    (75, HD_RECAP, 10.02, 'Yamal with the team beside the coach'),
    (143, RECEPTION, 369.75, 'another angle of Yamal in the champions line-up'),
    (218, RECEPTION, 48.10, 'captain Morata walking in with the trophy'),
    (303, RECEPTION, 87.52, 'Nico Williams steps up to shake hands'),
    (376, HD_RECAP, 16.30, 'detail of the Henri Delaunay Trophy and Spain ribbons'),
    (451, RECEPTION, 394.58, 'Yamal and the coach wearing the winner medal'),
    (503, HD_RECAP, 22.65, 'team members applauding around the trophy'),
    (567, RECEPTION, 72.20, 'team arrives beside the trophy'),
    (622, RECEPTION, 418.10, 'Spain fans raising hands and flags in Madrid'),
    (677, RECEPTION, 430.20, 'captain and team pose with a commemorative number-four shirt'),
    (722, RECEPTION, 440.19, 'wide view of the champions together'),
]


def read(name):
    return json.loads((HERE / name).read_text())


def fit_crop(name, box, size):
    with Image.open(MEDIA / name) as image:
        photo = ImageOps.exif_transpose(image).convert('RGB')
    return photo.crop(box).resize(size, Image.Resampling.LANCZOS)


def cover(scale):
    w, h = W * scale, H * scale
    hero = fit_crop('yamal-original.jpg', (943, 86, 1463, 840), (w, 1566 * scale))
    out = soft_background(hero, (w, h))
    fade = Image.new('L', hero.size)
    fade_draw = ImageDraw.Draw(fade)
    for y in range(hero.height):
        alpha = min(255, max(0, round((1378 * scale - y) * 255 / (380 * scale))))
        fade_draw.line((0, y, w, y), fill=alpha)
    out.paste(hero, (0, -70 * scale), fade)
    panel = fit_crop('morata-original.jpg', (642, 72, 1316, 673), (544 * scale, 486 * scale))
    out.paste('#ffcb58', (452 * scale, 1237 * scale, 1004 * scale, 1731 * scale))
    out.paste(panel, (456 * scale, 1241 * scale))
    draw = ImageDraw.Draw(out)
    title(draw, 'YAMAL TURNED', 527 * scale, 783 * scale, 110 * scale, max_width=936 * scale)
    title(draw, '17', 528 * scale, 974 * scale, 250 * scale, GOLD, max_width=900 * scale)
    title(draw, 'THEN WON THE EUROS', 521 * scale, 1169 * scale, 82 * scale, max_width=917 * scale)
    title(draw, 'SPAIN', 247 * scale, 1422 * scale, 72 * scale, max_width=320 * scale)
    title(draw, '2–1', 248 * scale, 1532 * scale, 127 * scale, GOLD, max_width=340 * scale)
    title(draw, 'ENGLAND', 249 * scale, 1640 * scale, 64 * scale, max_width=340 * scale)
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
    with Image.open(MEDIA / CANDLE) as image:
        rgba = image.convert('RGBA')
    alpha = rgba.getchannel('A')
    assert alpha.getextrema() == (0, 255)
    return ImageOps.contain(rgba.crop(alpha.getbbox()), (195, 234), Image.Resampling.LANCZOS)


def paint_candle(frame, n, first, end):
    p = (n - first) / (end - first - 1)
    bounce = math.sin(p * 6.6) * math.exp(-3.3 * p)
    item = sprite().rotate(-12 + 19 * p + 7 * bounce, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - first + 1) / 3, (end - n) / 4)
    if alpha < 1:
        item.putalpha(item.getchannel('A').point(lambda k: round(k * alpha)))
    frame.paste(item, (808 - item.width // 2, round(1489 - 60 * bounce) - item.height // 2), item)


def captions(alignment):
    cues = []
    for words in alignment['groups']:
        clean = [word['w'].strip(' ,.!?…').upper() for word in words]
        if 'SEVENTEEN' in clean:
            i = clean.index('SEVENTEEN')
            if i:
                cues.append((round(words[0]['s'] * FPS), round(words[i]['s'] * FPS), ' '.join(clean[:i])))
            cues.append((round(words[i]['s'] * FPS), round(words[i]['e'] * FPS + 4), '17'))
            continue
        if clean[:2] == ['FOUR', 'ASSISTS'] and len(clean) == 3:
            cues.append((round(words[0]['s'] * FPS), round(words[2]['s'] * FPS), '4 ASSISTS'))
            words, clean = words[2:], clean[2:]
        phrase = ' '.join(clean).replace('TWO ONE', '2–1').replace('FOUR ASSISTS', '4 ASSISTS')
        cues.append((round(words[0]['s'] * FPS), round(words[-1]['e'] * FPS + 2), phrase))
    return cues


def render():
    timing, align = read('voice-beat-timing.json'), read('voice-words.json')
    total = max(math.ceil(timing['seconds'] * FPS), CUTS[-1][0] + 8)
    assert 28 * FPS <= total <= 36 * FPS
    cues = captions(align)
    age_start = next(start for start, _, line in cues if line == '17')
    candle = (age_start + 2, age_start + 24)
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
            if moving is not None and (10 <= n < 68 or 591 <= n < 635):
                title(ImageDraw.Draw(frame), 'MADRID · 15 JUL 2024', 523, 520, 47, max_width=805, stroke=5)
            if moving is not None and cue_start <= n < cue_end:
                impact = max(0, 4 - n + cue_start) * 2
                highlight = words in ('17', '2–1', '4 ASSISTS')
                title(ImageDraw.Draw(frame), words, 524, 1040, (149 if highlight else 116) + impact,
                      GOLD if highlight else CREAM, max_width=920)
            if candle[0] <= n < candle[1]:
                assert moving is not None
                paint_candle(frame, n, *candle)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected ceremony frame after selected source window')
        edits.append(dict(first=first, end=end, camera=source, source_in=start,
            source_out=None if start is None else round(start + count / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '156-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits,
        'age_pulse_first': age_start, 'generated_overlay': dict(first=candle[0], end=candle[1], asset=CANDLE,
        region='lower right margin, below complete original picture')}, indent=2) + '\n')


if __name__ == '__main__':
    render()
