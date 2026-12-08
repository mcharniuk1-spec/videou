"""Render a documentary-first Short from the verified 102 picture and voice sources."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
FPS = 24
WIDTH, HEIGHT = SIZE = (1080, 1920)
FONT = '/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf'
SOURCE = EPISODE / 'media/soudi-original.mp4'
PORTRAIT = EPISODE / 'media/bellingham-ghana.jpg'
TIMING = HERE / '102-voice-timing.json'
SCORE = EPISODE / 'export/original-score.wav'

# Retain the intact cameraperson's frame. All time codes skip the stadium replay.
SHOTS = [
    ('portrait', 1.71, None), ('motion', 3.75, 58.55), ('motion', 5.75, 61.0),
    ('motion', 8.29, .20), ('motion', 9.83, 3.65), ('motion', 12.71, 10.25),
    ('motion', 15.08, 13.53), ('motion', 17.30, 45.70), ('motion', 19.70, 53.00),
    ('motion', 21.63, 55.89), ('motion', 23.79, 58.22), ('portrait', 26.95, None),
    ('motion', None, 25.0),
]
# Group by delivery. Numbers and time notations use their shortest legible forms.
GROUPS = [
    ((2, None), (3, None), (2, None), (2, None), (2, None), (2, None)),
    ((2, None), (2, '1–2 DOWN'), (2, None), (1, None), (3, None), (2, None), (2, None), (3, None)),
    ((3, '87′'), (2, None), (2, None), (1, None), (2, None), (2, None)),
    ((2, None), (1, None), (2, None), (2, None), (2, '88′'), (2, None), (1, None)),
    ((2, None), (3, None), (2, None), (1, None), (3, None), (3, None)),
]


def cues(data):
    result = []
    for beat, groups in zip(data['beats'], GROUPS, strict=True):
        words = beat['words']
        consumed = 0
        for length, override in groups:
            phrase = words[consumed:consumed + length]
            assert len(phrase) == length
            plain = ' '.join(word['word'] for word in phrase).upper()
            result.append((phrase[0]['start'], phrase[-1]['end'], override or plain))
            consumed += length
        assert consumed == len(words), (beat['id'], consumed, len(words))
    return result


def artwork(im, text, y, scale=1, colour='white', point_size=124):
    d = ImageDraw.Draw(im)
    size = scale * point_size
    while True:
        f = ImageFont.truetype(FONT, size)
        if f.getlength(text) <= 935 * scale:
            break
        size -= 2 * scale
    d.text((526 * scale, y * scale + 4 * scale), text, font=f, anchor='mm',
           fill='#130e11', stroke_width=15 * scale, stroke_fill='#171316')
    d.text((526 * scale, y * scale), text, font=f, anchor='mm', fill=colour,
           stroke_width=11 * scale, stroke_fill='#141414')


@lru_cache(maxsize=3)
def portrait(scale):
    with Image.open(PORTRAIT) as source:
        return ImageOps.fit(ImageOps.exif_transpose(source).convert('RGB'),
                            (WIDTH * scale, HEIGHT * scale), Image.Resampling.LANCZOS, centering=(.5, .15))


def cover(scale):
    im = portrait(scale).copy()
    artwork(im, 'A PENALTY?', 1170, scale, point_size=126)
    artwork(im, 'THEN RED.', 1305, scale, colour='#ff5a47', point_size=151)
    return im


@lru_cache(maxsize=45)
def text_overlay(value):
    im = Image.new('RGBA', (WIDTH, 260))
    colour = '#ffd64c' if any(c.isdigit() for c in value) or value == 'SECOND YELLOW.' else '#ff604f' if value in {'RED.', 'OFF.'} else 'white'
    emphasis = '′' in value or value == 'RED.'
    artwork(im, value, 130, colour=colour, point_size=212 if emphasis else 164)
    return im


def picture(source_start, frames):
    if source_start is None:
        source = portrait(1)
        for i in range(frames):
            inset = round(24 * i / max(1, frames - 1))
            yield source.resize(SIZE, Image.Resampling.BICUBIC,
                                box=(inset, 0, WIDTH - inset, HEIGHT - round(inset * 3)))
        return
    if source_start < 45:
        assert source_start + frames / FPS < 32
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(source_start), '-i', str(SOURCE), '-an',
                                '-vf', 'fps=24,scale=1080:1920:flags=bicubic,format=rgb24',
                                '-frames:v', str(frames), '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    size = WIDTH * HEIGHT * 3
    for _ in range(frames):
        frame = decoder.stdout.read(size)
        assert len(frame) == size
        yield Image.frombytes('RGB', SIZE, frame)
    decoder.stdout.close()
    assert decoder.wait() == 0


@lru_cache(maxsize=48)
def accent(asset, width):
    with Image.open(EPISODE / 'art' / asset) as source:
        sprite = source.convert('RGBA')
    sprite = sprite.crop(sprite.getbbox())
    return sprite.resize((width, round(sprite.height * width / sprite.width)), Image.Resampling.LANCZOS)


def stamp(sec):
    ms = round(1000 * sec)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'00:{m:02}:{s:02},{ms:03}'


def main(output=HERE, shots=SHOTS, accents=()):
    data = json.loads(TIMING.read_text())
    captions = cues(data)
    starts = [item[0] for item in captions]
    total = round(data['duration'] * FPS)
    silent = output / 'silent.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-video_size', '1080x1920',
           '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '5',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(silent)]
    writer = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    edl = []
    begin = 0
    for index, (kind, finish, input_second) in enumerate(shots):
        end = round(finish * FPS) if finish else total
        for n, im in enumerate(picture(input_second, end - begin), begin):
            sec = n / FPS
            i = bisect_right(starts, sec) - 1
            if i >= 0 and sec < captions[i][1] + .02:
                value = captions[i][2]
                plate = text_overlay(value)
                im.paste(plate, (0, 848), plate)
            for first, last, asset in accents:
                if first <= n < last:
                    phase = (n - first) / (last - first - 1)
                    sprite = accent(asset, round(240 + min(1, phase * 4) * 112))
                    im.paste(sprite, (720 - sprite.width // 2, round(1450 - phase * 130)), sprite)
            if n == (begin + end) // 2:
                im.resize((270, 480)).save(output / 'qa' / f'shot-{index:02}.jpg')
            writer.stdin.write(im.tobytes())
        edl.append({'first': begin, 'end': end, 'visual': kind, 'source_second': input_second})
        begin = end
    writer.stdin.close()
    assert writer.wait() == 0 and begin == total
    voice = HERE / '102-voice.wav'
    master = output / '102-penalty-to-red.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(voice), '-i', str(SCORE),
                    '-filter_complex', '[1:a]volume=1.0[voice];[2:a]volume=0.105,afade=t=out:st=28.65:d=0.45[bed];[voice][bed]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=8,aresample=44100[out]',
                    '-map', '0:v:0', '-map', '[out]', '-c:v', 'copy', '-c:a', 'aac', '-ac', '2', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', str(master)], check=True)
    for i, name in [(1, 'poster.jpg'), (2, 'poster-4k.jpg')]:
        cover(i).save(output / name, quality=94, subsampling=0)
    (output / '102.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n'
                                          for i, (a, b, line) in enumerate(captions, 1)))
    (output / 'edl.json').write_text(json.dumps({'fps': FPS, 'frames': total, 'shots': edl,
        'generated_overlay_ranges': [dict(first=a, end=b, asset=p) for a, b, p in accents]}, indent=2) + '\n')
    print(f'{total/FPS:.3f}s · {len(edl)} cuts · {len(captions)} voiced caption pulses')


if __name__ == '__main__':
    main()
