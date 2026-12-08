"""Cut the Howard save-number story around three original WHTV publications."""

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
LOCKER = 'white-house-ghana-locker.mp4'
AUDIENCE = 'white-house-weekly.mp4'
CALL = 'white-house-call.mp4'
QUOTE_AT = 612 / 24
QUOTE_FROM = 58.43
FPS, W, H, RATE = 24, 1080, 1920, 44100
SOURCE_HEIGHT = 608
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
TITLE = TYPE['title']
GOLD, CREAM, RED = '#ffdb69', '#fff8ec', '#ff775d'
CUTS = [
    (9, LOCKER, 44.65, 'Howard at the 2014 tournament in Natal'),
    (47, LOCKER, 48.57, 'Howard smiles as Biden greets him'),
    (80, AUDIENCE, 341.02, 'Obama arrives at the Belgium watch party'),
    (111, LOCKER, 59.51, 'Howard and teammates in the dressing room'),
    (145, AUDIENCE, 342.48, 'Belgium match crowd rises to welcome Obama'),
    (179, LOCKER, 17.57, 'Across the U.S. dressing room'),
    (215, AUDIENCE, 344.38, 'Obama sits with staff for USA–Belgium'),
    (243, LOCKER, 15.55, 'Team in the Natal dressing room'),
    (277, AUDIENCE, 347.54, 'Arriving at the screen-free audience shot'),
    (308, LOCKER, 42.39, 'Howard walks into his post-match conversation'),
    (343, AUDIENCE, 348.92, 'Obama reacts in the crowd'),
    (366, LOCKER, 50.07, 'Howard takes part in the team’s post-match chat'),
    (401, AUDIENCE, 350.11, 'Obama stands in front of the audience'),
    (435, LOCKER, 68.10, 'Wide reverse view of the team room'),
    (467, CALL, 71.53, 'Wide native Oval Office call shot'),
    (497, LOCKER, 36.2, 'The same squad at the 2014 tournament'),
    (529, CALL, 42.87, 'Obama putting the call through'),
    (553, LOCKER, 46.66, 'A final original close view of Howard'),
    (584, CALL, 74.4, 'Wide view as the phone conversation continues'),
    (612, CALL, QUOTE_FROM, 'Uninterrupted original sound and picture of the beard advice'),
    (671, CALL, 63.18, 'Obama listens and smiles'),
]
PHRASES = [
    [('FIFA COUNTED', 2), ('16', 1), ('TIM HOWARD SAVES.', 3), ('U.S. SOCCER', 2), ('COUNTED 15.', 2)],
    [('BELGIUM STILL NEEDED', 3), ('EXTRA TIME.', 2), ('IT WAS GOALLESS', 3), ('AFTER 90 MINUTES.', 2)],
    [('THEN DE BRUYNE', 2), ('AND LUKAKU SCORED.', 3), ('JULIAN GREEN', 2), ('PULLED ONE BACK.', 3), ('THE AMERICANS', 2), ('WERE OUT.', 2)],
    [('NEXT DAY,', 2), ('OBAMA CALLED', 2), ('HOWARD AND', 2), ('CLINT DEMPSEY.', 2), ('HE HAD SOME', 3), ('ADVICE FOR', 2), ('THE GOALKEEPER.', 2)],
]
QUOTE_CUES = [(58.49, 59.22, 'YOU’RE GONNA HAVE TO'), (59.22, 59.80, 'SHAVE YOUR BEARD'),
              (59.80, 60.31, 'SO THEY DON’T'), (60.31, 60.87, 'KNOW WHO YOU ARE.')]
CAMERA_LABELS = {LOCKER: 'NATAL · 16 JUN 2014', AUDIENCE: 'USA–BELGIUM · 1 JUL 2014', CALL: 'THE CALL · 2 JUL 2014'}


def fit(name, size, anchor=(.5, .5)):
    with Image.open(MEDIA / name) as image:
        return ImageOps.fit(ImageOps.exif_transpose(image).convert('RGB'), size, Image.Resampling.LANCZOS, centering=anchor)


def flags(draw, x, y, width, scale=1):
    height = width * .59
    border = 3 * scale
    draw.rectangle((x - border, y - border, x + width + border, y + height + border), fill=CREAM)
    for i in range(13):
        draw.rectangle((x, y + height * i / 13, x + width, y + height * (i + 1) / 13),
                       fill='#a62237' if i % 2 == 0 else '#fff8ef')
    draw.rectangle((x, y, x + width * .42, y + height * 7 / 13), fill='#203c70')
    for row in range(4):
        for column in range(5):
            sx, sy = x + width * (.065 + column * .071), y + height * (.08 + row * .12)
            draw.ellipse((sx - scale, sy - scale, sx + scale, sy + scale), fill=CREAM)
    x += width * 1.36
    draw.rectangle((x - border, y - border, x + width + border, y + height + border), fill=CREAM)
    for i, colour in enumerate(('#1b1b20', '#f9dc38', '#e83f4d')):
        draw.rectangle((x + width * i / 3, y, x + width * (i + 1) / 3, y + height), fill=colour)


def poster(scale):
    canvas = Image.new('RGB', (W * scale, H * scale), '#161b33')
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, 0), (W * scale, 0), (W * scale, 875 * scale), (0, 1370 * scale)], fill='#4a2d4d')
    for x in range(-680, W, 27):
        draw.line((x * scale, 0, (x + 760) * scale, H * scale), fill='#673751' if x % 2 else '#292945', width=2 * scale)
    TITLE(draw, 'WORLD CUP · 2014', 540 * scale, 105 * scale, 75 * scale, CREAM, 966 * scale)
    panels = [(36, 545, 'howard-june-2014.jpg', 'TIM HOWARD', 'NATAL · 16 JUN 2014', GOLD, (.30, .01)),
              (595, 449, 'obama-call.jpg', 'BARACK OBAMA', 'WHITE HOUSE · 2 JUL 2014', RED, (.31, .0))]
    for x, width, photo, player, date, colour, anchor in panels:
        draw.rectangle((x * scale, 202 * scale, (x + width) * scale, 1024 * scale), fill=colour)
        panel = fit(photo, ((width - 10) * scale, 812 * scale), anchor)
        canvas.paste(panel, ((x + 5) * scale, 207 * scale))
        draw = ImageDraw.Draw(canvas)
        center = (x + width / 2) * scale
        TITLE(draw, player, center, 920 * scale, 65 * scale, CREAM, (width - 25) * scale)
        TITLE(draw, date, center, 978 * scale, 32 * scale, CREAM, (width - 25) * scale, stroke=5 * scale)
    draw.rectangle((36 * scale, 1055 * scale, 1044 * scale, 1374 * scale), fill=GOLD)
    canvas.paste(fit('audience-belgium.jpg', (998 * scale, 309 * scale), (.5, .28)), (41 * scale, 1060 * scale))
    draw = ImageDraw.Draw(canvas)
    TITLE(draw, 'USA–BELGIUM · 1 JUL 2014', 540 * scale, 1337 * scale, 39 * scale, CREAM, 910 * scale, stroke=6 * scale)
    flags(draw, 424 * scale, 1418 * scale, 98 * scale, scale)
    TITLE(draw, '16 SAVES', 540 * scale, 1570 * scale, 165 * scale, GOLD, 970 * scale)
    TITLE(draw, 'FIFA COUNT', 540 * scale, 1665 * scale, 48 * scale, CREAM, 962 * scale)
    TITLE(draw, 'THEN OBAMA CALLED', 540 * scale, 1741 * scale, 72 * scale, CREAM, 962 * scale)
    COMMON['paint_mark'](canvas, 310 * scale, 385 * scale, 1790 * scale)
    return canvas


def footage(camera, source_in, count):
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(source_in), '-i', str(MEDIA / camera), '-an', '-vf',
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
    with Image.open(MEDIA / 'howard-save-art.png') as loaded:
        art = loaded.convert('RGBA')
    assert art.getchannel('A').getextrema()[0] == 0
    art = art.crop(art.getchannel('A').getbbox())
    art.thumbnail((576, 336), Image.Resampling.LANCZOS)
    art_folder = MEDIA / 'illustration-frames'
    art_folder.mkdir(exist_ok=True)
    art_placements = []
    accent_first = round(FPS * next(start for start, _, sub in cues if sub == '16'))
    accent_end = accent_first + 25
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
    for (first, camera, source_in, context), end in zip(CUTS, boundaries, strict=True):
        for n, source in zip(range(first, end), footage(camera, source_in, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), dark, .53)
            frame.paste(source, (0, source_y))
            draw = ImageDraw.Draw(frame)
            TITLE(draw, CAMERA_LABELS[camera], 540, 401, 44, CREAM, 940, stroke=5)
            if n < 104 or 250 <= n < 310:
                flags(draw, 420, 220, 102)
            if 409 <= n < 435:
                TITLE(draw, 'BELGIUM 2–1 USA', 540, 263, 79, GOLD, 970)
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
                position = (round(244 + 62 * phase), 1358 - round(33 * math.sin(math.pi * phase)))
                frame.paste(stamp, position, stamp)
                name = f'{n:04}.png'
                stamp.save(art_folder / name)
                art_placements.append(dict(file=name, final_frame=n, x=position[0], y=position[1]))
            if frames - 25 <= n:
                COMMON['paint_mark'](frame, 302, 389, 1624)
            encoder.stdin.write(frame.tobytes())
        edits.append(dict(first=first, end=end, camera=camera, source_in=source_in,
                          source_out=round(source_in + (end - first) / FPS, 6), sequence=context))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (art_folder / 'placement.json').write_text(json.dumps({'fps': FPS, 'placement': art_placements}, indent=2) + '\n')
    (HERE / '121-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, source_y, W, SOURCE_HEIGHT],
        'shots': edits, 'generated_overlay': dict(first=accent_first, end=accent_end, asset='media/howard-save-art.png')}, indent=2) + '\n')


def sound(frames, cues):
    length = frames / FPS
    rng = np.random.default_rng(121)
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
        if text in ('16', 'COUNTED 15.', 'EXTRA TIME.'):
            contact = .046 * (np.sin(2 * np.pi * (79 * t + 1.1 * (1 - np.exp(-32 * t)))) * np.exp(-20 * t) +
                    .3 * rng.normal(size=len(t)) * np.exp(-68 * t))
            add(start, contact)
        if text == 'OBAMA CALLED':
            phone = .018 * (np.sin(2 * np.pi * 440 * t) + .71 * np.sin(2 * np.pi * 480 * t))
            add(start, phone * (1 - np.exp(-68 * t)) * np.exp(-7 * t))
    bed[round((QUOTE_AT - .20) * RATE):] *= .20
    fade = round(.32 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / '121-score.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '121-voice.wav'),
        '-i', str(HERE / '121-score.wav'), '-i', str(HERE / 'qa' / 'beard-quote.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[3:a]volume=1.12,adelay=25500:all=1[q];[v][2:a][q]amix=inputs=3:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}', '-metadata',
        'copyright=Original About Football edit. Official US federal government footage in the public domain.',
        str(EXPORT / '121-howard-belgium.mp4')], check=True)


def main():
    timing = json.loads((HERE / '121-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    assert timing['duration'] < QUOTE_AT
    cues.extend((QUOTE_AT + a - QUOTE_FROM, QUOTE_AT + b - QUOTE_FROM, line) for a, b, line in QUOTE_CUES)
    frames = 682
    timecode = COMMON['timecode']
    (EXPORT / '121-howard-belgium.srt').write_text(''.join(f'{index}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for index, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames)
    sound(frames, cues)


if __name__ == '__main__':
    main()
