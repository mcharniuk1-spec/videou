"""Render the original Rabat awards camera and the frame-by-frame neo-synthwave accent."""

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
MASTER = HERE / '057-hakimi-caf-2025.mp4'
LANCZOS = Image.Resampling.LANCZOS
PINK, GOLD, WHITE = (208, 122, 245), (255, 202, 97), REFERENCE['WHITE']
ART_FIRST, ART_END = 600, 626
ART_BOX = (60, 1420, 1020, 1810)
CAM = (0, 598, 1080, 608)
PORTRAIT_STAGE = (0, 156, 1080, 1110)
COMPANION = (60, 1480, 480, 270)
# Each entry tracks the native centre x from first to last frame and fixes the source y and width.
PORTRAIT_WINDOWS = {
    0: (451, 523, 77, 472),
    34: (373, 456, 115, 498),
    71: (512, 571, 123, 467),
    105: (538, 506, 117, 470),
    207: (616, 600, 55, 530),
    241: (439, 483, 75, 540),
    278: (590, 790, 53, 459),
    389: (524, 565, 58, 489),
    429: (617, 655, 59, 472),
    469: (554, 549, 35, 510),
    506: (472, 533, 38, 510),
    543: (541, 622, 40, 510),
    654: (457, 525, 35, 481),
    696: (477, 481, 40, 476),
}
CAMERAS = {
    'arrival': ('alyaoum24-arrival-20251119-original.webm', CAM, 30),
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


def crop_window(frame, shot):
    x_start,x_end,y,width = shot['portrait_window']
    first,last = shot['start_frame'],shot['end_frame']-1
    x = x_start + (x_end - x_start) * (frame-first) / max(1,last-first)
    height = round(width*PORTRAIT_STAGE[3]/PORTRAIT_STAGE[2])
    left = min(max(round(x-width/2),0),CAM[2]-width)
    top = min(y,CAM[3]-height)
    return left,top,left+width,top+height


def decorate(native, shot, index):
    background = ImageOps.fit(native, (216, 384), Image.Resampling.BICUBIC)
    background = background.filter(ImageFilter.GaussianBlur(radius=10))
    background = background.resize((W, H), Image.Resampling.BICUBIC)
    background = Image.blend(background, Image.new('RGB', (W, H), (16, 9, 39)), .55)
    if 'portrait_window' in shot:
        hero = native.crop(crop_window(index, shot)).resize(PORTRAIT_STAGE[2:], LANCZOS)
        source = native.resize(COMPANION[2:], LANCZOS)
        background.paste(hero, PORTRAIT_STAGE[:2])
        background.paste(source, COMPANION[:2])
    else:
        background.paste(native, CAM[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'hakimi-neosynthwave-atlas.png')
    width,height=atlas.size
    names = ('hakimi-roll','hakimi-dismount','award-prop','points-prop')
    items = {}
    boxes = json.loads((ART/'sprite-regions.json').read_text())
    for name in names:
        area=tuple(round(q*(width if i%2==0 else height)) for i,q in enumerate(boxes[name]))
        piece = atlas.crop(area)
        bounds=piece.getbbox()
        assert bounds and (bounds[2]-bounds[0]) > 75 and (bounds[3]-bounds[1]) > 75
        items[name] = piece.crop(bounds)
        items[name].save(ART/f'{name}.png')
    return items


def art_frame(index, props):
    q = (index - ART_FIRST) / (ART_END - ART_FIRST - 1)
    out = Image.new('RGBA', (W, H))
    pose = ImageOps.contain(props['hakimi-roll' if q < .52 else 'hakimi-dismount'],
                           (355, 316), LANCZOS)
    trophy = ImageOps.contain(props['award-prop'], (181, 222), LANCZOS)
    glint = ImageOps.contain(props['points-prop'], (111, 97), LANCZOS)
    arc = np.sin(np.pi * q)
    out.alpha_composite(pose,(100+round(360*q),1480-round(29*arc)))
    out.alpha_composite(trophy,(734-round(15*arc),1536-round(35*arc)))
    out.alpha_composite(glint,(843-round(23*arc),1465-round(30*arc)))
    box=out.getbbox()
    assert box and box[0]>=ART_BOX[0] and box[1]>=ART_BOX[1] and box[2]<=ART_BOX[2] and box[3]<=ART_BOX[3]
    out.save(HERE/'frames'/f'award-entrance-{index-ART_FIRST:03d}.png',compress_level=1)
    return out


def cover(props):
    unit=2
    hero=next(native_picture('arrival',15.84,1))
    family=next(native_picture('arrival',42.75,1))
    hero.save(MEDIA/'hakimi-rabat-19-nov-2025.png')
    family.save(MEDIA/'hakimi-mother-rabat-19-nov-2025.png')
    canvas=ImageOps.fit(hero,(W*unit,H*unit),LANCZOS).convert('RGBA')
    canvas=canvas.filter(ImageFilter.GaussianBlur(24*unit))
    frame=Image.blend(canvas,Image.new('RGBA',canvas.size,(27,12,52,255)),.78)
    draw=ImageDraw.Draw(frame)
    for i in range(-1,11):
        x=i*120*unit
        draw.line((x,1919*unit,(x+570*unit),1160*unit),fill=(83,36,110),width=2*unit)
    for y in range(1300,1910,75):
        draw.line((0,y*unit,1080*unit,y*unit),fill=(83,36,110),width=2*unit)
    badge=OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    frame.alpha_composite(badge,(56*unit,59*unit))
    for still,y,w in [(hero,410,980),(family,1000,812)]:
        picture=ImageOps.contain(still,(w*unit,615*unit),LANCZOS).convert('RGBA')
        x=(W*unit-picture.width)//2
        y=y*unit
        draw.rectangle((x-5*unit,y-5*unit,x+picture.width+5*unit,y+picture.height+5*unit),fill=PINK if still is hero else GOLD)
        frame.alpha_composite(picture,(x,y))
    DRAW(draw,54*unit,230*unit,'KNEE SCOOTER.',119*unit,WHITE,970*unit,10*unit,anchor='lm')
    DRAW(draw,54*unit,351*unit,'533 POINTS.',144*unit,GOLD,970*unit,10*unit,anchor='lm')
    trophy=ImageOps.contain(props['award-prop'],(213*unit,272*unit),LANCZOS)
    frame.alpha_composite(trophy,(800*unit,1500*unit))
    DRAW(draw,55*unit,1663*unit,'HAKIMI',143*unit,WHITE,750*unit,11*unit,anchor='lm')
    DRAW(draw,55*unit,1828*unit,'CAF AWARDS 2025',62*unit,WHITE,733*unit,6*unit,anchor='lm')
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
    (HERE / '057-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots=(
        (34,'arrival',13.37,'Hakimi smiles in a tight actual red-carpet portrait'),
        (71,'arrival',1.06,'Hakimi glides towards the ceremony on the knee walker'),
        (105,'arrival',3.35,'The knee walker is clearly visible before the dismount'),
        (142,'arrival',8.25,'Hakimi straightens for photographs in a visible support boot'),
        (176,'arrival',11.30,'Photographers and attendants move in front of Hakimi'),
        (207,'arrival',34.68,'The camera follows Hakimi beckoning his mother'),
        (241,'arrival',36.42,'His mother steps in beside him'),
        (278,'arrival',39.60,'The pair begin to pose for the assembled photographers'),
        (312,'arrival',20.20,'Hakimi turns to the photographers in a solo portrait'),
        (350,'arrival',24.50,'Wide camera move across the press line and Hakimi'),
        (389,'arrival',27.15,'A long view shows Hakimi alone in front of the award backdrop'),
        (429,'arrival',29.92,'Hakimi nods towards the photographers'),
        (469,'arrival',32.00,'The original camera holds on Hakimi looking to his left'),
        (506,'arrival',48.33,'The family repositions for the photographers'),
        (543,'arrival',52.33,'Hakimi and his family smile for the wall of cameras'),
        (577,'arrival',57.20,'The family turns attention to another part of the press line'),
        (615,'arrival',63.30,'Hakimi and his brother escort their mother off the carpet'),
        (654,'arrival',67.23,'Fans and photographers raise phones to catch the departing family'),
        (696,'arrival',15.17,'A genuine tight view of Hakimi turning towards the reporters'),
        (total,'arrival',17.59,'Clean recognisable moving Hakimi portrait for the end and thumbnail'),
    )
    rows=[]
    start=0
    for end, source_id, origin, content in shots:
        assert end>start
        rows.append(dict(start_frame=start,end_frame=end,source_id=source_id,
                         source_start_seconds=origin,source_end_seconds=round(origin+(end-start)/FPS,7),
                         source_rectangle=CAMERAS[source_id][1],native_fps=CAMERAS[source_id][2],content=content))
        if start in PORTRAIT_WINDOWS:
            rows[-1].update(portrait_window=PORTRAIT_WINDOWS[start],
                            portrait_rectangle=PORTRAIT_STAGE, full_source_rectangle=COMPANION)
        else:
            rows[-1]['full_source_rectangle']=CAM
        start=end
    for source_id in CAMERAS:
        windows=sorted((r['source_start_seconds'],r['source_end_seconds'])
                       for r in rows if r['source_id']==source_id)
        assert all(previous[1]<=following[0] for previous,following in zip(windows,windows[1:])),source_id
    return rows


def main():
    props = split_atlas()
    cover(props)
    timing = json.loads((HERE / 'voice-timing.json').read_text())
    total = timing['total_frames']
    shots = create_cuts(total)
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST)/total <= .10
    cues = make_captions(timing)
    starts = [c['start'] for c in cues]
    silent = MEDIA / 'picture-silent.mp4'
    command = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pixel_format', 'rgb24',
               '-video_size', f'{W}x{H}', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
               '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(silent)]
    with sp.Popen(command, stdin=sp.PIPE) as output:
        for shot in shots:
            first, end, key = shot['start_frame'], shot['end_frame'], shot['source_id']
            frames = native_picture(key, shot['source_start_seconds'], end-first)
            for i, native in enumerate(frames, first):
                frame = decorate(native, shot, i)
                if ART_FIRST <= i < ART_END:
                    cel = art_frame(i, props)
                    frame.paste(cel, (0, 0), cel)
                draw = ImageDraw.Draw(frame)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis=token in {'ACHRAF HAKIMI','KNEE SCOOTER.','533 POINTS','317','IN 1998.','OF THE YEAR.'}
                    subtitle_y = 1366 if 'portrait_window' in shot else 1284
                    DRAW(draw,530,subtitle_y,token,151 if emphasis else 122,GOLD if emphasis else WHITE,952,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end'] - .18, 14.0)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Two original neo-synthwave knee walker poses, trophy and glow props below unobscured real camera.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
