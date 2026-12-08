#!/usr/bin/env python3
"""Composite 027's synthetic editorial illustrations at 24 fps."""

import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ART = HERE / 'art'
W, H, FPS, N = 1080, 1920, 24, 72
CYAN, PINK, AMBER, WHITE = (91, 225, 251), (231, 82, 166), (255, 195, 72), (247, 247, 250)
INK = (8, 15, 31)
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def centred(draw, text, xy, size, colour=WHITE):
    draw.text(xy, text, font=ImageFont.truetype(FONT, size), fill=colour, anchor='mm')


def trimmed(image):
    image = image.convert('RGBA')
    bounds = image.getchannel('A').point(lambda alpha: 255 if alpha > 70 else 0).getbbox()
    if bounds is None:
        raise ValueError('Missing expected isolated generated layer')
    return image.crop(bounds)


def sprite_cells(path):
    image = Image.open(path).convert('RGBA')
    sw, sh = image.width // 3, image.height // 2
    return [trimmed(image.crop((c*sw, r*sh, (c+1)*sw, (r+1)*sh))) for r in range(2) for c in range(3)]


def paste(canvas, image, xy, w, angle=0):
    im = image.resize((w, round(w * image.height / image.width)), Image.Resampling.LANCZOS)
    if angle:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(im, (round(xy[0] - im.width/2), round(xy[1] - im.height/2)))


def plate(name):
    return ImageOps.fit(Image.open(ART / name).convert('RGB'), (W,H), Image.Resampling.LANCZOS)


def rain(canvas, i):
    fx = Image.new('RGBA', (W,H))
    draw = ImageDraw.Draw(fx)
    for r in range(33):
        x = (241 * r - 5 * i) % W
        y = 235 + (147 * r + 12 * i) % 1265
        colour = CYAN if r % 3 else PINK
        draw.line((x, y, x-10, y+28), fill=(*colour, 17), width=2)
    canvas.alpha_composite(fx)


def note(draw):
    draw.rounded_rectangle((76, 254, 478, 314), radius=9, fill=INK, outline=CYAN, width=2)
    centred(draw, 'AI STADIUM ILLUSTRATION', (277,284), 26)


def scoreboard(canvas, i, board, ball):
    t = i/(N-1)
    ease = 1 - (1-t) ** 2
    y = 732 - 25 * math.sin(math.pi*t)
    paste(canvas, board, (540, y), 940)
    draw = ImageDraw.Draw(canvas)
    centred(draw, 'FERROVIÁRIA  2–0  INTER DE LIMEIRA', (540,y-12), 40)
    centred(draw, 'GROUP C · FINAL SCORE · 11 OCT 2026', (540,y+39), 25, CYAN)
    paste(canvas, ball, (174+655*ease, 1320-122*ease), round(143-50*ease), -410*ease)


def compare(canvas, i, ball):
    t = i/(N-1)
    pulse = (math.sin(math.tau*t)**2) * 55
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((80,507,1000,1177), radius=22, fill=INK, outline=CYAN, width=4)
    centred(draw, 'FINAL GROUP C TABLE', (540,569), 45)
    centred(draw, 'ARTICLE 20 · THE DECIDING COLUMN', (540,634), 29, CYAN)
    draw.rounded_rectangle((814,669,968,1025), radius=10, outline=(*AMBER,), width=3+round(pulse/20))
    fields = ((498,'PTS'),(623,'WINS'),(742,'GD'),(890,'GF'))
    for x,label in fields:
        centred(draw,label,(x,728),30,AMBER if label=='GF' else CYAN)
    for y,team,goals in ((829,'INTER',11),(950,'BRUSQUE',10)):
        draw.text((132,y),team,font=ImageFont.truetype(FONT,48),fill=WHITE,anchor='lm')
        for (x,label),value in zip(fields,(7,1,0,goals)):
            centred(draw,str(value),(x,y),56,AMBER if label=='GF' else WHITE)
    draw.line((117,881,960,881),fill=(34,68,100),width=3)
    centred(draw, 'GF = GOALS SCORED', (540,1090), 30, AMBER)
    draw.rounded_rectangle((105,1270,975,1293), radius=10, fill=(19,33,49))
    draw.rounded_rectangle((105,1270,105+round(870*max(.03,t)),1293), radius=10, fill=CYAN)
    paste(canvas, ball, (160+650*t,1394), 71, -180*t)


def tunnel(canvas, i, poses):
    t = i/(N-1)
    # Waving supporter's prop. The six cels and its foreground path both move independently.
    cel = poses[min(5,i//12)]
    x = 440 + 121 * math.sin(t*math.pi*1.1)
    y = 1110 + 100 * math.cos(t*math.tau)
    paste(canvas, cel, (x,y), round(515+66*t), 5*math.sin(math.tau*t))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((123,555,957,784),radius=15,fill=INK,outline=PINK,width=4)
    centred(draw, '35 YEARS', (540,641), 105, AMBER)
    centred(draw, 'BACK TO SÉRIE B', (540,725), 47, CYAN)


def make(name, source, draw_frame):
    directory = ART / name
    directory.mkdir(exist_ok=True)
    command = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}', '-r',str(FPS),'-i','-',
               '-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(ART/f'{name}.mp4')]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for i in range(N):
            canvas = source.copy().convert('RGBA')
            draw_frame(canvas,i)
            rain(canvas,i)
            note(ImageDraw.Draw(canvas))
            frame = canvas.convert('RGB')
            frame.save(directory / f'f{i+1:04d}.png',compress_level=1)
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f'Could not encode {name}')
    print(name, N, 'distinct rendered positions', flush=True)


def main():
    board = trimmed(Image.open(ART / 'scoreboard-transparent.png'))
    ball = trimmed(Image.open(ART / 'football-transparent.png'))
    scarf = sprite_cells(ART / 'scarf-sprites.png')
    stadium = plate('stadium-reference.png')
    make('s01',stadium,lambda canvas,i: scoreboard(canvas,i,board,ball))
    make('s02',stadium,lambda canvas,i: compare(canvas,i,ball))
    make('s03',plate('tunnel-background.png'),lambda canvas,i: tunnel(canvas,i,scarf))


if __name__ == '__main__':
    main()
