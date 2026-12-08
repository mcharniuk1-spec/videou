"""Frame-accurate, rights-labelled production render for About Football 101."""

import bisect
from functools import lru_cache
import json
import math
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
W, H, FPS = 1080, 1920, 24
NAVY, GOLD, PAPER, SKY = '#0d1b32', '#ffc247', '#fafdff', '#c4d2e7'
SANS = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
NARROW = '/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
SIZE = (W, H)

ARCHIVE = {
    'yamal': ('YAMAL  /  ATHLETIC v BARÇA', '07 MAR 2026', (.48, .53)),
    'olmo': ('OLMO  /  ARGENTINA v SPAIN', '19 JUL 2026', (.53, .07)),
    'riazor': ('ESTADIO RIAZOR', '05 NOV 2008', (.63, .49)),
    'raphinha': ('RAPHINHA  /  BRAZIL v MOROCCO', '13 JUN 2026', (.62, .43)),
    'raphinha-2': ('RAPHINHA  /  BRAZIL v MOROCCO', '13 JUN 2026', (.55, .10)),
    'yamal-spain': ('YAMAL  /  ARGENTINA v SPAIN', '19 JUL 2026', (.46, .39)),
}

@lru_cache(maxsize=256)
def font(size, narrow=False):
    return ImageFont.truetype(NARROW if narrow else SANS, size)

@lru_cache(maxsize=64)
def picture(path):
    return ImageOps.exif_transpose(Image.open(HERE / path)).convert('RGBA')

def alpha_crop(image):
    bounds = image.getchannel('A').point(lambda value: 255 if value > 128 else 0).getbbox()
    if not bounds:
        raise ValueError('Missing sprite alpha')
    return image.crop(bounds)

def extract_sprites():
    target = HERE / 'art/sprites'
    target.mkdir(exist_ok=True)
    tape = {
        'art/raphinha-poses.png': [
            ('crouch', (0, 0, 500, 512)), ('header', (500, 0, 1015, 510)),
            ('land', (1018, 0, 1536, 511)), ('right', (0, 523, 500, 1024)),
            ('left', (507, 522, 1020, 1024)), ('run', (1022, 510, 1536, 1024))
        ],
        'art/yamal-poses.png': [
            ('yamal-cross', (0, 0, 877, 887)), ('yamal-cheer', (887, 0, 1774, 887))
        ],
        'art/ball.png': [('ball', (0, 0, 1254, 1254))]
    }
    for path, poses in tape.items():
        sheet = picture(path)
        for key, rect in poses:
            sprite = alpha_crop(sheet.crop(rect))
            if key == 'left':
                sprite = ImageOps.mirror(sprite)
            sprite.save(target / f'{key}.png')

@lru_cache(maxsize=128)
def shaded(size, top, bottom, middle):
    w, h = size
    im = Image.new('RGBA', (1, h))
    for y in range(h):
        p = y / h
        strength = top + (middle - top) * p * 2 if p < .5 else middle + (bottom - middle) * (p - .5) * 2
        im.putpixel((0, y), (13, 27, 50, int(strength)))
    return im.resize((w, h))

def over(canvas, image, xy):
    canvas.alpha_composite(image, dest=(round(xy[0]), round(xy[1])))

def line(draw, xy, words, size, colour=PAPER, width=950, **style):
    narrow = style.pop('narrow', False)
    f = font(size, narrow)
    while f.getlength(words) > width and size > 15:
        size -= 2
        f = font(size, narrow)
    draw.text(xy, words, font=f, fill=colour, **style)

def label(draw, x, y, value, colour=PAPER, background=NAVY, size=28):
    width = math.ceil(font(size, True).getlength(value)) + 30
    draw.rounded_rectangle((x, y, x + width, y + size + 22), radius=8, fill=background)
    line(draw, (x + 15, y + 8), value, size, colour, narrow=True)

@lru_cache(maxsize=8)
def branding(width):
    raw = Image.open(PROJECT / 'brand/aboutfootball-youtube-avatar.png').convert('RGBA')
    raw = alpha_crop(raw)
    return raw.resize((width, round(width * raw.height / raw.width)), Image.Resampling.LANCZOS)

def mark(canvas, x, y, width=68, size=36):
    over(canvas, branding(width), (x, y))
    line(ImageDraw.Draw(canvas), (x + width + 15, y + (width * .11)), 'ABOUTFOOTBALL.UK', size, width=430)

@lru_cache(maxsize=30)
def photo_base(key, size):
    _, _, centering = ARCHIVE[key]
    return ImageOps.fit(picture(f'media/{key}.jpg'), size, Image.Resampling.BICUBIC,
                        centering=centering)

def cropped_photo(key, size, zoom=1, shift=0.0):
    base = photo_base(key, size)
    if zoom > 1:
        margin_x, margin_y = (size[0] - size[0] / zoom) / 2, (size[1] - size[1] / zoom) / 2
        offset = min(margin_x, max(-margin_x, shift*size[0]))
        return base.resize(size, Image.Resampling.BICUBIC, box=(
            margin_x+offset, margin_y, size[0]-margin_x+offset, size[1]-margin_y))
    return base.copy()

@lru_cache(maxsize=2)
def bg(size):
    return ImageOps.fit(picture('art/stadium.png'), size, Image.Resampling.LANCZOS)

def poster(mult=1):
    w, h = W * mult, H * mult
    canvas = bg((w, h)).copy()
    over(canvas, shaded((w, h), 242, 255, 60), (0, 0))
    def S(x): return round(mult * x)
    def xy(x, y): return S(x), S(y)
    def word(x, y, value, size, colour=PAPER, max_w=955, **kwargs):
        line(ImageDraw.Draw(canvas), xy(x, y), value, S(size), colour, width=S(max_w), **kwargs)
    draw = ImageDraw.Draw(canvas)
    mark(canvas, S(57), S(137), S(78), S(32))
    draw.rounded_rectangle((*xy(54, 236), *xy(796, 300)), radius=S(8), fill=NAVY,
                           outline=GOLD, width=S(2))
    word(78, 248, 'LALIGA  /  RIAZOR  /  29 NOV 2026', 33, GOLD, narrow=True)
    word(48, 327, 'THREE GOALS.', 116)
    word(48, 458, 'THREE WAYS.', 116, GOLD)
    for x, key, name, date in (
        (53, 'yamal-spain', 'LAMINE YAMAL', 'SPAIN  /  19 JUL 2026 ARCHIVE'),
        (527, 'raphinha-2', 'RAPHINHA', 'BRAZIL  /  13 JUN 2026 ARCHIVE')
    ):
        panel_size = xy(441, 575)
        image = cropped_photo(key, panel_size, zoom=1.05)
        if key == 'yamal-spain':
            src = picture('media/yamal-spain.jpg')
            image = src.resize(panel_size, Image.Resampling.LANCZOS, box=(1400, 80, 3200, 2427))
        if key == 'raphinha-2':
            src = picture('media/raphinha-2.jpg')
            image = src.resize(panel_size, Image.Resampling.LANCZOS, box=(800, 450, 2840, 3109))
        over(image, shaded(panel_size, 50, 222, 0), (0, 0))
        mask = Image.new('L', panel_size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, panel_size[0]-1, panel_size[1]-1), S(11), fill=255)
        canvas.paste(image, xy(x, 615), mask)
        draw.rounded_rectangle((*xy(x, 615), *xy(x+441, 1190)), radius=S(10), outline=GOLD, width=S(3))
        word(x+21, 1072, name, 39, max_w=404)
        word(x+21, 1131, date, 24, SKY, max_w=400, narrow=True)
    for x, term, minute in [(53, 'HEAD', '50′'), (365, 'RIGHT', '83′'), (677, 'LEFT', '90+1′')]:
        draw.rounded_rectangle((*xy(x, 1249), *xy(x+289, 1418)), radius=S(10), fill=NAVY,
                               outline=GOLD, width=S(3))
        word(x+18, 1270, minute, 57, GOLD, max_w=250)
        word(x+18, 1343, term, 43, max_w=250)
    word(53, 1460, 'DEPORTIVO 1–5 BARCELONA', 48, PAPER)
    word(53, 1530, 'YAMAL 1 GOAL + 2 ASSISTS', 40, GOLD, narrow=True)
    word(53, 1600, 'PLAYER PHOTOS FROM THE ARCHIVE', 28, SKY, narrow=True)
    return canvas.convert('RGB')

@lru_cache(maxsize=180)
def resized_sprite(name, height):
    sprite = picture(f'art/sprites/{name}.png')
    width = round(height * sprite.width / sprite.height)
    return sprite.resize((width, height), Image.Resampling.BICUBIC)

def sprite(canvas, name, height, x, y, rotation=0):
    im = resized_sprite(name, height)
    if rotation:
        im = im.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=True)
    over(canvas, im, (x - im.width / 2, y - im.height / 2))

def header(canvas, badge):
    draw = ImageDraw.Draw(canvas)
    mark(canvas, 48, 123)
    label(draw, 50, 197, badge, GOLD)
    return draw

def hud(draw, beat, visual, time):
    draw.rectangle((0, 1184, W, 1920), fill=NAVY)
    draw.rectangle((54, 1222, 870, 1225), fill='#455b79')
    draw.rectangle((54, 1222, 54 + int(816 * min(time / 48, 1)), 1225), fill=GOLD)
    line(draw, (52, 1260), beat['headline'], 76, width=860)
    line(draw, (55, 1363), beat['detail'], 36, GOLD, narrow=True)
    if visual in ('head', 'right', 'left'):
        shown = ['head', 'right', 'left'].index(visual)
        for index, name in enumerate(('HEAD', 'RIGHT', 'LEFT')):
            label(draw, 53 + index * 190, 1438, name, NAVY if index <= shown else SKY,
                  GOLD if index <= shown else '#263855', size=25)
    elif visual == 'score':
        line(draw, (55, 1434), 'YAMAL  /  1 GOAL + 2 ASSISTS', 30, SKY, narrow=True)
    else:
        line(draw, (55, 1434), 'DEPORTIVO v BARCELONA  /  29 NOV 2026', 25, SKY, narrow=True)

def archive_frame(visual, beat, p, time, take):
    canvas = bg(SIZE).copy()
    over(canvas, shaded(SIZE, 235, 255, 85), (0, 0))
    draw = header(canvas, 'MATCH STORY  /  29 NOV 2026')
    if visual in ('score', 'pair', 'cta'):
        for x, key, who in [(53, 'yamal-spain', 'YAMAL'), (511, 'raphinha-2', 'RAPHINHA')]:
            panel = cropped_photo(key, (448, 742), 1.02 + p * .03)
            over(panel, shaded(panel.size, 0, 195, 0), (0, 0))
            over(canvas, panel, (x, 329))
            draw.rectangle((x, 329, x+448, 1071), outline=GOLD, width=3)
            label(draw, x+14, 904, who, GOLD)
            label(draw, x+14, 970, ARCHIVE[key][1] + '  /  ARCHIVE', PAPER, size=24)
    else:
        photo_top, photo_h = (386, 590) if visual in ('yamal', 'riazor') else (300, 815)
        box = (930, photo_h)
        photo = cropped_photo(visual, box, 1.0 + .045*p, shift=(p-.5)*.045)
        over(photo, shaded(box, 5, 76, 0), (0, 0))
        over(canvas, photo, (52, photo_top))
        draw.rectangle((52, photo_top, 982, photo_top+photo_h), outline='#99b8dc', width=3)
        label(draw, 70, photo_top+18, 'REAL PHOTO  /  ARCHIVE', GOLD, size=25)
        what, date, _ = ARCHIVE[visual]
        line(draw, (54, photo_top+photo_h+20), f'{what}  /  {date}', 25, PAPER, narrow=True, width=790)
        if visual == 'yamal' and take == 0:
            draw.rounded_rectangle((735, 776, 953, 953), 14, fill=NAVY, outline=GOLD, width=2)
            sprite(canvas, 'yamal-cross' if p < .65 else 'yamal-cheer', 113, 843+8*math.sin(p*5), 846)
            line(draw, (752, 916), 'ILLUSTRATION', 21, GOLD, narrow=True, width=170)
    if visual == 'cta':
        draw.rectangle((50, 995, 960, 1128), fill=NAVY, outline=GOLD, width=3)
        mark(canvas, 75, 1028, 95, 48)
    hud(draw, beat, visual, time)
    return canvas

def curve(points, progress):
    u = 1 - progress
    return tuple(u ** 3 * a + 3 * u ** 2 * progress * b + 3 * u * progress ** 2 * c + progress ** 3 * d
                 for a, b, c, d in zip(*points))

def comic_frame(key, beat, p, time):
    canvas = bg(SIZE).copy()
    over(canvas, shaded(SIZE, 230, 235, 28), (0, 0))
    draw = header(canvas, 'ILLUSTRATED RECONSTRUCTION')
    word = {'head': 'THUD!', 'right': 'SNAP!', 'left': 'PING!'}[key]
    approach, release = {
        'head': (((1065, 615), (967, 535), (815, 508), (638, 520)),
                 ((638, 520), (691, 493), (711, 482), (743, 490))),
        'right': (((1010, 800), (830, 850), (685, 899), (620, 920)),
                  ((620, 920), (720, 836), (759, 621), (668, 554))),
        'left': (((38, 885), (112, 944), (176, 936), (247, 919)),
                 ((247, 919), (294, 762), (358, 624), (415, 552))),
    }[key]
    start, impact, finish = .04, .42, .90
    path = approach if p < impact else release
    origin, limit = (start, impact) if p < impact else (impact, finish)
    q = min(1.0, max(0.0, (p-origin)/(limit-origin)))
    if key == 'head':
        if p < .33:
            sprite(canvas, 'yamal-cross', 265, 852, 963, -5)
        stage = 'crouch' if p < .27 else 'header' if p < .65 else 'land'
        sprite(canvas, stage, 428, 448+68*p, 851-140*math.sin(math.pi*p), -3+p*6)
    else:
        if key == 'left' and p < .4:
            sprite(canvas, 'yamal-cross', 259, 171, 975)
        stage = 'crouch' if p < .33 else key if p < .70 else 'run'
        distance = 48 * math.sin(p*math.pi/2)
        sprite(canvas, stage, 446, 408+distance, 864, 3-4*p)
    if p > start:
        x, y = curve(path, q)
        for i in range(5, 0, -1):
            old_x, old_y = curve(path, max(0, q-.04*i))
            draw.line((old_x, old_y, x, y), fill=GOLD, width=max(2, 9-i))
        sprite(canvas, 'ball', round(71-18*max(0,(p-impact)/(1-impact))), x, y, -p*310)
    if .42 <= p < .77:
        draw.rounded_rectangle((709, 728, 967, 814), 12, fill=NAVY, outline=GOLD, width=3)
        line(draw, (740, 746), word, 45, GOLD, width=200)
    hud(draw, beat, key, time)
    return canvas

def caption(canvas, group, time):
    text = ' '.join(entry['w'].upper() for entry in group)
    f = font(55)
    while f.getlength(text) > 818:
        f = font(f.size - 2)
    draw = ImageDraw.Draw(canvas)
    x, y = 55, 1520
    draw.rounded_rectangle((40, 1508, 76 + round(f.getlength(text)), 1596), 13, fill='#050d1c')
    for entry in group:
        word = entry['w'].upper()
        colour = GOLD if entry['s'] <= time <= entry['e'] else PAPER
        draw.text((x, y), word, fill=colour, font=f)
        x += f.getlength(word + ' ')

def schedule(plan, timing):
    visual_order = [beat['visual'] for beat in plan['beats']]
    beats = timing['beats']
    shots = []
    end_frame = math.ceil((timing['seconds'] + .85) * FPS)
    for index, name in enumerate(visual_order):
        start = round(beats[index]['start'] * FPS)
        end = round(beats[index+1]['start'] * FPS) if index + 1 < len(beats) else end_frame
        if not index:
            shots.append((0, 14, 'poster', index, 0))
            start = 14
        take = 0
        if name in ('head', 'right', 'left') and end - start > 60:
            if name == 'left':
                shots.append((start, start+60, name, index, 0))
                start += 60
                shots.append((start, end, 'score', index, 1))
            else:
                raise ValueError(f'Unexpected long comic beat {name}')
        else:
            # Alternate the crop after a longer speech line without rewriting chronology.
            pieces = math.ceil((end-start)/94)
            start_base = start
            for take in range(pieces):
                a = start_base + round((end-start_base)*take/pieces)
                b = start_base + round((end-start_base)*(take+1)/pieces)
                alternate = {'yamal': 'yamal-spain', 'olmo': 'yamal', 'riazor': 'olmo',
                             'raphinha': 'pair', 'raphinha-2': 'raphinha', 'yamal-spain': 'yamal', 'score': 'cta'}
                visual = alternate.get(name, name) if take % 2 else name
                shots.append((a, b, visual, index, take))
    return shots

def encode(schedule_rows, plan, words, p1080):
    out_dir = HERE / 'frames'
    tmp_video = HERE / 'video-silent.mp4'
    proc = subprocess.Popen(
        ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '5', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', str(tmp_video)],
        stdin=subprocess.PIPE)
    groups = words['groups']
    starts = [group[0]['s'] for group in groups]
    encoded = []
    for first, last, name, beat, take in schedule_rows:
        info = plan['beats'][beat]
        if name == 'score' and take == 1:
            info = {'headline':'A PERFECT HAT-TRICK.', 'detail':'1–5  /  BARCELONA FIVE POINTS CLEAR'}
        animated = name in ('head', 'right', 'left')
        if animated:
            tape = out_dir / name
            tape.mkdir(parents=True, exist_ok=True)
        for frame_num in range(first, last):
            time = frame_num / FPS
            p = (frame_num-first) / max(1, (last-first)-1)
            if name == 'poster':
                frame = p1080.copy().convert('RGBA')
            elif animated:
                frame = comic_frame(name, info, p, time)
                frame.convert('RGB').save(tape / f'{frame_num-first:04d}.png', compress_level=1)
            else:
                frame = archive_frame(name, info, p, time, take)
            here = bisect.bisect_right(starts, time) - 1
            if name != 'poster' and here >= 0 and time < groups[here][-1]['e'] + .12:
                caption(frame, groups[here], time)
            rgb = frame.convert('RGB')
            if frame_num == (first+last)//2:
                rgb.resize((270, 480), Image.Resampling.BICUBIC).save(HERE/'qa'/f'{first:04d}-{name}.jpg', quality=89)
            proc.stdin.write(rgb.tobytes())
        encoded.append({'first_frame':first, 'end_frame':last, 'source_type':'illustration' if animated
                        else ('photo_composite' if name in ('poster', 'score', 'pair', 'cta') else 'archive_photo'),
                        'visual':name, 'beat':beat+1, 'source_in':round(first/FPS, 3), 'source_out':round(last/FPS, 3)})
        print(f'{first:4}–{last:4} {name}', flush=True)
    proc.stdin.close()
    if proc.wait():
        raise ValueError('FFmpeg failed')
    (HERE/'101-proof-edl.json').write_text(json.dumps({
        'frame_rate':FPS, 'frames':encoded[-1]['end_frame'], 'exact_event_moving_video_seconds':0,
        'asset_use':encoded
    }, indent=2)+'\n')

def main():
    extract_sprites()
    p1080 = poster(1)
    p1080.save(HERE / 'poster.png')
    poster(2).save(HERE / 'poster-4k.jpg', quality=96, subsampling=0)
    if '--poster' in sys.argv:
        return
    plan = json.loads((HERE / 'render-plan.json').read_text())
    timing = json.loads((HERE / 'voice-beat-timing.json').read_text())
    words = json.loads((HERE / 'voice-words.json').read_text())
    encode(schedule(plan, timing), plan, words, p1080)

if __name__ == '__main__':
    main()
