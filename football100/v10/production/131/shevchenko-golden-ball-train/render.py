"""Build Shevchenko’s rail-tour Short from the original Ternopil coverage."""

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
CAMERA = MEDIA / 'suspilne-ternopil-trophy.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
SOURCE_FRAMES = runpy.run_path(str(PRODUCTION / '153/liverpool-sixth-european-cup/render.py'))['source_frames']
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
TITLE = TYPE['title']
BLUE, GOLD, WHITE = '#82c6ff', '#ffdb69', '#fff8ec'
CUTS = [
    (9, 117.30, 'First close-up of the actual 2004 trophy'),
    (48, .23, 'Queue from the staircase'),
    (85, 16.8, 'Fans in the station concourse'),
    (125, 8.33, 'The trophy inside its illuminated display'),
    (166, 84.1, 'Supporters reach the trophy from the stairway'),
    (208, 21.3, 'Ternopil participant gives his view'),
    (247, 121.40, 'Gold panel and award inscription'),
    (287, 67.94, 'Supporter points their phone camera toward the exhibit'),
    (329, 12.02, 'Ternopil queue turns by the stairs'),
    (371, 88.07, 'Crowd from the upper gallery'),
    (412, 14.35, 'Ground-level crowd movement at the station'),
    (456, 112.15, 'People enter and leave the display area'),
    (501, 5.75, 'Visitors stand next to the exhibit in the station'),
    (543, 51.05, 'Photo opportunity next to the trophy'),
    (587, 124.00, 'Extreme close-up of the genuine trophy'),
    (633, 129.22, 'Wide station shot of the queue and exhibit'),
    (675, 126.10, 'Pan across the golden trophy'),
    (715, 119.25, 'Trophy and faces reflected in the glass case'),
]
PHRASES = [
    [('ANDRIY SHEVCHENKO', 1), ('SENT HIS', 2), ('BALLON D’OR', 1), ('ACROSS UKRAINE.', 2), ('BY TRAIN.', 2)],
    [('HE WON IT', 3), ('AT MILAN', 2), ('IN 2004.', 5), ('BEATING DECO', 2), ('BY 36 VOTES.', 3)],
    [('20 YEARS LATER,', 3), ('THE TROPHY', 2), ('CAME HOME', 2), ('FOR A', 2), ('RAIL TOUR.', 2)],
    [('FANS QUEUED', 2), ('AT TERNOPIL', 2), ('RAILWAY STATION', 2), ('JUST TO TAKE', 3), ('A PHOTO.', 2)],
    [('THE GOLDEN BALL', 3), ('TRAVELLED', 1), ('5,454 KM.', 7), ('IT EVEN REACHED', 3), ('HIS HOME DISTRICT,', 3), ('YAHOTYN.', 1)],
]


def fit(name, size, anchor=(.5, .5)):
    with Image.open(MEDIA / name) as image:
        return ImageOps.fit(ImageOps.exif_transpose(image).convert('RGB'), size, Image.Resampling.LANCZOS, centering=anchor)


def poster(scale):
    canvas = Image.new('RGB', (W * scale, H * scale), '#122537')
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, 0), (W * scale, 0), (W * scale, 1040 * scale), (0, 1508 * scale)], fill='#1c406b')
    for y in range(10, H, 25):
        for x in range(9, W, 27):
            shade = '#2c5780' if y < 1120 else '#1c3548'
            draw.ellipse((x * scale, y * scale, (x + 3) * scale, (y + 3) * scale), fill=shade)
    TITLE(draw, 'SHEVCHENKO’S BALLON D’OR', 540 * scale, 111 * scale, 73 * scale, WHITE, 972 * scale)
    for x, width, name, photo, date, colour, anchor in [
        (48, 567, 'ANDRIY SHEVCHENKO', 'shevchenko-milan-2004.jpg', 'MILAN · 2004', GOLD, (.67, .0)),
        (642, 388, 'SHEVCHENKO', 'shevchenko-2024.png', 'UKRAINE · JAN 2024', BLUE, (.53, .10)),
    ]:
        draw.rectangle((x * scale, 240 * scale, (x + width) * scale, 1010 * scale), fill=colour)
        panel = fit(photo, ((width - 10) * scale, 760 * scale), anchor)
        canvas.paste(panel, ((x + 5) * scale, 245 * scale))
        draw = ImageDraw.Draw(canvas)
        TITLE(draw, name, (x + width // 2) * scale, 926 * scale, 49 * scale, WHITE, (width - 40) * scale)
        TITLE(draw, date, (x + width // 2) * scale, 980 * scale, 29 * scale, WHITE, (width - 40) * scale, stroke=5)
    draw.rectangle((48 * scale, 1054 * scale, 1030 * scale, 1410 * scale), fill=GOLD)
    canvas.paste(fit('ternopil-golden-ball.jpg', (972 * scale, 346 * scale), (.5, .25)), (53 * scale, 1059 * scale))
    draw = ImageDraw.Draw(canvas)
    TITLE(draw, 'TERNOPIL · DEC 2024', 540 * scale, 1380 * scale, 35 * scale, WHITE, 800 * scale, stroke=5)
    TITLE(draw, '5,454 KM', 540 * scale, 1545 * scale, 196 * scale, GOLD, 970 * scale)
    TITLE(draw, 'BY TRAIN', 540 * scale, 1695 * scale, 101 * scale, BLUE, 906 * scale)
    COMMON['paint_mark'](canvas, 320 * scale, 380 * scale, 1780 * scale)
    return canvas


def picture(cues, frames):
    cover = poster(1)
    cover.save(EXPORT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    poster(2).save(EXPORT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'train-trophy-art.png') as loaded:
        art = loaded.convert('RGBA')
    assert art.getchannel('A').getextrema()[0] == 0
    art = art.crop(art.getchannel('A').getbbox())
    accent_first = round(FPS * next(start for start, _, sub in cues if sub == 'BY TRAIN.'))
    accent_end = accent_first + 28
    photo_first, photo_end = CUTS[0][0], CUTS[0][0] + 24
    portrait = fit('shevchenko-milan-2004.jpg', (176, 204), (.65, .0))
    dark = Image.new('RGB', (W, H), '#172e4b')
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
            frame = Image.blend(TYPE['soft_background'](source), dark, .42)
            frame.paste(source, (0, 444))
            draw = ImageDraw.Draw(frame)
            if n < 128 or 416 <= n < 505 or n >= 633:
                TITLE(draw, 'TERNOPIL · 17 DEC 2024', 540, 388, 46, WHITE, 940, stroke=5)
            if photo_first <= n < photo_end:
                draw.rectangle((449, 103, 631, 313), fill=GOLD)
                frame.paste(portrait, (452, 106))
                TITLE(draw, 'MILAN · 2004', 540, 338, 37, WHITE, 260, stroke=5)
            elapsed = n / FPS
            while active + 1 < len(cues) and elapsed >= cues[active + 1][0]:
                active += 1
            a, b, text = cues[active]
            if a <= elapsed < b:
                number = any(ch.isdigit() for ch in text)
                TITLE(draw, text, 540, 1220, 156 if number else 101, GOLD if number else WHITE, 955)
                if 'UKRAINE' in text or 'YAHOTYN' in text:
                    draw.rectangle((490, 1386, 590, 1416), fill='#0057b7')
                    draw.rectangle((490, 1416, 590, 1446), fill='#ffd700')
            if accent_first <= n < accent_end:
                phase = (n - accent_first) / (accent_end - accent_first)
                stamp = art.copy()
                stamp.thumbnail((501, 315), Image.Resampling.LANCZOS)
                alpha = int(255 * min(1., (n - accent_first + 1) / 3, (accent_end - n) / 5))
                stamp.putalpha(stamp.getchannel('A').point(lambda value: round(value * alpha / 255)))
                frame.paste(stamp, (round(140 + 348 * phase), 1369 - round(28 * math.sin(math.pi * phase))), stamp)
            if frames - 25 <= n:
                COMMON['paint_mark'](frame, 302, 389, 1624)
            encoder.stdin.write(frame.tobytes())
        cuts.append(dict(first=first, end=end, camera=CAMERA.name, source_in=source_in,
                         source_out=round(source_in + (end - first) / FPS, 6), sequence=context))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '131-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, 444, 1080, 608],
        'shots': cuts, 'generated_overlay': dict(first=accent_first, end=accent_end, asset='media/train-trophy-art.png'),
        'photo_overlay': dict(first=photo_first, end=photo_end, asset='media/shevchenko-milan-2004.jpg')}, indent=2) + '\n')


def sound(frames, cues):
    length = frames / FPS
    rng = np.random.default_rng(131)
    bed = np.zeros((round(RATE * length), 2), np.float32)
    pulse = np.arange(round(.38 * RATE)) / RATE

    def add(at, values, stereo=(1., 1.)):
        first = round(at * RATE)
        count = min(len(values), len(bed) - first)
        if count > 0:
            bed[first:first + count] += values[:count, None] * np.array(stereo)

    for i, t in enumerate(np.arange(.20, length, 60 / 125)):
        pitch = (55., 58.26, 73.42, 65.4)[(i // 4) % 4]
        bass = .03 * (np.sin(2 * np.pi * pitch * pulse) + .21 * np.sin(6 * np.pi * pitch * pulse)) * np.exp(-5 * pulse)
        kick = .048 * np.sin(2 * np.pi * (36 * pulse + 1.4 * (1 - np.exp(-30 * pulse)))) * np.exp(-14 * pulse)
        add(t, (bass + kick) * (1 - np.exp(-82 * pulse)))
        rail = .011 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-46 * pulse)
        add(t + .17, rail, (.77, 1.11) if i % 2 else (1.11, .77))
    for start, _, text in cues:
        if '2004' in text or '36' in text or '5,454' in text:
            bell = .038 * (np.sin(2 * np.pi * 584 * pulse) + .29 * np.sin(2 * np.pi * 884 * pulse))
            add(start, bell * (1 - np.exp(-130 * pulse)) * np.exp(-13 * pulse))
        if text == 'BY TRAIN.':
            horn = .029 * (np.sin(2 * np.pi * 370 * pulse) + .44 * np.sin(2 * np.pi * 494 * pulse))
            add(start + .15, horn * (1 - np.exp(-23 * pulse)) * np.exp(-5 * pulse))
    fade = round(.32 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / '131-score.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '131-voice.wav'),
        '-i', str(HERE / '131-score.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}', '-metadata',
        'copyright=CC BY-SA 4.0, individual components credited; https://creativecommons.org/licenses/by-sa/4.0/',
        str(EXPORT / '131-shevchenko-ballon-dor-train.mp4')], check=True)


def main():
    timing = json.loads((HERE / '131-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    frames = math.ceil(timing['duration'] * FPS)
    timecode = COMMON['timecode']
    (EXPORT / '131.srt').write_text(''.join(f'{index}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for index, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames)
    sound(frames, cues)


if __name__ == '__main__':
    main()
