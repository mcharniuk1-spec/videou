"""Build the exact MLS MVP press reel and the authored open-play accent."""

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
MASTER = HERE / '102-messi-back-to-back-mvp.mp4'
SOURCES = {'ceremony': MEDIA / 'mls-messi-mvp-broll.mp4',
           'garber': MEDIA / 'mls-mvp-garber.mov'}
LANCZOS = Image.Resampling.LANCZOS
GOLD, WHITE, MIAMI_PINK = (255, 213, 102), REFERENCE['WHITE'], (246, 139, 179)
ART_FIRST, ART_END = 254, 280

ART_BOX = (60, 1455, 1020, 1870)
CAM = (0, 501, 1080, 608)
STAGE = (0, 152, 1080, 1080)




def native_picture(source_in, count, source_id='ceremony'):
    width, height = CAM[2:]
    cmd = ['ffmpeg', '-v', 'error', '-threads', '3', '-ss', str(source_in), '-i', str(SOURCES[source_id]),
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
    # Portrait windows are intentionally restricted to actual award participants and their surroundings.
    # (left, top, size) in the 1080x608 decoded source.
    shots = (
        (28, 'ceremony', 140.98, (310, 52, 489), 'Messi’s genuine smile and the actual December MVP trophy'),
        (59, 'ceremony', 2.45, None, 'Exact real camera as the player walks onto the pitch'),
        (93, 'ceremony', 6.37, (279, 65, 486), 'Messi walking out among the assembled group, profile view'),
        (126,'ceremony', 10.63, (312, 68, 495), 'Moving view of Messi crossing the grass towards the press stage'),
        (157,'ceremony', 14.25, None, 'Messi greets league commissioner Don Garber on the grass'),
        (187,'ceremony', 21.77, (340, 70, 493), 'Dated award event, real Messi walks towards the stage stair'),
        (219,'ceremony', 25.37, (249, 62, 468), 'Different side angle of Messi walking onto the platform'),
        (250,'ceremony', 29.65, (527, 60, 502), 'Genuine Messi with the presenter in front of MLS shield marks'),
        (288,'ceremony', 37.22, None, 'Garber speaks to the team with Messi to his left'),
        (323,'ceremony', 66.64, (260, 70, 479), 'Actual league commissioner gestures from the award stage'),
        (357,'ceremony', 46.71, (352, 57, 502), 'Separate long-lens picture of the commissioner and Messi'),
        (390,'ceremony', 88.91, None, 'Intact camera reveals the stage and spectators seated in front'),
        (424,'ceremony', 111.36, (385, 82, 473), 'Authentic Messi and Garber anticipation before the handoff'),
        (458,'ceremony', 94.24, (315, 68, 490), 'Natural close view of Messi turning to the audience'),
        (492,'ceremony', 123.15, None, 'The presentation approaches from the left of the original camera'),
        (526,'ceremony', 136.45, (327, 65, 482), 'Messi accepts the microphone and the actual MVP prize is visible'),
        (560,'garber', 119.25, (282, 48, 491), 'The league commissioner speaks in the official award press scrum'),
        (594,'ceremony', 127.12, None, 'Exact handoff of the league trophy under the original MLS backdrop'),
        (632,'ceremony', 156.89, (234, 58, 512), 'Clear Messi in profile, visibly holding the trophy while speaking'),
        (670,'ceremony', 178.71, (281, 59, 506), 'Alternative front camera confirms Messi and the award'),
        (712,'ceremony', 197.03, (340, 54, 505), 'Garber and Messi smile together at the presentation'),
        (total,'ceremony', 208.15, (298, 49, 492), 'Messi holds the genuine regular-season award for the clean final frame'),
    )
    rows = []
    start = 0
    for end, source_id, source_start, crop, content in shots:
        assert end > start
        rows.append(dict(start_frame=start, end_frame=end, source_id=source_id,
                         source_start_seconds=source_start,
                         source_end_seconds=round(source_start+(end-start)/FPS,7),
                         source_crop=crop, source_rectangle=STAGE if crop else CAM, content=content))
        start = end
    for source_id in SOURCES:
        ordered = sorted((s['source_start_seconds'], s['source_end_seconds']) for s in rows
                         if s['source_id'] == source_id)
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
    (HERE / '102-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(output, 1)) + '\n')
    return output


def split_atlas():
    atlas = OPEN(ART / 'messi-mvp-atlas.png')
    names = ('receive', 'left-strike', 'pass', 'football', 'laurel', 'swoosh')
    components = {}
    rectangles = ((8,0,575,435),(588,0,1182,435),(1201,0,1774,433),
                  (26,444,543,886),(568,444,1161,886),(1172,447,1774,886))
    for name, rectangle in zip(names, rectangles):
        tile = atlas.crop(rectangle)
        rgb = np.asarray(tile.convert('RGB'), dtype=np.int16)
        light_neutral = (rgb.min(axis=2) > 177) & (np.ptp(rgb, axis=2) < 34)
        boundary_mask = ImageOps.expand(Image.fromarray(np.uint8(~light_neutral)*255), 1)
        ImageDraw.floodfill(boundary_mask,(0,0),128,thresh=0)
        alpha = boundary_mask.point(lambda c: 0 if c==128 else 255).crop((1,1,tile.width+1,tile.height+1))
        tile.putalpha(alpha.filter(ImageFilter.GaussianBlur(.6)))
        region = tile.getchannel('A').point(lambda alpha: 255 if alpha>28 else 0).getbbox()
        assert region and region[2]-region[0]>25 and region[3]-region[1]>25,name
        tile = tile.crop(region)
        tile.save(ART / f'{name}.png')
        components[name] = tile
    return components


def art_frame(i, props):
    progress = (i - ART_FIRST) / (ART_END - ART_FIRST - 1)
    cells = ('receive','left-strike','pass')
    hero = ImageOps.contain(props[cells[min(2, int(progress*3))]],(258,183),LANCZOS)
    ball = ImageOps.contain(props['football'],(68,68),LANCZOS)
    net = ImageOps.contain(props['laurel'],(244,178),LANCZOS)
    streak = ImageOps.contain(props['swoosh'],(244,111),LANCZOS)
    f = Image.new('RGBA',(W,H))
    f.alpha_composite(net,(755,1534))
    f.alpha_composite(hero,(180+round(progress*212),1776-hero.height-round(np.sin(progress*np.pi)*27)))
    flight = max(0,(progress-.65)/.35)
    if progress < .66:
        f.alpha_composite(ball,(472,1728))
    if progress >= .66:
        f.alpha_composite(streak,(492,1614))
        f.alpha_composite(ball,(528+round(340*flight),1720-round(177*flight+26*np.sin(np.pi*flight))))
    box = f.getbbox()
    assert box and box[0]>=ART_BOX[0] and box[1]>=ART_BOX[1] and box[2]<=ART_BOX[2] and box[3]<=ART_BOX[3]
    f.save(HERE/'frames'/f'messi-mvp-{i-ART_FIRST:03d}.png',compress_level=1)
    return f


def native_still(source_id, seconds, crop):
    source = SOURCES[source_id]
    command = ['ffmpeg','-v','error','-ss',str(seconds),'-i',str(source),'-frames:v','1',
               '-c:v','png','-f','image2pipe','-']
    from io import BytesIO
    return Image.open(BytesIO(sp.check_output(command))).convert('RGBA').crop(crop)


def cover(props):
    scale = 2
    base = next(native_picture(5.04,1))
    base = ImageOps.fit(base,(W*scale,H*scale),LANCZOS).convert('RGBA')
    base = base.filter(ImageFilter.GaussianBlur(12*scale))
    poster = Image.blend(base,Image.new('RGBA',base.size,(39,20,47,255)),.72)
    draw = ImageDraw.Draw(poster)
    for i in range(-4,14):
        x=i*154*scale
        draw.line((x,1920*scale,(x+434*scale),1280*scale),fill=(83,50,91),width=3*scale)
    badge=OPEN(REFERENCE['BRAND']).resize((285*scale,76*scale),LANCZOS)
    poster.alpha_composite(badge,(52*scale,64*scale))
    hero=ImageOps.contain(native_still('ceremony',210.20,(637,42,1385,1030)),(604*scale,781*scale),LANCZOS)
    commissioner=ImageOps.contain(native_still('garber',120.00,(570,61,1135,870)),(336*scale,515*scale),LANCZOS)
    draw.rectangle((46*scale,474*scale,58*scale+hero.width,486*scale+hero.height),fill=MIAMI_PINK)
    poster.alpha_composite(hero,(52*scale,480*scale))
    draw.rectangle((683*scale,518*scale,695*scale+commissioner.width,530*scale+commissioner.height),fill=GOLD)
    poster.alpha_composite(commissioner,(689*scale,524*scale))
    DRAW(draw,51*scale,218*scale,'29 GOALS.',152*scale,WHITE,970*scale,10*scale,anchor='lm')
    DRAW(draw,51*scale,365*scale,'19 ASSISTS.',144*scale,MIAMI_PINK,970*scale,11*scale,anchor='lm')
    DRAW(draw,54*scale,1164*scale,'LIONEL MESSI',83*scale,WHITE,654*scale,7*scale,anchor='lm')
    DRAW(draw,52*scale,1234*scale,'MVP PRESENTATION • DEC 2025',34*scale,WHITE,646*scale,4*scale,anchor='lm',italic=False)
    DRAW(draw,854*scale,1084*scale,'DON GARBER',54*scale,WHITE,338*scale,5*scale)
    DRAW(draw,854*scale,1146*scale,'MLS COMMISSIONER',31*scale,WHITE,346*scale,4*scale,italic=False)
    DRAW(draw,54*scale,1378*scale,'BACK-TO-BACK MVP',90*scale,GOLD,957*scale,8*scale,anchor='lm')
    DRAW(draw,55*scale,1476*scale,'2024 + 2025 • THE FIRST IN MLS',48*scale,WHITE,977*scale,5*scale,anchor='lm',italic=False)
    laurel=ImageOps.contain(props['laurel'],(205*scale,211*scale),LANCZOS)
    poster.alpha_composite(laurel,(803*scale,1638*scale))
    ball=ImageOps.contain(props['football'],(106*scale,106*scale),LANCZOS)
    poster.alpha_composite(ball,(670*scale,1740*scale))
    poster=poster.convert('RGB')
    poster.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    poster.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


def main():
    props = split_atlas()
    cover(props)
    timing = json.loads((HERE / 'voice-timing.json').read_text())
    total = timing['total_frames']
    shots = create_cuts(total)
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST)/total <= .10
    cues = make_captions(timing)
    cue_starts = [c['start'] for c in cues]
    silent = MEDIA / 'picture-silent.mp4'
    command = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pixel_format', 'rgb24',
               '-video_size', f'{W}x{H}', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
               '-threads', '6', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(silent)]
    with sp.Popen(command, stdin=sp.PIPE) as output:
        for shot in shots:
            first, end = shot['start_frame'], shot['end_frame']
            frames = native_picture(shot['source_start_seconds'], end-first,shot['source_id'])
            for i,native in enumerate(frames, first):
                frame = decorate(native, shot)
                if ART_FIRST <= i < ART_END:
                    cel = art_frame(i, props)
                    frame.paste(cel,(0,0),cel)
                draw = ImageDraw.Draw(frame)
                if i < 53:
                    wide = shot['source_crop'] is None
                    y = 1180 if wide else 1266
                    DRAW(draw,540,y,'2025 MLS MVP PRESENTATION',38,WHITE,720,4,italic=False)
                t=i/FPS
                cue_index=bisect_right(cue_starts,t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    highlight=token in {'29 GOALS.','19 ASSISTS.','28 REGULAR-SEASON GAMES.','28 GOALS','OPEN PLAY.','MESSI AGAIN.','2 YEARS RUNNING.'}
                    DRAW(draw,530,1342,token,159 if highlight else 126,MIAMI_PINK if highlight else WHITE,956,11)
                if i >= total-40:
                    DRAW(draw,532,1254,'BACK-TO-BACK MVP',110,GOLD,956,8)
                    DRAW(draw,532,1372,'2024 + 2025',62,WHITE,954,7)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end']-.03, ART_FIRST/FPS)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(MEDIA/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100',
            '-ac','2','-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger = dict(fps=FPS,total_frames=total,camera_windows=shots,clean_thumbnail_time=(total-12)/FPS,
                  art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,'box':ART_BOX,
                               'description':'A symbolic football boot, ball flight and laurel below the real December 2025 camera.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__ == '__main__':
    main()
