"""Build a motion-first episode out of Carl Setterlund’s same-night recordings."""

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
GOLD, CREAM, RED = '#ffd36e', '#fffefa', '#cb3e53'
FULL = 'donovan-full.webm'
HD = 'donovan-hd.webm'
JOZY = 'altidore.webm'
COACH = 'donovan-klinsmann.webm'
SPRITE = 'ball-post.png'


def cuts(voice):
    quotes = [round(voice['beats'][i]['start'] * FPS) for i in (0, 3, 5)]
    assert quotes[0] == 10
    return [
        (0, None, None, 'Opening cover: Donovan and Altidore'),
        (10, FULL, 423.89, 'Donovan makes his goalpost joke with original sound'),
        (64, HD, 24.00, 'Donovan smiles and signals from the press table'),
        (122, FULL, 101.55, 'Donovan sits at the microphone after his final cap'),
        (189, COACH, 267.35, 'Klinsmann answers questions about the match'),
        (245, JOZY, 22.20, 'Teammate Jozy Altidore after the match'),
        (quotes[1], JOZY, 34.88, 'Altidore recalls the backheel with original sound'),
        (356, HD, 16.25, 'Donovan gestures as he takes a question'),
        (417, FULL, 428.02, 'Donovan reflects on the shot and the goalpost'),
        (465, COACH, 253.85, 'Klinsmann at the press table after the match'),
        (534, FULL, 547.85, 'Donovan answers a late question'),
        (585, JOZY, 43.30, 'Altidore reflects on his teammate'),
        (quotes[2], FULL, 17.74, 'Donovan’s reaction to his farewell, with original sound'),
    ]



def read(name):
    return json.loads((HERE / name).read_text())


def background(panel, size=(W, H)):
    return Image.blend(soft_background(panel, size), Image.new('RGB', size, '#120f26'), .24)


def cover(scale):
    w, h = W * scale, H * scale
    with Image.open(MEDIA / 'donovan-portrait.jpg') as image:
        photo = image.convert('RGB')
    out = background(photo, (w, h))
    draw = ImageDraw.Draw(out)
    hero = ImageOps.fit(photo.crop((455, 122, 1133, 801)), (987 * scale, 947 * scale),
                        Image.Resampling.LANCZOS, centering=(.5, .15))
    draw.rounded_rectangle((36 * scale, 132 * scale, 1035 * scale, 1091 * scale), radius=13 * scale, fill=RED)
    out.paste(hero, (42 * scale, 138 * scale))
    with Image.open(MEDIA / 'altidore-portrait.jpg') as image:
        inset = image.convert('RGB').crop((303, 34, 638, 408))
    helper = ImageOps.fit(inset, (317 * scale, 352 * scale), Image.Resampling.LANCZOS)
    draw.rounded_rectangle((677 * scale, 1285 * scale, 1006 * scale, 1649 * scale), radius=12 * scale, fill=GOLD)
    out.paste(helper, (683 * scale, 1291 * scale))
    title(draw, 'DONOVAN WAS', 524 * scale, 1172 * scale, 106 * scale, max_width=917 * scale)
    title(draw, 'INCHES FROM', 361 * scale, 1341 * scale, 88 * scale, max_width=615 * scale)
    title(draw, 'GOAL 58', 360 * scale, 1473 * scale, 143 * scale, GOLD, max_width=630 * scale)
    title(draw, 'JOZY ALTIDORE', 841 * scale, 1690 * scale, 38 * scale, max_width=325 * scale)
    title(draw, 'USA · OCTOBER 2014', 360 * scale, 1606 * scale, 46 * scale, max_width=607 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, (369 * scale, 1775 * scale), badge)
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
        frame = background(panel)
        frame.paste(panel, (0, 615))
        yield frame
    decoder.stdout.close()
    if decoder.wait():
        raise RuntimeError(f'Original camera decode failed at {start}')


@lru_cache(maxsize=1)
def sprite():
    with Image.open(MEDIA / SPRITE) as image:
        rgba = image.convert('RGBA')
    alpha = rgba.getchannel('A')
    assert alpha.getextrema() == (0, 255)
    return ImageOps.contain(rgba.crop(alpha.getbbox()), (249, 259), Image.Resampling.LANCZOS)


def paint_post(frame, n, first, end):
    p = (n - first) / (end - first - 1)
    bounce = math.sin(p * 7.3) * math.exp(-3.3 * p)
    item = sprite().rotate(-12 + 19 * p + 7 * bounce, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - first + 1) / 3, (end - n) / 4)
    if alpha < 1:
        item.putalpha(item.getchannel('A').point(lambda k: round(k * alpha)))
    frame.paste(item, (770 - item.width // 2, round(1430 - 40 * bounce) - item.height // 2), item)


def captions(alignment):
    display = [
        ('I THINK', 2), ('THE GOAL', 2), ('WAS OFF-CENTRED', 2), ('A LITTLE BIT', 3),
        ('LANDON DONOVAN', 2), ('WAS INCHES', 2), ('FROM GOAL 58', 3), ('IT WAS', 2), ('HIS LAST GAME', 3),
        ('FOR THE U.S.', 3), ('IN THE', 2), ('25TH MINUTE', 2), ('JOZY ALTIDORE’S BACKHEEL', 3),
        ('SENT HIM THROUGH', 3), ('I TRIED', 2), ('TO DO WHAT', 3), ('HE ALWAYS DOES', 3), ('FOR ME', 2),
        ('DONOVAN BEAT', 2), ('THE KEEPER', 2), ('THE SHOT HIT', 3), ('THE FAR POST', 3), ('HE LEFT', 2),
        ('TO A', 2), ('STANDING OVATION', 2), ('IN THE', 2), ('41ST MINUTE', 2), ('HIS 157TH CAP', 6),
        ('ENDED 1–1', 3), ('IT WAS BEYOND', 3), ('MY WILDEST DREAMS', 3), ('FOR SURE', 2),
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
    total = math.ceil(timing['seconds'] * FPS)
    assert 28 <= total / FPS <= 36
    cues = captions(align)
    accent_first = next(start for start, _, word in cues if word == 'THE FAR POST')
    art = (accent_first, accent_first + 22)
    windows = cuts(timing)
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '17', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, camera, start, context), (end, _, _, _) in zip(windows, [*windows[1:], (total, None, None, None)]):
        count = end - first
        assert 0 < count <= (101 if end == total else 85), (first, end)
        moving = documentary_frames(camera, start, count) if start is not None else None
        for n in range(first, end):
            frame = next(moving) if moving is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            if 10 <= n < 65:
                title(ImageDraw.Draw(frame), 'AFTER THE MATCH · 10 OCT 2014', 523, 544, 44, max_width=900, stroke=5)
            if moving is not None and cue_start <= n < cue_end:
                impact = max(0, 4 - n + cue_start) * 2
                highlight = words in ('FROM GOAL 58', '25TH MINUTE', 'THE FAR POST', '41ST MINUTE', 'HIS 157TH CAP', 'ENDED 1–1')
                size = (148 if highlight else 115) + impact
                # The full source names on the interview clips are near the bottom of the picture.
                caption_y = 1002 if camera != JOZY else 1310
                title(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=920)
            if art[0] <= n < art[1]:
                assert moving is not None
                paint_post(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected original frame after selected source window')
        edits.append(dict(first=first, end=end, camera=camera, source_in=start,
            source_out=None if start is None else round(start + count / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    original_audio = [dict(first_frame=round(timing['beats'][i]['start'] * FPS),
        end_seconds=timing['beats'][i]['end'], camera=plan['source'], actor=plan['actor'],
        source_in=plan['source_in'], source_out=plan['source_out'])
        for i, plan in enumerate(read('render-plan.json')['beats']) if 'source' in plan]
    (HERE / '141-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits,
        'caption_pulses': cues, 'generated_overlay': dict(first=art[0], end=art[1], asset=SPRITE,
        region='lower right margin, below complete original picture'), 'original_audio': original_audio}, indent=2) + '\n')


if __name__ == '__main__':
    render()
