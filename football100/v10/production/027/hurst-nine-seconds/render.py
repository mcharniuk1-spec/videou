"""Build the Hurst first-person reel and the original goal illustration."""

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
MASTER = HERE / '027-hurst-nine-seconds.mp4'
SOURCE = MEDIA / 'prodirect-hurst-original.mp4'
LANCZOS = Image.Resampling.LANCZOS
GOLD, WHITE, ARCHIVE_RED = (255, 213, 102), REFERENCE['WHITE'], (146, 47, 74)
ART_FIRST, ART_END = 383, 409
PHOTO_FIRST, PHOTO_END = 628, 654
ART_BOX = (60, 1455, 1020, 1870)
CAM = (0, 501, 1080, 608)
STAGE = (0, 152, 1080, 1080)
HURST = MEDIA / 'hurst-carnaby-2016.png'
MBAPPE = MEDIA / 'mbappe-france-2018.jpg'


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
        (26, 24.04, (307, 75, 469), 'Hurst walks on Carnaby Street among scooters and assembled supporters'),
        (51, 54.78, (208, 171, 422), 'Clean close shot of the genuine Hurst autograph on a red shirt'),
        (81, 11.92, (137, 125, 480), 'Opening of the original Carnaby Street anniversary event'),
        (112, 15.20, (276, 83, 490), 'Commemorative heritage football filmed in the anniversary exhibition'),
        (146, 32.15, (326, 90, 490), 'Front of a red England shirt in the anniversary exhibition'),
        (177, 58.75, (142, 167, 432), 'Native autograph angle, hands and Hurst’s suit with no archive monitors'),
        (204, 374.90, (376, 53, 465), 'Close Hurst and presenter, exact original anniversary camera'),
        (235, 304.20, (478, 80, 489), 'Original anniversary audience and listening Hurst over his recorded explanation'),
        (268, 128.34, (61, 287, 285), 'Hands during Hurst’s original spoken account; crop below all archival monitors'),
        (301, 230.30, (428, 68, 476), 'Close 2016 interview profile and original retailer’s microphone'),
        (332, 216.77, (436, 93, 495), 'Another camera records Hurst talking to the two hosts'),
        (365, 25.28, (304, 76, 494), 'Hurst and the people gathered at the approach to the event'),
        (399, 364.38, None, 'Street-level complete pose and Hurst among spectators and scooters'),
        (432, 248.22, (470, 48, 480), 'Hurst gestures with both hands, true original alternative studio picture'),
        (465, 385.43, (239, 93, 495), 'Carnaby Street participants and group photo from the 50th anniversary event'),
        (498, 205.13, (390, 87, 487), 'Wider interview view from beside the anniversary audience'),
        (534, 194.20, None, 'Original event hosts sit with Hurst in front of the store shoe display'),
        (570, 252.92, (431, 82, 493), 'Different interview exchange, Hurst responds to a question'),
        (602, 165.16, (493, 82, 472), 'Hurst pauses and turns to the presenter'),
        (657, 184.52, None, 'Original candid wide of the discussion and a separately dated Mbappé portrait'),
        (688, 376.16, (397, 12, 548), 'Hurst’s clearly visible 2016 close-up as the later final is explained'),
        (total, 378.42, (514, 64, 478), 'Hurst and the interviewer on the same event camera; clean 1966 score'),
    )
    rows = []
    start = 0
    for end, source_start, crop, content in shots:
        assert end > start
        rows.append(dict(start_frame=start, end_frame=end, source_id='prodirect-hurst',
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
    (HERE / '027-en-GB.srt').write_text('\n\n'.join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(output, 1)) + '\n')
    return output


def split_atlas():
    atlas = OPEN(ART / 'hurst-goal-atlas.png')
    assert atlas.getchannel('A').getextrema()[0] == 0
    names = ('run-up', 'left-strike', 'follow-through', 'football', 'goal-net', 'swoosh')
    components = {}
    rectangles = ((0,0,680,469),(680,0,1430,469),(1430,0,2172,469),
                  (0,469,630,724),(630,469,1420,724),(1420,469,2172,724))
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
    net = ImageOps.contain(props['goal-net'],(244,178),LANCZOS)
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
    f.save(HERE/'frames'/f'hurst-goal-{i-ART_FIRST:03d}.png',compress_level=1)
    return f


def hurst_portrait():
    return OPEN(HURST).crop((492,22,875,646))


def cover(props):
    scale = 2
    base = next(native_picture(24.31,1))
    base = ImageOps.fit(base,(W*scale,H*scale),LANCZOS).convert('RGBA')
    base = base.filter(ImageFilter.GaussianBlur(12*scale))
    poster = Image.blend(base,Image.new('RGBA',base.size,(30,16,42,255)),.72)
    draw = ImageDraw.Draw(poster)
    for i in range(-4, 14):
        x = i*154*scale
        draw.line((x,1920*scale,(x+434*scale),1280*scale),fill=(83,51,84),width=3*scale)
    badge = OPEN(REFERENCE['BRAND']).resize((285*scale,76*scale),LANCZOS)
    poster.alpha_composite(badge,(52*scale,64*scale))
    main = ImageOps.contain(hurst_portrait(),(581*scale,809*scale),LANCZOS)
    mbappe = ImageOps.contain(OPEN(MBAPPE),(335*scale,485*scale),LANCZOS)
    draw.rectangle((46*scale,474*scale,58*scale+main.width,486*scale+main.height),fill=GOLD)
    poster.alpha_composite(main,(52*scale,480*scale))
    draw.rectangle((643*scale,520*scale,657*scale+mbappe.width,533*scale+mbappe.height),fill=ARCHIVE_RED)
    poster.alpha_composite(mbappe,(649*scale,526*scale))
    DRAW(draw,51*scale,218*scale,'9 SECONDS.',152*scale,GOLD,970*scale,10*scale,anchor='lm')
    DRAW(draw,51*scale,365*scale,'ONE SHOT.',153*scale,WHITE,970*scale,11*scale,anchor='lm')
    DRAW(draw,54*scale,1343*scale,'GEOFF HURST',75*scale,WHITE,582*scale,7*scale,anchor='lm')
    DRAW(draw,52*scale,1411*scale,'LONDON PHOTO • 2016',36*scale,WHITE,551*scale,4*scale,anchor='lm',italic=False)
    DRAW(draw,816*scale,1052*scale,'KYLIAN MBAPPÉ',49*scale,WHITE,338*scale,5*scale)
    DRAW(draw,816*scale,1110*scale,'FRANCE PHOTO • 2018',33*scale,WHITE,343*scale,4*scale,italic=False)
    DRAW(draw,814*scale,1222*scale,'56 YEARS',75*scale,GOLD,369*scale,8*scale)
    DRAW(draw,814*scale,1305*scale,'MATCHED IN 2022',37*scale,WHITE,372*scale,5*scale)
    DRAW(draw,55*scale,1523*scale,'ENGLAND 4–2 WEST GERMANY',55*scale,WHITE,970*scale,5*scale,anchor='lm')
    DRAW(draw,55*scale,1598*scale,'1966 WORLD CUP FINAL',47*scale,WHITE,827*scale,5*scale,anchor='lm',italic=False)
    net = ImageOps.contain(props['goal-net'],(275*scale,172*scale),LANCZOS)
    poster.alpha_composite(net,(728*scale,1670*scale))
    ball = ImageOps.contain(props['football'],(92*scale,92*scale),LANCZOS)
    poster.alpha_composite(ball,(624*scale,1763*scale))
    draw.rectangle((58*scale,1735*scale,193*scale,1812*scale),fill=WHITE)
    draw.rectangle((115*scale,1735*scale,136*scale,1812*scale),fill=(192,39,69))
    draw.rectangle((58*scale,1765*scale,193*scale,1782*scale),fill=(192,39,69))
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
    portrait = ImageOps.contain(OPEN(MBAPPE),(251,305),LANCZOS)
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
                    DRAW(draw,63,440,'MBAPPÉ • 2018 PHOTO',35,WHITE,410,4,anchor='lm',italic=False)
                if i < 53:
                    wide = shot['source_crop'] is None
                    y = 1182 if wide else 1266
                    DRAW(draw,540,y,'GEOFF HURST • LONDON, 2016',37,WHITE,722,4,italic=False)
                t=i/FPS
                cue_index=bisect_right(cue_starts,t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    highlight=token in {'SECONDS TO GO.','3–2.','9 SECONDS','BEYOND THE BAR,','THE TOP CORNER.','4–2.','56 YEARS LATER,','2022 FINAL.'}
                    DRAW(draw,530,1342,token,159 if highlight else 126,GOLD if highlight else WHITE,956,11)
                if i >= total-40:
                    DRAW(draw,532,1254,'ENGLAND 4–2 WEST GERMANY',96,GOLD,954,8)
                    DRAW(draw,532,1372,'1966 WORLD CUP FINAL',62,WHITE,954,7)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait() == 0
    mix = runpy.run_path(str(HERE / 'mix.py'))['main']
    quote_times = [(b['start'],b['end']) for b in timing['beats'] if b['source_clip']]
    mix(total/FPS, timing['beats'][2]['end']-.03, ART_FIRST/FPS,quote_times)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(MEDIA/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100',
            '-ac','2','-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger = dict(fps=FPS,total_frames=total,camera_windows=shots,clean_thumbnail_time=(total-12)/FPS,
                  photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'CC BY-SA 3.0','context':'Kylian Mbappé at the 2018 World Cup final'},
                  authentic_audio=[b for b in timing['beats'] if b['source_clip']],
                  art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,'box':ART_BOX,
                               'description':'Separate stylised left-foot strike of the 1966 goal. Hurst’s original 2016 moving camera is visible above it.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__ == '__main__':
    main()
