"""Render illustrated, separated foreground cels against shot plates."""
from pathlib import Path
import math
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

SRC = Path(__file__).parent
ART = SRC.parents[1] / '097'
SIZE = (1080, 1920)
FILTER = Image.Resampling.LANCZOS
DATA = {
    # frames, cels, projected heights, screen centres, bottom position, caption
    's1k1': (36, 4, (724, 740, 732, 750), (560, 553, 542, 550), 1430, None),
    's1k2': (48, 5, (677, 585, 523, 442, 360), (505, 523, 549, 563, 566), 1450, 'Istanbul'),
    's2k1': (48, 5, (668, 690, 695, 727, 740), (460, 502, 530, 558, 557), 1450, 'Perfect start'),
    's2k2': (48, 5, (485, 477, 490, 493, 499), (470, 524, 585, 540, 510), 1205, 'four-three against Villarreal'),
    's2k3': (48, 4, (1004, 1010, 1005, 996), (533, 535, 531, 535), 1450, 'Calm? Not very.'),
    's3k1': (48, 5, (588, 610, 618, 590, 567), (381, 451, 523, 591, 628), 1310, 'Nyoni and Isak'),
    's3k2': (36, 5, (735, 720, 746, 734, 716), (496, 520, 530, 513, 518), 1430, None),
    's3k3': (48, 5, (763, 776, 779, 781, 788), (562, 557, 558, 563, 561), 1446, 'led twice'),
    's4k1': (36, 4, (750, 716, 616, 386), (524, 528, 531, 537), 1428, 'Back both times'),
    's4k2': (48, 4, (375, 375, 375, 375), (540, 540, 540, 540), 1170, 'Greenwood and Archie Brown'),
    's4k3': (36, 4, (920, 920, 920, 920), (540, 543, 538, 540), 1430, None),
    's5k1': (24, 4, (610, 680, 727, 827), (515, 520, 525, 526), 1440, 'From the bench'),
    's5k2': (36, 5, (752, 749, 739, 728, 710), (458, 489, 525, 559, 598), 1440, 'substitute'),
    's5k3': (36, 5, (720, 716, 725, 713, 709), (457, 500, 530, 565, 565), 1428, 'Vedat Muriqi'),
    's5k4': (24, 4, (808, 821, 830, 815), (534, 541, 546, 541), 1428, None),
    's6k1': (48, 4, (375, 382, 375, 375), (540, 540, 540, 540), 1190, 'three-two'),
    's6k2': (36, 5, (678, 680, 676, 670, 667), (535, 535, 535, 535, 535), 1450, 'First points'),
    's6k3': (48, 4, (783, 790, 796, 783), (538, 540, 542, 545), 1430, None),
    's7k1': (24, 5, (630, 651, 660, 666, 677), (426, 469, 510, 541, 562), 1450, None),
    's7k2': (36, 4, (688, 695, 701, 700), (546, 542, 540, 545), 1430, None),
    's7k3': (24, 4, (560, 570, 580, 588), (538, 540, 540, 540), 1370, None),
    's7k4': (36, 4, (809, 806, 794, 785), (547, 542, 540, 539), 1445, None),
    's1k3': (36, 3, (760, 746, 752), (545, 550, 546), 1445, 'Led twice, lost'),
}


def split(im, count, sid):
    if sid in ('s4k2', 's6k1'):
        im = im.crop((0, round(im.height * .77), im.width, im.height))
    alpha = im.getchannel('A')
    active = np.count_nonzero(np.asarray(alpha) > 160, axis=0)
    cuts = [0]
    for i in range(1, count):
        center = round(im.width * i / count)
        delta = round(im.width / count * .12)
        cuts.append(min(range(center-delta, center+delta), key=lambda x: (active[x], abs(x-center))))
    cuts.append(im.width)
    if sid == 's3k1':
        cuts = [round(im.width * x) for x in (0, .173, .344, .558, .772, 1)]
    for left, right in zip(cuts, cuts[1:]):
        c = im.crop((left, 0, right, im.height))
        if sid == 's3k3':
            c = c.crop((5, 5, c.width - 5, c.height - 5))
        if sid in ('s4k2', 's6k1'):
            c = c.crop((round(.25*c.width), 12, round(.765*c.width), c.height-2))
        cutoff = 228 if sid == 's3k3' else 132
        mask = c.getchannel('A').point(lambda a: min(255, max(0, round((a - cutoff) * 255 / (255 - cutoff)))))
        c.putalpha(mask)
        yield c.crop(mask.getbbox())


def caption(s):
    size = 100
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Impact.ttf', size)
    while font.getlength(s) > 825 and size > 35:
        size -= 2
        font = font.font_variant(size=size)
    im = Image.new('RGBA', (900, 154))
    draw = ImageDraw.Draw(im)
    draw.text((450, 77), s, font=font, anchor='mm', fill='#fff1ba', stroke_width=6,
              stroke_fill='#171324')
    return im


def render(sid):
    frames, count, heights, centers, foot, line = DATA[sid]
    folder = SRC / sid
    plate_paths = {
        's4k1': SRC / 's3k3/plate.png', 's4k2': SRC / 's3k2/plate.png',
        's4k3': SRC / 's2k3/plate.png', 's5k1': SRC / 'bench.png',
        's5k2': SRC / 'bench.png', 's5k3': SRC / 's3k1/plate.png',
        's5k4': SRC / 's2k3/plate.png', 's6k1': SRC / 's3k2/plate.png',
        's6k2': SRC / 's3k2/plate.png', 's6k3': SRC / 's2k3/plate.png',
        's7k1': SRC / 's1k2/plate.png', 's7k2': SRC / 's1k1/plate.png',
        's7k3': SRC / 's1k1/plate.png', 's7k4': SRC / 's1k1/plate.png',
    }
    plate = ImageOps.fit(Image.open(plate_paths.get(sid, folder / 'plate.png')).convert('RGBA'),
                         SIZE, FILTER)
    poses_source = SRC / 's6k1/poses.png' if sid == 's4k2' else folder / 'poses.png'
    sheet = Image.open(poses_source).convert('RGBA')
    if sid == 's7k4':
        w, h = sheet.size
        font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Impact.ttf', round(h*.058))
        for x,y,angle in ((.173,.245,6), (.362,.519,3), (.575,.565,0), (.902,.414,-12)):
            strip = Image.new('RGBA', (round(w*.093), round(h*.073)), '#a63025')
            ImageDraw.Draw(strip).text((strip.width/2,strip.height/2), 'until Istanbul',
                                       font=font, anchor='mm', fill='#fff4c9')
            strip = strip.rotate(angle, Image.Resampling.BICUBIC, expand=True)
            sheet.alpha_composite(strip, (round(w*x-strip.width/2), round(h*y-strip.height/2)))
    poses = list(split(sheet, count, sid))
    if sid == 's4k2':
        basis = poses[0]
        pix = np.asarray(basis).copy()
        h, w = pix.shape[:2]
        ys, xs = np.ogrid[:h,:w]
        states = ((1,0),(1,1),(2,1),(2,2))
        poses = []
        for red, yellow in states:
            isolated = pix.copy()
            for group, positions in ((yellow, ((.28,.28),(.50,.28),(.72,.28))),
                                     (red, ((.386,.60),(.61,.60)))):
                for cx,cy in positions[group:]:
                    area = ((((xs/w-cx)/.084)**2 + ((ys/h-cy)/.145)**2) < 1)
                    isolated[area,:3] = (isolated[area,:3]*.27).astype('uint8')
            poses.append(Image.fromarray(isolated))
    label = caption(line) if line else None
    rail = None
    if sid in ('s1k1', 's1k3', 's2k3', 's4k3', 's5k4', 's6k3', 's7k4'):
        rail = Image.open(SRC / 'rail.png').convert('RGBA')
        rail = rail.crop(rail.getchannel('A').getbbox())
        rail = rail.resize((1310, round(rail.height * 1310 / rail.width)), FILTER)
    ball = None
    if sid in ('s1k3', 's2k1', 's3k1'):
        ball = Image.open(SRC.parent / '079/s1k2/ball.png').convert('RGBA')
        ball = ball.crop(ball.getchannel('A').getbbox())
    crowd = None
    if sid == 's4k1':
        crowd = Image.open(SRC / 'crowd.png').convert('RGBA')
        crowd = crowd.crop(crowd.getchannel('A').getbbox())
        crowd = crowd.resize((1260, round(crowd.height * 1260/crowd.width)), FILTER)
    prop = None
    if sid in ('s3k3', 's4k1', 's6k3', 's7k1'):
        prop = Image.open(SRC / 'transition-sign.png').convert('RGBA')
        prop = prop.crop(prop.getchannel('A').getbbox())
        prop = prop.resize((1240, round(prop.height*1240/prop.width)), FILTER)
    target = folder / 'review-frames'
    target.mkdir(exist_ok=True)
    for f in range(frames):
        position = f / frames * count
        key = min(count-1, math.floor(position))
        t = position - key
        phase = math.sin(math.pi * t)
        base = poses[key]
        h = round(heights[key] * (1 + (-.018 + .032 * t)))
        w = round(base.width * h / base.height)
        cel = base.resize((w, h), FILTER).rotate(-2 + t * 5, Image.Resampling.BICUBIC,
                                                 expand=True)
        im = plate.copy()
        im.alpha_composite(cel, (round(centers[key] - cel.width/2 + 19*(t-.5)),
                                 round(foot - cel.height - 34*phase + 6*t)))
        if crowd:
            rise = min(1, f/26)
            im.alpha_composite(crowd, (-90, round(1475 - 355*rise + 12*math.sin(f*.62))))
        if rail:
            im.alpha_composite(rail, (-115 + f // 5, 1358))
        if f >= 3 and label:
            top = {'s1k3': 1270, 's2k1': 609, 's2k2': 1240, 's2k3': 1200, 's3k1': 1250,
                   's3k3': 550, 's4k1': 638, 's4k2': 1235,
                   's5k1': 580, 's5k2': 560, 's5k3': 555,
                   's6k1': 1240, 's6k2': 572}.get(sid, 685)
            im.alpha_composite(label, (90, top))
        if ball and sid == 's3k1' and key == count - 1:
            tball = (f - 39) / (frames - 40)
            px = round(720 + 185 * tball)
            py = round(1180 - 425 * tball)
            sprite = ball.resize((98, 98), FILTER).rotate(f * 14, Image.Resampling.BICUBIC)
            im.alpha_composite(sprite, (px, py))
        if sid in ('s2k3', 's3k1') and (f >= frames-6 if sid == 's2k3' else f < 6):
            i = f - (frames-6) if sid == 's2k3' else f+6
            dx = (i+1)**2 * 6 if i < 6 else (12-i)**2 * 6
            padded = Image.new('RGBA', (SIZE[0] + dx, SIZE[1]))
            padded.alpha_composite(im.crop((0, 0, dx, SIZE[1])).transpose(Image.Transpose.FLIP_LEFT_RIGHT))
            padded.alpha_composite(im, (dx, 0))
            im = padded.crop((0, 0, *SIZE))
        if prop is not None and sid in ('s3k3', 's4k1') and (f >= frames-6 if sid == 's3k3' else f < 6):
            i = f-(frames-6) if sid == 's3k3' else f+6
            im.alpha_composite(prop, (-1230 + 212*i, 465))
        if prop is not None and sid in ('s6k3', 's7k1') and (f >= frames-6 if sid == 's6k3' else f < 6):
            i = f-(frames-6) if sid == 's6k3' else f+6
            width = round(500 + 61*min(i,11-i))
            board = prop.resize((width, round(prop.height*width/prop.width)), FILTER)
            board = board.rotate(-27 + i*2.7, Image.Resampling.BICUBIC)
            im = plate.copy()
            im.alpha_composite(board, (540-board.width//2, 840))
        if (sid == 's4k3' and f >= frames-6) or (sid == 's5k1' and f < 6):
            i = f-(frames-6) if sid == 's4k3' else 11-f
            scale = 1 + .14*i
            ww, hh = round(SIZE[0]/scale), round(SIZE[1]/scale)
            im = im.crop((540-ww//2, 1010-hh//2, 540+ww//2, 1010+hh//2)).resize(SIZE, FILTER)
        if (sid == 's5k4' and f >= frames-6) or (sid == 's6k1' and f < 6):
            i = f-(frames-6) if sid == 's5k4' else 5-f
            dx = (i+1)**2 * 6
            window = Image.new('RGBA',(SIZE[0]+dx, SIZE[1]))
            window.alpha_composite(im)
            window.alpha_composite(im.crop((SIZE[0]-dx, 0, *SIZE)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),
                                   (SIZE[0],0))
            im = window.crop((dx, 0, dx+SIZE[0], SIZE[1]))
        if ball and ((sid == 's1k3' and f >= frames-6) or (sid == 's2k1' and f < 6)):
            i = f - (frames-6) if sid == 's1k3' else 6 + f
            growth = (130, 228, 410, 710, 1140, 1540, 1540, 1140, 710, 410, 228, 130)
            size = growth[i]
            sprite = ball.resize((size, size), FILTER).rotate(i * 19, Image.Resampling.BICUBIC)
            im.alpha_composite(sprite, (930 - i*69 - size//2, 1070 - size//2))
        im.convert('RGB').save(target / f'f{f+1:04d}.png', compress_level=2)


if __name__ == '__main__':
    for shot in sys.argv[1:]:
        render(shot)
