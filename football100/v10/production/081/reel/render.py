"""Re-cut the verified Cubarsí evidence as an authentic, compact vertical Short."""

from functools import lru_cache
from pathlib import Path
import json
import math
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
PRODUCTION = EPISODE.parent
SOURCE = PRODUCTION / '167/media/white-house-ceremony-480p.webm'
OUT = HERE / 'export'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
W, H, FPS = 1080, 1920, 24
CREAM, GOLD = '#fffefa', '#ffd053'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
title, soft_background = REFERENCE['title'], REFERENCE['soft_background']
documentary_frames = REFERENCE['street_frames']
documentary_frames.__globals__.update(MEDIA=SOURCE.parent, SOURCE=SOURCE.name)
# Source windows use the original government camera. The two contiguous award
# windows are split at the edit points and the archive clip contains no gameplay.
MOTION_STARTS = [
    (11, 515.55), (72, 903.60), (127, 155.50), (181, 160.50),
    (249, 911.80), (304, 1077.50), (372, 1050.50),
    (439, 531.95), (490, 534.15), (540, 166.15), (597, 538.35),
]
BALLOT = {'first': 560, 'end': 581, 'asset': '../art/sprites/ballot.png', 'region': 'lower margin'}


def read(name):
    return json.loads((HERE / name).read_text())


@lru_cache(maxsize=8)
def photo(name):
    path = EPISODE / 'media' / (name + '.jpg')
    with Image.open(path) as source:
        im = ImageOps.exif_transpose(source).convert('RGB')
    if name == 'de-ligt':
        return im.crop((168, 0, 558, 497))
    return im


def cover(scale):
    w, h = W * scale, H * scale
    lead = photo('cubarsi')
    base = soft_background(lead, (w, h))
    panel = ImageOps.fit(lead, (w, 1250 * scale), Image.Resampling.LANCZOS, centering=(.5, .15))
    base.paste(panel, (0, 0))
    archive = photo('de-ligt')
    plus = ImageOps.fit(archive, (374 * scale, 495 * scale), Image.Resampling.LANCZOS, centering=(.48, .19))
    base.paste(plus, (637 * scale, 1260 * scale))
    d = ImageDraw.Draw(base)
    title(d, '475 / 500', 529 * scale, 1000 * scale, 162 * scale, GOLD, max_width=955 * scale)
    title(d, 'GOLDEN BOY', 529 * scale, 1170 * scale, 100 * scale, max_width=940 * scale)
    title(d, 'PAU CUBARSÍ', 331 * scale, 1435 * scale, 78 * scale, max_width=555 * scale)
    title(d, 'DE LIGT', 821 * scale, 1658 * scale, 46 * scale, max_width=340 * scale, stroke=5 * scale)
    title(d, '2019 PHOTO', 821 * scale, 1712 * scale, 34 * scale, max_width=340 * scale, stroke=4 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    base.paste(badge, (162 * scale, 1675 * scale), badge)
    return base


def paint_defender(position):
    image = photo('de-ligt')
    zoom = 1 + .10 * position
    w, h = image.width / zoom, image.height / zoom
    x, y = (image.width - w) * .49, (image.height - h) * .22
    patch = image.transform((image.width, image.height), Image.Transform.EXTENT, (x, y, x + w, y + h), Image.Resampling.BICUBIC)
    out = ImageOps.fit(patch, (W, H), Image.Resampling.BICUBIC, centering=(.05, .09))
    title(ImageDraw.Draw(out), '2019 PHOTO', 530, 489, 48, max_width=810, stroke=5)
    return out


@lru_cache(maxsize=1)
def ballot_sprite():
    with Image.open(HERE / BALLOT['asset']) as image:
        return ImageOps.contain(image.convert('RGBA'), (260, 228), Image.Resampling.LANCZOS)


def paint_ballot(frame, n):
    local = n - BALLOT['first']
    progress = local / (BALLOT['end'] - BALLOT['first'] - 1)
    drop = max(0, 1 - progress / .30) ** 2
    spring = math.sin(max(0, progress - .30) * math.tau * 2) * math.exp(-7 * progress)
    token = ballot_sprite().rotate(-12 * drop + 9 * spring, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1, (local + 1) / 3, (BALLOT['end'] - n) / 4)
    if alpha < 1:
        token.putalpha(token.getchannel('A').point(lambda k: round(k * alpha)))
    position = (533 - token.width // 2, round(1531 - 91 * drop - 98 * spring) - token.height // 2)
    assert position[1] + token.getchannel('A').getbbox()[1] >= 1264
    frame.paste(token, position, token)


def plan(timing, alignment):
    total = math.ceil(timing['seconds'] * FPS)
    score_start = round(next(it['s'] for it in alignment['words'] if it['w'] == 'seventy-five') * FPS)
    score_end = round(min(timing['beats'][0]['end'] + .1, score_start / FPS + 1.60) * FPS)
    defender_time = total - 59
    cuts = [(0, 11, 'cover', None)]
    for (first, original), (end, _) in zip(MOTION_STARTS, [*MOTION_STARTS[1:], (defender_time, None)]):
        cuts.append((first, end, 'july', original))
    cuts.append((defender_time, total, 'defender', None))
    return total, cuts, (score_start, score_end)


def caption_overlay(aligned):
    result = []
    for group in aligned['groups']:
        text = ' '.join(x['w'] for x in group).upper().strip(' ,.!?…')
        result.append((round(group[0]['s'] * FPS), round(group[-1]['e'] * FPS), text))
    return result


def render():
    timing = read('voice-beat-timing.json')
    aligned = read('voice-words.json')
    total, cuts, score = plan(timing, aligned)
    cues = caption_overlay(aligned)
    assert 28 * FPS <= total <= 36 * FPS
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '17', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    records = []
    active = 0
    for first, end, kind, source_in in cuts:
        count = end - first
        assert 0 < count <= 84
        moving = documentary_frames(source_in, count) if kind == 'july' else None
        for n in range(first, end):
            position = (n - first) / count
            frame = poster if kind == 'cover' else next(moving) if moving is not None else paint_defender(position)
            while active + 1 < len(cues) and cues[active + 1][0] <= n:
                active += 1
            start, finish, words = cues[active]
            if kind == 'july' and (n < 181 or 540 <= n < 575):
                title(ImageDraw.Draw(frame), 'JULY · FIFA WORLD CUP', 530, 520, 48, max_width=880, stroke=5)
            if kind == 'july' and source_in == 534.15 and position < .7:
                title(ImageDraw.Draw(frame), 'JULY · FIFA BEST YOUNG PLAYER', 530, 520, 48, max_width=880, stroke=5)
            if BALLOT['first'] <= n < BALLOT['end']:
                assert moving is not None
                paint_ballot(frame, n)
            if score[0] <= n < score[1]:
                impact = max(0, 4 - n + score[0]) * 5
                title(ImageDraw.Draw(frame), '475 / 500', 530, 1050, 170 + impact, GOLD)
            elif kind != 'cover' and start <= n < max(start + 3, finish + 2):
                amount = max(0, 3 - n + start) * 3
                title(ImageDraw.Draw(frame), words, 530, 1040, 135 + amount)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected ceremony frame after intended source window')
        records.append(dict(first=first, end=end, visual=kind, source_in=source_in,
                            source_out=None if source_in is None else round(source_in + count / FPS, 6)))
        print(first, end, kind, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Video encoding failed')
    (HERE / 'edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'score_frames': score,
        'generated_overlay': BALLOT, 'shots': records}, indent=2) + '\n')


if __name__ == '__main__':
    render()
