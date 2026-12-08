"""Render the away-goals story with the federation’s genuine press cameras."""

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
GOLD, CREAM, GREEN, RED = '#ffd36e', '#fffefa', '#1d8f6c', '#ce4458'
POST = 'mexico-post.mp4'
PRE = 'mexico-pre.mp4'
STADIUM = 'mexico-stadium.mp4'
SPRITE = 'two-away-goals.png'
SCORES = (389, 446)


def cuts(voice):
    quote = round(voice['beats'][4]['start'] * FPS)
    return [
        (0, None, None, None, 'Opening cover: Rafael Márquez and an archive portrait of Jesús Corona'),
        (10, POST, 796.70, 'AFTER THE MATCH · 17 NOV', 'Rafael Márquez takes a question after the second leg'),
        (80, PRE, 418.10, 'BEFORE THE MATCH · 16 NOV', 'Rafael Márquez and César Montes at the pre-match media session'),
        (145, PRE, 1253.20, 'MÁRQUEZ AND CÉSAR MONTES', 'César Montes at the pre-match media session'),
        (212, POST, 968.03, 'AFTER THE MATCH · 17 NOV', 'Rafael Márquez answers questions after the second leg'),
        (260, STADIUM, 1248.22, 'FIXTURE ANNOUNCEMENT · 14 OCT', 'Federation and venue officials display team shirts at the fixture announcement'),
        (320, POST, 1133.03, 'AFTER THE MATCH · 17 NOV', 'Márquez gestures after the home leg'),
        (380, POST, 1328.33, None, 'Márquez listens during his post-match interview'),
        (443, PRE, 1140.20, 'BEFORE THE MATCH · 16 NOV', 'Márquez speaks before the home leg as Montes listens'),
        (493, POST, 1177.30, 'AFTER THE MATCH · 17 NOV', 'Márquez discusses the qualifying result'),
        (quote, POST, 836.45, 'MÁRQUEZ · TRANSLATED', 'Márquez’s original Spanish reaction about his first win'),
        (592, POST, 1022.72, None, 'Márquez addresses the next opponent, the United States'),
        (644, POST, 1343.80, None, 'Márquez at the closing of his post-match presser'),
    ]



def read(name):
    return json.loads((HERE / name).read_text())


def background(panel, size=(W, H)):
    return Image.blend(soft_background(panel, size), Image.new('RGB', size, '#071f1d'), .42)


def corona_photo(size):
    with Image.open(MEDIA / 'corona-porto-2018.jpg') as image:
        return ImageOps.fit(image.convert('RGB').crop((71, 3, 384, 431)), size,
                            Image.Resampling.LANCZOS, centering=(.5, .15))


def cover(scale):
    w, h = W * scale, H * scale
    with Image.open(MEDIA / 'marquez-post-portrait.jpg') as image:
        photo = image.convert('RGB')
    out = background(photo, (w, h))
    draw = ImageDraw.Draw(out)
    hero = ImageOps.fit(photo.crop((447, 167, 946, 674)), (987 * scale, 947 * scale),
                        Image.Resampling.LANCZOS, centering=(.5, .15))
    draw.rounded_rectangle((36 * scale, 126 * scale, 1035 * scale, 1085 * scale), radius=13 * scale, fill=GREEN)
    out.paste(hero, (42 * scale, 132 * scale))
    draw.rounded_rectangle((691 * scale, 1270 * scale, 1019 * scale, 1634 * scale), radius=12 * scale, fill=GOLD)
    out.paste(corona_photo((316 * scale, 352 * scale)), (697 * scale, 1276 * scale))
    title(draw, '3–3 ON AGGREGATE', 526 * scale, 1175 * scale, 104 * scale, GOLD, max_width=917 * scale)
    title(draw, 'WHY MEXICO', 359 * scale, 1356 * scale, 91 * scale, max_width=615 * scale)
    title(draw, 'WENT THROUGH', 359 * scale, 1473 * scale, 82 * scale, max_width=616 * scale)
    title(draw, 'TECATITO CORONA', 856 * scale, 1671 * scale, 33 * scale, max_width=329 * scale)
    title(draw, 'PORTO · 2018 ARCHIVE', 856 * scale, 1717 * scale, 23 * scale, max_width=320 * scale)
    title(draw, 'MEXICO V JAMAICA', 359 * scale, 1599 * scale, 46 * scale, max_width=590 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, (369 * scale, 1780 * scale), badge)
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
    return ImageOps.contain(rgba.crop(alpha.getbbox()), (231, 138), Image.Resampling.LANCZOS)


def paint_balls(frame, n, first, end):
    p = (n - first) / (end - first - 1)
    bounce = math.sin(p * 7.3) * math.exp(-3.3 * p)
    item = sprite().rotate(-12 + 19 * p + 7 * bounce, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - first + 1) / 3, (end - n) / 4)
    if alpha < 1:
        item.putalpha(item.getchannel('A').point(lambda k: round(k * alpha)))
    frame.paste(item, (800 - item.width // 2, round(1586 - 30 * bounce) - item.height // 2), item)


def captions(alignment):
    display = [
        ('3–3', 1), ('ON AGGREGATE', 2), ('HERE’S WHY', 2), ('MEXICO WENT THROUGH', 3),
        ('JAMAICA LED', 2), ('3–0', 1), ('IN KINGSTON', 2), ('GILBERTO MORA', 2), ('AND JULIÁN QUIÑONES', 3),
        ('PULLED TWO BACK', 3), ('AT HOME', 2), ('TECATITO CORONA', 2), ('STRUCK WITH', 2), ('HIS LEFT', 2),
        ('IN THE', 2), ('35TH MINUTE', 2), ('1–0', 1), ('3–3 OVERALL', 2), ('TWO AWAY GOALS', 3),
        ('FOR MEXICO', 2), ('NONE FOR JAMAICA', 3), ('THAT WAS', 2), ('THE TIEBREAKER', 2),
        ('WE WERE LOOKING', 3), ('FOR THAT', 2), ('FIRST WIN', 2), ('NEXT UP', 2), ('THE UNITED STATES', 3),
        ('IN THE SEMI-FINAL', 3),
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
    accent_first = next(start for start, _, word in cues if word == 'TWO AWAY GOALS')
    art = (accent_first, accent_first + 19)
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
    for (first, camera, start, label, context), (end, _, _, _, _) in zip(windows, [*windows[1:], (total, None, None, None, None)]):
        count = end - first
        assert 0 < count <= 85, (first, end)
        moving = documentary_frames(camera, start, count) if start is not None else None
        for n in range(first, end):
            frame = next(moving) if moving is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            if label and n - first < 46:
                title(ImageDraw.Draw(frame), label, 523, 544, 44, max_width=905, stroke=5)
            if moving is not None and cue_start <= n < cue_end:
                impact = max(0, 4 - n + cue_start) * 2
                highlight = words in ('3–3', '3–0', '35TH MINUTE', '1–0', '3–3 OVERALL', 'TWO AWAY GOALS', 'FIRST WIN')
                size = (148 if highlight else 115) + impact
                title(ImageDraw.Draw(frame), words, 524, 1048, size, GOLD if highlight else CREAM, max_width=915)
            if 275 <= n < 337:
                tile = corona_photo((165, 212))
                draw = ImageDraw.Draw(frame)
                draw.rounded_rectangle((755, 1306, 930, 1528), radius=6, fill=GOLD)
                frame.paste(tile, (760, 1311))
                title(draw, 'CORONA · PORTO 2018', 841, 1559, 34, max_width=336, stroke=4)
            if SCORES[0] <= n < SCORES[1]:
                draw = ImageDraw.Draw(frame)
                for x, name, result in ((309, 'KINGSTON · LEG 1', 'JAM 3–2 MEX'), (762, 'GUADALUPE · LEG 2', 'MEX 1–0 JAM')):
                    draw.rounded_rectangle((x-210, 1322, x+210, 1508), radius=16, fill='#081e1a', outline='#4ab198', width=4)
                    title(draw, name, x, 1365, 37, max_width=375, stroke=4)
                    title(draw, result, x, 1447, 68, GOLD, max_width=370, stroke=5)
            if art[0] <= n < art[1]:
                assert moving is not None
                paint_balls(frame, n, *art)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected original frame after selected source window')
        edits.append(dict(first=first, end=end, camera=camera, source_in=start,
            source_out=None if start is None else round(start + count / FPS, 6), context=context, label=label))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    original_audio = [dict(first_frame=round(timing['beats'][i]['start'] * FPS),
        end_seconds=timing['beats'][i]['end'], camera=plan['source'], actor=plan['actor'],
        source_in=plan['source_in'], source_out=plan['source_out'])
        for i, plan in enumerate(read('render-plan.json')['beats']) if 'source' in plan]
    (HERE / '144-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edits,
        'caption_pulses': cues, 'generated_overlay': dict(first=art[0], end=art[1], asset=SPRITE,
        region='lower right margin, below complete original picture'), 'original_audio': original_audio,
        'scorecard_overlay': {'first': SCORES[0], 'end': SCORES[1]}}, indent=2) + '\n')


if __name__ == '__main__':
    render()
