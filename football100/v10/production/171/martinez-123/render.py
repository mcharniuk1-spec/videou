"""Render the neo-synthwave Martínez story over original 2022 street footage."""

from functools import lru_cache
import json
import math
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
MEDIA, OUT = HERE / 'media', HERE / 'export'
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
WRITE_TITLE = TYPE['title']
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
CAMERA = 'S6NQhYgxR6g.mp4'
SOURCE_FILTER = 'fps=24,crop=1720:966:100:56,scale=1080:608:flags=lanczos'
FPS, W, H, RATE = 24, 1080, 1920, 44100
CYAN, WHITE, PINK = '#78f6ff', '#fbfaff', '#f691cf'
CUTS = [
    (10, 236.8), (57, 300.8), (94, 39.5), (138, 58.2), (185, 73.1),
    (227, 84.9), (271, 127.6), (311, 157.2), (353, 177.3), (393, 195.9),
    (432, 207.1), (471, 222.2), (511, 247.0), (553, 263.0), (599, 274.2),
    (640, 288.0), (685, 314.6), (725, 331.0),
]
PHRASES = [
    [('ONE MORE SHOT', 3), ('COULD HAVE ENDED', 3), ('MESSI’S WORLD CUP', 3), ('DREAM.', 1)],
    [('IT WAS 3–3', 4), ('IN THE FINAL.', 3), ('123′.', 5), ('RANDAL KOLO MUANI', 3), ('WAS CLEAN THROUGH.', 3)],
    [('EMI MARTÍNEZ', 2), ('RUSHED OUT.', 2), ('THE SHOT', 2), ('WAS LOW.', 2),
     ('MARTÍNEZ STUCK', 2), ('OUT HIS', 2), ('LEFT BOOT.', 2)],
    [('THEN CAME PENALTIES.', 3), ('MARTÍNEZ SAVED', 2), ('FROM COMAN.', 2), ('MONTIEL SCORED', 2), ('THE WINNER.', 2)],
    [('ARGENTINA WON', 2), ('THEIR 3RD', 2), ('WORLD CUP.', 2), ('IN BUENOS AIRES,', 3), ('THIS WAS', 2), ('THE RELEASE.', 2)],
]


@lru_cache(maxsize=3)
def badge(width):
    with Image.open(BADGE) as brand:
        mark = brand.convert('RGBA')
        mark.thumbnail((width, width), Image.Resampling.LANCZOS)
    return mark


def paint_mark(frame, width, left, top):
    mark = badge(width)
    frame.paste(mark, (left, top), mark)


def photo(name, box, size):
    with Image.open(MEDIA / name) as loaded:
        source = ImageOps.exif_transpose(loaded).convert('RGB')
    limits = tuple(round(v * (source.width if i % 2 == 0 else source.height)) for i, v in enumerate(box))
    return ImageOps.fit(source.crop(limits), size, Image.Resampling.LANCZOS)


def make_poster(scale):
    panel = Image.new('RGB', (W * scale, H * scale), '#10142f')
    draw = ImageDraw.Draw(panel)
    for i in range(-4, 17):
        x = i * 113 * scale
        draw.line((x, 0, x + 615 * scale, H * scale), fill='#24224c', width=3 * scale)
    for i in range(0, H * scale, 43 * scale):
        draw.line((0, i, W * scale, i + W * scale // 8), fill='#1e284d', width=2 * scale)
    dibu = photo('dibu-egypt-2026.jpg', (.42, .20, .94, .64), (616 * scale, 892 * scale))
    messi = photo('messi-qatar-2022.jpg', (.16, .08, .83, .91), (362 * scale, 454 * scale))
    kolo = photo('kolo-nantes-2020.jpg', (.17, .03, .96, .53), (281 * scale, 266 * scale))
    for source, x, y, colour in [(dibu, 47, 159, CYAN), (messi, 662, 211, PINK), (kolo, 723, 712, CYAN)]:
        panel.paste(colour, (x * scale, y * scale, x * scale + source.width + 12 * scale, y * scale + source.height + 12 * scale))
        panel.paste(source, ((x + 6) * scale, (y + 6) * scale))
    draw = ImageDraw.Draw(panel)
    WRITE_TITLE(draw, 'WORLD CUP FINAL · 2022', 539 * scale, 92 * scale, 59 * scale, WHITE, 950 * scale)
    WRITE_TITLE(draw, 'MARTÍNEZ · 2026', 352 * scale, 1007 * scale, 42 * scale, WHITE, 590 * scale, stroke=5 * scale)
    WRITE_TITLE(draw, 'MESSI · 2022', 843 * scale, 626 * scale, 35 * scale, WHITE, 342 * scale, stroke=4 * scale)
    WRITE_TITLE(draw, 'KOLO MUANI · 2020', 859 * scale, 955 * scale, 28 * scale, WHITE, 267 * scale, stroke=4 * scale)
    WRITE_TITLE(draw, '123′', 540 * scale, 1237 * scale, 278 * scale, CYAN, 975 * scale)
    WRITE_TITLE(draw, 'THE SAVE THAT KEPT', 533 * scale, 1458 * scale, 94 * scale, WHITE, 975 * scale)
    WRITE_TITLE(draw, 'MESSI’S DREAM ALIVE', 533 * scale, 1563 * scale, 88 * scale, WHITE, 975 * scale)
    paint_mark(panel, 340 * scale, 368 * scale, 1756 * scale)
    return panel


def timecode(seconds):
    minutes, remaining = divmod(round(seconds * 1000), 60000)
    whole, millis = divmod(remaining, 1000)
    return f'00:{minutes:02d}:{whole:02d},{millis:03d}'


def captions(timing):
    lines = []
    for beat, items in zip(timing['beats'], PHRASES, strict=True):
        cursor = 0
        for line, tokens in items:
            segment = beat['words'][cursor:cursor + tokens]
            assert len(segment) == tokens, (line, beat)
            lines.append([max(10 / FPS, segment[0]['start'] - .045), segment[-1]['end'] + .08, line])
            cursor += tokens
        assert len(beat['words']) == cursor, beat
    for index in range(len(lines) - 1):
        lines[index][1] = min(lines[index][1], lines[index + 1][0])
    assert all(first < end for first, end, _ in lines)
    return lines


def footage(start, count):
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(MEDIA / CAMERA), '-an', '-vf',
        SOURCE_FILTER, '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    stride = 1080 * 608 * 3
    for _ in range(count):
        raw = decoder.stdout.read(stride)
        if len(raw) != stride:
            raise RuntimeError(f'Original camera ended at {start}')
        yield Image.frombytes('RGB', (1080, 608), raw)
    decoder.stdout.close()
    assert decoder.wait() == 0


def paint_flags(draw, y):
    x, w, h = 339, 110, 63
    draw.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill='#98faff')
    for i, colour in enumerate(('#66bbee', '#ffffff', '#66bbee')):
        draw.rectangle((x, y + (i * h) // 3, x + w, y + ((i + 1) * h) // 3), fill=colour)
    draw.ellipse((x + 51, y + 27, x + 59, y + 35), fill='#f4bb43')
    x = 625
    draw.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill='#98faff')
    for i, colour in enumerate(('#243782', '#ffffff', '#ed263b')):
        draw.rectangle((x + (i * w) // 3, y, x + ((i + 1) * w) // 3, y + h), fill=colour)


def picture(cues, total, art_range):
    poster = make_poster(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    make_poster(2).save(OUT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'neon-boot-save.png') as loaded:
        art = loaded.convert('RGBA')
    assert art.getchannel('A').getextrema()[0] == 0
    backdrop = Image.new('RGB', (W, H), '#111331')
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', '-movflags', '+faststart', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(10):
        encoder.stdin.write(poster.tobytes())
    edl = [dict(first=0, end=10, camera=None, sequence='Dated real portrait cover')]
    cuts = [(first, start) for first, start in CUTS if first < total]
    active = 0
    for (first, start), (end, _) in zip(cuts, [*cuts[1:], (total, 0)], strict=True):
        for n, source in zip(range(first, end), footage(start, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), backdrop, .55)
            frame.paste(source, (0, 467))
            draw = ImageDraw.Draw(frame)
            if n < 52:
                WRITE_TITLE(draw, 'BUENOS AIRES · 18 DEC 2022', 540, 382, 45, WHITE, 990, stroke=5)
            t = n / FPS
            while active + 1 < len(cues) and t >= cues[active + 1][0]:
                active += 1
            a, b, line = cues[active]
            if a <= t < b:
                metric = any(character.isdigit() for character in line)
                WRITE_TITLE(draw, line, 538, 1237, 152 if metric else 108, CYAN if metric else WHITE, 958)
                if '3–3' in line:
                    paint_flags(draw, 1400)
            if art_range[0] <= n < art_range[1]:
                i = n - art_range[0]
                sprite = art.copy()
                expansion = round(579 + 91 * math.sin(math.pi * i / (art_range[1] - art_range[0])))
                sprite.thumbnail((expansion, 335), Image.Resampling.LANCZOS)
                frame.paste(sprite, ((W - sprite.width) // 2, 1378), sprite)
            if n >= total - 36:
                paint_mark(frame, 280, 400, 1638)
            encoder.stdin.write(frame.tobytes())
        edl.append(dict(first=first, end=end, camera=CAMERA, source_in=start,
                        source_out=round(start + (end - first) / FPS, 6)))
        print(first, end, start, flush=True)
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '171-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'camera_area': [0, 467, 1080, 608],
        'shots': edl, 'generated_overlay': dict(first=art_range[0], end=art_range[1], asset='media/neon-boot-save.png')}, indent=2) + '\n')


def score(total, cues):
    length = total / FPS
    bed = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(171)

    def add(at, values, stereo=(1.0, 1.0)):
        first = round(at * RATE)
        count = min(len(values), len(bed) - first)
        if count > 0:
            bed[first:first + count] += values[:count, None] * np.array(stereo)

    pulse = np.arange(round(.36 * RATE)) / RATE
    octave = (49, 58.27, 73.42, 65.41)
    for i, t in enumerate(np.arange(.20, length, 60 / 112)):
        hz = octave[(i // 4) % len(octave)]
        synth = .044 * (np.sin(2 * np.pi * hz * pulse) + .36 * np.sin(2 * np.pi * hz * 2 * pulse))
        sub = .048 * np.sin(2 * np.pi * (36 * pulse + 1.53 * (1 - np.exp(-29 * pulse))))
        add(t, (synth * np.exp(-6 * pulse) + sub * np.exp(-15 * pulse)) * (1 - np.exp(-77 * pulse)))
        add(t + .22, .012 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-24 * pulse), (.82, 1.11) if i % 2 else (1.11, .82))
    for start, _, line in cues:
        if line in ('LEFT BOOT.', '123′.', 'IT WAS 3–3', 'THE WINNER.'):
            boot = .075 * np.sin(2 * np.pi * (56 * pulse + 1.53 * (1 - np.exp(-27 * pulse)))) * np.exp(-16 * pulse)
            ping = .026 * (np.sin(2 * np.pi * 593 * pulse) + .27 * np.sin(2 * np.pi * 1076 * pulse)) * np.exp(-12 * pulse)
            add(start, (boot + ping) * (1 - np.exp(-185 * pulse)))
    rise = np.arange(round(2.5 * RATE)) / RATE
    wavelet = np.convolve(rng.normal(size=len(rise)), np.ones(29) / 29, 'same') * .043 * np.sin(math.pi * rise / 2.5) ** 2
    add(length - 2.56, wavelet, (.92, 1.12))
    fade = round(.3 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / 'score-and-foley.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '171-voice.wav'),
        '-i', str(HERE / 'score-and-foley.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}',
        '-metadata', 'license=Creative Commons Attribution-ShareAlike 4.0 International', str(OUT / '171-martinez-123.mp4')], check=True)


def main():
    OUT.mkdir(exist_ok=True)
    timing = json.loads((HERE / '171-voice-timing.json').read_text())
    cues = captions(timing)
    total = math.ceil(timing['duration'] * FPS)
    accent = round(next(a for a, _, line in cues if line == 'LEFT BOOT.') * FPS)
    (OUT / '171.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for i, (a, b, line) in enumerate(cues, 1)))
    picture(cues, total, (accent, accent + 34))
    score(total, cues)


if __name__ == '__main__':
    main()
