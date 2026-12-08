"""Directed animated cels for scenes 3–7, with separate illustrated props."""
import math
from pathlib import Path
import sys
import numpy as np
from random import Random
from PIL import Image, ImageDraw

from opening import SRC, SIZE, R, B, stage, load, add, trim, splits, text

COUNTS = {'s3k1':40, 's3k2':50, 's3k3':39, 's3k4':40, 's4k1':40, 's4k2':40,
          's4k3':29, 's4k4':40, 's5k1':30, 's5k2':40, 's5k3':29, 's5k4':30,
          's6k1':40, 's6k2':40, 's6k3':49, 's6k4':40, 's7k1':40, 's7k2':30, 's7k3':39}
POSES = {'s3k1':3, 's3k2':4, 's3k3':3, 's3k4':3, 's4k1':5, 's4k2':6, 's4k3':3,
         's4k4':4, 's5k1':6, 's5k2':3, 's5k3':3, 's6k1':4, 's6k3':4, 's6k4':4,
         's7k1':3, 's7k2':3, 's7k3':3, 's5k4':3}
LABELS = {'s3k1':'2022', 's3k2':"Ballon d'Or", 's3k3':'356 points',
          's4k1':'Al-Ittihad', 's4k2':'21 goals', 's4k3':'28 games', 's4k4':'double',
          's5k1':'Al-Hilal', 's5k2':'6-0','s5k3':'Six months', 's5k4':'gone',
          's6k1':'ambassador','s6k2':'reported twenty-three million','s6k3':'cancelled',
          's7k1':'Formula One','s7k2':'kart','s7k3':'very comfy pit lane'}
BRASS = '#ba7d31'


def panel(im, word, *, center=(306,680), w=420, size=68):
    x, y = center
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((x-w//2,y-54,x+w//2,y+54),radius=13,fill='#212837',
                           outline='#bd8d46',width=7)
    text(im,word,(x,y),size)


def interp(a,b,t):
    return a+(b-a)*t


def phase(f,n,k):
    return min(k-1, (f-1)*k//n)


def wipe(im,t,side):
    dx=round(t*223)
    if not dx:
        return im
    im=im.transform(SIZE,Image.Transform.AFFINE,(1,side*dx*.001,-side*dx,0,1,0),B)
    if side>0:
        im.paste(im.crop((dx,0,dx+2,SIZE[1])).resize((dx,SIZE[1])),(0,0))
    else:
        im.paste(im.crop((1078-dx,0,1080-dx,SIZE[1])).resize((dx,SIZE[1])),(1080-dx,0))
    return im


def fizz(im,f,seed):
    draw=ImageDraw.Draw(im)
    rnd=Random(seed)
    for i in range(35):
        x=rnd.randrange(140,920)
        y=rnd.randrange(240,990)+f*rnd.randrange(4,17)
        if y>1400: continue
        x+=int(24*math.sin(f*.18+i))
        draw.line((x,y,x+8,y+13),fill=('#ffdc78','#f7a94e','#f2dcbc')[i%3],width=5)


def clean_pose(cel):
    data = np.asarray(cel)
    rgb = data[:, :, :3].astype(int)
    neutral = (rgb.max(axis=2)-rgb.min(axis=2) < 33) & (rgb.min(axis=2) > 168)
    alpha = data[:, :, 3]
    outside = Image.fromarray(np.where(neutral | (alpha < 110),255,0).astype('uint8')).copy()
    for pt in [(x,0) for x in range(0,cel.width,8)] + [(0,y) for y in range(0,cel.height,8)] + [(cel.width-1,y) for y in range(0,cel.height,8)] + [(x,cel.height-1) for x in range(0,cel.width,8)]:
        if outside.getpixel(pt)==255:
            ImageDraw.floodfill(outside,pt,128)
    mask=np.where(np.asarray(outside)==128,0,alpha).astype('uint8')
    cel.putalpha(Image.fromarray(mask))
    return trim(cel)


def animation_poses(raw,shot):
    if shot=='s5k1':
        cells=[]
        for i in range(6):
            row,col=divmod(i,3)
            x0=col*raw.width/3
            y0=row*raw.height/2
            cells.append(clean_pose(raw.crop((round(x0+raw.width*.009),round(y0+raw.height*.047),
                                              round(x0+raw.width/3-raw.width*.008),
                                              round(y0+raw.height/2-raw.height*.017)))))
        return cells
    if shot=='s5k3':
        edges=((9,8,198,287),(292,9,532,288),(626,8,798,289))
        return [clean_pose(raw.crop((round(a*raw.width/900), round(b*raw.height/300),
                                     round(c*raw.width/900), round(d*raw.height/300))))
                for a,b,c,d in edges]
    if shot in ('s6k3','s7k3'):
        n=POSES[shot]
        return [clean_pose(raw.crop((round(i*raw.width/n)+7,7,
                                     round((i+1)*raw.width/n)-7,raw.height-17)))
                for i in range(n)]
    return splits(raw,POSES[shot])


def render(shot):
    n=COUNTS[shot]
    scene=int(shot[1])
    plate_name={3:'common/garage.png',4:'common/amber.png',5:'common/blue.png',
                6:'s1k2/plate.png',7:'s1k2/plate.png'}[scene]
    custom=Path(shot)/'plate.png'
    plate=stage(custom if (SRC/custom).exists() else plate_name)
    car=trim(load('common/car.png'))
    empty=trim(load('common/empty.png'))
    ball=trim(load('../079/s1k2/ball.png'))
    poses=animation_poses(load(Path(shot)/'poses.png'),shot) if shot in POSES else []
    if scene==3:
        cup=trim(load('common/trophy.png'))
    if shot in ('s5k3',):
        calendar, paper=splits(load('common/calendar.png'),2)
    if scene in (6,7):
        chair=trim(load('common/chair.png'))
    if shot in ('s6k2','s6k3','s6k4'):
        contract, coins, stamp, hand=splits(load('s6k2/props.png'),4)
    if shot in ('s3k1','s4k4','s6k4','s7k1'):
        mo=splits(load('s1k2/poses.png'),3)
    if shot=='s6k1':
        mo=[poses.pop()]
    if shot == 's4k4':
        cup=trim(load('common/silver.png'))
    out=SRC/shot/'review-frames'
    out.mkdir(exist_ok=True)
    label=LABELS.get(shot)
    for f in range(1,n+1):
        t=(f-1)/(n-1)
        q=math.sin(f*.38)
        im=plate.copy()
        p=phase(f,n,len(poses)) if poses else 0
        if shot=='s3k1':
            add(im,cup,733,1160,h=240)
            add(im,mo[2],935,1430,h=420,angle=q)
            add(im,poses[p],234+384*t,1430+7*q,h=676,angle=q*1.6)
            fizz(im,f,10)
            if f<=6: im=wipe(im,((7-f)/6)**2,1)
        elif shot=='s3k2':
            if f<18: add(im,cup,345,1260,h=260)
            add(im,poses[p],598+8*q,1420+5*q,h=730,angle=q*2.7)
            fizz(im,f,12)
        elif shot=='s3k3':
            draw=ImageDraw.Draw(im)
            draw.rounded_rectangle((275,843,868,1405),radius=26,fill='#293328',outline=BRASS,width=8)
            draw.rounded_rectangle((360,1226,482,1332),radius=15,fill='#b29669')
            top=1260-round(420*min(t*1.4,1))
            draw.rounded_rectangle((579,top,728,1332),radius=15,fill='#e8a337',outline='#fff09e',width=7)
            add(im,poses[p],764+q*7,1350-240*t,h=351,angle=q*2)
        elif shot=='s3k4':
            add(im,cup,810,1221,h=140)
            if f<25: add(im,poses[p],480+q*4,1368,h=660,angle=q*1.8)
            add(im,car,610+max(0,f-18)*13,1460+5*q,w=950,angle=q)
            if f>=35:
                offset=(f-34)*290
                add(im,car,-530+offset,1640,w=1790,angle=-9)
        elif shot=='s4k1':
            add(im,empty,784-230*t,1435,w=779)
            add(im,poses[p],402+285*t,1450-84*math.sin(t*math.pi)+4*q,h=698,angle=q*2)
            add(im,ball,859-4*f,1435,w=85,h=85,angle=f*13)
            if f<=6: add(im,car,1500+f*240,1620,w=1790,angle=-9)
        elif shot=='s4k2':
            add(im,poses[p],365+138*t,1430+4*q,h=703,angle=q*2)
            u=max(0,(f-19)/21)
            d=round(124-72*u)
            add(im,ball,614+365*u,1432-445*u+7*q,w=d,h=d,angle=f*18)
        elif shot=='s4k3':
            add(im,poses[p],583+6*q,1437,h=735,angle=q*1.8)
            for i in range(6):
                d=65+i*3
                x=245+i*112+(f-20)*(-1)**i*(4+i) if f>20 else 245+112*i
                add(im,ball,x,1370+(i%3)*26,w=d,h=d,angle=f*(9+i))
        elif shot=='s4k4':
            add(im,empty,739,1452,w=832)
            add(im,poses[p],408+8*q,1419,h=606,angle=q*1.7)
            add(im,mo[2],938,1450,h=365,angle=q*2.5)
            if f>=12: add(im,cup,817,1240,h=164)
            if f>=23: add(im,cup,881,1247,h=149)
            if f>=35:
                d=(130,210,310,490,690,920)[f-35]
                add(im,ball,911,928+d/2,w=d,h=d,angle=f*10)
        elif shot=='s5k1':
            add(im,empty,205,1410,w=555)
            add(im,poses[p],537+109*t,1419+8*q,h=651,angle=q*2.5)
            for i in range(3):
                u=max(0,(f-(9+7*i))/20)
                add(im,ball,695+i*89+143*u,1388-i*35-317*u,w=83,h=83,angle=f*20+i*26)
            if f<=6:
                d=(920,680,480,310,190,115)[f-1]
                add(im,ball,911-12*f,927+d/2,w=d,h=d,angle=(f+39)*10)
        elif shot=='s5k2':
            draw=ImageDraw.Draw(im)
            draw.rounded_rectangle((100,810,558,1055),radius=17,fill='#21364b',
                                   outline=BRASS,width=8)
            value='6-0' if f>=21 else ('' if f<10 else '–   –')
            if value: text(im,value,(319,927),96)
            add(im,poses[p],764+19*q,1506,h=697,angle=q*2.3)
        elif shot=='s5k3':
            add(im,calendar,757,1370,h=626)
            for i in range(6):
                if f>=9+i*2:
                    v=f-9-i*2
                    add(im,paper,782-v*(11+i),963+v*(9+i),h=104,angle=v*8)
            add(im,poses[p],380+9*q,1410,h=615,angle=q*2.5)
        elif shot=='s5k4':
            add(im,poses[p],849-624*t,1424+7*q,w=792,angle=q)
            if f>=25: im=wipe(im,((f-24)/6)**2,-1)
        elif shot=='s6k1':
            add(im,mo[0],266+4*q,1446,h=480,angle=q*1.6)
            add(im,chair,754,1500,h=610)
            add(im,poses[p],635+93*t,1437-47*(p>0),h=(634,578,540)[p],angle=q*2)
            if f<=6: im=wipe(im,((7-f)/6)**2,-1)
        elif shot=='s6k2':
            add(im,chair,660,1521,h=1010)
            add(im,contract,532,1258,h=400)
            for i in range(5):
                if f>=11+4*i:
                    add(im,coins,549+i*53,1183-9*i,h=75+i*17)
            add(im,hand,868-2.7*f,1327+7*q,h=201,angle=q*2.7)
            if f>=27: add(im,stamp,672,907+7*(f-27),h=221,angle=q*3)
        elif shot=='s6k3':
            add(im,poses[p],337+390*min(t,.81),1439,h=677,angle=q*1.8)
            add(im,contract,250,1340,h=180)
            if f>=20: add(im,stamp,287,1009+7*(f-20),h=191,angle=q*3)
        elif shot=='s6k4':
            add(im,chair,410,1519,h=549)
            add(im,mo[2],872,1436,h=456,angle=q*1.4)
            add(im,poses[p],722-315*t,1430,h=653-143*(p>1),angle=q*2)
            if f<25: add(im,stamp,873,1018-9*f,h=161,angle=q*2.4)
        elif shot=='s7k1':
            add(im,chair,318,1511,h=518)
            add(im,mo[0],183+3*f,1450,h=424,angle=q*2)
            add(im,empty,746-88*t,1446,w=801)
            add(im,poses[p],537+44*t,1372-40*(p==2),h=623-82*(p==2),angle=q*2.1)
        elif shot=='s7k2':
            add(im,poses[p],104+901*t,1420-13*q,w=470,angle=q*3)
        elif shot=='s7k3':
            add(im,chair,634,1780,h=1100)
            add(im,poses[p],634+6*q,1513,w=730+4*f,angle=q*2.0)
        if label and shot != 's5k2':
            long=shot in ('s6k2','s7k3')
            panel(im,label,center=(530,769 if shot=='s6k2' else 660) if long else (296,717),
                  w=880 if long else 450,size=59 if long else 69)
        im.convert('RGB').save(out/f'f{f:04d}.png',compress_level=2)


if __name__ == '__main__':
    for s in sys.argv[1:]:
        render(s)
