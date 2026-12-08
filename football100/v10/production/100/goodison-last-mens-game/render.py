"""Render the original Goodison farewell cameras and the frame-by-frame neo-synthwave accent."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
REFERENCE = runpy.run_path(str(HERE.parents[1] / '178' / 'render.py'))
DRAW, OPEN = REFERENCE['line'], REFERENCE['opened']
W, H, FPS = 1080, 1920, 24
MEDIA, ART = HERE / 'media', HERE / 'art'
MASTER = HERE / '100-goodison-last-mens-game.mp4'
PORTRAIT = MEDIA / 'ndiaye-france-senegal-20260616.jpg'
COLEMAN = MEDIA / 'coleman-everton-20180420.png'
LANCZOS = Image.Resampling.LANCZOS
SKY, GOLD, WHITE = (99, 210, 252), (255, 202, 97), REFERENCE['WHITE']
PHOTO_FIRST, PHOTO_END = 0, 30
ART_FIRST, ART_END = 411, 437
ART_BOX = (70, 1480, 1020, 1820)
CAM = (0, 603, 1080, 608)
CAMERAS = {
    'day': ('toffee-tv-final-day-original.mp4', CAM, 24000/1001),
    'season': ('toffee-tv-end-of-an-era-original.mp4', CAM, 30),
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
    background = Image.blend(background, Image.new('RGB', (W, H), (7, 12, 46)), .63)
    background.paste(native, box[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'goodison-synthwave-atlas.png')
    x, y = atlas.size
    regions = (
        ((0,0),(622,0),(622,700),(0,700)),
        ((627,0),(1280,0),(1280,699),(627,699)),
        ((0,705),(730,705),(730,1280),(0,1280)),
        ((733,705),(1280,705),(1280,1280),(733,1280)),
    )
    names = ('supporter-quiet','supporter-farewell','stand','football')
    items = {}
    for outline, name in zip(regions, names):
        mask = Image.new('L',atlas.size)
        vertices = [(round(px*x/1280),round(py*y/1280)) for px,py in outline]
        ImageDraw.Draw(mask).polygon(vertices,fill=255)
        piece = atlas.copy()
        piece.putalpha(ImageChops.multiply(atlas.getchannel('A'),mask))
        bounds = piece.getbbox()
        assert bounds and (bounds[2]-bounds[0]) > 80 and (bounds[3]-bounds[1]) > 80
        items[name] = piece.crop(bounds)
        items[name].save(ART/f'{name}.png')
    return items


def art_frame(index, props):
    q = (index - ART_FIRST) / (ART_END - ART_FIRST - 1)
    out = Image.new('RGBA', (W, H))
    size = 190 + round(68 * np.sin(np.pi * q))
    prop = ImageOps.contain(props['football' if q < .50 else 'stand'], (size, size), LANCZOS)
    pose = ImageOps.contain(props['supporter-quiet' if q < .5 else 'supporter-farewell'],
                            (242, 285), LANCZOS)
    out.alpha_composite(prop, (244 + round(182*q), 1550 - round(47 * np.sin(np.pi*q))))
    out.alpha_composite(pose, (740 - round(53*q), 1510 - round(28 * np.sin(np.pi*q))))
    assert out.getbbox() is not None
    assert out.getbbox()[1] >= ART_BOX[1] and out.getbbox()[3] <= ART_BOX[3]
    out.save(HERE / 'frames' / f'goodison-farewell-{index-ART_FIRST:03d}.png', compress_level=1)
    return out


def cover(props):
    unit = 2
    face = OPEN(PORTRAIT)
    source_face = OPEN(COLEMAN)
    width,height = source_face.size
    coach = source_face.crop((round(width*.05),0,round(width*.92),round(height*.51)))
    camera = next(native_picture('day',49.95,1))
    canvas = ImageOps.fit(camera,(W*unit,H*unit),LANCZOS).convert('RGBA')
    canvas = canvas.filter(ImageFilter.GaussianBlur(24*unit))
    frame=Image.blend(canvas,Image.new('RGBA',canvas.size,(6,13,44,255)),.85)
    draw=ImageDraw.Draw(frame)
    for i in range(10):
        x=i*120*unit
        draw.line((x,1797*unit,(x+320*unit),1410*unit),fill=(43,65,136),width=3*unit)
    badge=OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    frame.alpha_composite(badge,(58*unit,68*unit))
    hero=ImageOps.contain(face,(690*unit,1032*unit),LANCZOS)
    companion=ImageOps.contain(coach,(295*unit,380*unit),LANCZOS)
    x,y=58*unit,466*unit
    draw.rectangle((x-5*unit,y-5*unit,x+hero.width+5*unit,y+hero.height+5*unit),fill=SKY)
    frame.alpha_composite(hero,(x,y))
    x,y=779*unit,551*unit
    draw.rectangle((x-5*unit,y-5*unit,x+companion.width+5*unit,y+companion.height+5*unit),fill=(153,98,170))
    frame.alpha_composite(companion,(x,y))
    stand=ImageOps.contain(props['stand'],(930*unit,307*unit),LANCZOS)
    frame.alpha_composite(stand,((W*unit-stand.width)//2,1530*unit))
    DRAW(draw,54*unit,254*unit,'133 YEARS.',178*unit,GOLD,957*unit,9*unit,anchor='lm')
    DRAW(draw,57*unit,388*unit,'NDIAYE HAD ONE HALF.',86*unit,WHITE,952*unit,7*unit,anchor='lm')
    DRAW(draw,66*unit,1455*unit,'ILIMAN NDIAYE',52*unit,WHITE,650*unit,6*unit,anchor='lm')
    DRAW(draw,66*unit,1513*unit,'SENEGAL  •  JUN 2026',37*unit,WHITE,640*unit,4*unit,anchor='lm',italic=False)
    DRAW(draw,925*unit,932*unit,'COLEMAN',45*unit,WHITE,270*unit,5*unit)
    DRAW(draw,925*unit,990*unit,'EVERTON 2018',33*unit,WHITE,270*unit,4*unit,italic=False)
    DRAW(draw,924*unit,1167*unit,'2–0',111*unit,GOLD,280*unit,7*unit)
    DRAW(draw,539*unit,1878*unit,'GOODISON  •  18 MAY 2025',40*unit,WHITE,947*unit,5*unit,italic=False)
    frame=frame.convert('RGB')
    frame.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    frame.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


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
    (HERE / '100-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots = (
        (33,'day',34.1,'The actual team coach reaches the dense Goodison welcome'),
        (66,'day',2.30,'Early close hand-held crowd with raised arms and blue smoke'),
        (102,'day',10.20,'The camera sees the coach lights between the spectators'),
        (137,'day',15.78,'Hands and a small blue flare come into close focus'),
        (172,'day',25.34,'Police and fans turn toward the approaching coach'),
        (208,'day',36.64,'The coach passes another section of the cheering crowd'),
        (246,'season',2421.30,'Independent angle of the open-air stage and matchday crowd'),
        (280,'day',12.15,'Crowd arms reach up beside the blue smoke'),
        (317,'day',28.82,'The camera looks at the side of the arriving team coach'),
        (351,'day',20.20,'Supporters with flags move ahead of the coach'),
        (387,'day',31.22,'The bus fills the nearby lens as it passes'),
        (422,'day',5.04,'Blue mist moves across another group of supporters'),
        (460,'season',2429.52,'A second original angle in the packed street behind the site'),
        (496,'day',39.32,'Fans gather behind the coach as the smoke lifts'),
        (530,'day',17.68,'The camera follows cheers and hands at the roadside'),
        (566,'day',45.05,'A wide move across fans outside the stadium'),
        (603,'day',49.85,'The actual Goodison lettering above the waiting supporters'),
        (641,'day',52.26,'The real Everton crest on the Goodison facade'),
        (682,'day',54.15,'Additional matchday crowd angle near the stadium frontage'),
        (total,'day',47.25,'A clear wide street view of supporters by Goodison before the studio transition'),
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
    face = ImageOps.contain(OPEN(PORTRAIT), (390,382), LANCZOS)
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
                    x,y=88,108
                    draw.rectangle((x-4,y-4,x+face.width+4,y+face.height+4),fill=SKY)
                    frame.paste(face,(x,y),face)
                    DRAW(draw, x+face.width//2, 524,'NDIAYE  •  JUN 2026',37,WHITE,944,4,italic=False)
                if i < 53:
                    DRAW(draw,540,1337,'GOODISON  •  18 MAY 2025',40,WHITE,950,4,italic=False)
                if ART_FIRST <= i < ART_END:
                    DRAW(draw,540,1355,'45+2′',98,GOLD,800,7)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis=token in {'133 YEARS.','ILIMAN NDIAYE','NEEDED ONE HALF','6 MINUTES IN,','THE SECOND.','EVERTON WOMEN'}
                    DRAW(draw,530,1069,token,151 if emphasis else 124,GOLD if emphasis else WHITE,952,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end'] - .5, 17.65)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST, 'end_frame':PHOTO_END, 'licence':'CC BY-SA 4.0'},
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Two original neo-synthwave supporter poses, football and symbolic stand props.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
