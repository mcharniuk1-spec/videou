"""Render the original Universal Munich newsreel and the frame-by-frame neo-synthwave accent."""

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
MASTER = HERE / '033-harry-gregg-munich-return.mp4'
LANCZOS = Image.Resampling.LANCZOS
PINK, GOLD, WHITE = (208, 122, 245), (255, 202, 97), REFERENCE['WHITE']
ART_FIRST, ART_END = 588, 612
PHOTO_FIRST, PHOTO_END = 0, 25
BILL_FIRST, BILL_END = 446, 466
ART_BOX = (60, 1480, 1020, 1890)
CAM = (0, 451, 1080, 810)
PORTRAIT_STAGE = (0, 145, 1080, 1140)
COMPANION = (60, 1500, 432, 324)
PORTRAIT = MEDIA / 'harry-gregg-1960.jpg'
TEAM = MEDIA / 'manchester-united-1960.jpg'
PORTRAIT_WINDOWS = {
    33: (489,530,64,672),
    70: (613,644,16,684),
    135: (455,475,66,683),
    168: (515,574,55,710),
    239: (550,584,37,701),
    279: (558,617,50,697),
    362: (511,558,55,718),
    467: (543,593,52,701),
    504: (536,557,34,711),
    647: (551,555,39,698),
    678: (602,574,30,699),
}
CAMERAS = {'newsreel': ('universal-munich-feb-1958-original.ogv', CAM, 30000/1001)}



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
    background = Image.blend(background, Image.new('RGB', (W, H), (22, 28, 29)), .66)
    if 'portrait_window' in shot:
        hero = native.crop(crop_window(index, shot)).resize(PORTRAIT_STAGE[2:], LANCZOS)
        source = native.resize(COMPANION[2:], LANCZOS)
        background.paste(hero, PORTRAIT_STAGE[:2])
        background.paste(source, COMPANION[:2])
    else:
        background.paste(native, CAM[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'gregg-period-atlas.png')
    width,height=atlas.size
    names = ('gregg-set','gregg-save','old-football','goal-net')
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


def foulkes_portrait():
    team=OPEN(TEAM)
    width,height=team.size
    crop=team.crop((round(width*.166),round(height*.097),round(width*.329),round(height*.397)))
    crop.save(MEDIA/'bill-foulkes-1960-extract.png')
    return crop


def art_frame(index, props):
    q=(index-ART_FIRST)/(ART_END-ART_FIRST-1)
    out=Image.new('RGBA',(W,H))
    pose=ImageOps.contain(props['gregg-set' if q<.55 else 'gregg-save'],(303,310),LANCZOS)
    net=ImageOps.contain(props['goal-net'],(397,239),LANCZOS)
    ball=ImageOps.contain(props['old-football'],(82,88),LANCZOS)
    arc=np.sin(np.pi*q)
    out.alpha_composite(net,(524,1550))
    out.alpha_composite(pose,(440-round(135*q),1510-round(19*arc)))
    if q<.55:
        out.alpha_composite(ball,(832-round(640*q),1615+round(22*arc)))
    box=out.getbbox()
    assert box and box[0]>=ART_BOX[0] and box[1]>=ART_BOX[1] and box[2]<=ART_BOX[2] and box[3]<=ART_BOX[3]
    out.save(HERE/'frames'/f'gregg-back-in-goal-{index-ART_FIRST:03d}.png',compress_level=1)
    return out


def cover(props):
    unit=2
    hero=OPEN(PORTRAIT)
    bill=foulkes_portrait()
    travel=next(native_picture('newsreel',47.07,1))
    canvas=ImageOps.fit(travel,(W*unit,H*unit),LANCZOS).convert('RGBA')
    canvas=canvas.filter(ImageFilter.GaussianBlur(25*unit))
    frame=Image.blend(canvas,Image.new('RGBA',canvas.size,(21,34,34,255)),.86)
    draw=ImageDraw.Draw(frame)
    for i in range(-1,11):
        x=i*120*unit
        draw.line((x,1919*unit,(x+540*unit),1310*unit),fill=(59,74,63),width=2*unit)
    badge=OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    frame.alpha_composite(badge,(57*unit,61*unit))
    hero=ImageOps.contain(hero,(560*unit,788*unit),LANCZOS)
    bill=ImageOps.contain(bill,(300*unit,405*unit),LANCZOS)
    draw.rectangle((50*unit,417*unit,62*unit+hero.width,429*unit+hero.height),fill=GOLD)
    frame.alpha_composite(hero,(56*unit,423*unit))
    draw.rectangle((674*unit,472*unit,686*unit+bill.width,484*unit+bill.height),fill=(136,166,141))
    frame.alpha_composite(bill,(680*unit,478*unit))
    DRAW(draw,54*unit,209*unit,'13 DAYS LATER.',135*unit,GOLD,950*unit,10*unit,anchor='lm')
    DRAW(draw,54*unit,344*unit,'BACK IN GOAL.',119*unit,WHITE,970*unit,8*unit,anchor='lm')
    DRAW(draw,56*unit,1273*unit,'HARRY GREGG',79*unit,WHITE,632*unit,7*unit,anchor='lm')
    DRAW(draw,56*unit,1332*unit,'ARCHIVE PHOTO • 1960',33*unit,WHITE,630*unit,4*unit,anchor='lm',italic=False)
    DRAW(draw,831*unit,917*unit,'BILL FOULKES',45*unit,WHITE,291*unit,5*unit)
    DRAW(draw,831*unit,973*unit,'1960 PHOTO',33*unit,WHITE,286*unit,4*unit,italic=False)
    DRAW(draw,830*unit,1139*unit,'3–0',122*unit,GOLD,300*unit,9*unit)
    DRAW(draw,835*unit,1242*unit,'19 FEB 1958',41*unit,WHITE,304*unit,4*unit,italic=False)
    secondary=ImageOps.contain(travel,(661*unit,425*unit),LANCZOS).convert('RGBA')
    frame.alpha_composite(secondary,((W*unit-secondary.width)//2,1420*unit))
    net=ImageOps.contain(props['goal-net'],(186*unit,226*unit),LANCZOS)
    frame.alpha_composite(net,(857*unit,1600*unit))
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
    (HERE / '033-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots=(
        (33,'newsreel',42.17,'United team travel archival moment and authentic dated Gregg portrait'),
        (70,'newsreel',37.00,'Original British street newsstand and newspaper readers'),
        (106,'newsreel',30.35,'Clean close angle of the stationary aircraft propeller and moving archive camera'),
        (135,'newsreel',32.10,'Separate close mechanical exterior at the crash site, no people visible'),
        (168,'newsreel',39.11,'British readers move together in the street under contemporary coverage'),
        (203,'newsreel',43.70,'Newsreel’s moving view of the team during air travel'),
        (239,'newsreel',54.31,'Exterior footage of responders passing by snow-covered wreckage'),
        (279,'newsreel',57.34,'Two adults walking together past fuselage in the snow'),
        (321,'newsreel',62.09,'Securely identified propeller and aircraft nose in daylight'),
        (362,'newsreel',64.36,'A wider pan reveals the aircraft body in daylight'),
        (399,'newsreel',66.34,'Contemporary exterior of the damaged building from a distance'),
        (430,'newsreel',68.24,'The snow-covered surroundings beyond the crash site'),
        (467,'newsreel',45.67,'Earlier team travel clearly separated from the match account; dated Foulkes photograph'),
        (504,'newsreel',47.22,'Period team travel, with original source picture and time context intact'),
        (541,'newsreel',40.60,'Contemporary news coverage in Britain'),
        (577,'newsreel',59.17,'Non-graphic daylight responders, with clear source chronology'),
        (613,'newsreel',35.47,'British street archive and physically separate symbolic illustrated goalkeeper'),
        (647,'newsreel',52.86,'Original exterior archive as the narration closes'),
        (678,'newsreel',48.81,'Natural closer view of the travelling United players'),
        (total,'newsreel',50.12,'Intact archive team faces for the final clean frame'),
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
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST+PHOTO_END-PHOTO_FIRST+BILL_END-BILL_FIRST)/total <= .10
    cues = make_captions(timing)
    starts = [c['start'] for c in cues]
    portrait = ImageOps.contain(OPEN(PORTRAIT),(260,296),LANCZOS)
    bill = ImageOps.contain(foulkes_portrait(),(240,253),LANCZOS)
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
                if PHOTO_FIRST <= i < PHOTO_END:
                    x,y=91,64
                    draw.rectangle((x-4,y-4,x+portrait.width+4,y+portrait.height+4),fill=GOLD)
                    frame.paste(portrait,(x,y),portrait)
                    DRAW(draw,200,395,'GREGG • 1960',37,WHITE,300,4,italic=False)
                if BILL_FIRST <= i < BILL_END:
                    x,y=92,67
                    draw.rectangle((x-4,y-4,x+bill.width+4,y+bill.height+4),fill=GOLD)
                    frame.paste(bill,(x,y),bill)
                    DRAW(draw,199,351,'FOULKES • 1960',36,WHITE,295,4,italic=False)
                if 430<=i<504 or 647<=i<total-24:
                    if 'portrait_window' in shot:
                        DRAW(draw,818,1555,'TEAM TRAVEL',36,WHITE,425,4,italic=False)
                        DRAW(draw,818,1602,'FEB 1958',33,WHITE,425,4,italic=False)
                    else:
                        DRAW(draw,777,335,'TEAM TRAVEL • FEB 1958',35,WHITE,553,4,italic=False)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis=token in {'HARRY GREGG','1958,','13 DAYS LATER,','3–0.','A CLEAN SHEET.'}
                    subtitle_y = 1389 if 'portrait_window' in shot else 1356
                    DRAW(draw,530,subtitle_y,token,151 if emphasis else 122,GOLD if emphasis else WHITE,952,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end'] - .05, 22.95)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'PD-Sweden-photo'},
                  companion_photo={'start_frame':BILL_FIRST,'end_frame':BILL_END,'licence':'PD-Sweden-photo'},
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Symbolic Gregg set and catch poses, period football and goal net below the intact 1958 archival camera.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
