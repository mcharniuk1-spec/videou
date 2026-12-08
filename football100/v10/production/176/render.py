#!/usr/bin/env python3
"""Render 176's labelled archive review, poster, original comic cels and timeline."""

import argparse
from bisect import bisect_right
from functools import lru_cache
import json
import math
from pathlib import Path
import subprocess as sp

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
BRAND = ROOT.parents[2] / 'brand' / 'portrait'
ART = ROOT / 'art'
W, H, FPS = 1080, 1920, 24
BOX = (9, 15, 29)
NAVY = (14, 23, 45)
GOLD = (255, 197, 66)
CREAM = (254, 245, 220)
MUTED = (171, 183, 199)
FONT = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
SEMIBOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
P = Image.Resampling.LANCZOS
PHOTOS = {
    'ronaldo': ('ronaldo-20260702.jpg', 'CRISTIANO RONALDO', '02 JUL 2026'),
    'samu': ('samu-20260331.jpg', 'SAMÚ COSTA', '31 MAR 2026'),
    'felix': ('felix-20260331.jpg', 'JOÃO FÉLIX', '31 MAR 2026'),
}


@lru_cache(maxsize=256)
def font(size, bold):
    return ImageFont.truetype(FONT if bold else SEMIBOLD, size)


def label(draw, x, y, value, size, colour=CREAM, width=900, anchor='lm', bold=True, scale=1):
    x, y, size, width = (round(v * scale) for v in (x, y, size, width))
    while draw.textlength(value, font=font(size, bold)) > width:
        size -= 1
    draw.text((x, y), value, font=font(size, bold), fill=colour, anchor=anchor)


@lru_cache(maxsize=20)
def rgba(path):
    with Image.open(path) as source:
        return ImageOps.exif_transpose(source).convert('RGBA')


def at(canvas, asset, box, scale=1, resample=P):
    x, y, width, height = (round(v * scale) for v in box)
    sized = asset.resize((width, height), resample=resample)
    canvas.paste(sized, (x, y), sized)


@lru_cache(maxsize=4)
def night(scale=1):
    frame = ImageOps.fit(rgba(ART / 'stadium.png'), (W * scale, H * scale), method=P)
    fill = Image.new('RGBA', frame.size, (3, 10, 25, 167))
    return Image.alpha_composite(frame, fill).convert('RGB')


def box(draw, bounds, fill, *, outline=None, scale=1, radius=0):
    draw.rounded_rectangle(tuple(round(i * scale) for i in bounds), radius=round(radius * scale),
                           fill=fill, outline=outline, width=round(2 * scale))


def photo_panel(canvas, person, x, y, width, *, scale=1, caption=True):
    name, title, date = PHOTOS[person]
    height = round(width * 1.5)
    frame = ImageDraw.Draw(canvas)
    box(frame, (x-3, y-3, x+width+3, y+height+3), GOLD, scale=scale)
    at(canvas, rgba(ROOT / 'media' / name), (x, y, width, height), scale)
    if caption:
        box(frame, (x, y+height-69, x+width, y+height), BOX, scale=scale)
        label(frame, x+12, y+height-45, title, 30, width=width-24, scale=scale)
        label(frame, x+12, y+height-16, 'ARCHIVE  /  '+date, 20, GOLD, width=width-24, bold=False, scale=scale)


def poster(scale):
    frame = night(scale).copy()
    draw = ImageDraw.Draw(frame)
    box(draw, (60, 166, 920, 181), GOLD, scale=scale)
    label(draw, 60, 214, 'SAUDI PRO LEAGUE  /  28 NOV 2026', 24, GOLD, bold=False, scale=scale)
    label(draw, 60, 289, 'RONALDO HIT', 100, width=881, scale=scale)
    label(draw, 60, 397, 'THE BAR.', 123, width=850, scale=scale)
    photo_panel(frame, 'ronaldo', 60, 531, 545, scale=scale)
    photo_panel(frame, 'samu', 626, 531, 294, scale=scale)
    photo_panel(frame, 'felix', 626, 990, 294, scale=scale)
    box(draw, (60, 1455, 920, 1589), GOLD, scale=scale)
    label(draw, 80, 1489, 'AL NASSR', 34, BOX, scale=scale)
    label(draw, 80, 1547, 'STILL HIT', 46, BOX, scale=scale)
    label(draw, 893, 1510, '100', 110, BOX, anchor='rm', width=250, scale=scale)
    label(draw, 889, 1563, 'LEAGUE GAMES SCORING', 19, BOX, anchor='rm', width=284, scale=scale)
    label(draw, 60, 1632, 'AL HAZEM  0–1  AL NASSR  /  COSTA 26′', 27, width=860, scale=scale)
    label(draw, 60, 1663, 'ARCHIVE PHOTOS  /  BRYAN BERLIN · WIKIPORTRAITS · CC BY-SA 4.0', 16, MUTED, width=860, bold=False, scale=scale)
    at(frame, rgba(BRAND / 'aboutfootball_corner_badge.png'), (60, 78, 258, 69), scale)
    label(draw, 348, 113, 'ABOUTFOOTBALL.UK', 21, GOLD, width=500, scale=scale)
    return frame


def save_posters():
    poster(1).save(ROOT / 'poster.jpg', quality=94, subsampling=0)
    poster(2).save(ROOT / 'poster-4k.jpg', quality=95, subsampling=0)


def header(draw, category):
    label(draw, 62, 201, category, 23, GOLD, bold=False)
    label(draw, 926, 201, '28 NOV 2026', 23, CREAM, anchor='rm', bold=False)
    draw.line((62, 230, 926, 230), fill=GOLD, width=3)


def metric_card(key, p):
    frame = night().copy()
    draw = ImageDraw.Draw(frame)
    header(draw, 'SAUDI PRO LEAGUE  /  MATCH REPORT')
    if key in {'99','100','streak'}:
        complete = key != '99'
        label(draw, 62, 347, 'AL NASSR', 73)
        label(draw, 60, 540, '100' if complete else '99', 234, GOLD)
        label(draw, 69, 716, 'GAMES IN A ROW WITH A GOAL', 35, width=860)
        unlocked = 100 if complete else 99
        current = min(unlocked, round(83 + 20 * p)) if key == 'streak' else unlocked
        for i in range(100):
            x, y = 72 + i % 10 * 83, 798 + i // 10 * 55
            colour = CREAM if i == 99 and current == 100 else GOLD if i < current else (47, 59, 81)
            box(draw, (x, y, x+64, y+34), colour, radius=5)
        if key == 'streak':
            label(draw, 69, 1390, 'CONFIRMED BY THE SAUDI PRO LEAGUE', 25, GOLD, bold=False)
        return frame
    if key == 'duel':
        label(draw, 60, 343, 'WHICH WOULD YOU REPLAY?', 59, width=865)
        photo_panel(frame, 'ronaldo', 64, 451, 408)
        photo_panel(frame, 'samu', 516, 451, 408)
        label(draw, 65, 1131, 'OFF THE BAR', 36, GOLD, width=407)
        label(draw, 518, 1131, 'THE WINNER', 36, GOLD, width=403)
        label(draw, 65, 1206, 'ARCHIVE PHOTOS  /  BRYAN BERLIN · WIKIPORTRAITS · CC BY-SA 4.0', 19, MUTED, width=860, bold=False)
        return frame
    if key == 'outro':
        at(frame, rgba(BRAND / 'aboutfootball_lockup_stacked.png'), (238, 470, 560, 403))
        label(draw, 540, 986, 'WHICH MOMENT WOULD YOU REPLAY?', 43, anchor='mm', width=905)
        label(draw, 540, 1069, 'ABOUTFOOTBALL.UK', 40, GOLD, anchor='mm')
        label(draw, 540, 1170, 'ARCHIVE PHOTOS AND COMIC RECONSTRUCTION', 23, MUTED, anchor='mm', bold=False)
        return frame
    label(draw, 62, 374, 'THE SCORING STREAK', 48, GOLD)
    if key == 'defeat':
        label(draw, 62, 590, '20 NOV 2026', 30, GOLD)
        label(draw, 62, 729, 'AL AHLI  3–1', 106, width=861)
        label(draw, 62, 871, 'AL NASSR', 106, width=861)
        label(draw, 62, 1079, 'DEFEAT. ONE GOAL. STREAK INTACT.', 37, width=861)
    else:
        label(draw, 62, 560, 'AL HAZEM', 74)
        label(draw, 62, 767, '0–1', 224, GOLD)
        label(draw, 62, 968, 'AL NASSR', 74)
        label(draw, 62, 1108, '26′ SAMÚ COSTA', 46, GOLD)
    return frame


@lru_cache(maxsize=8)
def photo_base(person):
    filename = PHOTOS[person][0]
    return rgba(ROOT / 'media' / filename).resize((683, 1024), P)


def photo_card(person, elapsed):
    frame = night().copy()
    draw = ImageDraw.Draw(frame)
    header(draw, 'SOURCE PHOTO  /  PORTUGAL ARCHIVE')
    _, name, date = PHOTOS[person]
    label(draw, 70, 313, name, 76, width=868)
    x, y = 151 - round(33 * elapsed), 383 + round(14 * elapsed)
    width = 633 + round(27 * elapsed)
    height = round(width * 1.5)
    box(draw, (x-5, y-5, x+width+5, y+height+5), GOLD)
    at(frame, photo_base(person), (x, y, width, height), resample=Image.Resampling.BILINEAR)
    label(draw, 80, 1398, date+'  /  BRYAN BERLIN · WIKIPORTRAITS', 23, GOLD, bold=False)
    label(draw, 80, 1430, 'CC BY-SA 4.0', 21, MUTED, bold=False)
    return frame


def split_attacking_cels(filename, names):
    atlas = rgba(ART / filename)
    alpha = atlas.getchannel('A')
    mask = alpha.point(lambda value: 255 if value > 32 else 0)
    candidates = []
    component_id = 1
    for y in range(0, mask.height, 9):
        for x in range(0, mask.width, 9):
            if mask.getpixel((x, y)) != 255:
                continue
            ImageDraw.floodfill(mask, (x, y), component_id)
            candidates.append(component_id)
            component_id += 1
            if component_id == 255:
                raise ValueError(f'Too many isolated shapes in {filename}')
    counts = mask.histogram()
    layers = []
    for key in sorted(candidates, key=lambda val: counts[val], reverse=True)[:3]:
        selected = mask.point(lambda value: 255 if value == key else 0)
        bounds = selected.getbbox()
        cut = atlas.copy()
        cut.putalpha(ImageChops.multiply(alpha, selected.filter(ImageFilter.MaxFilter(5))))
        layers.append((bounds[0], cut.crop(cut.getbbox())))
    if len(layers) != len(names):
        raise ValueError(f'Could not recover every actor cel from {filename}')
    for name, (_, actor) in zip(names, sorted(layers, key=lambda layer: layer[0])):
        actor.save(ART / 'cels' / f'{name}.png')


def separate_cels():
    (ART / 'cels').mkdir(exist_ok=True)
    split_attacking_cels('attacking-poses.png', ('ronaldo-kick', 'felix-kick', 'samu-kick'))
    if (ART / 'reaction-poses.png').exists():
        split_attacking_cels('reaction-poses.png', ('ronaldo-prep', 'felix-prep', 'samu-prep'))
    atlas = rgba(ART / 'keepers-props.png')
    width, height = atlas.size
    for name, (column, row) in zip(('keeper-reach', 'keeper-ready', 'ball', 'goal'), ((0,0),(1,0),(0,1),(1,1))):
        cel = atlas.crop((column*width//2, row*height//2, (column+1)*width//2, (row+1)*height//2))
        cel.crop(cel.getchannel('A').getbbox()).save(ART / 'cels' / f'{name}.png')


@lru_cache(maxsize=32)
def cel_value(name, height, reverse):
    stem = ART / 'cels' / f'{name}.png'
    if not stem.exists() and name.endswith('-prep'):
        stem = stem.with_name(name.replace('-prep', '-kick')+'.png')
    cut = rgba(stem)
    if reverse:
        cut = ImageOps.mirror(cut)
    return cut.resize((round(height * cut.width/cut.height), height), P)


def place(canvas, name, x, y, height, *, angle=0, reverse=False):
    src = cel_value(name, int(height), reverse)
    if angle:
        src = src.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.paste(src, (round(x-src.width/2), round(y-src.height/2)), src)


@lru_cache(maxsize=2)
def field():
    asset = ART / ('day-field.png' if (ART / 'day-field.png').exists() else 'stadium.png')
    return ImageOps.fit(rgba(asset), (W,H), method=P).convert('RGB')


def lerp(low, high, p):
    return low+(high-low)*p


def curve(p, *points):
    """Interpolate an artist-directed on-screen ball path."""
    p = max(0, min(p, 0.999999)) * (len(points)-1)
    index = int(p)
    return tuple(lerp(a,b,p-index) for a,b in zip(points[index], points[index+1]))


def ball_path(frame, p, points, *, height=88, vanish=1):
    x, y = curve(p, *points)
    draw = ImageDraw.Draw(frame)
    for j in range(5, 0, -1):
        age = max(0, p-.024*j)
        px, py = curve(age, *points)
        radius = max(2, 9-j)
        draw.ellipse((px-radius, py-radius, px+radius, py+radius), fill=(255, 222, 125))
    if p < vanish:
        place(frame, 'ball', x, y, height, angle=round(280*p))
    return x, y


@lru_cache(maxsize=1)
def bar_background():
    return ImageOps.fit(field().crop((0,0,W,846)),(W,H),method=P,centering=(.78,.57)).filter(ImageFilter.GaussianBlur(6))


def motion_frame(key, p):
    frame = bar_background().copy() if key == 'bar' else field().copy()
    draw = ImageDraw.Draw(frame)
    box(draw, (59, 167, 946, 238), BOX)
    header(draw, 'COMIC RECONSTRUCTION')
    if key in {'bar', 'strike'}:
        if key == 'bar':
            place(frame, 'goal', 674, 1000, 670)
            hit = (753, 720)
            path = ((504, 920), hit, (836, 1040), (985, 1285))
            impact = .33
        else:
            hit = (787, 868)
            path = ((246, 1167), (515, 930), hit, (926, 1063))
            impact = .67
        if key == 'strike':
            phase = 'ronaldo-prep' if p < .33 else 'ronaldo-kick'
            place(frame, phase, lerp(247,373,min(1,p*2)), 1084-29*math.sin(math.pi*p), 518)
        ball_path(frame, p, path, height=68)
        if abs(p-impact) < .095:
            x, y = hit
            for i in range(7):
                angle = math.tau*i/7
                draw.line((x+46*math.cos(angle), y+46*math.sin(angle), x+110*math.cos(angle), y+110*math.sin(angle)), fill=GOLD, width=8)
        tagline = 'RONALDO  /  OFF THE BAR'
    elif key == 'cross':
        phase = 'felix-prep' if p < .3 else 'felix-kick'
        place(frame, phase, 766-70*p, 1026+22*math.sin(math.pi*p), 568, reverse=True)
        ball_path(frame, p, ((854, 1216), (716, 1170), (506, 1131), (255, 1069)), height=73)
        tagline = 'FÉLIX  /  LOW CROSS'
    elif key in {'glove','spill'}:
        phase = 'keeper-ready' if p < .38 and key == 'glove' else 'keeper-reach'
        place(frame, phase, 508+60*p, 1018+63*p, 483)
        points = ((927, 1185), (777, 1058), (660, 1092), (733, 1253)) if key == 'glove' else ((672, 1092), (730, 1241), (840, 1220), (879, 1260))
        ball_path(frame, p, points, height=82)
        tagline = 'ONE TOUCH  /  BALL SPILLS' if key == 'spill' else 'THE KEEPER GETS A HAND TO IT'
    else:
        phase = 'samu-prep' if p < .29 else 'samu-kick'
        place(frame, phase, 708-122*p, 1079-49*math.sin(math.pi*p), 584)
        ball_path(frame, p, ((658, 1196), (595, 1132), (453, 953), (291, 865)), height=77, vanish=.98)
        tagline = '26′ SAMÚ COSTA  /  HALF-VOLLEY'
    box(draw, (62, 1343, 925, 1425), BOX)
    label(draw, 82, 1385, tagline, 40, width=811)
    return frame


MOTION = {'bar','strike','cross','glove','spill','volley'}


def plan_shots(story, timings):
    edges = [round(beat['start']*FPS) for beat in timings['beats']]
    edges.append(round(timings['duration']*FPS))
    shots = []
    for index, beat in enumerate(story['beats']):
        start, end = edges[index:index+2]
        words = timings['beats'][index]['words']
        keys = beat['shots']
        shot_edges = [start]
        for key in keys[1:]:
            match = next(word for word in words if word['word'] == key['at'])
            shot_edges.append(round(match['start']*FPS))
        shot_edges.append(end)
        for key, first, last in zip(keys, shot_edges, shot_edges[1:]):
            assert first < last, (index, key, first, last)
            shots.append({'scene':key['scene'], 'start_frame':first, 'end_frame':last, 'beat':index+1})
    return shots


def caption_groups(timings):
    words = []
    for beat in timings['beats']:
        for start in range(0,len(beat['words']),3):
            words.append(beat['words'][start:start+3])
    return words


def caption(frame, elapsed, groups, starts):
    slot = bisect_right(starts, elapsed)-1
    if slot < 0 or elapsed > groups[slot][-1]['end']+.11:
        return
    words = groups[slot]
    draw = ImageDraw.Draw(frame)
    text = ' '.join(word['word'].upper() for word in words)
    size = 58
    while draw.textlength(text, font=font(size, True)) > 850:
        size -= 2
    face = font(size, True)
    x = 515 - draw.textlength(text, font=face)/2
    for word in words:
        text = word['word'].upper()
        color = GOLD if word['start'] <= elapsed <= word['end'] else CREAM
        draw.text((x, 1510), text, font=face, fill=color, anchor='lm', stroke_width=7, stroke_fill=BOX)
        x += draw.textlength(text+' ', font=face)


def render_video(story, timings, shots):
    groups = caption_groups(timings)
    starts = [group[0]['start'] for group in groups]
    poster_frame = poster(1)
    motion_root = ART / 'motion'
    motion_root.mkdir(exist_ok=True)
    video = ROOT / '176-picture.mp4'
    command = ['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
               '-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18',
               '-threads','4','-pix_fmt','yuv420p',str(video)]
    with sp.Popen(command, stdin=sp.PIPE) as encoder:
        for index, shot in enumerate(shots,1):
            key, first, last = (shot[name] for name in ('scene','start_frame','end_frame'))
            cel_folder = motion_root / f'{index:02d}-{key}'
            if key in MOTION:
                cel_folder.mkdir(exist_ok=True)
            minireview = {first,(first+last)//2,last-1}
            for frame_no in range(first,last):
                progress = (frame_no-first)/max(1,last-first-1)
                if key == 'poster':
                    frame = poster_frame.copy()
                elif key in PHOTOS:
                    frame = photo_card(key,progress)
                elif key in MOTION:
                    frame = motion_frame(key,progress)
                    frame.resize((540,960),Image.Resampling.BOX).save(cel_folder / f'{frame_no-first:04d}.png', compress_level=1)
                else:
                    frame = metric_card(key,progress)
                if key != 'poster':
                    caption(frame,frame_no/FPS,groups,starts)
                encoder.stdin.write(frame.tobytes())
                if frame_no in minireview:
                    frame.resize((270,480),P).save(ROOT / 'qa' / f'{index:02d}-{key}-{frame_no:04d}.jpg',quality=86)
            print(f'{index:02}/{len(shots)} {key}',flush=True)
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError('Picture did not encode.')
    return video


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--poster-only',action='store_true')
    args = parser.parse_args()
    save_posters()
    if args.poster_only:
        return
    separate_cels()
    story = json.loads((ROOT / 'story.json').read_text())
    timings = json.loads((ROOT / '176-voice-timing.json').read_text())
    shots = plan_shots(story,timings)
    (ROOT / '176-edit-timeline.json').write_text(json.dumps({'fps':FPS,'shots':shots},indent=2)+'\n')
    srt = ROOT / '176.srt'
    srt.write_text(srt.read_text().upper())
    from sound import render_audio
    music_and_fx = render_audio(shots, FPS, shots[-1]['end_frame']/FPS)
    picture = render_video(story,timings,shots)
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(picture),'-i',str(ROOT / '176-voice.wav'),'-i',str(music_and_fx),
            '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[voice];[voice][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[a]',
            '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',
            '-shortest',str(ROOT / '176-archive-review.mp4')],check=True)
    picture.unlink()


if __name__ == '__main__':
    main()
