"""Cut the first 2014 World Cup hat-trick around Lusa’s original Lisbon camera."""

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
EXPORT = HERE / 'export'
MEDIA = HERE / 'media'
CAMERA = MEDIA / 'lusa-portugal-germany-fans.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
SOURCE_HEIGHT = 594
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
TITLE = TYPE['title']
GOLD, CREAM, RED = '#ffdb69', '#fff8ec', '#ff775d'
CUTS = [
    (9, 33.65, 'Portugal supporters after the opening match'),
    (40, 4.12, 'Supporters and Portuguese flag at Marquês'),
    (71, 16.20, 'Two Portuguese supporters seen from the aisle'),
    (107, 40.12, 'Fans watch from Parque Eduardo VII'),
    (145, 35.40, 'Faces in the Portuguese section'),
    (183, 47.40, 'German colours among the crowd'),
    (221, 54.45, 'Catarina gives her account of the match'),
    (261, 19.03, 'Portuguese supporters in profile'),
    (302, 45.37, 'Side view of the public viewing crowd'),
    (341, 52.56, 'Lisbon crowd from the top of the park'),
    (383, 38.23, 'Close crowd reaction filmed from within the crowd'),
    (421, 67.65, 'Supporters discuss the match'),
    (457, 50.12, 'German and Portuguese colours in the park'),
    (495, 60.27, 'Catarina against the moving Lisbon crowd'),
    (532, 64.12, 'Original post-match interview from the opposite angle'),
    (571, 121.45, 'People leaving the park'),
    (606, 77.0, 'João and Fabian together'),
    (640, 90.75, 'Different colours, side by side'),
    (675, 106.41, 'The same pair listen to the reporter'),
    (716, 109.90, 'The two friends laugh together'),
]
PHRASES = [
    [('THOMAS MÜLLER', 1), ('SCORED THREE.', 2), ('CRISTIANO RONALDO’S', 2), ('PORTUGAL GOT NONE.', 3)],
    [('IN GERMANY’S', 2), ('100TH WORLD CUP MATCH,', 4), ('MÜLLER OPENED', 2), ('WITH A PENALTY.', 3), ('MATS HUMMELS', 1), ('HEADED IN THE SECOND.', 4)],
    [('THEN PEPE', 2), ('CONFRONTED MÜLLER', 2), ('AND GOT SENT OFF', 4), ('IN THE 37TH MINUTE.', 4)],
    [('MÜLLER SCORED', 2), ('JUST BEFORE THE BREAK,', 4), ('THEN FINISHED', 2), ('HIS HAT-TRICK', 2), ('AFTER IT.', 2), ('4–0.', 2)],
    [('IN LISBON,', 2), ('TWO FRIENDS', 2), ('ON OPPOSITE SIDES', 3), ('WATCHED IT TOGETHER.', 3), ('THEY WERE STILL FRIENDS', 4), ('AT FULL TIME.', 3)],
]


def fit(name, size, anchor=(.5, .5)):
    with Image.open(MEDIA / name) as image:
        return ImageOps.fit(ImageOps.exif_transpose(image).convert('RGB'), size, Image.Resampling.LANCZOS, centering=anchor)


def flags(draw, x, y, width, scale=1):
    height = width * .59
    border = 3 * scale
    draw.rectangle((x - border, y - border, x + width + border, y + height + border), fill=CREAM)
    for i, colour in enumerate(('#1c171d', '#dd3034', '#ffcb41')):
        draw.rectangle((x, y + height * i / 3, x + width, y + height * (i + 1) / 3), fill=colour)
    x += width * 1.36
    draw.rectangle((x - border, y - border, x + width + border, y + height + border), fill=CREAM)
    draw.rectangle((x, y, x + width, y + height), fill='#d92939')
    draw.rectangle((x, y, x + width * .40, y + height), fill='#16834e')
    cx, cy = x + width * .40, y + height * .5
    radius = height * .225
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill='#ffd953')
    draw.ellipse((cx - radius * .43, cy - radius * .60, cx + radius * .43, cy + radius * .60), fill='#ffefda')


def poster(scale):
    canvas = Image.new('RGB', (W * scale, H * scale), '#201d34')
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, 0), (W * scale, 0), (W * scale, 810 * scale), (0, 1370 * scale)], fill='#523351')
    for x in range(-680, W, 27):
        draw.line((x * scale, 0, (x + 760) * scale, H * scale), fill='#744365' if x % 2 else '#3a2946', width=2 * scale)
    TITLE(draw, 'WORLD CUP · 2014', 540 * scale, 106 * scale, 78 * scale, CREAM, 966 * scale)
    panels = [(36, 525, 'muller-2014.jpg', 'MÜLLER', 'RIO FINAL · JUL 2014', GOLD, (.5, .0)),
              (576, 468, 'ronaldo-portugal-portrait.jpg', 'RONALDO', 'PORTUGAL · JUN 2013', RED, (.5, .0))]
    for x, width, photo, player, date, colour, anchor in panels:
        draw.rectangle((x * scale, 202 * scale, (x + width) * scale, 993 * scale), fill=colour)
        panel = fit(photo, ((width - 10) * scale, 781 * scale), anchor)
        canvas.paste(panel, ((x + 5) * scale, 207 * scale))
        draw = ImageDraw.Draw(canvas)
        center = (x + width / 2) * scale
        TITLE(draw, player, center, 899 * scale, 69 * scale, CREAM, (width - 25) * scale)
        TITLE(draw, date, center, 956 * scale, 34 * scale, CREAM, (width - 25) * scale, stroke=5 * scale)
    draw.rectangle((36 * scale, 1026 * scale, 1044 * scale, 1392 * scale), fill=GOLD)
    canvas.paste(fit('lisbon-friends.jpg', (998 * scale, 356 * scale), (.5, .27)), (41 * scale, 1031 * scale))
    draw = ImageDraw.Draw(canvas)
    TITLE(draw, 'LISBON · 16 JUN 2014', 540 * scale, 1351 * scale, 39 * scale, CREAM, 910 * scale, stroke=6 * scale)
    flags(draw, 424 * scale, 1431 * scale, 98 * scale, scale)
    TITLE(draw, '4–0', 540 * scale, 1606 * scale, 208 * scale, GOLD, 970 * scale)
    TITLE(draw, 'MÜLLER SCORED THREE', 540 * scale, 1730 * scale, 76 * scale, CREAM, 962 * scale)
    COMMON['paint_mark'](canvas, 310 * scale, 385 * scale, 1790 * scale)
    return canvas


def footage(source_in, count):
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(source_in), '-i', str(CAMERA), '-an', '-vf',
        f'fps={FPS},scale={W}:{SOURCE_HEIGHT}:flags=lanczos', '-frames:v', str(count), '-f', 'rawvideo',
        '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    stride = W * SOURCE_HEIGHT * 3
    for _ in range(count):
        pixels = decoder.stdout.read(stride)
        if len(pixels) != stride:
            raise RuntimeError(f'Could not decode original camera at {source_in}')
        yield Image.frombytes('RGB', (W, SOURCE_HEIGHT), pixels)
    decoder.stdout.close()
    assert decoder.wait() == 0


def picture(cues, frames):
    cover = poster(1)
    cover.save(EXPORT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    poster(2).save(EXPORT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'muller-hattrick-art.png') as loaded:
        art = loaded.convert('RGBA')
    assert art.getchannel('A').getextrema()[0] == 0
    art = art.crop(art.getchannel('A').getbbox())
    art.thumbnail((576, 336), Image.Resampling.LANCZOS)
    accent_first = round(FPS * next(start for start, _, sub in cues if sub == 'HIS HAT-TRICK'))
    accent_end = accent_first + 30
    source_y = 450
    dark = Image.new('RGB', (W, H), '#2c1b33')
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(CUTS[0][0]):
        encoder.stdin.write(cover.tobytes())
    edits = [dict(first=0, end=CUTS[0][0], camera=None, sequence='Photo hook')]
    boundaries = [edit[0] for edit in CUTS[1:]] + [frames]
    cue_index = 0
    for (first, source_in, context), end in zip(CUTS, boundaries, strict=True):
        for n, source in zip(range(first, end), footage(source_in, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), dark, .53)
            frame.paste(source, (0, source_y))
            draw = ImageDraw.Draw(frame)
            if n < 135 or 592 <= n < 673:
                TITLE(draw, 'LISBON · 16 JUN 2014', 540, 401, 49, CREAM, 940, stroke=5)
            if n < 104 or 250 <= n < 310 or 565 <= n < 604:
                flags(draw, 420, 220, 102)
            elapsed = n / FPS
            while cue_index + 1 < len(cues) and elapsed >= cues[cue_index + 1][0]:
                cue_index += 1
            a, b, text = cues[cue_index]
            if a <= elapsed < b:
                number = any(ch.isdigit() for ch in text)
                TITLE(draw, text, 531, 1198, 151 if number else 97, GOLD if number else CREAM, 953)
            if accent_first <= n < accent_end:
                phase = (n - accent_first) / (accent_end - accent_first)
                stamp = art.copy()
                alpha = int(255 * min(1., (n - accent_first + 1) / 3, (accent_end - n) / 5))
                stamp.putalpha(stamp.getchannel('A').point(lambda value: round(value * alpha / 255)))
                frame.paste(stamp, (round(244 + 62 * phase), 1358 - round(33 * math.sin(math.pi * phase))), stamp)
            if frames - 25 <= n:
                COMMON['paint_mark'](frame, 302, 389, 1624)
            encoder.stdin.write(frame.tobytes())
        edits.append(dict(first=first, end=end, camera=CAMERA.name, source_in=source_in,
                          source_out=round(source_in + (end - first) / FPS, 6), sequence=context))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '122-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, source_y, W, SOURCE_HEIGHT],
        'shots': edits, 'generated_overlay': dict(first=accent_first, end=accent_end, asset='media/muller-hattrick-art.png')}, indent=2) + '\n')


def sound(frames, cues):
    length = frames / FPS
    rng = np.random.default_rng(122)
    bed = np.zeros((round(RATE * length), 2), np.float32)
    t = np.arange(round(.47 * RATE)) / RATE

    def add(at, values, stereo=(1., 1.)):
        first = round(at * RATE)
        count = min(len(values), len(bed) - first)
        if count > 0:
            bed[first:first + count] += values[:count, None] * np.array(stereo)

    for i, onset in enumerate(np.arange(.12, length, 60 / 130)):
        if 23.75 < onset < 24.62:
            continue
        pitch = (65.4, 49., 58.27, 55.)[(i // 4) % 4]
        bass = .032 * (np.sin(2 * np.pi * pitch * t) + .21 * np.sin(6 * np.pi * pitch * t)) * np.exp(-5 * t)
        kick = .049 * np.sin(2 * np.pi * (36 * t + 1.5 * (1 - np.exp(-28 * t)))) * np.exp(-15 * t)
        add(onset, (bass + kick) * (1 - np.exp(-79 * t)))
        ticks = .009 * np.diff(rng.normal(size=len(t) + 1)) * np.exp(-43 * t)
        add(onset + .17, ticks, (.72, 1.11) if i % 2 else (1.11, .72))
    for start, _, text in cues:
        if text in ('WITH A PENALTY.', 'HIS HAT-TRICK'):
            boot = .043 * (np.sin(2 * np.pi * (80 * t + 1.2 * (1 - np.exp(-35 * t)))) * np.exp(-18 * t) +
                    .3 * rng.normal(size=len(t)) * np.exp(-63 * t))
            add(start, boot)
        if text == 'IN THE 37TH MINUTE.':
            whistle = .017 * np.sin(2 * np.pi * (2040 * t + 11 * t ** 2)) * (1 - np.exp(-73 * t)) * np.exp(-13 * t)
            add(start, whistle)
        if text == '4–0.':
            add(start, .041 * (np.sin(2 * np.pi * 523 * t) + .34 * np.sin(2 * np.pi * 785 * t)) * np.exp(-9 * t))
    fade = round(.32 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / '122-score.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '122-voice.wav'),
        '-i', str(HERE / '122-score.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}', '-metadata',
        'copyright=CC BY-SA 3.0, individual components credited; https://creativecommons.org/licenses/by-sa/3.0/',
        str(EXPORT / '122-muller-portugal.mp4')], check=True)


def main():
    timing = json.loads((HERE / '122-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    frames = math.ceil(timing['duration'] * FPS)
    timecode = COMMON['timecode']
    (EXPORT / '122-muller-portugal.srt').write_text(''.join(f'{index}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for index, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames)
    sound(frames, cues)


if __name__ == '__main__':
    main()
