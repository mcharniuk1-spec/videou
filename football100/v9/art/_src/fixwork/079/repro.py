"""Directed compositing for the last seven 079 shots from drawn cels."""
import math
from pathlib import Path
import runpy
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC = Path('<VIDEO_OPS>/research/football100/v9/art/_src/079')
SIZE = 1080, 1920
R = Image.Resampling.LANCZOS
B = Image.Resampling.BICUBIC
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
COUNTS = {'s5k3': 44, 's6k1': 45, 's6k2': 44, 's6k3': 44, 's7k1': 45, 's7k2': 33, 's7k3': 44}


def trim(cel):
    alpha = cel.getchannel('A')
    cel.putalpha(alpha.point(lambda p: 0 if p < 120 else p))
    return cel.crop(cel.getchannel('A').getbbox())


def cels(path, n):
    im = Image.open(path).convert('RGBA')
    cuts = [round(im.width * i / n) for i in range(n + 1)]
    parts = []
    for idx, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if path.parent.name == 's6k1':
            part = im.crop((a + 11, 12, b - 11, im.height - 12))
            data = np.asarray(part)
            rgb = data[:, :, :3].astype(int)
            pale = ((rgb.max(axis=2) - rgb.min(axis=2) < 34) & (rgb.min(axis=2) > 160))
            part.putalpha(Image.fromarray(np.where(pale, 0, data[:, :, 3]).astype('uint8')))
        elif path.parent.name == 's6k3':
            part = im.crop((a + 16, 16, b - 16, im.height - 17))
            data = np.asarray(part)
            rgb = data[:, :, :3].astype(int)
            pale = ((rgb.max(axis=2) - rgb.min(axis=2) < 30) & (rgb.min(axis=2) > 176))
            part.putalpha(Image.fromarray(np.where(pale, 0, data[:, :, 3]).astype('uint8')))
        else:
            part = im.crop((a + 5, 6, b - 5, im.height - 6))
            if path.parent.name == 's6k2':
                regions = ((7,82,221,260),(232,98,447,224),(458,38,674,267),(681,91,894,230))
                x0,y0,x1,y1=regions[idx]
                part=im.crop((round(x0*im.width/900),round(y0*im.height/300),round(x1*im.width/900),round(y1*im.height/300)))
                data=np.asarray(part)
                rgb=data[:, :, :3].astype(int)
                alpha=data[:, :, 3]
                opacity=Image.fromarray(np.where(alpha > 140, 255, 0).astype('uint8')).copy()
                candidates=[]
                for yy in range(10, part.height, 18):
                    for xx in range(10, part.width, 18):
                        if opacity.getpixel((xx, yy)) != 255:
                            continue
                        ImageDraw.floodfill(opacity, (xx, yy), 128)
                        component = np.asarray(opacity) == 128
                        candidates.append((int(component.sum()), component.copy()))
                        opacity = Image.fromarray(np.where(component, 0, np.asarray(opacity)).astype('uint8')).copy()
                member = max(candidates, key=lambda item: item[0])[1]
                part.putalpha(Image.fromarray(np.where(member, alpha, 0).astype('uint8')))
        parts.append(trim(part))
    return parts


def access(path):
    return trim(Image.open(path).convert('RGBA'))


def add(im, cel, h, cx, foot, turn=0):
    w = round(h * cel.width / cel.height)
    sprite = cel.resize((w, h), R).rotate(turn % 360, B, expand=True)
    im.alpha_composite(sprite, (round(cx - sprite.width/2), round(foot - sprite.height)))


def phase(f, cuts):
    return sum(f >= i for i in cuts)


def sway(f):
    return math.sin(f*.39)


def whip(im, dx):
    if not dx:
        return im
    im = im.transform(SIZE, Image.Transform.AFFINE,
                      (1, .0011 * dx, dx, 0, 1, 0), B)
    im.paste(im.crop((1078-dx, 0, 1080-dx, 1920)).resize((dx, 1920)), (1080-dx, 0))
    return im


def lettered(im, text, position, size=78, color='#f3dfb2', ink='#192034'):
    draw = ImageDraw.Draw(im)
    draw.multiline_text(position, text, fill=color, font=ImageFont.truetype(FONT, size),
                        anchor='mm', align='center', stroke_width=2, stroke_fill=ink)


def render(sid):
    here = SRC / sid
    plate_name = 'plate-corrected.png' if sid == 's5k3' else 'plate.png'
    plate = ImageOps.fit(Image.open(here/plate_name).convert('RGBA'), SIZE, R)
    if sid == 's6k1':
        plate = plate.crop((0, 240, 1080, 1920)).resize(SIZE, R)
    ball = access(SRC/'s1k2/ball.png')
    if sid == 's5k3':
        actor = cels(here/'king.png', 3)
        keeper = list(runpy.run_path(str(SRC/'s3k2/render.py'))['keeper_cels']())
    elif sid == 's6k1':
        actor = cels(here/'poses.png', 5)
    elif sid == 's6k2':
        actor = cels(here/'props.png', 4)
    elif sid == 's6k3':
        actor = cels(here/'props.png', 4)
    elif sid == 's7k1':
        actor = cels(here/'poses.png', 3)
    elif sid == 's7k2':
        actor = cels(here/'props.png', 4)
    else:
        actor = cels(here/'pat.png', 3)
        players = list(runpy.run_path(str(SRC/'s1k1/render.py'))['player_cels']())
    out = Path('<VIDEO_OPS>/research/football100/v9/art/_src/fixwork/079/repro')/sid
    out.mkdir(parents=True, exist_ok=True)
    for f in range(1, COUNTS[sid] + 1):
        im = plate.copy()
        q = sway(f)
        if sid == 's5k3':
            add(im, actor[phase(f, (15, 25))], 440, 715 + 2*f, 1255 + 6*q, q*2)
            add(im, keeper[phase(f, (7, 12, 24, 34))], 465, 542 - 5*f, 1358-55*math.sin(math.pi*f/44), q*2)
            add(im, ball, round(59 - min(f, 26)/2), max(94,650-22*f),
                1010+10*min(f,29)+4*q, f*23)
            if f >= 39:
                im = whip(im, (f-38)**2 * 6)
        elif sid == 's6k1':
            add(im, actor[phase(f, (11, 23, 31, 37))], 711,
                min(672, 314+12*f)+5*q, 1460+6*q, q*2)
            if f <= 6:
                im = whip(im, round(190*(1-(f-1)/6)**2))
        elif sid == 's6k2':
            if f >= 13:
                add(im, actor[3], 142, 715, 1026)
            if f >= 27:
                draw = ImageDraw.Draw(im)
                draw.line((614, 1090, 590, min(1240, 1090+(f-26)*9)), fill='#1d2534', width=18)
            add(im, actor[phase(f, (13, 26))], 445,
                877-5*min(f,37)+4*q, 1250+3*q, q*2)
        elif sid == 's6k3':
            p = phase(f, (12, 28))
            add(im, actor[p], 622, 645+5*q, 1450-8.0*f, q*2)
            add(im, actor[3], 126, 813+3*q, max(788, 1435-17*f), q*3)
        elif sid == 's7k1':
            add(im, actor[phase(f, (13, 29))], 600, 375+3*q+f, 1450, q*2)
            if f >= 17:
                lettered(im, 'Bradford\nCity', (842+min(0, 5*(f-22)), 1368), 43)
        elif sid == 's7k2':
            p = phase(f, (12, 23))
            add(im, actor[p], 595, 525+5*q, 1450-2.0*f, q*2)
            add(im, actor[3], 133, 466+min(f*15, 332), 1390-13*f, q*3)
        else:
            p = phase(f, (12, 23, 33))
            add(im, players[(0, 1, 3, 4)[p]], 521, 452+4*q, 1440-58*(p==2), q*2)
            add(im, actor[phase(f, (18, 35))], 595, 828+4*q, 1436, q*2)
            if f >= 31:
                lettered(im, 'part-timers', (783, 1170), 43)
        im.convert('RGB').save(out/f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    for shot in sys.argv[1:]:
        render(shot)
