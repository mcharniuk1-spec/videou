"""Render the Turin story from the club's original interview and one animated accent."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
visuals = runpy.run_path(str(EPISODE.parent / '102/reel/render.py'))
artwork, stamp = visuals['artwork'], visuals['stamp']
SOURCE = EPISODE / 'media/realmadrid-original.mp4'
FPS = 24
WIDTH, HEIGHT = SIZE = (1080, 1920)
FRAMES = 698
QUOTE_SOURCE = 138.90
QUOTE_FRAME = 618
ANIMATION = (424, 462)
SHOTS = (
    (48, 1.00, 'tight'), (109, 102.20, 'wide'), (145, 112.90, 'tight'),
    (197, 8.15, 'mid'), (236, 26.00, 'tight'), (278, 76.75, 'mid'),
    (327, 67.00, 'tight'), (365, 58.60, 'wide'), (423, 68.90, 'tight'),
    (477, 71.40, 'mid'), (529, 125.10, 'tight'), (573, 127.35, 'mid'),
    (QUOTE_FRAME, 133.65, 'tight'), (FRAMES, QUOTE_SOURCE, 'wide'),
)
GROUPS = (
    ((2, None), (2, None), (1, None), (3, None), (2, None), (3, None)),
    ((2, None), (2, None), (3, None), (2, None), (2, '3′'), (2, None),
     (3, None), (3, None)),
    ((3, '64′'), (3, None), (3, None), (2, None), (2, None)),
    ((3, None), (3, None), (3, None), (2, None), (2, None), (3, None)),
)


def captions():
    beats = json.loads((HERE / '165-voice-timing.json').read_text())['beats']
    result = []
    for beat, groups in zip(beats, GROUPS, strict=True):
        start = 0
        for length, override in groups:
            words = beat['words'][start:start + length]
            assert len(words) == length
            result.append((words[0]['start'], words[-1]['end'],
                           override or ' '.join(word['word'] for word in words).upper()))
            start += length
        assert start == len(beat['words']), beat['id']
    quote_end_start = QUOTE_FRAME / FPS + 141.32 - QUOTE_SOURCE
    result.append((quote_end_start, FRAMES / FPS - 0.02, 'GRAZIE.'))
    return result


def decoder(start, count, layout):
    crop = {
        'tight': ('crop=486:864:716:4,scale=1080:1920:flags=bicubic', SIZE),
        'mid': ('crop=828:864:545:4,scale=1080:1127:flags=bicubic', (1080, 1127)),
        'wide': ('scale=1080:608:flags=bicubic', (1080, 608)),
    }
    filter_, size = crop[layout]
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(SOURCE),
                             '-an', '-vf', f'fps=24,{filter_},format=rgb24', '-threads', '2',
                             '-frames:v', str(count), '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    expected = size[0] * size[1] * 3
    for _ in range(count):
        pixels = proc.stdout.read(expected)
        assert len(pixels) == expected, start
        frame = Image.frombytes('RGB', size, pixels)
        if layout != 'tight':
            blur = ImageOps.fit(frame, (135, 240)).filter(ImageFilter.GaussianBlur(12))
            matte = Image.blend(blur.resize(SIZE, Image.Resampling.BICUBIC),
                                Image.new('RGB', SIZE, '#10102a'), .69)
            matte.paste(frame, (0, 330 if layout == 'mid' else 490))
            frame = matte
        yield frame
    proc.stdout.close()
    assert proc.wait() == 0


@lru_cache(maxsize=48)
def caption_plate(text):
    plate = Image.new('RGBA', (WIDTH, 260))
    gold = text in {'3′', '64′', 'GRAZIE.', 'BICYCLE KICK.'}
    artwork(plate, text, 130, colour='#ffcf43' if gold else 'white',
            point_size=195 if '′' in text or text == 'GRAZIE.' else 156)
    return plate


def portrait(source, size):
    with Image.open(EPISODE / 'media' / source) as image:
        return ImageOps.fit(ImageOps.exif_transpose(image).convert('RGB'), size,
                            centering=(.5, .28))


def still_poster(scale):
    source, = decoder(2.30, 1, 'tight')
    full = source.resize((WIDTH * scale, HEIGHT * scale), Image.Resampling.LANCZOS)
    shading = Image.new('RGBA', full.size)
    draw = ImageDraw.Draw(shading)
    for y in range(940 * scale, 1920 * scale):
        alpha = min(232, max(0, round((y / scale - 940) * .52)))
        draw.line((0, y, WIDTH * scale, y), fill=(15, 11, 33, alpha))
    full.paste(shading, (0, 0), shading)
    with Image.open(EPISODE / 'art/turin-stadium.png') as art:
        lighting = ImageOps.fit(art.convert('RGB'), (WIDTH * scale, 360 * scale))
    full.paste(Image.blend(full.crop((0, 1560 * scale, WIDTH * scale, HEIGHT * scale)),
                           lighting, .45), (0, 1560 * scale))
    for x, name in [(142, 'buffon.jpg'), (694, 'carvajal.jpg')]:
        side = 204 * scale
        mask = Image.new('L', (side, side))
        ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
        full.paste(portrait(name, (side, side)), (x * scale, 1320 * scale), mask)
    artwork(full, 'HE SCORED.', 1080, scale, point_size=142)
    artwork(full, 'THEY STOOD.', 1226, scale, colour='#ffcf43', point_size=133)
    artwork(full, '64′', 1430, scale, colour='#ffcf43', point_size=152)
    badge_path = EPISODE.parents[2] / 'brand/portrait/aboutfootball_corner_badge.png'
    with Image.open(badge_path) as source:
        badge = ImageOps.contain(source.convert('RGBA'), (336 * scale, 102 * scale))
    full.paste(badge, ((WIDTH * scale - badge.width) // 2, 1680 * scale), badge)
    return full


def render():
    subtitle = captions()
    cue_start = [cue[0] for cue in subtitle]
    with Image.open(EPISODE / 'art/ronaldo-kick.png') as source:
        kick = source.convert('RGBA')
        kick = kick.crop(kick.getbbox())
    silent = HERE / 'qa' / '165-silent.mp4'
    writer = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                               '-video_size', '1080x1920', '-framerate', str(FPS), '-i', '-', '-c:v',
                               'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '5', '-pix_fmt',
                               'yuv420p', '-movflags', '+faststart', str(silent)], stdin=subprocess.PIPE)
    start = 0
    edl = []
    for index, (end, source_in, layout) in enumerate(SHOTS):
        for n, frame in enumerate(decoder(source_in, end - start, layout), start):
            if ANIMATION[0] <= n < ANIMATION[1]:
                phase = (n - ANIMATION[0]) / (ANIMATION[1] - ANIMATION[0] - 1)
                height = round(330 + 86 * min(1, phase * 3))
                width = round(kick.width * height / kick.height)
                sprite = kick.resize((width, height), Image.Resampling.LANCZOS)
                frame.paste(sprite, (round(178 + 91 * phase), round(1325 - 90 * phase)), sprite)
            sec = n / FPS
            i = bisect_right(cue_start, sec) - 1
            if i >= 0 and sec < subtitle[i][1] + .02:
                value = subtitle[i][2]
                plate = caption_plate(value)
                y = 1240 if start == QUOTE_FRAME else 1180
                frame.paste(plate, (0, y - 130), plate)
            if n == (start + end) // 2 or n == 446:
                frame.resize((270, 480)).save(HERE / 'qa' / f'shot-{n:03}.jpg', quality=89)
            writer.stdin.write(frame.tobytes())
        edl.append({'first': start, 'end': end, 'source_type': 'real_motion',
                    'source': str(SOURCE.relative_to(EPISODE)), 'source_in': source_in,
                    'source_out': round(source_in + (end - start) / FPS, 6), 'layout': layout})
        start = end
    writer.stdin.close()
    assert writer.wait() == 0 and start == FRAMES
    for scale, name in ((1, 'poster.jpg'), (2, 'poster-4k.jpg')):
        still_poster(scale).save(HERE / name, quality=94, subsampling=0)
    (HERE / '165.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n'
                                          for i, (a, b, line) in enumerate(subtitle, 1)))
    (HERE / 'edl.json').write_text(json.dumps({'fps': FPS, 'frames': FRAMES, 'shots': edl,
        'generated_overlay_ranges': [dict(first=ANIMATION[0], end=ANIMATION[1],
                                          asset='../art/ronaldo-kick.png')],
        'original_audio_source_in': QUOTE_SOURCE, 'original_audio_first': QUOTE_FRAME}, indent=2) + '\n')
    render_sound(silent)


def render_sound(silent):
    length = FRAMES / FPS
    quote_length = (FRAMES - QUOTE_FRAME) / FPS
    mix = (
        '[1:a]aresample=44100,aformat=channel_layouts=stereo,apad[voice];'
        f'[2:a]aresample=44100,volume=.095,afade=t=out:st={QUOTE_FRAME/FPS - .55}:d=0.6[bed];'
        f'[3:a]atrim=duration={quote_length},asetpts=PTS-STARTPTS,aresample=44100,'
        f'volume=1.2,afade=t=in:d=0.07,afade=t=out:st={quote_length-.12}:d=0.12,'
        f'adelay={round(QUOTE_FRAME/FPS*1000)}:all=1[quote];'
        '[4:a]atrim=start=21.15:end=21.48,asetpts=PTS-STARTPTS,volume=1.36,adelay=18325:all=1[kick];'
        f'[voice][bed][quote][kick]amix=inputs=4:duration=first:normalize=0,atrim=duration={length},'
        'loudnorm=I=-15:TP=-1.5:LRA=8,aresample=44100[out]'
    )
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(HERE / '165-voice.wav'),
                    '-i', str(EPISODE / '165-music.wav'), '-ss', str(QUOTE_SOURCE), '-i',
                    str(HERE / 'realmadrid-original-audio.m4a'), '-i', str(EPISODE / '165-foley.wav'),
                    '-filter_complex', mix, '-map', '0:v:0',
                    '-map', '[out]', '-c:v', 'copy', '-c:a', 'aac', '-ac', '2', '-b:a', '192k',
                    '-movflags', '+faststart', str(HERE / '165-turin-ovation-reel.mp4')], check=True)


if __name__ == '__main__':
    render()
