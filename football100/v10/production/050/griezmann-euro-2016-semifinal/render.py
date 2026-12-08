"""Build the Lille eyewitness edit, original penalty cels, and real-photo cover."""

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
MASTER = HERE / '050-griezmann-euro-2016-semifinal.mp4'
SOURCE = MEDIA / 'memoires-lille-semifinal-original.mp4'
LANCZOS = Image.Resampling.LANCZOS
GOLD, WHITE, FRENCH_BLUE = (255, 213, 102), REFERENCE['WHITE'], (25, 82, 189)
ART_FIRST, ART_END = 336, 362
PHOTO_FIRST, PHOTO_END = 0, 24
ART_BOX = (60, 1455, 1020, 1870)
CAM = (0, 501, 1080, 608)
STAGE = (0, 152, 1080, 1080)
GRIEZMANN = MEDIA / 'griezmann-euro2016.png'
NEUER = MEDIA / 'neuer-germany-2018.jpg'


def native_picture(source_in, count):
    width, height = CAM[2:]
    cmd = ['ffmpeg', '-v', 'error', '-threads', '3', '-ss', str(source_in), '-i', str(SOURCE),
           '-an', '-vf', f'fps={FPS},scale={width}:{height}:flags=lanczos', '-frames:v', str(count),
           '-threads', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    stride = width * height * 3
    with sp.Popen(cmd, stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw = archive.stdout.read(stride)
            if len(raw) != stride:
                raise RuntimeError(f'Eyewitness file ended at {source_in:g}')
            yield Image.frombytes('RGB', (width, height), raw)
        assert archive.wait() == 0


def create_cuts(total):
    # Portrait windows are intentionally restricted to actual people and street views.
    # (left, top, size) in the 1080x608 decoded source.
    shots = (
        (28, 404.46, None, 'Opening tease, Lille supporters together in evening floodlight'),
        (59, 43.32, (286, 102, 488), 'Fan selfie with Lille-Europe and Place François-Mitterrand behind'),
        (92, 46.14, None, 'Officials and France supporters enter the real UEFA fan zone'),
        (127, 50.14, (252, 120, 471), 'A France fan and scarf approach the forecourt'),
        (163, 62.31, None, 'Close real tricolour lifts over people walking towards the crowd'),
        (200, 78.82, (0, 115, 465), 'People move across the forecourt past the original camera'),
        (232, 81.18, (272, 127, 466), 'Tighter reverse view of the crowd near the approach'),
        (267, 202.39, (98, 247, 361), 'Close watchers look up together, screens out of picture'),
        (300, 182.19, (90, 150, 450), 'Supporters wait together, tight faces and tricolour makeup'),
        (334, 190.16, (106, 178, 430), 'Tension in the faces and a fan holding his scarf'),
        (367, 243.42, (44, 213, 394), 'Daylight eruption, close raised arms and reaction, no screen'),
        (401, 256.66, (42, 153, 453), 'Camera tracks through red flags and the celebration'),
        (437, 282.57, (150, 118, 488), 'Half-time crowd under trees, transitioning towards night'),
        (471, 299.63, (169, 188, 415), 'At dusk, supporters tighten and wait, no scoreboard laid in'),
        (506, 351.89, (312, 247, 361), 'Close fan eruption, real camera pans across arms and faces'),
        (539, 355.09, (270, 95, 501), 'Second distinct reaction, two friends in frame, evening sky'),
        (574, 364.08, None, 'French fans turning together under the lights'),
        (610, 442.09, (517, 160, 447), 'Raised arms, real France watcher and a contrasting dusk angle'),
        (647, 410.70, None, 'Celebration foreground faces and coloured flare light'),
        (684, 432.69, (256, 91, 500), 'Close supporter beside floodlights, actual end-of-match mood'),
        (total, 417.76, None, 'Clean moving night celebration and final selectable cover frame'),
    )
    rows = []
    start = 0
    for end, source_start, crop, content in shots:
        assert end > start
        rows.append(dict(start_frame=start, end_frame=end, source_id='memoires-lille',
                         source_start_seconds=source_start,
                         source_end_seconds=round(source_start+(end-start)/FPS,7),
                         source_crop=crop, source_rectangle=STAGE if crop else CAM, content=content))
        start = end
    ordered = sorted((s['source_start_seconds'], s['source_end_seconds']) for s in rows)
    assert all(a[1] <= b[0] for a,b in zip(ordered, ordered[1:]))
    return rows


def source_panel(native, crop):
    if crop is None:
        return native
    left, top, size = crop
    assert left+size <= native.width and top+size <= native.height
    return native.crop((left, top, left+size, top+size)).resize(STAGE[2:], LANCZOS)


def decorate(native, shot):
    panel = source_panel(native, shot['source_crop'])
    background = ImageOps.fit(panel, (180, 320), Image.Resampling.BICUBIC)
    background = background.filter(ImageFilter.GaussianBlur(14)).resize((W,H), Image.Resampling.BILINEAR)
    frame = Image.blend(background,Image.new('RGB',(W,H),(9,17,34)),.61)
    frame.paste(panel, tuple(shot['source_rectangle'][:2]))
    return frame


def stamp(sec):
    minute, milliseconds = divmod(round(sec * 1000), 60000)
    second, milliseconds = divmod(milliseconds, 1000)
    return f'00:{minute:02}:{second:02},{milliseconds:03}'


def make_captions(timing):
    cues = timing['cues']
    output = []
    for i, cue in enumerate(cues):
        ceiling = cues[i+1]['start'] if i + 1 < len(cues) else timing['total_frames'] / FPS
        output.append({**cue, 'end': min(ceiling, max(cue['end'], cue['start'] + .30))})
    for previous, cue in zip(output, output[1:]):
        minimum = .30
        if cue['end'] - cue['start'] < minimum:
            cue['start'] = max(previous['start'] + minimum, cue['end'] - minimum)
            previous['end'] = min(previous['end'], cue['start'])
    (HERE / '050-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(output, 1)) + '\n')
    return output


def split_atlas():
    atlas = OPEN(ART / 'griezmann-penalty-atlas.png')
    assert atlas.getchannel('A').getextrema()[0] == 0
    names = ('run-up', 'left-strike', 'follow-through', 'football', 'net', 'swoosh')
    components = {}
    rectangles = ((0,0,530,575),(530,0,1177,575),(1177,0,1774,575),
                  (0,575,520,887),(520,575,1160,887),(1160,575,1774,887))
    for name, rectangle in zip(names, rectangles):
        tile = atlas.crop(rectangle)
        region = tile.getchannel('A').point(lambda alpha: 255 if alpha>28 else 0).getbbox()
        assert region and region[2]-region[0]>25 and region[3]-region[1]>25,name
        tile = tile.crop(region)
        tile.save(ART / f'{name}.png')
        components[name] = tile
    return components


def art_frame(i, props):
    progress = (i - ART_FIRST) / (ART_END - ART_FIRST - 1)
    cells = ('run-up','left-strike','follow-through')
    hero = ImageOps.contain(props[cells[min(2, int(progress*3))]],(295,278),LANCZOS)
    ball = ImageOps.contain(props['football'],(68,68),LANCZOS)
    net = ImageOps.contain(props['net'],(235,166),LANCZOS)
    streak = ImageOps.contain(props['swoosh'],(244,111),LANCZOS)
    f = Image.new('RGBA',(W,H))
    f.alpha_composite(net,(755,1570))
    f.alpha_composite(hero,(180+round(progress*212),1776-hero.height-round(np.sin(progress*np.pi)*27)))
    flight = max(0,(progress-.49)/.51)
    if flight > .19:
        f.alpha_composite(streak,(462,1600))
    f.alpha_composite(ball,(470+round(358*flight),1728-round(112*flight+34*np.sin(np.pi*flight))))
    box = f.getbbox()
    assert box and box[0]>=ART_BOX[0] and box[1]>=ART_BOX[1] and box[2]<=ART_BOX[2] and box[3]<=ART_BOX[3]
    f.save(HERE/'frames'/f'griezmann-penalty-{i-ART_FIRST:03d}.png',compress_level=1)
    return f


def cover(props):
    scale = 2
    base = next(native_picture(46.43,1))
    base = ImageOps.fit(base,(W*scale,H*scale),LANCZOS).convert('RGBA')
    base = base.filter(ImageFilter.GaussianBlur(17*scale))
    poster = Image.blend(base,Image.new('RGBA',base.size,(11,27,64,255)),.72)
    draw = ImageDraw.Draw(poster)
    for i in range(-4, 14):
        x = i*154*scale
        draw.line((x,1920*scale,(x+434*scale),1280*scale),fill=(33,64,120),width=3*scale)
    badge = OPEN(REFERENCE['BRAND']).resize((285*scale,76*scale),LANCZOS)
    poster.alpha_composite(badge,(52*scale,64*scale))
    main = ImageOps.contain(OPEN(GRIEZMANN),(609*scale,736*scale),LANCZOS)
    goalkeeper = ImageOps.contain(OPEN(NEUER),(326*scale,478*scale),LANCZOS)
    draw.rectangle((46*scale,474*scale,58*scale+main.width,486*scale+main.height),fill=GOLD)
    poster.alpha_composite(main,(52*scale,480*scale))
    draw.rectangle((690*scale,511*scale,700*scale+goalkeeper.width,521*scale+goalkeeper.height),fill=FRENCH_BLUE)
    poster.alpha_composite(goalkeeper,(695*scale,516*scale))
    DRAW(draw,51*scale,222*scale,'2 GOALS.',154*scale,WHITE,970*scale,10*scale,anchor='lm')
    DRAW(draw,51*scale,371*scale,'58 YEARS.',154*scale,GOLD,970*scale,11*scale,anchor='lm')
    DRAW(draw,53*scale,1271*scale,'ANTOINE GRIEZMANN',68*scale,WHITE,650*scale,7*scale,anchor='lm')
    DRAW(draw,54*scale,1346*scale,'EURO 2016 PHOTO',35*scale,WHITE,595*scale,4*scale,anchor='lm',italic=False)
    DRAW(draw,857*scale,1015*scale,'MANUEL NEUER',47*scale,WHITE,330*scale,5*scale)
    DRAW(draw,857*scale,1074*scale,'2018 PHOTO',30*scale,WHITE,330*scale,4*scale,italic=False)
    DRAW(draw,851*scale,1219*scale,'2–0',122*scale,GOLD,285*scale,9*scale)
    DRAW(draw,54*scale,1439*scale,'FRANCE v GERMANY',60*scale,WHITE,735*scale,5*scale,anchor='lm')
    DRAW(draw,54*scale,1510*scale,'EURO 2016 SEMI-FINAL',44*scale,WHITE,735*scale,5*scale,anchor='lm',italic=False)
    net = ImageOps.contain(props['net'],(278*scale,278*scale),LANCZOS)
    poster.alpha_composite(net,(741*scale,1568*scale))
    ball = ImageOps.contain(props['football'],(96*scale,96*scale),LANCZOS)
    poster.alpha_composite(ball,(663*scale,1748*scale))
    for i,colour in enumerate(((26,65,161),(250,248,238),(200,43,56))):
        draw.rectangle(((53+i*47)*scale,1640*scale,(53+(i+1)*47)*scale,1719*scale),fill=colour)
    poster=poster.convert('RGB')
    poster.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    poster.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


def main():
    props = split_atlas()
    cover(props)
    timing = json.loads((HERE / 'voice-timing.json').read_text())
    total = timing['total_frames']
    shots = create_cuts(total)
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST+PHOTO_END-PHOTO_FIRST)/total <= .10
    cues = make_captions(timing)
    cue_starts = [c['start'] for c in cues]
    portrait = ImageOps.contain(OPEN(GRIEZMANN),(275,330),LANCZOS)
    silent = MEDIA / 'picture-silent.mp4'
    command = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pixel_format', 'rgb24',
               '-video_size', f'{W}x{H}', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
               '-threads', '6', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(silent)]
    with sp.Popen(command, stdin=sp.PIPE) as output:
        for shot in shots:
            first, end = shot['start_frame'], shot['end_frame']
            frames = native_picture(shot['source_start_seconds'], end-first)
            for i,native in enumerate(frames, first):
                frame = decorate(native, shot)
                if ART_FIRST <= i < ART_END:
                    cel = art_frame(i, props)
                    frame.paste(cel,(0,0),cel)
                draw = ImageDraw.Draw(frame)
                if PHOTO_FIRST <= i < PHOTO_END:
                    x,y=64,102
                    draw.rectangle((x-5,y-5,x+portrait.width+4,y+portrait.height+5),fill=GOLD)
                    frame.paste(portrait,(x,y),portrait)
                    DRAW(draw,63,462,'GRIEZMANN • EURO 2016',32,WHITE,410,4,anchor='lm',italic=False)
                if i < 53:
                    DRAW(draw,540,1182 if i<28 else 1266,'LILLE FAN ZONE • 7 JUL 2016',36,WHITE,699,4,italic=False)
                t=i/FPS
                cue_index=bisect_right(cue_starts,t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    highlight=token in {'58 YEARS.','72ND MINUTE,','TWO GOALS.','2–0.','WITH SIX.'}
                    DRAW(draw,530,1342,token,159 if highlight else 126,GOLD if highlight else WHITE,956,11)
                if i >= total-40:
                    DRAW(draw,532,1254,'FRANCE 2–0 GERMANY',102,GOLD,954,8)
                    DRAW(draw,532,1372,'EURO 2016 SEMI-FINAL',61,WHITE,954,7)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end']-.03, ART_FIRST/FPS)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(MEDIA/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100',
            '-ac','2','-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger = dict(fps=FPS,total_frames=total,camera_windows=shots,clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'CC BY-SA 4.0','context':'EURO 2016 Switzerland–France'},
                  art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,'box':ART_BOX,
                               'description':'Separate original penalty illustration. Native Lille supporters remain above.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__ == '__main__':
    main()
