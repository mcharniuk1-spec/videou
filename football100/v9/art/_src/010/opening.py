"""Frame-directed opening for 010 from painted cels."""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC = Path(__file__).parent
ART = SRC.parents[1] / '010'
SIZE = (1080, 1920)
R = Image.Resampling.LANCZOS
B = Image.Resampling.BICUBIC
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
COUNTS = {'s1k1':40, 's1k2':30, 's1k3':39, 's2k1':40, 's2k2':30, 's2k3':39, 's2k4':30}


def load(p):
    return Image.open(SRC/p).convert('RGBA')


def trim(im):
    alpha = im.getchannel('A').point(lambda a: 0 if a < 118 else a)
    im.putalpha(alpha)
    return im.crop(alpha.getbbox())


def splits(im, count):
    boundaries = [round(im.width * i / count) for i in range(count+1)]
    return [trim(im.crop((a, 0, b, im.height))) for a,b in zip(boundaries,boundaries[1:])]


def add(im, sprite, cx, bottom, *, w=None, h=None, angle=0):
    if h is None:
        h = round(sprite.height*w/sprite.width)
    if w is None:
        w = round(sprite.width*h/sprite.height)
    sprite = sprite.resize((w,h),R).rotate(angle,B,expand=True)
    im.alpha_composite(sprite, (round(cx-sprite.width/2), round(bottom-sprite.height)))


def stage(name):
    return ImageOps.fit(load(name),SIZE,R)


def text(im, label, pt, size):
    ImageDraw.Draw(im).text(pt,label,fill='#fff5c3',anchor='mm',
                           font=ImageFont.truetype(FONT,size),
                           stroke_width=3,stroke_fill='#181e29')


def scene_wipe(im, ball, index):
    ds = (90,180,330,590,1020,1500,1500,1020,590,330,180,90)
    d = ds[index]
    add(im,ball,995-86*index,1035+d/2,w=d,h=d,angle=(index*19)%360)


def whip_right(im, strength):
    dx = round(223 * strength)
    if not dx:
        return im
    im = im.transform(SIZE, Image.Transform.AFFINE, (1, .001*dx, -dx, 0, 1, 0), B)
    im.paste(im.crop((dx, 0, dx+2, SIZE[1])).resize((dx, SIZE[1])), (0, 0))
    return im


def render(shot):
    p = Path(shot)
    venue = (p/'plate.png') if (SRC/p/'plate.png').exists() else 's1k2/plate.png'
    plate = stage('s1k1/plate-corrected.png' if shot == 's1k1' else venue)
    car = trim(load('common/car.png'))
    empty = trim(load('common/empty.png'))
    ball = trim(load('../079/s1k2/ball.png'))
    if shot in ('s1k1','s1k2','s1k3','s2k1','s2k4'):
        poses = splits(load(p/'poses.png'),4 if shot in ('s1k3','s2k4') else 3)
    if shot in ('s2k2','s2k3'):
        karts = splits(load('s2k2/kart.png'),3)
        benz = splits(load('s2k1/poses.png'),3)
    if shot == 's2k3':
        phone = trim(load(p/'phone.png'))
    dest = SRC/p/'review-frames'
    dest.mkdir(exist_ok=True)
    for f in range(1,COUNTS[shot]+1):
        im = plate.copy()
        q = math.sin(f*.47)
        if shot == 's1k1':
            k = (f>=14)+(f>=28)
            add(im,poses[k],626+8*q,1497+3*q,w=818+f*2,angle=q*2.7)
            text(im,'Formula One',(338,679),76)
        elif shot == 's1k2':
            if f >= 21:
                add(im,car,669,1421+4*q,w=925,angle=q)
            else:
                add(im,car,669,1421,w=925)
            k=(f>=11)+(f>=21)
            add(im,poses[k],245+min(f,16)*16,1446+6*q,h=545,angle=q*1.6)

        elif shot == 's1k3':
            k = (f>=9)+(f>=19)+(f>=29)
            add(im,poses[k],574+3*q,1437+8*q,h=(510,620,678,691)[k],angle=q*2)
            add(im,empty,619,1510,w=927)
            if f>=34:
                scene_wipe(im,ball,f-34)
        elif shot == 's2k1':
            add(im,car,724,1500,w=881)
            k = (f>=14)+(f>=27)
            add(im,poses[k],381+2*f,1451+4*q,h=714,angle=q*2)
            if f<=6:
                scene_wipe(im,ball,f+5)
        elif shot == 's2k2':
            add(im,car,617,1350,w=875)
            add(im,benz[(f>=12)+(f>=22)],609,1419+4*q,h=593,angle=q*1.7)
            k=(f>=11)+(f>=21)
            add(im,karts[k],min(810,165+27*f),1460-11*max(0,q),w=344,angle=q*4)
            text(im,'Karting',(238,775),74)
        elif shot == 's2k3':
            add(im,phone,548,1442,h=889)
            add(im,car,551,1220,w=min(455,160+10*f),angle=q)
            add(im,karts[0],557+4*f,1344,w=max(86,188-3*f),angle=1.5*q)
            text(im,'Kart vs\nFormula One',(550,713),69)
        else:
            k=(f>=11)+(f>=21)
            add(im,poses[3],715,1438+4*q,h=691,angle=q*1.5)
            add(im,poses[k],340-17*max(0,f-20),1450+4*q,w=507,angle=q*2)
            if f >= 25:
                im = whip_right(im, ((f-24)/6)**2)
        im.convert('RGB').save(dest/f'f{f:04d}.png',compress_level=2)


if __name__ == '__main__':
    for s in sys.argv[1:]:
        render(s)
