"""Render the original 2012 City supporters’ cameras and the frame-by-frame neo-synthwave accent."""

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
MASTER = HERE / '094-aguero-9320.mp4'
PORTRAIT = MEDIA / 'aguero-stuart-grout-20120514.jpg'
TROPHY = MEDIA / 'mancini-nasri-aguero-oldelpaso-20120514.jpg'
LANCZOS = Image.Resampling.LANCZOS
SKY, GOLD, WHITE = (135, 222, 255), (255, 202, 97), REFERENCE['WHITE']
PHOTO_FIRST, PHOTO_END = 76, 105
ART_FIRST, ART_END = 403, 429
ART_BOX = (70, 1480, 1020, 1820)
CAMERAS = {
    'stott': ('kelly-stott-title-parade.mp4', (0, 534, 1080, 810), 10),
    'market': ('keith-dewsnup-market-street.mp4', (0, 534, 1080, 810), 30),
    'tram': ('keith-dewsnup-tram.mp4', (0, 534, 1080, 810), 30),
    'pub': ('haroonk74-friendship-inn.mp4', (0, 615, 1080, 648), 30),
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
    background = Image.blend(background, Image.new('RGB', (W, H), (7, 18, 30)), .63)
    background.paste(native, box[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'city-title-atlas.png')
    x, y = atlas.size
    regions = ((0, 0, x//2, y//2), (x//2, 0, x, y//2), (0, y//2, x//2, y), (x//2, y//2, x, y))
    names = ('supporter-anticipation', 'supporter-celebration', 'stopwatch', 'title-cup')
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
    prop = ImageOps.contain(props['stopwatch' if q < .50 else 'title-cup'], (size, size), LANCZOS)
    pose = ImageOps.contain(props['supporter-anticipation' if q < .5 else 'supporter-celebration'],
                            (242, 285), LANCZOS)
    out.alpha_composite(prop, (244 + round(182*q), 1550 - round(47 * np.sin(np.pi*q))))
    out.alpha_composite(pose, (740 - round(53*q), 1510 - round(28 * np.sin(np.pi*q))))
    assert out.getbbox() is not None
    assert out.getbbox()[1] >= ART_BOX[1] and out.getbbox()[3] <= ART_BOX[3]
    out.save(HERE / 'frames' / f'city-noise-{index-ART_FIRST:03d}.png', compress_level=1)
    return out


def cover(props):
    unit = 2
    face = OPEN(PORTRAIT)
    event = OPEN(TROPHY)
    dark = ImageOps.fit(face, (W * unit, H * unit), LANCZOS)
    dark = dark.filter(ImageFilter.GaussianBlur(25 * unit))
    frame = Image.blend(dark, Image.new('RGBA', dark.size, (3, 14, 33, 255)), .83)
    draw = ImageDraw.Draw(frame)
    for x, y, colour in ((50, 908, SKY), (1006, 1172, (203, 111, 160)), (54, 1743, SKY)):
        draw.line((x*unit, y*unit, 1026*unit, (y-100)*unit), fill=colour, width=3*unit)
    badge = OPEN(REFERENCE['BRAND']).resize((284*unit, 76*unit), LANCZOS)
    frame.alpha_composite(badge, (58*unit, 70*unit))
    hero = ImageOps.fit(face, (968*unit, 718*unit), LANCZOS, centering=(.5, .47))
    group = ImageOps.contain(event, (800*unit, 499*unit), LANCZOS)
    draw.rectangle((50*unit, 452*unit, 1030*unit, 1182*unit), fill=SKY)
    draw.rectangle((226*unit, 1253*unit, 1030*unit, 1760*unit), fill=(180, 107, 154))
    frame.alpha_composite(hero, (56*unit, 458*unit))
    frame.alpha_composite(group, (229*unit, 1258*unit))
    clock = ImageOps.contain(props['stopwatch'], (215*unit, 225*unit), LANCZOS)
    frame.alpha_composite(clock, (57*unit, 1241*unit))
    DRAW(draw, 52*unit, 264*unit, '93:20', 212*unit, GOLD, 970*unit, 9*unit, anchor='lm')
    DRAW(draw, 61*unit, 396*unit, 'CITY STOLE THE TITLE', 86*unit, WHITE, 950*unit, 7*unit, anchor='lm')
    DRAW(draw, 76*unit, 1128*unit, 'SERGIO AGÜERO', 56*unit, WHITE, 920*unit, 6*unit, anchor='lm')
    DRAW(draw, 539*unit, 1827*unit, 'MANCHESTER  •  14 MAY 2012', 42*unit, WHITE, 953*unit, 5*unit, italic=False)
    frame = frame.convert('RGB')
    frame.save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    frame.resize((W, H), LANCZOS).save(HERE / 'poster.jpg', quality=94, subsampling=0)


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
    (HERE / '094-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots = (
        (34, 'stott', 14.3, 'Blue City open-top bus, squad waving on arrival'),
        (66, 'stott', 23.2, 'The approaching front deck and a swinging sky-blue scarf'),
        (105, 'market', 3.2, 'Fists and flags above Market Street spectators'),
        (143, 'stott', 52.15, 'Close passing team faces and sky-blue sleeves'),
        (176, 'stott', 18.5, 'The bus emerges with the Together marking visible'),
        (210, 'market', 7.7, 'Supporters sing together on the bus stop roof'),
        (244, 'stott', 83.55, 'Squad by the back rail turn towards the public'),
        (281, 'stott', 27.1, 'Players at the front corner look down as the bus rolls on'),
        (313, 'market', 14.4, 'Flag rises from the shoulder alongside the crowd'),
        (349, 'stott', 45.6, 'The bus passes close with arms already raised'),
        (385, 'market', 18.6, 'The fans throw their hands high in the air'),
        (419, 'stott', 48.15, 'A low-angle close-up of squad celebrations from street level'),
        (450, 'stott', 78.9, 'Looking back along the upper deck at the players'),
        (484, 'pub', .57, 'Friendship Inn reaction minutes after the match ended, no TV in frame'),
        (520, 'stott', 77.05, 'A moving street-level view of the upper deck'),
        (557, 'tram', 60.5, 'City supporter smiles as the homecoming crowd takes the tram'),
        (594, 'stott', 12.2, 'The first group of players clear a foreground signal'),
        (630, 'market', 24.7, 'Dewsnup catches a final blue flag and the lads laughing'),
        (663, 'stott', 86.15, 'As the back of the parade bus moves off, supporters clap'),
        (total-18, 'stott', 49.75, 'The squad look down on crowd as the city celebrates'),
        (total, 'stott', 75.15, 'Clean final blue bus close-up after the spoken ending'),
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
    face = ImageOps.fit(OPEN(PORTRAIT), (390, 385), LANCZOS, centering=(.43, .44))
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
                    draw.rectangle((81, 103, 481, 497), fill=SKY)
                    frame.paste(face, (86, 108), face)
                if i < 53 or 484 <= i < 515:
                    DRAW(draw, 541, 1445, 'CITY HOMECOMING  •  14 MAY 2012', 40, WHITE, 950, 4, italic=False)
                if key == 'pub':
                    DRAW(draw, 541, 1421, 'AFTER FULL-TIME  •  13 MAY 2012', 40, WHITE, 950, 4, italic=False)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis = token in {'AT 90 MINUTES,', 'AT 93:20,', 'CHAMPIONS.', 'CITY WERE 2–1',
                                         '10-MAN QPR.', '3–2.', '44 YEARS', 'MANCHESTER WAS BLUE.'}
                    DRAW(draw, 530, 1138, token, 151 if emphasis else 124, GOLD if emphasis else WHITE, 952, 11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end'] - .7, timing['beats'][2]['start'] + 2.45)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST, 'end_frame':PHOTO_END, 'licence':'CC BY 2.0'},
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Two illustrated fan poses and separate stopwatch and crown-cup props.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
