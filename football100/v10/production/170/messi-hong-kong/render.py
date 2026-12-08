"""Edit China News Service's original Hong Kong camera into the Messi short."""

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
OUT = HERE / 'export'
MEDIA = HERE / 'media'
CAMERA = MEDIA / 'cns-match.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
TYPE = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
SOURCE_FRAMES = runpy.run_path(str(PRODUCTION / '153/liverpool-sixth-european-cup/render.py'))['source_frames']
TITLE = TYPE['title']
PINK, PALE = '#ffa5c4', '#fff9ed'
SHOTS = [
    (10, 76.1), (50, 79.60), (89, 62.26), (125, 136.5), (168, 129.5), (203, 31.5),
    (242, 95.1), (278, 158.2), (320, 21.4), (360, 85.3), (401, 123.9), (441, 10.12),
    (482, 170.2), (522, 36.8), (556, 193.1), (591, 33.35), (624, 46.5), (667, 81.3),
]
PHRASES = [
    [('THAT’S MESSI', 2), ('WALKING OUT', 2), ('IN HONG KONG.', 3), ('HE PLAYED', 2), ('0 MINUTES.', 2)],
    [('MIAMI WON 4–1.', 4), ('BUT FANS', 2), ('HAD COME', 2), ('FOR MESSI.', 2), ('HIS COACH SAID', 3),
     ('PLAYING HIM', 2), ('WOULD HAVE BEEN', 3), ('TOO RISKY.', 2)],
    [('3 DAYS LATER,', 3), ('MESSI CAME OFF', 3), ('THE BENCH', 2), ('IN TOKYO.', 2), ('HE SAID', 2),
     ('THE INJURY', 2), ('FELT BETTER', 2), ('BY THEN.', 2)],
    [('BACK IN HONG KONG,', 4), ('THE ORGANISER', 2), ('OFFERED FANS', 2), ('WITH ELIGIBLE TICKETS', 3),
     ('50% BACK.', 4)],
    [('WOULD HALF', 2), ('HAVE BEEN ENOUGH', 3), ('FOR YOU?', 2)],
]


def photograph(name, fractions, size):
    with Image.open(MEDIA / name) as loaded:
        source = loaded.convert('RGB')
    box = tuple(round(v * (source.width if i % 2 == 0 else source.height)) for i, v in enumerate(fractions))
    return ImageOps.fit(source.crop(box), size, Image.Resampling.LANCZOS)


def make_poster(scale):
    frame = Image.new('RGB', (W * scale, H * scale), '#211327')
    draw = ImageDraw.Draw(frame)
    draw.polygon([(0, 0), (760 * scale, 0), (490 * scale, H * scale), (0, H * scale)], fill='#4e2547')
    for y in range(13, H, 25):
        for x in range(14, W, 26):
            if (x + y) % 4:
                draw.ellipse((x * scale, y * scale, (x + 3) * scale, (y + 3) * scale), fill='#692f62')
    messi = photograph('messi-original.jpg', (.32, .25, .75, .99), (646 * scale, 835 * scale))
    martino = photograph('martino-original-964.jpg', (.23, .06, .82, .91), (355 * scale, 456 * scale))
    crowd = photograph('fans-original.jpg', (.04, .20, .92, .95), (490 * scale, 248 * scale))
    for image, x, y, colour in [(messi, 46, 159, PINK), (martino, 675, 324, PALE), (crowd, 533, 789, PINK)]:
        frame.paste(colour, (x * scale, y * scale, x * scale + image.width + 12 * scale, y * scale + image.height + 12 * scale))
        frame.paste(image, ((x + 6) * scale, (y + 6) * scale))
    draw = ImageDraw.Draw(frame)
    TITLE(draw, 'HONG KONG · 4 FEB 2024', 535 * scale, 98 * scale, 61 * scale, PALE, 968 * scale)
    TITLE(draw, '0 MINUTES.', 535 * scale, 1191 * scale, 163 * scale, PINK, 969 * scale)
    TITLE(draw, '50% REFUND OFFER.', 535 * scale, 1379 * scale, 101 * scale, PALE, 969 * scale)
    TITLE(draw, 'A MESSI FRIENDLY', 535 * scale, 1517 * scale, 74 * scale, PALE, 969 * scale)
    COMMON['paint_mark'](frame, 338 * scale, 367 * scale, 1736 * scale)
    return frame


def picture(cues, frames, ticket_window, flag_cue):
    poster = make_poster(1)
    poster.save(OUT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    make_poster(2).save(OUT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    with Image.open(MEDIA / 'ticket.png') as loaded:
        ticket = loaded.convert('RGBA')
    assert ticket.getchannel('A').getextrema()[0] == 0
    sombre = Image.new('RGB', (W, H), '#24182e')
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', '-movflags', '+faststart', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(10):
        encoder.stdin.write(poster.tobytes())
    edl = [dict(first=0, end=10, camera=None, sequence='Exact real photo cover from the reporter’s camera')]
    cuts = [(first, start) for first, start in SHOTS if first < frames]
    active = 0
    for (first, start), (end, _) in zip(cuts, [*cuts[1:], (frames, 0)], strict=True):
        for n, source in zip(range(first, end), SOURCE_FRAMES(str(CAMERA), start, end - first), strict=True):
            frame = Image.blend(TYPE['soft_background'](source), sombre, .40)
            frame.paste(source, (0, 469))
            draw = ImageDraw.Draw(frame)
            if n < 49 or 302 <= n < 458:
                TITLE(draw, 'HONG KONG · 4 FEB 2024', 540, 397, 45, PALE, 990, stroke=5)
            t = n / FPS
            while active + 1 < len(cues) and t >= cues[active + 1][0]:
                active += 1
            a, b, line = cues[active]
            if a <= t < b:
                metric = any(character.isdigit() for character in line)
                TITLE(draw, line, 535, 1235, 151 if metric else 108, PINK if metric else PALE, 960)
            if flag_cue[0] <= n < flag_cue[1]:
                draw.rounded_rectangle((467, 1395, 613, 1485), radius=9, fill='#faf8f3')
                draw.ellipse((521, 1420, 559, 1458), fill='#c82c46')
            if ticket_window[0] <= n < ticket_window[1]:
                i = n - ticket_window[0]
                overlay = ticket.copy()
                overlay.thumbnail((round(520 + 110 * math.sin(math.pi * i / (ticket_window[1] - ticket_window[0]))), 325),
                                  Image.Resampling.LANCZOS)
                frame.paste(overlay, ((W - overlay.width) // 2, 1390), overlay)
            if n >= frames - 30:
                COMMON['paint_mark'](frame, 290, 395, 1640)
            encoder.stdin.write(frame.tobytes())
        edl.append(dict(first=first, end=end, camera=CAMERA.name, source_in=start,
                        source_out=round(start + (end - first) / FPS, 6)))
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '170-edl.json').write_text(json.dumps({'fps': FPS, 'frames': frames, 'camera_area': [0, 469, 1080, 608],
        'shots': edl, 'generated_overlay': dict(first=ticket_window[0], end=ticket_window[1], asset='media/ticket.png'),
        'graphic_overlay': dict(first=flag_cue[0], end=flag_cue[1], asset='drawn Japan flag')}, indent=2) + '\n')


def sound(frames, cues):
    length = frames / FPS
    bed = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(170)
    pulse = np.arange(round(.34 * RATE)) / RATE

    def add(at, values, pan=(1., 1.)):
        start = round(at * RATE)
        count = min(len(values), len(bed) - start)
        if count > 0:
            bed[start:start + count] += values[:count, None] * np.array(pan)

    for i, t in enumerate(np.arange(.20, length, 60 / 116)):
        pitch = (55., 58.27, 73.42, 65.41)[(i // 4) % 4]
        bass = .032 * np.sin(2 * np.pi * pitch * pulse) * np.exp(-5 * pulse)
        kick = .061 * np.sin(2 * np.pi * (36 * pulse + 1.45 * (1 - np.exp(-30 * pulse)))) * np.exp(-14 * pulse)
        add(t, (bass + kick) * (1 - np.exp(-80 * pulse)))
        add(t + .25, .013 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-31 * pulse), (.84, 1.08))
    for start, _, line in cues:
        if any(metric in line for metric in ('0 MINUTES', '4–1', '3 DAYS', '50%')):
            ping = .037 * (np.sin(2 * np.pi * 531 * pulse) + .27 * np.sin(2 * np.pi * 1031 * pulse))
            add(start, ping * (1 - np.exp(-150 * pulse)) * np.exp(-15 * pulse))
            if '50%' in line:
                tear = .032 * np.diff(rng.normal(size=len(pulse) + 1)) * np.exp(-19 * pulse)
                add(start + .065, tear, (1.12, .87))
    fade = round(.3 * RATE)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / 'score-and-foley.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '170-voice.wav'),
        '-i', str(HERE / 'score-and-foley.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={title}', str(OUT / '170-messi-hong-kong.mp4')], check=True)


def main():
    OUT.mkdir(exist_ok=True)
    timing = json.loads((HERE / '170-voice-timing.json').read_text())
    captions = COMMON['captions']
    captions.__globals__['PHRASES'] = PHRASES
    cues = captions(timing)
    frames = math.ceil(timing['duration'] * FPS)
    first = round(next(a for a, _, line in cues if line == '50% BACK.') * FPS)
    flag = round(next(a for a, _, line in cues if line == 'IN TOKYO.') * FPS)
    timecode = COMMON['timecode']
    (OUT / '170.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n'
        for i, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames, (first, first + 34), (flag, flag + 15))
    sound(frames, cues)


if __name__ == '__main__':
    main()
