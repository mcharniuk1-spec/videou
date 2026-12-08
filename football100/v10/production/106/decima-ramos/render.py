"""Cut La Décima from the original Madrid government reception camera."""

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
CAMERA = MEDIA / 'madrid-presidency-decima.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
SOURCE_FRAMES = runpy.run_path(str(PRODUCTION / '153/liverpool-sixth-european-cup/render.py'))['source_frames']
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
TITLE = TYPE['title']
CYAN, PINK, WHITE, GOLD = '#78f8f2', '#ff84ca', '#fff6ff', '#ffd972'
CUTS = [
    (9, 28.27, 'Sergio Ramos with the microphone on the balcony'),
    (50, 35.95, 'Puerta del Sol cheering crowd'),
    (91, 15.18, 'Community presidency balcony and club banner'),
    (130, 44.57, 'Players arrive in the civic reception hall'),
    (171, 4.70, 'The outside welcome by the Madrid regional government'),
    (212, 31.79, 'Balcony crowd and Spain flag'),
    (253, 25.11, 'Supporters with scarves at Puerta del Sol'),
    (291, 46.39, 'Luka Modrić and teammates sit together'),
    (333, 17.96, 'First-person view from the balcony over the supporters'),
    (373, 30.15, 'Ramos’s return appearance, face and reaction'),
    (410, 26.72, 'Supporters celebrating in the street'),
    (446, 57.96, 'Original trophy on the reception table'),
    (492, 51.27, 'Wide civic audience before the trophy speech'),
    (533, 59.93, 'Authentic European Cup trophy, panning past cameras'),
    (574, 7.01, 'Attendees greet the club at the entrance'),
    (615, 33.62, 'The players on the balcony together'),
    (655, 49.22, 'Young Madrid fans in the reception'),
    (698, 63.87, 'Team in the reception hall with the tenth cup'),
    (726, 19.72, 'Over the shoulder toward the fans from the balcony'),
]
PHRASES = [
    [('92:48.', 2), ('THAT’S WHEN', 2), ('SERGIO RAMOS', 1), ('CHANGED THE FINAL.', 3)],
    [('ATLÉTICO LED', 2), ('FROM DIEGO GODÍN’S', 2), ('HEADER.', 1), ('THEY WERE MINUTES', 3), ('FROM THEIR FIRST', 3), ('CHAMPIONS LEAGUE.', 2)],
    [('LUKA MODRIĆ', 1), ('SWUNG IN', 2), ('THE CORNER.', 2), ('RAMOS GOT', 2), ('HIS HEAD TO IT.', 4), ('1–1.', 2)],
    [('IN EXTRA TIME,', 3), ('BALE, MARCELO', 2), ('AND RONALDO', 2), ('MADE IT', 2), ('4–1.', 2)],
    [('12 YEARS', 2), ('AFTER THEIR NINTH', 3), ('EUROPEAN CUP,', 2), ('MADRID HAD', 2), ('THEIR 10TH.', 2), ('THE NEXT DAY,', 3), ('RAMOS BROUGHT', 2), ('IT HOME.', 2)],
]


def fit(path, size, area=None, position=(.5, .5)):
    with Image.open(path) as opened:
        photo = ImageOps.exif_transpose(opened).convert('RGB')
    if area:
        photo = photo.crop(tuple(round(value * photo.size[index % 2]) for index, value in enumerate(area)))
    return ImageOps.fit(photo, size, Image.Resampling.LANCZOS, centering=position)


def poster(scale):
    canvas = Image.new('RGB', (W * scale, H * scale), '#141632')
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, 0), (W * scale, 0), (W * scale, 922 * scale), (0, 1508 * scale)], fill='#281944')
    for i in range(-10, 30):
        x = i * 103 * scale
        draw.line((x, 1545 * scale, 540 * scale + (x - 540 * scale) * .28, 805 * scale), fill='#4b255e', width=2 * scale)
    for y in range(924, 1560, 74):
        draw.line((0, y * scale, W * scale, y * scale), fill='#49245b', width=2 * scale)
    TITLE(draw, 'THE 10TH EUROPEAN CUP', 540 * scale, 105 * scale, 68 * scale, WHITE, 976 * scale)
    panel_data = [
        (44, 233, 513, 694, MEDIA / 'ramos-real-2012.jpg', None, (.56, .28), 'SERGIO RAMOS', '2012 CLUB ARCHIVE', CYAN),
        (579, 233, 456, 334, HERE / 'qa' / 'source-29.00.jpg', (.258, .16, .64, .75), (.5, .34), 'RAMOS · MADRID', '25 MAY 2014', PINK),
        (579, 589, 456, 337, MEDIA / 'ramos-modric-2013.jpg', (.398, .248, .557, .544), (.50, .15), 'LUKA MODRIĆ', '2013 CLUB ARCHIVE', GOLD),
    ]
    for x, y, width, height, path, region, position, name, date, colour in panel_data:
        draw.rectangle((x * scale, y * scale, (x + width) * scale, (y + height) * scale), fill=colour)
        panel = fit(path, ((width - 10) * scale, (height - 10) * scale), region, position)
        canvas.paste(panel, ((x + 5) * scale, (y + 5) * scale))
        draw = ImageDraw.Draw(canvas)
        TITLE(draw, name, (x + width // 2) * scale, (y + height - 79) * scale, 48 * scale, WHITE, (width - 40) * scale)
        TITLE(draw, date, (x + width // 2) * scale, (y + height - 34) * scale, 28 * scale, WHITE, (width - 42) * scale, stroke=5)
    draw.rectangle((46 * scale, 1003 * scale, 1034 * scale, 1337 * scale), fill=PINK)
    panorama = fit(MEDIA / 'decima-balcony-2014.jpg', (978 * scale, 324 * scale))
    canvas.paste(panorama, (51 * scale, 1008 * scale))
    draw = ImageDraw.Draw(canvas)
    TITLE(draw, 'REAL MADRID 4–1 ATLÉTICO', 540 * scale, 1285 * scale, 52 * scale, WHITE, 916 * scale)
    TITLE(draw, '92:48', 540 * scale, 1496 * scale, 239 * scale, CYAN, 923 * scale)
    TITLE(draw, 'A HEADER FOR HISTORY', 540 * scale, 1663 * scale, 83 * scale, WHITE, 933 * scale)
    COMMON['paint_mark'](canvas, 330 * scale, 375 * scale, 1780 * scale)
    return canvas


def picture(cues, frames):
    cover = poster(1)
    cover.save(EXPORT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    poster(2).save(EXPORT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'ramos-header-art.png') as loaded:
        art = loaded.convert('RGBA')
    art = art.crop(art.getchannel('A').getbbox())
    cameo = round(FPS * next(start for start, _, sub in cues if sub == 'HIS HEAD TO IT.'))
    cameo_end = cameo + 23
    dark = Image.new('RGB', (W, H), '#222140')
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(CUTS[0][0]):
        encoder.stdin.write(cover.tobytes())
    cuts = [dict(first=0, end=CUTS[0][0], camera=None, sequence='Photo hook')]
    boundaries = [edit[0] for edit in CUTS[1:]] + [frames]
    active = 0
    for (first, source_in, context), end in zip(CUTS, boundaries, strict=True):
        for n, source in zip(range(first, end), SOURCE_FRAMES(str(CAMERA), source_in, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), dark, .45)
            frame.paste(source, (0, 430))
            draw = ImageDraw.Draw(frame)
            if n < 127 or 675 <= n:
                TITLE(draw, 'MADRID · 25 MAY 2014', 540, 366, 43, WHITE, 950, stroke=5)
            elapsed = n / FPS
            while active + 1 < len(cues) and elapsed >= cues[active + 1][0]:
                active += 1
            a, b, text = cues[active]
            if a <= elapsed < b:
                number = any(ch.isdigit() for ch in text)
                TITLE(draw, text, 540, 1212, 166 if number else 100,
                      CYAN if '92:48' in text or '1–1' in text else GOLD if number else WHITE, 958)
            if cameo <= n < cameo_end:
                phase = (n - cameo) / (cameo_end - cameo)
                shape = art.copy()
                shape.thumbnail((560, 412), Image.Resampling.LANCZOS)
                alpha = int(255 * min(1., (n - cameo + 1) / 3, (cameo_end - n) / 4))
                shape.putalpha(shape.getchannel('A').point(lambda value: round(value * alpha / 255)))
                frame.paste(shape, (round(286 + 95 * phase), 1356 - round(80 * math.sin(math.pi * phase))), shape)
            if frames - 25 <= n:
                COMMON['paint_mark'](frame, 300, 390, 1624)
            encoder.stdin.write(frame.tobytes())
        cuts.append(dict(first=first, end=end, camera=CAMERA.name, source_in=source_in,
                         source_out=round(source_in + (end - first) / FPS, 6), sequence=context))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '106-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, 430, 1080, 608],
        'shots': cuts, 'generated_overlay': dict(first=cameo, end=cameo_end, asset='media/ramos-header-art.png')}, indent=2) + '\n')


def sound(frames, cues):
    length = frames / FPS
    rng = np.random.default_rng(106)
    bed = np.zeros((round(RATE * length), 2), np.float32)
    pulse = np.arange(round(.44 * RATE)) / RATE

    def add(at, values, stereo=(1., 1.)):
        first = round(at * RATE)
        count = min(len(values), len(bed) - first)
        if count > 0:
            bed[first:first + count] += values[:count, None] * np.array(stereo)

    for i, t in enumerate(np.arange(.20, length, 60 / 123)):
        pitch = (46.25, 55., 51.91, 61.74)[(i // 4) % 4]
        bass = .030 * (np.sin(2 * np.pi * pitch * pulse) + .21 * np.sin(6 * np.pi * pitch * pulse)) * np.exp(-5 * pulse)
        kick = .051 * np.sin(2 * np.pi * (36 * pulse + 1.4 * (1 - np.exp(-30 * pulse)))) * np.exp(-14 * pulse)
        add(t, (bass + kick) * (1 - np.exp(-82 * pulse)))
        high = .016 * np.sin(2 * np.pi * (3 * pitch + 63) * pulse) * (1 - np.exp(-50 * pulse)) * np.exp(-8 * pulse)
        add(t + .18, high, (.77, 1.11) if i % 2 else (1.11, .77))
    for start, _, text in cues:
        if '92:48' in text or '1–1' in text or '4–1' in text or '10TH' in text:
            bell = .038 * (np.sin(2 * np.pi * 584 * pulse) + .3 * np.sin(2 * np.pi * 884 * pulse))
            add(start, bell * (1 - np.exp(-130 * pulse)) * np.exp(-13 * pulse))
        if text == 'HIS HEAD TO IT.':
            knock = .063 * np.sin(2 * np.pi * (56 * pulse + 2.8 * (1 - np.exp(-17 * pulse))))
            add(start + .22, knock * (1 - np.exp(-90 * pulse)) * np.exp(-23 * pulse))
    fade = round(.32 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / '106-score.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '106-voice.wav'),
        '-i', str(HERE / '106-score.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}', '-metadata',
        'copyright=CC BY-SA 4.0, individual components credited; https://creativecommons.org/licenses/by-sa/4.0/',
        str(EXPORT / '106-ramos-la-decima.mp4')], check=True)


def main():
    timing = json.loads((HERE / '106-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    frames = math.ceil(timing['duration'] * FPS)
    timecode = COMMON['timecode']
    (EXPORT / '106.srt').write_text(''.join(f'{index}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for index, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames)
    sound(frames, cues)


if __name__ == '__main__':
    main()
