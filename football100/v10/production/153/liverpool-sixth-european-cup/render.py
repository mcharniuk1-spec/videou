"""Edit two original fan cameras over a sourced 2019 European Cup recap."""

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
EXPORT = HERE / 'export'
MEDIA = HERE / 'media'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
STYLE = runpy.run_path(str(PRODUCTION / '163/render.py'))
FPS, WIDTH, HEIGHT, RATE = 24, 1080, 1920, 44100
GOLD, CREAM, RED = '#ffd053', '#fffdf5', '#e54438'
CAMERAS = ('sarah-lorde-parade.mp4', 'tideswellman-parade.mp4')
CUTS = [
    (10, 1, 45.7, 'Silver trophy hangs over the bus front'),
    (62, 0, 44.6, 'The same parade from street level, players looking down'),
    (99, 1, 35.1, 'Supporters and the next approaching bus'),
    (159, 0, 33.2, 'The first bus rounds the corner past supporters'),
    (205, 1, 48.6, 'Fists and scarves above the red bus'),
    (257, 0, 48.8, 'Players celebrate along the street'),
    (293, 1, 72.7, 'Wide view of supporters by the city buildings'),
    (354, 1, 86.8, 'The length of the crowd from higher up'),
    (408, 0, 53.8, 'Players and bus side pass the street camera'),
    (469, 1, 121.7, 'Camera tracks the open-top bus lettering'),
    (515, 1, 42.7, 'Supporters see the silver cup above street level'),
    (570, 0, 59.8, 'Supporters raise their arms as the bus drives away'),
    (619, 1, 94.2, 'A wider view of the parade crowd'),
    (678, 1, 133.0, 'Bus rail and people holding their scarves in the air'),
    (725, 0, 62.7, 'Street crowd following the two buses'),
    (768, 1, 139.4, 'Last angle of the open-top parade before the credits'),
]
PHRASES = [
    [('JÜRGEN KLOPP', 2), ('HAD LOST', 2), ('6 FINALS', 2), ('IN A ROW.', 3)],
    [('THEN CAME', 2), ('TOTTENHAM.', 1), ('24 SECONDS IN', 3), ('LIVERPOOL HAD', 2), ('A PENALTY.', 2),
     ('MO SALAH', 2), ('BURIED IT', 2), ('IN THE', 2), ('2ND MINUTE.', 2)],
    [('SPURS KEPT COMING.', 3), ('ALISSON MADE', 2), ('8 SAVES.', 2), ('THEN DIVOCK ORIGI', 3),
     ('CAME OFF', 2), ('THE BENCH', 2), ('AND FINISHED IT', 3), ('IN THE 87TH.', 3)],
    [('2–0.', 2), ('A 6TH EUROPEAN CUP', 4), ('FOR LIVERPOOL.', 2), ('THE NEXT DAY', 3),
     ('THE CITY CAME OUT', 4), ('TO WELCOME THEM HOME.', 4)],
    [('6 STRAIGHT LOSSES.', 3), ('ONE WIN.', 2), ('A CITY', 2), ('PAINTED RED.', 2)],
]


@lru_cache(maxsize=3)
def brand_mark(width):
    with Image.open(BADGE) as brand:
        mark = brand.convert('RGBA')
        mark.thumbnail((width, width), Image.Resampling.LANCZOS)
    return mark


def badge(frame, width, left, top):
    mark = brand_mark(width)
    frame.paste(mark, (left, top), mark)


def archive_photo(name, box, size):
    with Image.open(MEDIA / name) as loaded:
        photo = ImageOps.exif_transpose(loaded).convert('RGB')
    x1, y1, x2, y2 = box
    native = (round(x1 * photo.width), round(y1 * photo.height), round(x2 * photo.width), round(y2 * photo.height))
    return ImageOps.fit(photo.crop(native), size, Image.Resampling.LANCZOS)


def make_poster(scale):
    canvas = Image.new('RGB', (WIDTH * scale, HEIGHT * scale), '#230d15')
    illustration = ImageDraw.Draw(canvas)
    illustration.polygon([(0, 0), (850 * scale, 0), (775 * scale, 1920 * scale), (0, 1920 * scale)], fill='#4b1721')
    for y in range(13, 1920, 25):
        for x in range(15, 1080, 26):
            if (x + y) % 4:
                size = (3 + (x // 135 + y // 140) % 4) * scale
                illustration.ellipse((x * scale, y * scale, x * scale + size, y * scale + size), fill='#682b39')
    klopp = archive_photo('klopp-parade.jpg', (.22, .15, .81, .97), (674 * scale, 814 * scale))
    salah = archive_photo('salah-parade.jpg', (.425, .247, .717, .965), (393 * scale, 611 * scale))
    canvas.paste('#ffd053', (44 * scale, 166 * scale, 734 * scale, 996 * scale))
    canvas.paste(klopp, (52 * scale, 174 * scale))
    canvas.paste('#fffdf5', (630 * scale, 445 * scale, 1039 * scale, 1072 * scale))
    canvas.paste(salah, (638 * scale, 453 * scale))
    draw = ImageDraw.Draw(canvas)
    title = STYLE['title']
    title(draw, 'LIVERPOOL · JUNE 2019', 530 * scale, 102 * scale, 52 * scale, CREAM, 990 * scale, stroke=5 * scale)
    title(draw, '6 STRAIGHT', 530 * scale, 1196 * scale, 146 * scale, GOLD, 970 * scale)
    title(draw, 'FINAL LOSSES.', 530 * scale, 1330 * scale, 119 * scale, CREAM, 975 * scale)
    title(draw, 'THEN SALAH STEPPED UP.', 530 * scale, 1502 * scale, 74 * scale, CREAM, 976 * scale)
    badge(canvas, 338 * scale, 367 * scale, 1742 * scale)
    return canvas


def timed_phrases(timing):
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


def source_frames(camera, start, count):
    command = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(MEDIA / camera), '-an', '-vf',
               'fps=24,scale=1080:608:flags=lanczos', '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    decoder = subprocess.Popen(command, stdout=subprocess.PIPE)
    stride = 1080 * 608 * 3
    for _ in range(count):
        pixels = decoder.stdout.read(stride)
        if len(pixels) != stride:
            raise RuntimeError(f'Could not decode {camera} at {start}')
        yield Image.frombytes('RGB', (1080, 608), pixels)
    decoder.stdout.close()
    assert decoder.wait() == 0


def render_picture(captions, total, accent):
    title = STYLE['title']
    poster = make_poster(1)
    with Image.open(MEDIA / 'comic-trophy.png') as art:
        trophy = art.convert('RGBA')
    alpha_min, alpha_max = trophy.getchannel('A').getextrema()
    assert alpha_min == 0 and alpha_max >= 240
    poster.save(EXPORT / 'poster-1080x1920.jpg', quality=95, subsampling=0)
    make_poster(2).save(EXPORT / 'poster-2160x3840.jpg', quality=95, subsampling=0)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        f'{WIDTH}x{HEIGHT}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
        '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace',
        'bt709', '-movflags', '+faststart', str(HERE / 'picture.mp4')], stdin=subprocess.PIPE)
    for _ in range(10):
        encoder.stdin.write(poster.tobytes())
    cuts = [cut for cut in CUTS if cut[0] < total]
    edl = [dict(first=0, end=10, camera=None, sequence='Exact Klopp and Salah portraits')]
    current = 0
    for (first, index, start, scene), (end, _, _, _) in zip(cuts, [*cuts[1:], (total, 0, 0, '')], strict=True):
        camera = CAMERAS[index]
        for frame_num, panel in zip(range(first, end), source_frames(camera, start, end - first), strict=True):
            frame = STYLE['soft_background'](panel)
            frame.paste(panel, (0, 477))
            draw = ImageDraw.Draw(frame)
            if frame_num < 54:
                title(draw, 'LIVERPOOL PARADE · 2 JUN 2019', 540, 394, 45, CREAM, 1010, stroke=5)
            t = frame_num / FPS
            while current + 1 < len(captions) and t >= captions[current + 1][0]:
                current += 1
            cue_start, cue_end, phrase = captions[current]
            if cue_start <= t < cue_end:
                metric = any(character.isdigit() for character in phrase)
                title(draw, phrase, 531, 1237, 133 if metric else 104, GOLD if metric else CREAM, 958)
            if accent[0] <= frame_num < accent[1]:
                i = frame_num - accent[0]
                overlay = trophy.copy()
                width = round(342 + 67 * math.sin(math.pi * i / (accent[1] - accent[0])))
                overlay.thumbnail((width, 330), Image.Resampling.LANCZOS)
                frame.paste(overlay, ((WIDTH - overlay.width) // 2, 1450), overlay)
            if frame_num >= total - 42:
                badge(frame, 280, 400, 1638)
            encoder.stdin.write(frame.tobytes())
        edl.append(dict(first=first, end=end, camera=camera, source_in=start,
                        source_out=round(start + (end - first) / FPS, 6), sequence=scene))
        print(f'{first}–{end}: {scene}', flush=True)
    encoder.stdin.close()
    assert encoder.wait() == 0
    (HERE / '153-edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'camera_area': [0, 477, 1080, 608],
        'shots': edl, 'generated_overlay': dict(first=accent[0], end=accent[1], asset='media/comic-trophy.png')}, indent=2) + '\n')


def render_mix(total, captions):
    length = total / FPS
    score = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(153)

    def add(at, values, pan=(1.0, 1.0)):
        first = round(at * RATE)
        count = min(len(values), len(score) - first)
        if count > 0:
            score[first:first + count] += values[:count, None] * np.array(pan)

    beat = np.arange(round(.57 * RATE)) / RATE
    notes = (58.27, 69.30, 65.41, 77.78)
    for i, t in enumerate(np.arange(.20, length, 60 / 104)):
        hz = notes[(i // 4) % len(notes)]
        bass = .041 * (np.sin(2 * np.pi * hz * beat) + .27 * np.sin(2 * np.pi * 2 * hz * beat))
        kick = .052 * np.sin(2 * np.pi * (36 * beat + 1.6 * (1 - np.exp(-28 * beat))))
        add(t, (bass * np.exp(-2.8 * beat) + kick * np.exp(-15 * beat)) * (1 - np.exp(-70 * beat)))
        clap = np.diff(rng.normal(size=len(beat) + 1)) * np.exp(-30 * beat) * .012
        add(t + .29, clap, (1.07, .83) if i % 2 else (.83, 1.07))
    highlights = [(start, line) for start, _, line in captions if any(number in line for number in ('24', '8 SAVES', '87TH', '6TH'))]
    for start, _ in highlights:
        strike = .027 * (np.sin(2 * np.pi * 542 * beat) + .4 * np.sin(2 * np.pi * 1093 * beat)) * np.exp(-17 * beat)
        add(start, strike * (1 - np.exp(-200 * beat)))
        boot = .043 * np.sin(2 * np.pi * (51 * beat + 1.4 * (1 - np.exp(-38 * beat)))) * np.exp(-20 * beat)
        add(start, boot)
    swell = np.arange(round(2.4 * RATE)) / RATE
    crowd = rng.normal(size=len(swell)).astype(np.float32)
    crowd = np.convolve(crowd, np.ones(29) / 29, 'same') * .037 * np.sin(math.pi * swell / 2.4) ** 2
    add(length - 2.7, crowd, (.78, 1.12))
    fade = round(.3 * RATE)
    score[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(str(HERE / 'score-and-foley.wav'), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    destination = EXPORT / '153-klopp-six-finals.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '153-voice.wav'),
        '-i', str(HERE / 'score-and-foley.wav'), '-filter_complex',
        '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata',
        f'title={json.loads((HERE / "story.json").read_text())["title"]}', str(destination)], check=True)


def main():
    EXPORT.mkdir(exist_ok=True)
    timing = json.loads((HERE / '153-voice-timing.json').read_text())
    captions = timed_phrases(timing)
    total = math.ceil(timing['duration'] * FPS)
    expected = next(first for first, _, line in captions if '6TH EUROPEAN' in line)
    accent = (round(expected * FPS), round(expected * FPS) + 34)
    def timecode(seconds):
        minutes, remaining = divmod(round(seconds * 1000), 60000)
        whole, millis = divmod(remaining, 1000)
        return f'00:{minutes:02d}:{whole:02d},{millis:03d}'
    (EXPORT / '153.srt').write_text(''.join(f'{index}\n{timecode(start)} --> {timecode(end)}\n{line}\n\n'
        for index, (start, end, line) in enumerate(captions, 1)))
    render_picture(captions, total, accent)
    render_mix(total, captions)


if __name__ == '__main__':
    main()
