"""Ranking-stairs character cels and independent illustrated prop actions."""
from pathlib import Path
import math
import sys
import runpy
from PIL import Image, ImageDraw, ImageOps

SRC = Path(__file__).parent
ART = SRC.parents[1] / '067'
PREV = runpy.run_path(str(SRC.parent/'010/opening.py'))
R, B, SIZE, add, trim, text = (PREV[x] for x in ('R','B','SIZE','add','trim','text'))
TUNE = {
 's1k1':(34,'foyer',670,470,1430), 's1k2':(45,'foyer',650,580,1440),
 's1k3':(34,'summit',0,0,0), 's2k1':(56,'foyer',672,620,1448),
 's2k2':(45,'foyer',632,338,1440),'s2k3':(56,'foyer',700,687,1446),
 's3k1':(45,'lower',664,571,1440),'s3k2':(45,'lower',627,714,1450),
 's3k3':(45,'lower',645,620,1455),'s4k1':(45,'middle',646,588,1450),
 's4k2':(34,'middle',634,397,1447),'s4k3':(45,'middle',641,522,1484),
 's5k1':(56,'middle',676,695,1454),'s5k2':(45,'middle',655,649,1459),
 's5k3':(56,'middle',668,620,1470),'s6k1':(34,'upper',640,626,1451),
 's6k2':(23,'upper',585,534,1446),'s6k3':(33,'upper',609,724,1444),
 's6k4':(34,'upper',631,629,1431),'s7k1':(56,'summit',640,640,1456),
 's7k2':(45,'summit',616,453,1454),'s7k3':(57,'middle',673,557,1470)
}
SIGNS={'s1k2':'Not the winner','s2k2':'73 goals','s3k1':'top ten',
       's3k2':'Pedri 9th','s3k3':'Mbappe 6th','s4k1':'Kane is 5th',
       's4k2':'finishing slump','s5k3':'Raphinha is fourth','s6k1':'5th to 3rd',
       's6k3':'Bellingham 2nd','s7k1':'Yamal number one','s7k2':'shot quality'}
MARKERS = {
 's1k1':(12,23),'s1k2':(13,25),'s2k1':(14,32),'s2k2':(12,32),'s2k3':(13,33),
 's3k1':(12,24),'s3k2':(13,28),'s3k3':(13,29),'s4k1':(12,26),'s4k2':(12,23),
 's4k3':(13,28),'s5k1':(15,35),'s5k2':(12,26),'s5k3':(15,34),
 's6k1':(12,23),'s6k2':(8,15),'s6k3':(11,23),'s6k4':(12,24),
 's7k1':(17,34),'s7k2':(14,29),'s7k3':(16,35)
}


def load(p):
    return Image.open(SRC/p).convert('RGBA')


def keyframes(p, n=3):
    art=load(p)
    bounds=[0]
    opacity=art.getchannel('A').point(lambda a: 255 if a>154 else 0)
    import numpy as np
    score=np.count_nonzero(np.asarray(opacity),axis=0)
    for i in range(1,n):
        pivot=round(art.width*i/n)
        window=art.width//(n*8)
        bounds.append(min(range(pivot-window,pivot+window+1),
                          key=lambda x:(int(score[x]),abs(x-pivot))))
    bounds.append(art.width)
    return [trim(art.crop((a,0,b,art.height))) for a,b in zip(bounds,bounds[1:])]


def tag(im,label,center,alpha=1.0,size=64):
    x,y=center
    w=max(250,min(793,round(len(label)*size*.63)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x-w//2,y-46,x+w//2,y+46),radius=12,fill='#382721',
                        outline='#d3a657',width=7)
    text(im,label,center,size)


def move(im,dx):
    if not dx: return im
    im=im.transform(SIZE,Image.Transform.AFFINE,
                    (1,abs(dx)*.001,-dx,0,1,0),B)
    if dx>0:
        im.paste(im.crop((dx,0,dx+2,1920)).resize((dx,1920)),(0,0))
    else:
        d=abs(dx)
        im.paste(im.crop((1078-d,0,1080-d,1920)).resize((d,1920)),(1080-d,0))
    return im


def pose_position(s,f,u,x,foot):
    if s=='s1k1': return (x+u*219,foot-30*u)
    if s=='s3k1': return (x-140+u*247,foot-u*160)
    if s=='s5k1': return (x-286+min(u,.58)*460,foot-20*math.sin(math.pi*u))
    if s=='s6k1': return (x-170+228*u,foot-105*math.sin(math.pi*u))
    if s=='s7k1': return (x-100+min(u,.64)*200,foot-12*u)
    return (x,foot)


def render(sid):
    n,venue,height,center,bottom=TUNE[sid]
    plate=ImageOps.fit(load('shared/'+venue+'.png'),SIZE,R)
    ball=trim(load('../079/s1k2/ball.png'))
    award=trim(load('shared/ball.png')) if sid in ('s3k3','s4k1','s7k3') else None
    net=trim(load('shared/net.png')) if sid in ('s2k2','s4k2','s7k2') else None
    books=keyframes('shared/book.png') if sid in ('s1k3','s6k4','s7k1','s7k3') else None
    corrected=sid+'/poses-corrected.png'
    poses=keyframes(corrected if (SRC/corrected).exists() else sid+'/poses.png') if sid in MARKERS else []
    dest=SRC/sid/'review-frames'
    dest.mkdir(parents=True,exist_ok=True)
    for f in range(1,n+1):
        u=(f-1)/(n-1)
        q=math.sin(f*.39)
        p=sum(f>=i for i in MARKERS.get(sid,()))
        im=plate.copy()
        if sid in ('s2k2','s4k2','s7k2'):
            goal_x={'s2k2':740,'s4k2':778,'s7k2':804}[sid]
            add(im,net,goal_x,1420,w=450,angle=q*(1 if u>.61 else 0))
        if sid=='s2k2':
            for j in range(11):
                step=(f-j*3)
                if step<0: continue
                v=min(1,step/20)
                d=round(58-19*v)
                add(im,ball,365+364*v+(j%4)*19,1295-152*math.sin(math.pi*v)+(j%3)*29,
                    w=d,h=d,angle=10*step)
        if sid in ('s4k2','s7k2'):
            if sid=='s4k2':
                v=max(0,(f-12)/12)
                bx=514+259*(v if v<=1 else max(0,2-v))
                by=1380-77*math.sin(v*math.pi)+4*q
            else:
                v=max(0,(f-15)/30)
                bx=540+281*v
                by=1411-236*v-90*math.sin(math.pi*v)+3*q
            d=round(70-11*min(1,v))
            add(im,ball,bx,by,w=d,h=d,angle=f*22)
        if sid in ('s4k3','s6k1','s5k1'):
            if sid=='s4k3':
                add(im,ball,345,1420+5*q,w=77,h=77,angle=f*6)
            else:
                for j in range(5):
                    dt=max(0,f-25-j*2) if sid=='s5k1' else f
                    bx=(677+29*j+(-1)**j*dt*(2+j))
                    add(im,ball,bx,1364+j*16+2*q,w=68,h=68,angle=dt*18)
        if sid=='s1k3':
            add(im,books[sum(f>=x for x in (11,23))],744+4*q,1009,h=143,angle=q*4)
        if sid in ('s3k2','s3k3','s6k3') and f>=13:
            small={'s3k2':'Pedri 9','s3k3':'Mbappe 6','s6k3':'Bellingham 2'}[sid]
            tag(im,small,(605+round(131*max(0,(24-f)/11)),1120+round(4*q)),size=57)
        if poses:
            x,y=pose_position(sid,f,u,center,bottom)
            add(im,poses[p],x+5*q,y+5*q,h=round(height+8*q+12*u),angle=1.55*q)
        if sid=='s6k2' and f>=8:
            add(im,ball,711+7*q,895+14*math.sin(f*.31),w=104,h=104,angle=f*24)
        if sid=='s7k1' and f<17:
            add(im,books[0],702+4*q,1310,h=167,angle=q*1.6)
        if sid=='s7k3':
            if f<35:
                draw=ImageDraw.Draw(im)
                px=698+round(15*q)
                by=742+12*f
                draw.line((px,631,px-30,by),fill='#6e142c',width=14)
                add(im,books[0],px-30,by+83,h=93,angle=q*3)
            else:
                add(im,award,352,1390,h=215)
        if sid in SIGNS:
            label=SIGNS[sid]
            tag(im,label,(max(288, min(420, len(label)*19+76)),694),size=61 if len(label)>13 else 67)
        if sid=='s1k3' and f>=n-5 or sid=='s2k1' and f<=6:
            i=f-(n-5) if sid=='s1k3' else 5+f
            d=(110,180,310,540,860,1390,1390,860,540,310,180,110)[i]
            add(im,ball,969-78*i,1037+d/2,w=d,h=d,angle=19*i)
        if sid=='s2k3' and f>=n-5 or sid=='s3k1' and f<=6:
            im=move(im,round(210*((f-n+6)/6 if sid=='s2k3' else (7-f)/6)**2))
        if sid=='s3k3' and f>=n-5 or sid=='s4k1' and f<=6:
            i=f-n+5 if sid=='s3k3' else 5+f
            add(im,award,-1330+i*248,1740,h=1670,angle=-12)
        if sid=='s4k3' and f>=n-5 or sid=='s5k1' and f<=6:
            power=(f-n+6)/6 if sid=='s4k3' else (7-f)/6
            scale=1+2.3*power**2
            im=im.transform(SIZE,Image.Transform.AFFINE,(1/scale,0,550-550/scale,0,1/scale,970-970/scale),B)
        if sid=='s5k3' and f>=n-5 or sid=='s6k1' and f<=6:
            im=move(im,-round(210*((f-n+6)/6 if sid=='s5k3' else (7-f)/6)**2))
        if sid=='s6k4' and f>=n-5 or sid=='s7k1' and f<=6:
            level=(f-n+6) if sid=='s6k4' else 7-f
            add(im,books[0],688,1302,h=118+12*level,angle=0)
        im.convert('RGB').save(dest/f'f{f:04d}.png',compress_level=2)


if __name__=='__main__':
    for s in sys.argv[1:]: render(s)
