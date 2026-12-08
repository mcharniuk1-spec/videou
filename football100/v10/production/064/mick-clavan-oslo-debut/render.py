"""Render the original Oslo 1948 newsreel and the frame-by-frame neo-synthwave accent."""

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
MASTER = HERE / '064-mick-clavan-oslo-debut.mp4'
LANCZOS = Image.Resampling.LANCZOS
PINK, GOLD, WHITE = (208, 122, 245), (255, 202, 97), REFERENCE['WHITE']
ART_FIRST, ART_END = 554, 582
PHOTO_FIRST, PHOTO_END = 201, 225
ART_BOX = (60, 1480, 1020, 1900)
CAM = (0, 400, 1080, 864)
PORTRAIT_STAGE = (0, 130, 1080, 1170)
COMPANION = (60, 1510, 420, 336)
PORTRAIT = MEDIA / 'clavan-portrait-1964.jpg'
WINNER = MEDIA / 'van-der-tuyn-1951.jpg'
PORTRAIT_WINDOWS = {
    0: (509,569,54,655),
    69: (533,546,50,680),
    102: (650,633,63,760),
    172: (553,587,79,681),
    254: (566,511,36,740),
    280: (462,555,47,736),
    372: (491,548,70,716),
    401: (550,650,85,725),
    599: (486,553,50,740),
    641: (560,544,56,715),
    689: (535,564,26,746),
}
CAMERAS = {'oslo': ('polygoon-oslo-26-may-1948-original.webm', CAM, 25)}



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
    background = Image.blend(background, Image.new('RGB', (W, H), (25, 16, 38)), .64)
    if 'portrait_window' in shot:
        hero = native.crop(crop_window(index, shot)).resize(PORTRAIT_STAGE[2:], LANCZOS)
        source = native.resize(COMPANION[2:], LANCZOS)
        background.paste(hero, PORTRAIT_STAGE[:2])
        background.paste(source, COMPANION[:2])
    else:
        background.paste(native, CAM[:2])
    return background


def split_atlas():
    atlas = OPEN(ART / 'clavan-neosynthwave-atlas.png')
    width,height=atlas.size
    names = ('clavan-run','clavan-celebrate','leather-ball','grass-flash')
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
    q = (index-ART_FIRST)/(ART_END-ART_FIRST-1)
    out = Image.new('RGBA',(W,H))
    pose = ImageOps.contain(props['clavan-run' if q<.55 else 'clavan-celebrate'], (360,320),LANCZOS)
    ball = ImageOps.contain(props['leather-ball'], (117,117),LANCZOS)
    flash = ImageOps.contain(props['grass-flash'],(310,131),LANCZOS)
    arc = np.sin(np.pi*q)
    out.alpha_composite(flash,(288+round(330*q),1740-round(19*arc)))
    out.alpha_composite(pose,(116+round(400*q),1500-round(15*arc)))
    if q >= .55:
        out.alpha_composite(ball,(390+round(390*q),1700-round(47*arc)))
    box=out.getbbox()
    assert box and box[0]>=ART_BOX[0] and box[1]>=ART_BOX[1] and box[2]<=ART_BOX[2] and box[3]<=ART_BOX[3]
    out.save(HERE/'frames'/f'clavan-first-cap-{index-ART_FIRST:03d}.png',compress_level=1)
    return out


def cover(props):
    unit=2
    hero=OPEN(PORTRAIT)
    winner=OPEN(WINNER)
    match=next(native_picture('oslo',131.70,1))
    canvas=ImageOps.fit(match,(W*unit,H*unit),LANCZOS).convert('RGBA')
    canvas=canvas.filter(ImageFilter.GaussianBlur(25*unit))
    frame=Image.blend(canvas,Image.new('RGBA',canvas.size,(29,17,45,255)),.80)
    draw=ImageDraw.Draw(frame)
    for i in range(-1,11):
        x=i*120*unit
        draw.line((x,1919*unit,(x+540*unit),1310*unit),fill=(83,55,107),width=2*unit)
    badge=OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    frame.alpha_composite(badge,(57*unit,63*unit))
    hero=ImageOps.contain(hero,(590*unit,774*unit),LANCZOS)
    winner=ImageOps.contain(winner,(305*unit,505*unit),LANCZOS)
    draw.rectangle((50*unit,436*unit,62*unit+hero.width,448*unit+hero.height),fill=GOLD)
    frame.alpha_composite(hero,(56*unit,442*unit))
    draw.rectangle((684*unit,466*unit,696*unit+winner.width,478*unit+winner.height),fill=PINK)
    frame.alpha_composite(winner,(690*unit,472*unit))
    DRAW(draw,54*unit,205*unit,'HIS 1948 DEBUT.',118*unit,GOLD,962*unit,10*unit,anchor='lm')
    DRAW(draw,54*unit,347*unit,'HE LEVELLED IT.',100*unit,WHITE,970*unit,8*unit,anchor='lm')
    DRAW(draw,56*unit,1261*unit,'MICK CLAVAN',79*unit,WHITE,632*unit,7*unit,anchor='lm')
    DRAW(draw,56*unit,1325*unit,'ARCHIVE PHOTO • 1964',33*unit,WHITE,630*unit,4*unit,anchor='lm',italic=False)
    DRAW(draw,844*unit,822*unit,'VAN DER TUYN',47*unit,WHITE,307*unit,5*unit)
    DRAW(draw,844*unit,887*unit,'1951 PHOTO',32*unit,WHITE,304*unit,4*unit,italic=False)
    DRAW(draw,845*unit,1060*unit,'2–1',120*unit,GOLD,300*unit,9*unit)
    secondary=ImageOps.contain(match,(965*unit,437*unit),LANCZOS).convert('RGBA')
    frame.alpha_composite(secondary,((W*unit-secondary.width)//2,1420*unit))
    ball=ImageOps.contain(props['leather-ball'],(166*unit,176*unit),LANCZOS)
    frame.alpha_composite(ball,(777*unit,1620*unit))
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
    (HERE / '064-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(result, 1)) + '\n')
    return result


def create_cuts(total):
    shots=(
        (33,'oslo',38.65,'Opening low camera shot tracks the players’ boots and ball with real turf movement'),
        (69,'oslo',27.05,'Players are lined up for the start as shown by the original newsreel'),
        (102,'oslo',45.25,'Close pass by a moving player on the actual Ullevaal grass'),
        (124,'oslo',58.20,'An open midfield phase shows both sets of players'),
        (172,'oslo',73.45,'Actual free-kick attack and goalmouth sequence of Norway’s opener'),
        (198,'oslo',84.91,'A closer touch by the wing during an open passage'),
        (227,'oslo',94.70,'Original 1948 passage with players carrying forward after falling behind'),
        (254,'oslo',121.80,'Lifted view of the build-up before the Clavan goal'),
        (280,'oslo',126.06,'Dutch advance in original newsreel before the archive changes camera'),
        (308,'oslo',128.00,'Original low-angle ball and bodies in the build-up to the equaliser'),
        (372,'oslo',131.16,'Wide original on the actual Clavan equaliser, 33rd minute'),
        (401,'oslo',215.20,'Second-half archive shows defensive challenge and 1948 match recovery'),
        (433,'oslo',218.19,'Dutch attack and close movement near the area before the winner'),
        (489,'oslo',221.00,'Original camera of Van der Tuyn’s 77th-minute winner sees the ball and aftermath'),
        (525,'oslo',224.74,'Original players walk off after the Netherlands’ first victory over Norway'),
        (558,'oslo',231.05,'Original spectators form their ring dance at the end'),
        (599,'oslo',153.30,'Same match action after half-time with low separate original illustration'),
        (641,'oslo',166.50,'Wide and close camera action as additional original match context'),
        (689,'oslo',109.85,'Additional early match action, illustrative of this player’s first appearance'),
        (total,'oslo',51.70,'Clean original footage of the pitch and players for the final thumbnail opportunity'),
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
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST+PHOTO_END-PHOTO_FIRST)/total <= .10
    cues = make_captions(timing)
    starts = [c['start'] for c in cues]
    portrait = ImageOps.contain(OPEN(PORTRAIT),(260,270),LANCZOS)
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
                    x,y=765,66
                    draw.rectangle((x-4,y-4,x+portrait.width+4,y+portrait.height+4),fill=GOLD)
                    frame.paste(portrait,(x,y),portrait)
                    DRAW(draw,864,368,'CLAVAN 1964',36,WHITE,262,4,italic=False)
                t = i/FPS
                cue_index = bisect_right(starts, t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token = cues[cue_index]['text']
                    emphasis=token in {'IN 1948,','MICKEY MOUSE','MICK CLAVAN,','1–1','33RD MINUTE.','2–1.','FIRST EVER WIN','NEARLY 17 YEARS'}
                    subtitle_y = 1383 if 'portrait_window' in shot else 1352
                    DRAW(draw,530,subtitle_y,token,151 if emphasis else 122,GOLD if emphasis else WHITE,952,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][1]['end'] - .08, 13.4)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(MEDIA / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-t', str(total/FPS), '-movflags', '+faststart', str(MASTER)], check=True)
    ledger = dict(fps=FPS, total_frames=total, camera_windows=shots, clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'CC BY-SA 3.0 NL'},
                  art_overlay={'start_frame':ART_FIRST, 'end_frame':ART_END, 'box':ART_BOX,
                               'description':'Clavan run and celebration poses, leather ball and grass flash below authentic 1948 picture.'})
    (HERE / 'edl.json').write_text(json.dumps(ledger, indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s', flush=True)


if __name__ == '__main__':
    main()
