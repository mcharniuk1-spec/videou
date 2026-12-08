"""Cut the Portugal women's first World Cup qualifying story from original cameras."""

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
OUT, MEDIA = HERE / 'export', HERE / 'media'
LISBON, CLUB = 'lusa-qualification.webm', 'benfica-costa-context.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
SOURCE_FRAMES = runpy.run_path(str(PRODUCTION / '153/liverpool-sixth-european-cup/render.py'))['source_frames']
TITLE = TYPE['title']
GREEN, GOLD, CREAM, RED = '#72f1ad', '#ffdf76', '#fff9e9', '#ec454d'
SHOTS = [
    (10, CLUB, 13.95, 'Carole Costa listening before a club match'),
    (53, LISBON, 1.15, 'Portugal squad receiving a welcome'),
    (95, LISBON, 5.3, 'Players laughing behind the president'),
    (134, LISBON, 8.95, 'Close reaction in the welcoming line'),
    (176, LISBON, 18.2, 'Wide shot of the qualified squad'),
    (218, LISBON, 88.35, 'Homecoming group and Portuguese scarves'),
    (258, LISBON, 105.75, 'Welcome and handshakes'),
    (299, CLUB, 25.2, 'Benfica huddle and dressing room'),
    (339, LISBON, 96.72, 'Homecoming group shifts around the president'),
    (379, CLUB, 11.25, 'Carole Costa close-up in the dressing room'),
    (435, LISBON, 76.12, 'President raises his arm beside the squad'),
    (477, LISBON, 85.65, 'Portugal squad takes up position'),
    (523, LISBON, 102.15, 'Two players smiling during the welcome'),
    (569, LISBON, 108.26, 'Wide Portuguese squad close'),
    (611, CLUB, 15.92, 'Carole Costa portrait angle'),
    (654, CLUB, 34.02, 'Benfica huddle after the coach speaks'),
    (697, LISBON, 82.4, 'Wide team and president'),
    (737, LISBON, 91.25, 'Players applaud at the reception'),
]
PHRASES = [
    [('ONE PENALTY', 2), ('STOOD BETWEEN', 2), ('PORTUGAL AND', 2), ('THEIR FIRST', 2), ('WOMEN’S WORLD CUP.', 3)],
    [('DIANA GOMES', 1), ('PUT PORTUGAL AHEAD.', 3), ('CAMEROON EQUALISED', 2), ('AT 89′.', 4)],
    [('THEN CAME', 2), ('A HANDBALL', 2), ('IN STOPPAGE TIME.', 3), ('DEFENDER', 1), ('CAROLE COSTA', 1), ('STEPPED UP.', 2)],
    [('SHE SCORED', 2), ('AT 90+4′.', 4), ('PORTUGAL WON', 2), ('2–1.', 2), ('THEY WERE GOING', 3), ('TO THE WORLD CUP.', 4)],
    [('THREE YEARS LATER,', 3), ('COSTA BROKE', 2), ('PORTUGAL’S WOMEN’S RECORD', 3), ('WITH HER', 2), ('188TH CAP.', 5)],
]


def photograph(name, size, anchor=(.5, .5)):
    with Image.open(MEDIA / name) as original:
        return ImageOps.fit(original.convert('RGB'), size, Image.Resampling.LANCZOS, centering=anchor)


def cameroon(draw, left, top, scale=1):
    for i, colour in enumerate(('#007a5e', '#ce1126', '#fcd116')):
        draw.rectangle((left + 30 * i * scale, top, left + 30 * (i + 1) * scale, top + 55 * scale), fill=colour)
    star = [(left + scale * (45 + (11 if p % 2 == 0 else 4) * math.cos(-math.pi / 2 + p * math.pi / 5)),
             top + scale * (27 + (11 if p % 2 == 0 else 4) * math.sin(-math.pi / 2 + p * math.pi / 5))) for p in range(10)]
    draw.polygon(star, fill='#fcd116')


def poster(scale):
    canvas = Image.new('RGB', (W * scale, H * scale), '#101d23')
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, 0), (W * scale, 0), (W * scale, 902 * scale), (0, 1640 * scale)], fill='#184a3f')
    draw.polygon([(W * scale, 371 * scale), (W * scale, 1473 * scale), (932 * scale, 1508 * scale),
                  (551 * scale, 765 * scale)], fill='#552d37')
    for y in range(14, H, 25):
        for x in range(11, W, 26):
            shade = '#2c5b4b' if y < 1200 - x // 3 else '#264049'
            draw.ellipse((x * scale, y * scale, (x + 3) * scale, (y + 3) * scale), fill=shade)
    TITLE(draw, 'PORTUGAL’S FIRST', 540 * scale, 95 * scale, 80 * scale, CREAM, 997 * scale)
    TITLE(draw, 'WOMEN’S WORLD CUP', 540 * scale, 177 * scale, 76 * scale, GREEN, 997 * scale)
    for x, width, colour, photo, name, date in [
        (48, 584, GREEN, 'costa-benfica-2023.png', 'CAROLE COSTA', 'BENFICA · 2023'),
        (655, 375, GOLD, 'diana-benfica-2025.png', 'DIANA GOMES', 'BENFICA · 2025'),
    ]:
        draw.rectangle((x * scale, 288 * scale, (x + width) * scale, 1030 * scale), fill=colour)
        panel = photograph(photo, ((width - 10) * scale, 731 * scale), (.5, .27))
        canvas.paste(panel, ((x + 5) * scale, 293 * scale))
        draw = ImageDraw.Draw(canvas)
        centre = (x + width // 2) * scale
        TITLE(draw, name, centre, 944 * scale, 53 * scale, CREAM, (width - 17) * scale)
        TITLE(draw, date, centre, 996 * scale, 30 * scale, CREAM, (width - 17) * scale, stroke=5)
    panel = photograph('portugal-homecoming.jpg', (647 * scale, 344 * scale))
    canvas.paste(panel, (49 * scale, 1093 * scale))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((46 * scale, 1090 * scale, 698 * scale, 1440 * scale), outline=GREEN, width=4 * scale)
    TITLE(draw, 'LISBON · FEB 2023', 369 * scale, 1400 * scale, 36 * scale, CREAM, 540 * scale, stroke=5)
    TITLE(draw, '2–1', 867 * scale, 1223 * scale, 142 * scale, CREAM, 320 * scale)
    cameroon(draw, 821 * scale, 1330 * scale, scale)
    TITLE(draw, '90+4′', 540 * scale, 1560 * scale, 191 * scale, GOLD, 962 * scale)
    TITLE(draw, 'ONE PENALTY', 540 * scale, 1699 * scale, 94 * scale, CREAM, 920 * scale)
    COMMON['paint_mark'](canvas, 310 * scale, 385 * scale, 1775 * scale)
    return canvas


def picture(cues, frames):
    cover = poster(1)
    cover.save(OUT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    poster(2).save(OUT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'penalty-accent.png') as loaded:
        ball = loaded.convert('RGBA')
    assert ball.getchannel('A').getextrema()[0] == 0
    ball = ball.crop(ball.getchannel('A').getbbox())
    accent_first = round(FPS * next(start for start, _, line in cues if line == 'AT 90+4′.'))
    accent_end = accent_first + 28
    photo_first = round(FPS * next(start for start, _, line in cues if line == 'DIANA GOMES'))
    photo_end = photo_first + 14
    diana = photograph('diana-benfica-2025.png', (171, 190), (.5, .19))
    dark = Image.new('RGB', (W, H), '#122528')
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(10):
        encoder.stdin.write(cover.tobytes())
    edl = [dict(first=0, end=10, camera=None, sequence='Photographic cover')]
    active = 0
    ends = [next_shot[0] for next_shot in SHOTS[1:]] + [frames]
    for (first, camera, start, label), end in zip(SHOTS, ends, strict=True):
        for n, source in zip(range(first, end), SOURCE_FRAMES(str(MEDIA / camera), start, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), dark, .51)
            frame.paste(source, (0, 468))
            draw = ImageDraw.Draw(frame)
            context = 'BENFICA · 2023' if camera == CLUB else 'LISBON · FEB 2023'
            TITLE(draw, context, 540, 407, 40, CREAM, 960, stroke=5)
            t = n / FPS
            while active + 1 < len(cues) and t >= cues[active + 1][0]:
                active += 1
            a, b, line = cues[active]
            if a <= t < b:
                number = any(ch.isdigit() for ch in line)
                TITLE(draw, line, 540, 1231, 142 if number else 99,
                      GOLD if number else CREAM, 947)
                if 'CAMEROON' in line or '89′' in line:
                    cameroon(draw, 495, 1435)
                if '188TH' in line:
                    TITLE(draw, 'MARCH 2026', 540, 1432, 43, GREEN, 840, stroke=5)
            if photo_first <= n < photo_end:
                draw.rectangle((449, 135, 630, 335), fill=GOLD)
                frame.paste(diana, (454, 140))
                TITLE(draw, '2025', 540, 353, 28, CREAM, 200, stroke=5)
            if accent_first <= n < accent_end:
                phase = (n - accent_first) / (accent_end - accent_first)
                icon = ball.copy()
                icon.thumbnail((240, 178), Image.Resampling.LANCZOS)
                icon = icon.rotate(18 - 40 * phase, Image.Resampling.BICUBIC, expand=True)
                x = round(284 + 424 * phase)
                y = 1514 - round(69 * math.sin(math.pi * phase))
                frame.paste(icon, (x, y), icon)
            if n >= frames - 25:
                COMMON['paint_mark'](frame, 290, 395, 1614)
            encoder.stdin.write(frame.tobytes())
        edl.append(dict(first=first, end=end, camera=camera, source_in=start,
                        source_out=round(start + (end - first) / FPS, 6), sequence=label))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '172-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, 468, 1080, 608],
        'shots': edl, 'generated_overlay': dict(first=accent_first, end=accent_end, asset='media/penalty-accent.png'),
        'photo_overlay': dict(first=photo_first, end=photo_end, asset='media/diana-benfica-2025.png')}, indent=2) + '\n')


def mix(frames, cues):
    length = frames / FPS
    bed = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(172)
    pulse = np.arange(round(.34 * RATE)) / RATE

    def add(at, values, stereo=(1., 1.)):
        first = round(at * RATE)
        count = min(len(values), len(bed) - first)
        if count > 0:
            bed[first:first + count] += values[:count, None] * np.array(stereo)

    shot_start = next(t for t, _, label in cues if label == 'AT 90+4′.')
    for index, t in enumerate(np.arange(.20, length, 60 / 127)):
        if shot_start - .34 < t < shot_start + .33:
            continue
        pitch = (58.3, 73.4, 65.4, 55.)[(index // 4) % 4]
        bass = .027 * np.sin(2 * np.pi * pitch * pulse) * np.exp(-5 * pulse)
        kick = .061 * np.sin(2 * np.pi * (36 * pulse + 1.45 * (1 - np.exp(-30 * pulse)))) * np.exp(-14 * pulse)
        add(t, (bass + kick) * (1 - np.exp(-80 * pulse)))
        add(t + .22, .010 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-31 * pulse), (.84, 1.02))
    for start, _, line in cues:
        if any(metric in line for metric in ('89′', '90+4′', '2–1', '188TH')):
            hit = .058 * np.exp(-25 * pulse) * np.sin(2 * np.pi * (49 * pulse + 4 * (1 - np.exp(-11 * pulse))))
            air = .013 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-27 * pulse)
            add(start, (hit + air) * (1 - np.exp(-125 * pulse)))
    fade = round(.3 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / 'score-and-foley.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '172-voice.wav'),
        '-i', str(HERE / 'score-and-foley.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}',
        '-metadata', 'copyright=See attributed CC BY 3.0 originals in the description',
        str(OUT / '172-costa-first-world-cup.mp4')], check=True)


def main():
    OUT.mkdir(exist_ok=True)
    timing = json.loads((HERE / '172-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    frames = math.ceil(timing['duration'] * FPS)
    timecode = COMMON['timecode']
    (OUT / '172.srt').write_text(''.join(f'{index}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for index, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames)
    mix(frames, cues)


if __name__ == '__main__':
    main()
