"""Render the original 2019 Brazilian street cameras and the frame-by-frame comic realism accent."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
REFERENCE = runpy.run_path(str(HERE.parents[1] / '178' / 'render.py'))
DRAW, OPEN = REFERENCE['line'], REFERENCE['opened']
W, H, FPS = 1080, 1920, 24
MEDIA, ART = HERE / 'media', HERE / 'art'
MASTER = HERE / '047-gabigol-three-minutes.mp4'
PORTRAIT = MEDIA / 'gabigol-flamengo-arthur-miranda-20220611.jpg'
BORRE = MEDIA / 'borre-magersa78-20190915.jpg'
LANCZOS = Image.Resampling.LANCZOS
RED, GOLD, WHITE = (223, 59, 67), (255, 202, 97), REFERENCE['WHITE']
PHOTO_FIRST, PHOTO_END = 0, 30
ART_FIRST, ART_END = 418, 444
ART_BOX = (70, 1480, 1020, 1820)
CAM = (0, 603, 1080, 608)
CAMERAS = {
    'mega': ('mega-zoom-original.mp4', CAM, 60000/1001),
    'rolim': ('rolim-noticias-original.mp4', CAM, 25),
    'farias': ('ricardo-farias-original.mp4', CAM, 30000/1001),
}


def native_picture(source_id, source_in, count):
    name, (_, _, width, height), _ = CAMERAS[source_id]
    cmd = ['ffmpeg', '-v', 'error', '-threads', '4', '-ss', str(source_in), '-i', str(MEDIA / name),
           '-an', '-vf', f'fps={FPS},scale={width}:{height}:flags=lanczos', '-frames:v', str(count),
           '-threads', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    stride = width * height * 3
    with sp.Popen(cmd, stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw = archive.stdout.read(stride)
            if len(raw) != stride:
                raise RuntimeError(f'{source_id} ended at {source_in:g}')
            yield Image.frombytes('RGB', (width, height), raw)
        assert archive.wait() == 0


def decorate(native, box):
    background = ImageOps.fit(native, (216, 384), Image.Resampling.BICUBIC)
    background = background.filter(ImageFilter.GaussianBlur(radius=10))
    background = background.resize((W, H), Image.Resampling.BICUBIC)
    background = Image.blend(background, Image.new('RGB', (W, H), (26, 8, 15)), .63)
    background.paste(native, box[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'flamengo-comic-atlas.png')
    x, y = atlas.size
    regions = ((0, 0, x//2, y//2), (x//2, 0, x, y//2), (0, y//2, x//2, y), (x//2, y//2, x, y))
    names = ('supporter-anticipation', 'supporter-celebration', 'football', 'title-cup')
    items = {}
    for box, name in zip(regions, names):
        piece = atlas.crop(box)
        assert piece.getchannel('A').getextrema()[0] == 0
        bounds = piece.getbbox()
        assert bounds and (bounds[2]-bounds[0]) > 80 and (bounds[3]-bounds[1]) > 80
        items[name] = piece.crop(bounds)
        items[name].save(ART / f'{name}.png')
    return items


def art_frame(index, props):
    q = (index - ART_FIRST) / (ART_END - ART_FIRST - 1)
    out = Image.new('RGBA', (W, H))
    size = 190 + round(68 * np.sin(np.pi * q))
    prop = ImageOps.contain(props['football' if q < .50 else 'title-cup'], (size, size), LANCZOS)
    pose = ImageOps.contain(props['supporter-anticipation' if q < .5 else 'supporter-celebration'],
                            (242, 285), LANCZOS)
    out.alpha_composite(prop, (244 + round(182*q), 1550 - round(47 * np.sin(np.pi*q))))
    out.alpha_composite(pose, (740 - round(53*q), 1510 - round(28 * np.sin(np.pi*q))))
    assert out.getbbox() is not None
    assert out.getbbox()[1] >= ART_BOX[1] and out.getbbox()[3] <= ART_BOX[3]
    out.save(HERE / 'frames' / f'flamengo-joy-{index-ART_FIRST:03d}.png', compress_level=1)
    return out


def head_only():
    photo = OPEN(PORTRAIT)
    width, height = photo.size
    return photo.crop((round(width*.18),0,round(width*.78),round(height*.45)))


def cover(props):
    unit = 2
    face = head_only()
    second = OPEN(BORRE)
    dark = ImageOps.fit(face, (W * unit, H * unit), LANCZOS)
    dark = dark.filter(ImageFilter.GaussianBlur(25 * unit))
    frame = Image.blend(dark, Image.new('RGBA', dark.size, (25, 4, 15, 255)), .81)
    draw = ImageDraw.Draw(frame)
    for i in range(10):
        x = i * 120 * unit
        draw.line((x, 1780*unit, (x + 340*unit), 1300*unit), fill=(83,31,43), width=3*unit)
    badge = OPEN(REFERENCE['BRAND']).resize((284*unit, 76*unit), LANCZOS)
    frame.alpha_composite(badge, (58*unit, 70*unit))
    hero = ImageOps.fit(face, (968*unit, 720*unit), LANCZOS, centering=(.5, .42))
    opponent = ImageOps.contain(second, (350*unit, 530*unit), LANCZOS)
    draw.rectangle((50*unit, 461*unit, 1030*unit, 1196*unit), fill=RED)
    draw.rectangle((61*unit, 1237*unit, (72*unit+opponent.width), (1247*unit+opponent.height)), fill=RED)
    frame.alpha_composite(hero, (56*unit, 468*unit))
    frame.alpha_composite(opponent, (66*unit, 1242*unit))
    trophy = ImageOps.contain(props['title-cup'], (354*unit, 400*unit), LANCZOS)
    frame.alpha_composite(trophy, (577*unit, 1320*unit))
    DRAW(draw, 52*unit, 267*unit, '3 MINUTES.', 199*unit, GOLD, 970*unit, 9*unit, anchor='lm')
    DRAW(draw, 61*unit, 401*unit, 'GABIGOL ENDED THE WAIT', 86*unit, WHITE, 950*unit, 7*unit, anchor='lm')
    DRAW(draw, 76*unit, 1128*unit, 'GABIGOL  •  2022', 54*unit, WHITE, 920*unit, 6*unit, anchor='lm')
    DRAW(draw, 74*unit, 1830*unit, 'BORRÉ  •  2019', 42*unit, WHITE, 520*unit, 5*unit, anchor='lm', italic=False)
    DRAW(draw, 824*unit, 1768*unit, '38 YEARS', 76*unit, GOLD, 375*unit, 6*unit)
    frame = frame.convert('RGB')
    frame.save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    frame.resize((W,H), LANCZOS).save(HERE / 'poster.jpg', quality=94, subsampling=0)


def stamp(sec):
    minute, milliseconds = divmod(round(sec * 1000), 60000)
    second, milliseconds = divmod(milliseconds, 1000)
    return f'00:{minute:02}:{second:02},{milliseconds:03}'


def make_captions(timing):
    cues = timing['cues']
    result = []
    for i, cue in enumerate(cues):
        ceiling = cues[i+1]['start'] if i + 1 < len(cues) else timing['total_frames'] / FPS
        end = min(ceiling, max(cue['end'], cue['start'] + .24))
        result.append({**cue, 'end': end})
    for previous, cue in zip(result, result[1:]):
        minimum = .30
        if cue['end'] - cue['start'] < minimum:
            cue['start'] = max(previous['start'] + minimum, cue['end'] - minimum)
            previous['end'] = min(previous['end'], cue['start'])
    (HERE / '047-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots = (
        (34, 'rolim', 17.1, 'Supporters wave at the Rolim de Moura camera'),
        (69, 'mega', 443.6, 'The same-night crowd lights up as people shout'),
        (107, 'rolim', 48.45, 'A supporter in a black-and-red shirt lifts his arms'),
        (145, 'mega', 131.5, 'The reporter swings toward close street supporters'),
        (174, 'mega', 113.0, 'The same-night crowd gathers behind the original street reporter'),
        (208, 'mega', 124.9, 'The close crowd turns toward the original camera'),
        (242, 'rolim', 33.65, 'Rain glints off the street as the red-clad crowd emerges'),
        (278, 'mega', 482.2, 'The street becomes crowded with groups of Flamengo supporters'),
        (313, 'farias', 312.4, 'Raised camera shows the crowd packing the streets in Maranhão'),
        (350, 'mega', 133.6, 'The exact-match-night crowd closes around the street camera'),
        (385, 'mega', 490.65, 'A supporter in a number ten shirt passes through the street crowd'),
        (422, 'rolim', 45.9, 'An adult and young supporter celebrate side by side'),
        (457, 'mega', 450.9, 'A supporter holds an arm high at the camera'),
        (489, 'mega', 583.6, 'The camera follows two supporters stepping forward and cheering'),
        (529, 'mega', 623.8, 'A supporter calls into the reporter’s microphone'),
        (567, 'rolim', 57.4, 'Local supporters travel in cars under the rain'),
        (601, 'mega', 967.0, 'More exact-match-night supporters gather at the reporter’s curbside camera'),
        (634, 'mega', 65.2, 'The reporter camera follows red tail lights and moving street traffic'),
        (668, 'mega', 516.0, 'Red shirts continue to fill the public street'),
        (total, 'rolim', 21.3, 'A crowd closes in and raises red scarves on a clean payoff'),
    )
    rows = []
    start = 0
    for end, source_id, origin, content in shots:
        assert end > start
        rows.append(dict(start_frame=start, end_frame=end, source_id=source_id,
                         source_start_seconds=origin, source_end_seconds=round(origin+(end-start)/FPS, 7),
                         source_rectangle=CAMERAS[source_id][1], native_fps=CAMERAS[source_id][2], content=content))
        start = end
    for source_id in CAMERAS:
        pairs = sorted((r['source_start_seconds'], r['source_end_seconds']) for r in rows
                       if r['source_id'] == source_id)
        assert all(previous[1] <= following[0] for previous, following in zip(pairs, pairs[1:])), source_id
    return rows


def main():
    props = split_atlas()
    cover(props)
    timing = json.loads((HERE / 'voice-timing.json').read_text())
    total = timing['total_frames']
    shots = create_cuts(total)
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST+PHOTO_END-PHOTO_FIRST)/total <= .10
    cues = make_captions(timing)
    starts = [c['start'] for c in cues]
    face = ImageOps.fit(head_only(), (390, 382), LANCZOS, centering=(.50, .47))
    silent = MEDIA / 'picture-silent.mp4'
    command = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pixel_format', 'rgb24',
               '-video_size', f'{W}x{H}', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
               '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(silent)]
    with sp.Popen(command, stdin=sp.PIPE) as output:
        for shot in shots:
            first, end, key = shot['start_frame'], shot['end_frame'], shot['source_id']
            box = shot['source_rectangle']
            frames = native_picture(key, shot['source_start_seconds'], end-first)
            for i, native in enumerate(frames, first):
                frame = decorate(native, box)
                if ART_FIRST <= i < ART_END:
                    cel = art_frame(i, props)
                    frame.paste(cel, (0, 0), cel)
                draw = ImageDraw.Draw(frame)
                if PHOTO_FIRST <= i < PHOTO_END:
                    draw.rectangle((81, 103, 481, 496), fill=RED)
                    frame.paste(face, (86, 108), face)
                    DRAW(draw, 280, 524, 'GABIGOL  •  2022', 40, WHITE, 945, 4, italic=False)
                if i < 50:
                    DRAW(draw, 540, 1337, 'BRAZIL  •  NOV 2019', 42, WHITE, 945, 4, italic=False)
                if 554 <= i < 605:
                    DRAW(draw, 540, 1337, 'FAN CELEBRATIONS IN BRAZIL', 42, WHITE, 945, 4, italic=False)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis = token in {'38 YEARS.', '89TH MINUTE,', 'AT 90+2,', 'IN 3 MINUTES.', 'THE WINNER.'}
                    DRAW(draw, 530, 1069, token, 151 if emphasis else 124, GOLD if emphasis else WHITE, 952, 11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end'] - .7, timing['beats'][2]['start'] + 2.45)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST, 'end_frame':PHOTO_END, 'licence':'CC0 1.0'},
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Two comic supporter poses and separate football and trophy props.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
