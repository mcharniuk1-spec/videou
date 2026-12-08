"""Build the Golden Shoe short from a first-hand camera and credited real portraits."""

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
CAMERA = MEDIA / 'lusa-sporting.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
SOURCE_FRAMES = runpy.run_path(str(PRODUCTION / '153/liverpool-sixth-european-cup/render.py'))['source_frames']
TITLE = TYPE['title']
GOLD, CREAM, GREEN = '#ffdb72', '#fffaf1', '#4ee0a4'
SHOTS = [
    (10, 84.20), (50, 111.34), (90, 43.1), (130, 13.2), (169, 121.2), (211, 92.4),
    (251, 45.15), (292, 141.4), (333, 75.6), (375, 95.4), (415, 26.4), (454, 39.6),
    (495, 79.65), (535, 86.9), (576, 98.7), (616, 118.1), (658, 53.2), (700, 138.90), (740, 124.4),
]
PHRASES = [
    [('VIKTOR GYÖKERES', 2), ('SCORED 39', 2), ('LEAGUE GOALS', 2), ('AND STILL LOST', 3), ('THE GOLDEN SHOE.', 3)],
    [('SPORTING WON', 2), ('THE TITLE.', 2), ('HE SCORED', 2), ('THEIR LAST GOAL,', 3), ('AND LISBON', 2), ('WENT GREEN.', 2)],
    [('ONE WEEK LATER,', 3), ('KYLIAN MBAPPÉ', 1), ('SCORED TWICE', 2), ('ON THE FINAL', 3), ('DAY.', 1), ('THAT MADE', 2), ('31.', 1)],
    [('IN SPAIN,', 2), ('2× PER GOAL.', 3), ('IN PORTUGAL,', 2), ('1.5× PER GOAL.', 4), ('THAT’S 62 POINTS', 3), ('TO 58.5.', 5)],
    [('8 FEWER GOALS.', 3), ('ONE GOLDEN SHOE.', 3), ('SHOULD EVERY GOAL', 3), ('COUNT THE SAME?', 3)],
]


def fit(name, fractions, size):
    with Image.open(MEDIA / name) as original:
        source = original.convert('RGB')
    bounds = tuple(round(v * (source.width if i % 2 == 0 else source.height)) for i, v in enumerate(fractions))
    return ImageOps.fit(source.crop(bounds), size, Image.Resampling.LANCZOS)


def poster(scale):
    canvas = Image.new('RGB', (W * scale, H * scale), '#0e191a')
    draw = ImageDraw.Draw(canvas)
    draw.polygon([(0, 0), (W * scale, 0), (W * scale, 1150 * scale), (0, 1600 * scale)], fill='#173e39')
    for y in range(4, H, 25):
        for x in range(4, W, 26):
            if (x + y) % 4:
                draw.ellipse((x * scale, y * scale, (x + 3) * scale, (y + 3) * scale), fill='#285247')
    TITLE(draw, 'EUROPEAN GOLDEN SHOE', 540 * scale, 103 * scale, 67 * scale, CREAM, 997 * scale)
    for x, name, image, framing, date, colour, metric in [
        (45, 'GYÖKERES', 'gyokeres-2026-archive.jpg', (.1, 0, .98, .83), '4 JUN 2026', GREEN, '39'),
        (550, 'MBAPPÉ', 'mbappe-2026-archive.jpg', (.23, .14, .61, .83), '14 JUL 2026', GOLD, '31'),
    ]:
        panel = fit(image, framing, (470 * scale, 751 * scale))
        draw.rectangle((x * scale, 195 * scale, (x + 481) * scale, 957 * scale), fill=colour)
        canvas.paste(panel, ((x + 5) * scale, 200 * scale))
        draw = ImageDraw.Draw(canvas)
        TITLE(draw, name, (x + 239) * scale, 984 * scale, 64 * scale, CREAM, 465 * scale)
        TITLE(draw, date, (x + 239) * scale, 1052 * scale, 33 * scale, CREAM, 465 * scale, stroke=5)
        TITLE(draw, metric, (x + 239) * scale, 1210 * scale, 206 * scale, colour, 465 * scale)
    TITLE(draw, 'GOALS', 540 * scale, 1360 * scale, 78 * scale, CREAM, 993 * scale)
    TITLE(draw, 'HOW DID 31 WIN?', 540 * scale, 1547 * scale, 111 * scale, GOLD, 970 * scale)
    COMMON['paint_mark'](canvas, 338 * scale, 367 * scale, 1736 * scale)
    return canvas


def render_picture(cues, frames):
    cover = poster(1)
    cover.save(OUT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    poster(2).save(OUT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'golden-boot.png') as loaded:
        boot = loaded.convert('RGBA')
    assert boot.getchannel('A').getextrema()[0] == 0
    boot = boot.crop(boot.getchannel('A').getbbox())
    art_start = round(24 * next(a for a, _, line in cues if line == 'ONE GOLDEN SHOE.'))
    art_end = art_start + 30
    portraits = []
    for label, name, framing, colour in [
        ('VIKTOR GYÖKERES', 'gyokeres-2026-archive.jpg', (.22, 0, .76, .35), GREEN),
        ('KYLIAN MBAPPÉ', 'mbappe-2026-archive.jpg', (.43, .12, .59, .39), GOLD),
    ]:
        first = round(24 * next(a for a, _, line in cues if line == label))
        photograph = fit(name, framing, (210, 210))
        mask = Image.new('L', photograph.size)
        ImageDraw.Draw(mask).ellipse((0, 0, 209, 209), fill=255)
        portraits.append((first, first + 14, photograph, mask, colour))
    dark = Image.new('RGB', (W, H), '#111f25')
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', '-movflags', '+faststart', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(10):
        encoder.stdin.write(cover.tobytes())
    edl = [dict(first=0, end=10, camera=None, sequence='Dated photographic portrait cover')]
    active = 0
    for (first, start), (end, _) in zip(SHOTS, [*SHOTS[1:], (frames, 0)], strict=True):
        for n, source in zip(range(first, end), SOURCE_FRAMES(str(CAMERA), start, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), dark, .50)
            frame.paste(source, (0, 455))
            draw = ImageDraw.Draw(frame)
            if n < 52 or 286 <= n < 330:
                TITLE(draw, 'LISBON · MAY 2025', 540, 391, 43, CREAM, 990, stroke=5)
            t = n / FPS
            while active + 1 < len(cues) and t >= cues[active + 1][0]:
                active += 1
            a, b, line = cues[active]
            if a <= t < b:
                number = any(ch.isdigit() for ch in line)
                shade = GREEN if '39' in line or '1.5×' in line or '58.5' in line else GOLD
                TITLE(draw, line, 535, 1225, 151 if number else 105, shade if number else CREAM, 965)
            for start_photo, end_photo, portrait, mask, colour in portraits:
                if start_photo <= n < end_photo:
                    x = 440 + max(0, 4 - n + start_photo) * 8
                    draw.ellipse((x - 5, 129 - 5, x + 215, 344), fill=colour)
                    frame.paste(portrait, (x, 129), mask)
                    TITLE(draw, '2026', x + 105, 359, 33, CREAM, 210, stroke=5)
            if art_start <= n < art_end:
                phase = (n - art_start) / (art_end - art_start)
                icon = boot.copy()
                icon.thumbnail((round(230 + 80 * math.sin(math.pi * phase)), 225), Image.Resampling.LANCZOS)
                frame.paste(icon, (540 - icon.width // 2, 1420 - round(33 * math.sin(math.pi * phase))), icon)
            if n >= frames - 25:
                COMMON['paint_mark'](frame, 290, 395, 1640)
            encoder.stdin.write(frame.tobytes())
        edl.append(dict(first=first, end=end, camera=CAMERA.name, source_in=start,
                        source_out=round(start + (end - first) / FPS, 6)))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '168-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, 455, 1080, 608],
        'shots': edl, 'generated_overlay': dict(first=art_start, end=art_end, asset='media/golden-boot.png'),
        'portrait_overlays': [dict(first=a, end=b) for a, b, _, _, _ in portraits]}, indent=2) + '\n')


def mix_audio(frames, cues):
    length = frames / FPS
    bed = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(168)
    pulse = np.arange(round(.34 * RATE)) / RATE

    def add(at, values, pan=(1., 1.)):
        start = round(at * RATE)
        count = min(len(values), len(bed) - start)
        if count > 0:
            bed[start:start + count] += values[:count, None] * np.array(pan)

    for i, t in enumerate(np.arange(.20, length, 60 / 122)):
        pitch = (55., 65.4, 73.4, 58.3)[(i // 4) % 4]
        bass = .029 * np.sin(2 * np.pi * pitch * pulse) * np.exp(-5 * pulse)
        kick = .057 * np.sin(2 * np.pi * (36 * pulse + 1.45 * (1 - np.exp(-30 * pulse)))) * np.exp(-14 * pulse)
        add(t, (bass + kick) * (1 - np.exp(-80 * pulse)))
        add(t + .22, .012 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-31 * pulse), (.85, 1.04))
    for start, _, line in cues:
        if any(metric in line for metric in ('39', '31', '1.5×', '2×', '62', '58.5', 'ONE GOLDEN')):
            bell = .033 * (np.sin(2 * np.pi * 659.3 * pulse) + .28 * np.sin(2 * np.pi * 1154.2 * pulse))
            add(start, bell * (1 - np.exp(-130 * pulse)) * np.exp(-15 * pulse))
    fade = round(.3 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / 'score-and-foley.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '168-voice.wav'),
        '-i', str(HERE / 'score-and-foley.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}', '-metadata',
        'copyright=CC BY-SA 4.0, individual components credited; https://creativecommons.org/licenses/by-sa/4.0/',
        str(OUT / '168-golden-shoe-39-31.mp4')], check=True)


def main():
    OUT.mkdir(exist_ok=True)
    timing = json.loads((HERE / '168-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    frames = math.ceil(timing['duration'] * FPS)
    timecode = COMMON['timecode']
    (OUT / '168.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for i, (a, b, line) in enumerate(cues, 1)))
    render_picture(cues, frames)
    mix_audio(frames, cues)


if __name__ == '__main__':
    main()
