"""Cut Ronaldo’s own club unveiling and later shirt evidence for a vertical Short."""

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
GOLD, CREAM = '#ffc755', '#fffefa'
FILM = 'real-madrid-farewell-source.mp4'
SPRITE = 'shirt-switch.png'
RAUL = 'raul-patrickpedia-2019.jpg'
SPEEDS = {10: .66}
# Each cut is a unique first-party camera window. The tribute and stage clips are later.
CUTS = [
    (0, None, 'Opening cover: Ronaldo and Raúl'),
    (10, 11.48, '2009 unveiling: Ronaldo smiles at the podium, slightly slowed'),
    (42, 2.955, '2009 unveiling: Ronaldo applauds the fans'),
    (93, 6.63, '2009 unveiling: No. 9 walking on stage'),
    (117, 5.08, '2009 unveiling: packed Bernabéu stands'),
    (154, 7.64, '2009 unveiling: No. 9 salutes while facing away from camera'),
    (169, 360.40, 'Later archive: club stage lights at the Bernabéu'),
    (185, 363.91, 'Later archive: club personnel with a trophy at a Madrid civic celebration'),
    (199, 9.56, '2009 unveiling: the back of the No. 9 shirt with the club officials'),
    (245, 12.795, '2009 unveiling: Ronaldo faces the stands'),
    (277, 353.105, '2015 club tribute: Ronaldo and Pérez with the silver boot, then the official photo-op'),
    (338, 361.075, 'Later archive: alternate club-camera view of stage entry and trophy lift'),
    (365, 369.88, 'Later archive: Bernabéu stage lights and Ronaldo graphics'),
    (411, 14.13, '2009 unveiling: actual No. 9 shirt as Ronaldo salutes the crowd'),
    (450, 371.84, 'Later Bernabéu celebration: actual No. 7 shirt, then Ronaldo turns to the camera'),
]
TOTAL = 495
ART = (430, 450)



def read(name):
    return json.loads((HERE / name).read_text())


def background(panel, size=(W, H)):
    return Image.blend(soft_background(panel, size), Image.new('RGB', size, '#170c10'), .31)


def photo(name):
    with Image.open(MEDIA / name) as image:
        return image.convert('RGB')


def cover(scale):
    w, h = W * scale, H * scale
    face = photo('ronaldo-unveiling-face.jpg')
    jersey = photo('ronaldo-unveiling-shirt.jpg')
    out = background(face, (w, h))
    draw = ImageDraw.Draw(out)
    hero = ImageOps.fit(face.crop((390, 85, 914, 628)), (808 * scale, 732 * scale),
                        Image.Resampling.LANCZOS, centering=(.5, .15))
    draw.rounded_rectangle((36 * scale, 188 * scale, 855 * scale, 932 * scale), radius=13 * scale, fill=GOLD)
    out.paste(hero, (42 * scale, 194 * scale))
    inset = jersey.crop((394, 205, 640, 573)).resize((312 * scale, 398 * scale), Image.Resampling.LANCZOS)
    draw.rounded_rectangle((714 * scale, 638 * scale, 1038 * scale, 1048 * scale), radius=12 * scale, fill=GOLD)
    out.paste(inset, (720 * scale, 644 * scale))
    # The moving edition preserves the original whole frame. On the cover retain its crest as drawn in-source.
    source_mark = face.crop((1147, 28, 1212, 114)).resize((71 * scale, 94 * scale), Image.Resampling.LANCZOS)
    out.paste(source_mark, (924 * scale, 256 * scale))
    secondary = raul_photo().resize((274 * scale, 345 * scale), Image.Resampling.LANCZOS)
    draw.rounded_rectangle((721 * scale, 1220 * scale, 1007 * scale, 1577 * scale), radius=12 * scale, fill=GOLD)
    out.paste(secondary, (727 * scale, 1226 * scale))
    title(draw, 'CR7 ARRIVED', 512 * scale, 1130 * scale, 115 * scale, max_width=915 * scale)
    title(draw, 'IN A NO. 9', 373 * scale, 1326 * scale, 151 * scale, GOLD, max_width=650 * scale)
    title(draw, 'SHIRT', 375 * scale, 1460 * scale, 112 * scale, max_width=635 * scale)
    title(draw, 'RAÚL · 2019', 865 * scale, 1621 * scale, 37 * scale, max_width=274 * scale)
    title(draw, 'BERNABÉU · 2009', 370 * scale, 1595 * scale, 51 * scale, max_width=600 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    out.paste(badge, (369 * scale, 1755 * scale), badge)
    return out


@lru_cache(maxsize=1)
def raul_photo():
    return photo(RAUL).crop((15, 235, 689, 1084))


def documentary_frames(source, start, count, speed):
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(MEDIA / source),
        '-an', '-vf', f'setpts=(PTS-STARTPTS)/{speed},fps=24,scale=1080:608:flags=lanczos,format=rgb24', '-frames:v', str(count),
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
    return ImageOps.contain(rgba.crop(alpha.getbbox()), (346, 165), Image.Resampling.LANCZOS)


def paint_switch(frame, n, first, end):
    p = (n - first) / (end - first - 1)
    bounce = math.sin(p * 7.3) * math.exp(-3.3 * p)
    item = sprite().rotate(-12 + 19 * p + 7 * bounce, Image.Resampling.BICUBIC, expand=True)
    alpha = min(1.0, (n - first + 1) / 3, (end - n) / 4)
    if alpha < 1:
        item.putalpha(item.getchannel('A').point(lambda k: round(k * alpha)))
    frame.paste(item, (770 - item.width // 2, round(1410 - 44 * bounce) - item.height // 2), item)


def captions(alignment):
    display = [
        ('CRISTIANO RONALDO', 2), ('ARRIVED AT MADRID', 3), ('WEARING', 1), ('NO. 9', 2),
        ('75,000', 2), ('PACKED THE BERNABÉU', 3), ('AFTER HIS RECORD', 3), ('£80 MILLION', 1),
        ('MOVE FROM', 2), ('MANCHESTER UNITED', 2), ('THE 7', 2), ('BELONGED TO', 2), ('CAPTAIN RAÚL', 2),
        ('ONE SEASON LATER', 3), ('RAÚL LEFT', 2), ('FOR SCHALKE', 2), ('RONALDO TOOK', 2), ('7', 1),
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
    assert 20 <= TOTAL / FPS <= 26 and timing['seconds'] * FPS < TOTAL
    cues = captions(align)
    poster = cover(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    cover(2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '17', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart',
        str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first, start, context), (end, _, _) in zip(CUTS, [*CUTS[1:], (TOTAL, None, None)]):
        count = end - first
        assert 0 < count <= 85, (first, end)
        speed = SPEEDS.get(first, 1)
        moving = documentary_frames(FILM, start, count, speed) if start is not None else None
        for n in range(first, end):
            frame = next(moving) if moving is not None else poster
            while active + 1 < len(cues) and n >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            label = None
            if 10 <= n < 54 or 411 <= n < 441:
                label = '6 JULY 2009 · BERNABÉU'
            elif 277 <= n < 317:
                label = 'LATER · 2015 CLUB TRIBUTE'
            elif 169 <= n < 199 or 338 <= n < 411 or 450 <= n < 495:
                label = 'YEARS LATER · MADRID CELEBRATION'
            if label:
                title(ImageDraw.Draw(frame), label, 523, 545, 45, max_width=835, stroke=5)
            if moving is not None and cue_start <= n < cue_end:
                impact = max(0, 4 - n + cue_start) * 2
                highlight = words in ('NO. 9', '75,000', '£80 MILLION', 'THE 7', '7')
                size = (148 if highlight else 115) + impact
                # Allow the real shirt numbers to stay uncovered at the final match cut.
                caption_y = 1062 if n < 411 else 1240
                title(ImageDraw.Draw(frame), words, 524, caption_y, size, GOLD if highlight else CREAM, max_width=920)
            if 320 <= n < 365:
                tile = raul_photo().resize((172, 216), Image.Resampling.LANCZOS)
                editor = ImageDraw.Draw(frame)
                editor.rounded_rectangle((772, 1291, 954, 1517), radius=7, fill=GOLD)
                frame.paste(tile, (777, 1296))
                title(editor, 'RAÚL · 2019', 862, 1547, 34, max_width=235, stroke=4)
            if ART[0] <= n < ART[1]:
                assert moving is not None
                paint_switch(frame, n, *ART)
            encoder.stdin.write(frame.tobytes())
        if moving is not None and list(moving):
            raise RuntimeError('Unexpected original frame after selected source window')
        edits.append(dict(first=first, end=end, camera=FILM if moving else None, source_in=start,
            source_out=None if start is None else round(start + count / FPS * speed, 6), playback_speed=speed, context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encode failed')
    (HERE / '133-edl.json').write_text(json.dumps({'fps': FPS, 'frames': TOTAL, 'shots': edits,
        'caption_pulses': cues, 'generated_overlay': dict(first=ART[0], end=ART[1], asset=SPRITE,
        region='lower right margin, below complete original picture'),
        'documentary_photo_overlay': dict(first=320, end=365, asset=RAUL)}, indent=2) + '\n')


if __name__ == '__main__':
    render()
