"""Render the original 2025 Naples street cameras and the frame-by-frame neo-synthwave accent."""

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
MASTER = HERE / '071-mctominay-fourth-scudetto.mp4'
PORTRAIT = MEDIA / 'mctominay-jahrenvisuals-20261020.jpg'
LUKAKU = MEDIA / 'lukaku-zaitsev-20210612.jpg'
LANCZOS = Image.Resampling.LANCZOS
SKY, GOLD, WHITE = (99, 210, 252), (255, 202, 97), REFERENCE['WHITE']
PHOTO_FIRST, PHOTO_END = 0, 30
ART_FIRST, ART_END = 373, 399
ART_BOX = (70, 1480, 1020, 1820)
CAM = (0, 603, 1080, 608)
CAMERAS = {
    'tvcity': ('tvcity-torre-del-greco-original.mp4', CAM, 25),
    'licos': ('licos-napoli-original.webm', CAM, 30000/1001),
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
    background = Image.blend(background, Image.new('RGB', (W, H), (7, 17, 38)), .63)
    background.paste(native, box[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'napoli-synthwave-atlas.png')
    x, y = atlas.size
    regions = (
        ((0,0),(807,0),(807,238),(714,272),(653,320),(634,570),(0,592)),
        ((808,0),(1280,0),(1280,710),(640,710),(640,565),(735,320),(808,238)),
        ((0,710),(640,710),(640,1280),(0,1280)),
        ((642,712),(1280,712),(1280,1280),(642,1280)),
    )
    names = ('volley-apex','volley-landing','football','title-shield')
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
    prop = ImageOps.contain(props['football' if q < .50 else 'title-shield'], (size, size), LANCZOS)
    pose = ImageOps.contain(props['volley-apex' if q < .5 else 'volley-landing'],
                            (242, 285), LANCZOS)
    out.alpha_composite(prop, (244 + round(182*q), 1550 - round(47 * np.sin(np.pi*q))))
    out.alpha_composite(pose, (740 - round(53*q), 1510 - round(28 * np.sin(np.pi*q))))
    assert out.getbbox() is not None
    assert out.getbbox()[1] >= ART_BOX[1] and out.getbbox()[3] <= ART_BOX[3]
    out.save(HERE / 'frames' / f'napoli-turn-{index-ART_FIRST:03d}.png', compress_level=1)
    return out


def head_only():
    p = OPEN(PORTRAIT)
    width, height = p.size
    return p.crop((round(width*.37), 0, round(width*.80), round(height*.60)))


def cover(props):
    unit = 2
    face = OPEN(PORTRAIT)
    opponent = OPEN(LUKAKU)
    dark = ImageOps.fit(face,(W*unit,H*unit),LANCZOS).filter(ImageFilter.GaussianBlur(25*unit))
    frame = Image.blend(dark,Image.new('RGBA',dark.size,(3,14,37,255)),.86)
    draw = ImageDraw.Draw(frame)
    for i in range(10):
        x = i * 120 * unit
        draw.line((x,1797*unit,(x+320*unit),1340*unit),fill=(34,71,124),width=3*unit)
    badge = OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    frame.alpha_composite(badge,(58*unit,68*unit))
    hero = ImageOps.fit(face,(968*unit,720*unit),LANCZOS,centering=(.57,.46))
    companion = ImageOps.contain(opponent,(410*unit,505*unit),LANCZOS)
    draw.rectangle((50*unit,463*unit,1030*unit,1196*unit),fill=SKY)
    draw.rectangle((64*unit,1244*unit,(75*unit+companion.width),(1255*unit+companion.height)),fill=(151,82,147))
    frame.alpha_composite(hero,(56*unit,469*unit))
    frame.alpha_composite(companion,(69*unit,1249*unit))
    shield = ImageOps.contain(props['title-shield'],(333*unit,305*unit),LANCZOS)
    frame.alpha_composite(shield,(628*unit,1317*unit))
    DRAW(draw,54*unit,260*unit,'UNITED SOLD HIM.',133*unit,GOLD,957*unit,9*unit,anchor='lm')
    DRAW(draw,57*unit,399*unit,'THEN HE WON THE SCUDETTO.',77*unit,WHITE,952*unit,7*unit,anchor='lm')
    DRAW(draw,77*unit,1147*unit,'MCTOMINAY  •  2026',56*unit,WHITE,920*unit,6*unit,anchor='lm')
    DRAW(draw,74*unit,1789*unit,'LUKAKU  •  2021',43*unit,WHITE,510*unit,5*unit,anchor='lm',italic=False)
    DRAW(draw,790*unit,1709*unit,'42′',133*unit,GOLD,370*unit,7*unit)
    DRAW(draw,788*unit,1815*unit,'TITLE-WINNER',50*unit,WHITE,440*unit,5*unit)
    frame = frame.convert('RGB')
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
    (HERE / '071-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots = (
        (36,'tvcity',37.2,'Flares and flags fill the original opening street camera'),
        (72,'licos',416.5,'The first-person camera is surrounded by moving supporters'),
        (109,'tvcity',383.3,'A supporter throws their arms into the air'),
        (146,'tvcity',236.2,'Blue shirts and Italian colours cross the camera in close-up'),
        (182,'licos',441.1,'The camera tilts up to an enormous blue flag'),
        (222,'tvcity',105.0,'A supporter spreads both arms in the open street'),
        (258,'tvcity',26.4,'Blue Forza Napoli decorations and flags pass the audience'),
        (296,'tvcity',174.35,'Supporters walk to the centre of Piazza Luigi Palomba'),
        (334,'tvcity',328.45,'A flag rises towards the church frontage'),
        (371,'licos',402.3,'Blue flags wave as haze fills the side street'),
        (410,'tvcity',269.1,'A cluster of supporters populates the frame from all sides'),
        (447,'tvcity',290.0,'The original handheld camera turns toward more cheers'),
        (484,'tvcity',425.1,'Pink flares light up supporters’ moving faces'),
        (522,'licos',425.0,'Naples supporters press forward and wave into the lens'),
        (558,'tvcity',44.65,'The broad view reveals a crowd spanning the whole street'),
        (594,'tvcity',473.3,'Flags rise above the moving spectators near a red flare'),
        (631,'tvcity',461.15,'A supporter holds his arms high as others pass'),
        (666,'licos',409.1,'The original first-person camera pans across another group'),
        (706,'tvcity',87.5,'Supporters in blue come forward directly towards the camera'),
        (total-18,'tvcity',489.0,'A wider final glimpse of the moving vehicle and street party'),
        (total,'tvcity',509.5,'The camera tilts above the midnight streets'),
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
                    draw.rectangle((81,103,481,496),fill=SKY)
                    frame.paste(face,(86,108),face)
                    DRAW(draw,283,526,'MCTOMINAY  •  2026',39,WHITE,950,4,italic=False)
                if i < 53:
                    DRAW(draw,540,1337,'NAPLES AREA  •  23 MAY 2025',40,WHITE,950,4,italic=False)
                if 373 <= i < 399:
                    DRAW(draw,540,1355,'42′',98,GOLD,800,7)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis = token in {'SOLD HIM.', 'MCTOMINAY TWISTED', '2–0.', '1 POINT CLEAR', 'THEIR 4TH SCUDETTO.'}
                    DRAW(draw,530,1069,token,151 if emphasis else 124,GOLD if emphasis else WHITE,952,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end'] - .5, 15.75)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST, 'end_frame':PHOTO_END, 'licence':'CC BY 4.0'},
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Two original neo-synthwave volley poses, football and title-shield props.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
