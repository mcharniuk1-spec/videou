"""Build the Inter parade eyewitness edit, original goal cels, and real-photo cover."""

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
MASTER = HERE / '025-inter-derby-second-star.mp4'
SOURCE = MEDIA / 'think-travel-grow-inter-parade.mp4'
LANCZOS = Image.Resampling.LANCZOS
GOLD, WHITE, INTER_BLUE = (255, 213, 102), REFERENCE['WHITE'], (25, 82, 189)
ART_FIRST, ART_END = 208, 234
PHOTO_FIRST, PHOTO_END = 0, 18
ACERBI_FIRST, ACERBI_END = 113, 132
ART_BOX = (60, 1455, 1020, 1870)
CAM = (0, 501, 1080, 608)
STAGE = (0, 152, 1080, 1080)
THURAM = MEDIA / 'thuram-salzburg-2023.jpg'
ACERBI = MEDIA / 'acerbi-salzburg-2023.jpg'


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
        (29, 110.14, None, 'The Inter team bus appears beyond the moving blue smoke and crowd'),
        (59, 96.39, (241, 150, 446), 'Close blue and gold haze over supporters from an alternate moment'),
        (91, 8.74, (31, 98, 484), 'Fans start to carry blue flags into the street of Milan'),
        (112, 14.19, None, 'Side-on supporters walk the route around Piazzale Lotto'),
        (145, 41.55, None, 'A walkway rises above the crowd as fans hold club colours'),
        (176, 34.37, (489, 119, 445), 'A blue and black flag swings above the supporters'),
        (209, 46.14, (201, 140, 431), 'Close bodies and real supporters prepare to welcome the blue bus'),
        (244, 69.25, (305, 127, 448), 'Fans raise their flags as the street narrows under trees'),
        (279, 31.39, (379, 130, 458), 'A contrasting crowd of faces across the street walks toward the camera'),
        (313, 54.35, (130, 113, 457), 'Another angle on the tree-lined avenue as the smoke starts to rise'),
        (346, 74.67, (465, 109, 473), 'Upward hands and flags brighten as the procession approaches'),
        (375, 24.16, (179, 113, 469), 'A separate street-level pan tracks a supporter and Inter colours'),
        (409, 63.53, (266, 128, 459), 'Supporters stand on a step as flares light the view'),
        (445, 83.03, (617, 142, 428), 'At ground level a huge club flag moves past a wave of blue smoke'),
        (476, 91.2, (468, 135, 429), 'A red flare and near faces animate the first official parade payoff'),
        (510, 106.58, None, 'The first bus directly in view as supporters lift their flags'),
        (544, 114.31, (276, 125, 476), 'Players and their party on the moving bus, smoke around the railing'),
        (578, 119.47, (306, 97, 494), 'A close natural view catches the bus and waving flags between the trees'),
        (610, 124.70, None, 'The team bus moves right through foreground arms and raised phones'),
        (647, 129.68, (438, 129, 457), 'The camera catches the next stretch of supporters and second coach'),
        (total, 135.24, None, 'Intact source angle across the passing parade for the clean selectable frame'),
    )
    rows = []
    start = 0
    for end, source_start, crop, content in shots:
        assert end > start
        rows.append(dict(start_frame=start, end_frame=end, source_id='think-travel-grow',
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
    (HERE / '025-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(output, 1)) + '\n')
    return output


def split_atlas():
    atlas = OPEN(ART / 'thuram-derby-atlas.png')
    assert atlas.getchannel('A').getextrema()[0] == 0
    names = ('cut-inside', 'right-strike', 'follow-through', 'football', 'two-stars', 'swoosh')
    components = {}
    rectangles = ((0,0,642,523),(642,0,1390,523),(1390,0,2172,523),
                  (0,523,642,724),(642,523,1320,724),(1320,523,2172,724))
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
    cells = ('cut-inside','right-strike','follow-through')
    hero = ImageOps.contain(props[cells[min(2, int(progress*3))]],(295,278),LANCZOS)
    ball = ImageOps.contain(props['football'],(68,68),LANCZOS)
    stars = ImageOps.contain(props['two-stars'],(207,118),LANCZOS)
    streak = ImageOps.contain(props['swoosh'],(244,111),LANCZOS)
    f = Image.new('RGBA',(W,H))
    f.alpha_composite(stars,(791,1534))
    f.alpha_composite(hero,(180+round(progress*212),1776-hero.height-round(np.sin(progress*np.pi)*27)))
    flight = max(0,(progress-.65)/.35)
    if progress < .33:
        f.alpha_composite(ball,(470,1728))
    if progress >= .66:
        f.alpha_composite(streak,(492,1614))
        f.alpha_composite(ball,(528+round(340*flight),1720-round(104*flight+34*np.sin(np.pi*flight))))
    box = f.getbbox()
    assert box and box[0]>=ART_BOX[0] and box[1]>=ART_BOX[1] and box[2]<=ART_BOX[2] and box[3]<=ART_BOX[3]
    f.save(HERE/'frames'/f'thuram-derby-{i-ART_FIRST:03d}.png',compress_level=1)
    return f


def acerbi_portrait():
    # The number 15 defender is the front-facing subject in the licensed Salzburg photo.
    return OPEN(ACERBI).crop((1010,616,1435,1337))


def cover(props):
    scale = 2
    base = next(native_picture(112.77,1))
    base = ImageOps.fit(base,(W*scale,H*scale),LANCZOS).convert('RGBA')
    base = base.filter(ImageFilter.GaussianBlur(12*scale))
    poster = Image.blend(base,Image.new('RGBA',base.size,(12,20,63,255)),.68)
    draw = ImageDraw.Draw(poster)
    for i in range(-4, 14):
        x = i*154*scale
        draw.line((x,1920*scale,(x+434*scale),1280*scale),fill=(43,57,123),width=3*scale)
    badge = OPEN(REFERENCE['BRAND']).resize((285*scale,76*scale),LANCZOS)
    poster.alpha_composite(badge,(52*scale,64*scale))
    main = ImageOps.contain(OPEN(THURAM),(570*scale,756*scale),LANCZOS)
    defender = ImageOps.contain(acerbi_portrait(),(342*scale,568*scale),LANCZOS)
    draw.rectangle((46*scale,474*scale,58*scale+main.width,486*scale+main.height),fill=GOLD)
    poster.alpha_composite(main,(52*scale,480*scale))
    draw.rectangle((649*scale,511*scale,661*scale+defender.width,523*scale+defender.height),fill=INTER_BLUE)
    poster.alpha_composite(defender,(655*scale,517*scale))
    DRAW(draw,51*scale,227*scale,'ONE DERBY.',151*scale,WHITE,970*scale,10*scale,anchor='lm')
    DRAW(draw,51*scale,374*scale,'TWO STARS.',151*scale,GOLD,970*scale,11*scale,anchor='lm')
    DRAW(draw,53*scale,1294*scale,'MARCUS THURAM',71*scale,WHITE,599*scale,7*scale,anchor='lm')
    DRAW(draw,54*scale,1367*scale,'INTER PHOTO • AUG 2023',33*scale,WHITE,595*scale,4*scale,anchor='lm',italic=False)
    DRAW(draw,826*scale,1133*scale,'FRANCESCO ACERBI',46*scale,WHITE,347*scale,5*scale)
    DRAW(draw,826*scale,1197*scale,'INTER PHOTO • NOV 2023',30*scale,WHITE,346*scale,4*scale,italic=False)
    DRAW(draw,825*scale,1350*scale,'2–1',120*scale,GOLD,304*scale,9*scale)
    DRAW(draw,54*scale,1471*scale,'AC MILAN v INTER',63*scale,WHITE,735*scale,5*scale,anchor='lm')
    DRAW(draw,54*scale,1549*scale,'SCUDETTO NO. 20 • 2024',43*scale,WHITE,770*scale,5*scale,anchor='lm',italic=False)
    stars = ImageOps.contain(props['two-stars'],(319*scale,251*scale),LANCZOS)
    poster.alpha_composite(stars,(685*scale,1619*scale))
    ball = ImageOps.contain(props['football'],(106*scale,106*scale),LANCZOS)
    poster.alpha_composite(ball,(580*scale,1720*scale))
    for i,colour in enumerate(((24,130,80),(252,250,242),(197,43,59))):
        draw.rectangle(((53+i*47)*scale,1680*scale,(53+(i+1)*47)*scale,1760*scale),fill=colour)
    poster=poster.convert('RGB')
    poster.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    poster.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


def main():
    props = split_atlas()
    cover(props)
    timing = json.loads((HERE / 'voice-timing.json').read_text())
    total = timing['total_frames']
    shots = create_cuts(total)
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST+PHOTO_END-PHOTO_FIRST+ACERBI_END-ACERBI_FIRST)/total <= .10
    cues = make_captions(timing)
    cue_starts = [c['start'] for c in cues]
    portrait = ImageOps.contain(OPEN(THURAM),(276,327),LANCZOS)
    defender = ImageOps.contain(acerbi_portrait(),(238,327),LANCZOS)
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
                    DRAW(draw,63,462,'THURAM • AUG 2023',35,WHITE,410,4,anchor='lm',italic=False)
                    DRAW(draw,633,267,'SECOND',108,WHITE,482,9)
                    DRAW(draw,633,391,'STAR.',114,GOLD,482,10)
                if ACERBI_FIRST <= i < ACERBI_END:
                    x,y=64,102
                    draw.rectangle((x-5,y-5,x+defender.width+4,y+defender.height+5),fill=GOLD)
                    frame.paste(defender,(x,y),defender)
                    DRAW(draw,63,462,'ACERBI • NOV 2023',35,WHITE,410,4,anchor='lm',italic=False)
                if i < 53 or 471 <= i < 516:
                    wide = shot['source_crop'] is None
                    y = 1182 if wide else 1266
                    DRAW(draw,540,y,'MILAN PARADE • 28 APR 2024',36,WHITE,699,4,italic=False)
                t=i/FPS
                cue_index=bisect_right(cue_starts,t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    highlight=token in {'SECOND STAR.','NUMBER TWO.','2–1.','20.','7 HOURS','TWO STARS.','ONE CITY.'}
                    DRAW(draw,530,1342,token,159 if highlight else 126,GOLD if highlight else WHITE,956,11)
                if i >= total-40:
                    DRAW(draw,532,1254,'AC MILAN 1–2 INTER',105,GOLD,954,8)
                    DRAW(draw,532,1372,'TITLE NO. 20 • 22 APR 2024',58,WHITE,954,7)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    mix(total/FPS, timing['beats'][2]['end']-.03, ART_FIRST/FPS)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(MEDIA/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100',
            '-ac','2','-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger = dict(fps=FPS,total_frames=total,camera_windows=shots,clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'CC BY-SA 4.0','context':'Marcus Thuram during the Inter August 2023 friendly'},
                  companion_photo={'start_frame':ACERBI_FIRST,'end_frame':ACERBI_END,'licence':'CC BY-SA 4.0','context':'Francesco Acerbi during the Salzburg match in November 2023'},
                  art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,'box':ART_BOX,
                               'description':'Separate original right-foot drive illustration. The genuine April 28 parade remains visible.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__ == '__main__':
    main()
