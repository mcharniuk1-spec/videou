"""Cardiff comeback. Layered poses and separate score, tactics and ball actions."""
import json
import math
from pathlib import Path
import runpy
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps

SRC=Path(__file__).parent
ART=SRC.parents[1]
PLAN=json.loads((ART.parent/'plan.json').read_text())['074']
COUNTS={s['id']:s['frames'] for scene in PLAN['scenes'] for s in scene['shots']}
P=runpy.run_path(str(SRC.parent/'010/opening.py'))
R,B,SIZE,add,trim,text=(P[k] for k in ('R','B','SIZE','add','trim','text'))
DATA={
 's1k1':('score',3,('hands',420,796,1308),'3-0'),
 's1k2':('score',3,('gwil',575,784,1449),'3-3'),
 's1k3':('touch',3,('parker',685,628,1450),'Welcome'),
 's2k1':('score',3,('hands',365,789,1290),''),
 's2k2':('touch',3,('parker',713,540,1450),'First game'),
 's2k3':('touch',3,('hands',455,779,1450),'Straight back up'),
 's3k1':('field',5,('moylan',680,626,1450),'Moylan'),
 's3k2':('field',5,('moylan',645,683,1445),''),
 's3k3':('field',5,('moylan',689,614,1450),'Hat-trick'),
 's4k1':('room',3,('parker',687,615,1450),'Half-time'),
 's4k2':('room',3,('hands',452,789,1445),'Changes'),
 's4k3':('field',5,('mukasa',673,619,1450),'Mukasa'),
 's5k1':('field',3,('moylan',706,500,1450),''),
 's5k2':('field',5,('engels',650,667,1450),'Engels'),
 's5k3':('score',3,('gwil',580,792,1425),'3-2'),
 's6k1':('field',5,('bowen',685,625,1450),'Bowen'),
 's6k2':('field',6,('kilman',688,655,1448),'Kilman'),
 's6k3':('score',3,('gwil',585,774,1450),'3-3'),
 's7k1':('touch',3,('parker',676,578,1450),'Eighth'),
 's7k2':('touch',3,('duo',675,563,1450),'Unbeaten: one game'),
 's7k3':('touch',3,('parker',676,510,1450),'Welcome')
}
FOOTBALL=('s3k1','s3k2','s3k3','s4k3','s5k2','s6k1','s6k2')


def load(name):
    return Image.open(SRC/name).convert('RGBA')


def atlas(im,n):
    scores=np.count_nonzero(np.asarray(im.getchannel('A'))>170,axis=0)
    cuts=[0]
    for i in range(1,n):
        pivot=round(im.width*i/n)
        win=im.width//(n*8)
        cuts.append(min(range(pivot-win,pivot+win+1),key=lambda j:(scores[j],abs(j-pivot))))
    cuts.append(im.width)
    return [trim(im.crop((a,0,b,im.height))) for a,b in zip(cuts,cuts[1:])]


def tag(im,label,point,size=68):
    x,y=point
    width=max(242, min(786, round(len(label)*size*.62)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x-width//2,y-48,x+width//2,y+48),radius=15,fill='#203553',
                        outline='#d0b181',width=7)
    text(im,label,(x,y),size)


def num(im,value,center,size):
    d=ImageDraw.Draw(im)
    x,y=center
    w,h=size
    d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),radius=max(7,w//12),
                        fill='#f4ddaa',outline='#32343b',width=max(3,w//23))
    text(im,str(value),(x,y),round(h*.70))


def scoreboard(im,board,state,x,y,width=720,flip=0,card=None):
    height=round(board.height*width/board.width)
    add(im,board,x,y+height/2,w=width)
    for i,k in enumerate(state):
        cx=x+round((i-.5)*width*.36)
        if flip > 0 and i==1 and card is not None:
            ch=round(height*.62)
            cw=round(width*.22*(.2+.8*abs(math.cos(flip*math.pi))))
            add(im,card,cx,y+ch/2,w=cw,h=ch,angle=12*math.sin(math.pi*flip))
        else:
            num(im,k,(cx,y+round(height*.035)),(round(width*.22),round(height*.62)))


def tactics(im,board,x,bottom,delta,angle=0):
    add(im,board,x,bottom,w=659,angle=angle)
    mx=x-12+round(10*math.sin(delta*math.pi))
    my=round(bottom-93-330*delta)
    d=ImageDraw.Draw(im)
    d.ellipse((mx-24,my-14,mx+24,my+14),fill='#912445',outline='#2d2130',width=5)
    d.line((mx-11,my-7,mx+4,my-10),fill='#eb9aa5',width=4)


def pull(im,dx):
    if not dx: return im
    im=im.transform(SIZE,Image.Transform.AFFINE,(1,dx*.001,-dx,0,1,0),B)
    if dx>0:
        im.paste(im.crop((dx,0,dx+2,1920)).resize((dx,1920)),(0,0))
    else:
        d=abs(dx)
        im.paste(im.crop((1078-d,0,1080-d,1920)).resize((d,1920)),(1080-d,0))
    return im


def render(sid):
    n=COUNTS[sid]
    venue,numposes,(role,height,center,bottom),label=DATA[sid]
    scene_file='room-clean' if venue=='room' else venue
    plate=ImageOps.fit(load('shared/'+scene_file+'.png'),SIZE,R)
    poses=atlas(load(sid+'/poses.png'),numposes)
    ball=trim(load('../079/s1k2/ball.png'))
    board=trim(load('shared/board.png')) if sid in ('s1k1','s1k2','s2k1','s3k1','s3k2','s3k3','s4k3','s5k3','s6k3','s7k3') else None
    scheme=trim(load('shared/tactics.png')) if sid in ('s2k3','s3k3','s4k1','s4k2','s7k1') else None
    cards=atlas(load('shared/readout.png'),3) if sid in ('s1k1','s1k2','s2k1','s5k3','s6k3','s7k1') else None
    gwil=atlas(load('s1k2/poses.png'),3)[1] if sid in ('s7k3','s3k2') else None
    dest=SRC/sid/'review-frames'
    dest.mkdir(parents=True,exist_ok=True)
    for f in range(1,n+1):
        u=(f-1)/(n-1)
        q=math.sin(f*.42)
        k=min(numposes-1,int((f-1)*numposes/n))
        im=plate.copy()
        cx,foot=center,bottom
        if sid in ('s1k1','s1k2','s2k1','s5k3','s6k3'):
            trigger={'s1k1':27,'s1k2':1,'s2k1':26,'s5k3':28,'s6k3':24}[sid]
            scores={'s1k1':((3,0),(3,3)),'s1k2':((3,3),(3,3)),
                    's2k1':((3,3),(0,0)),'s5k3':((3,1),(3,2)),'s6k3':((3,2),(3,3))}[sid]
            turn=0 if sid=='s1k2' else max(0,1-abs(f-trigger)/7)
            scoreboard(im,board,scores[f>=trigger],503,1004,width=744,
                       flip=turn,card=cards[min(2,round(turn*2))])
        elif sid=='s7k3':
            scoreboard(im,board,(3,3),684,790,width=495)
            add(im,gwil,899,1130,h=323,angle=2*q)
        elif sid in ('s3k1','s3k2','s3k3','s4k3') and f>n//2:
            score={'s3k1':(1,0),'s3k2':(2,0),'s3k3':(3,0),'s4k3':(3,1)}[sid]
            scoreboard(im,board,score,799,815,width=405)
            if gwil: add(im,gwil,924,896,h=246,angle=2*q)
        if sid in ('s2k3','s4k2'):
            tactics(im,scheme,535,1407,u,angle=q*.35)
        if sid in FOOTBALL or sid=='s2k2' or sid=='s7k3':
            cx += (104*u if sid not in ('s6k1','s7k3') else -191*u)
        if sid=='s6k2':
            foot-=180*math.sin(math.pi*u)
        if sid=='s5k1':
            cx=505+28*u
        if sid=='s1k3':
            draw=ImageDraw.Draw(im)
            draw.ellipse((776+round(5*q),1046+round(114*u),805+round(5*q),1075+round(114*u)),
                         fill='#a23a53',outline='#4a263c',width=3)
        if sid=='s7k2':
            if f>=10:tag(im,'Unbeaten',(343,1085),size=55)
            if f>=28:tag(im,'1 game',(789,1085),size=57)
        add(im,poses[k],cx+6*q,foot+4*q,h=round(height+11*q+8*u),angle=1.6*q)
        if sid in FOOTBALL:
            v=max(0,(f-(n*.4))/(n*.6))
            d=round(84-49*min(1,v))
            if sid=='s6k1':
                x,y=655-522*v,1395-648*v-155*math.sin(v*math.pi)
            elif sid=='s6k2':
                x,y=473+395*u,1095-280*math.sin(math.pi*u)-176*u
            else:
                x,y=707-513*v,1403-301*v-75*math.sin(v*math.pi)
            add(im,ball,x,y,w=d,h=d,angle=f*22)
        if label:
            tag(im,label,(468 if len(label)>13 else 321,675),size=64 if len(label)>13 else 70)
        if sid=='s1k3' and f>=n-5 or sid=='s2k1' and f<=6:
            i=f-n+5 if sid=='s1k3' else 5+f
            d=(100,180,320,570,900,1440,1440,900,570,320,180,100)[i]
            add(im,ball,1014-86*i,1015+d/2,w=d,h=d,angle=18*i)
        if sid=='s2k3' and f>=n-5 or sid=='s3k1' and f<=6:
            im=pull(im, round(210*((f-n+6)/6 if sid=='s2k3' else (7-f)/6)**2))
        if sid=='s3k3' and f>=n-5 or sid=='s4k1' and f<=6:
            i=f-n+5 if sid=='s3k3' else 5+f
            add(im,scheme,-1190+i*255,1705,w=1300,h=1265,angle=-26)
        if sid=='s4k3' and f>=n-5 or sid=='s5k1' and f<=6:
            factor=(f-n+6)/6 if sid=='s4k3' else (7-f)/6
            scale=1+3.1*factor**2
            im=im.transform(SIZE,Image.Transform.AFFINE,(1/scale,0,540-540/scale,0,1/scale,956-956/scale),B)
        if sid=='s5k3' and f>=n-5 or sid=='s6k1' and f<=6:
            im=pull(im,-round(210*((f-n+6)/6 if sid=='s5k3' else (7-f)/6)**2))
        if sid=='s6k3' and f>=n-5 or sid=='s7k1' and f<=6:
            fact=(f-n+6)/6 if sid=='s6k3' else (7-f)/6
            add(im,cards[0],801,1075,h=round(120+fact*130),angle=q)
        im.convert('RGB').save(dest/f'f{f:04d}.png',compress_level=2)


if __name__=='__main__':
    for s in sys.argv[1:]:render(s)
