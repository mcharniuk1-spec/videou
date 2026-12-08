"""Deterministic vector art for v3. Design coordinates are half-size."""
import math
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
INK='#211d29'; WHITE='#fff8e4'; YELLOW='#ffd92c'; SHADOW='#efb82a'
@lru_cache
def font(n):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',n)
class Art:
    def __init__(self,color):self.im=Image.new('RGB',(540,960),color);self.d=ImageDraw.Draw(self.im)
    def box(self,b,c,r=10,w=2):self.d.rounded_rectangle(b,r,fill=c,outline=INK if w else None,width=max(1,w))
    def oval(self,x,y,rx,ry,c,w=2):self.d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c,outline=INK if w else None,width=max(1,w))
    def line(self,p,c=INK,w=2):self.d.line(p,fill=c,width=w,joint='curve')
    def shape(self,p,c,w=2):
        self.d.polygon(p,fill=c)
        if w:self.line(p+[p[0]],INK,w)
    def txt(self,x,y,s,n,color=WHITE,ink=2,maxw=420):
        while n>10 and font(n).getlength(s)>maxw:n-=1
        self.d.text((x+1,y+2),s,font=font(n),anchor='mm',fill=INK,stroke_width=ink,stroke_fill=INK)
        self.d.text((x,y),s,font=font(n),anchor='mm',fill=color,stroke_width=ink,stroke_fill=INK)
    def finish(self):return self.im.resize((1080,1920),Image.Resampling.LANCZOS)
def clamp(t):return max(0,min(1,t))
def ease(t):t=clamp(t);return t*t*(3-2*t)
def kf(f,points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if f<=b:return x+(y-x)*ease((f-a)/(b-a))
    return points[-1][1]
def tube(a,p,n,c):
    a.line(p,INK,n+3);a.line(p,c,n)
    for x,y in p:a.oval(x,y,n/2,n/2,c,0)
def person(a,x,y,h,kit,hair,cut=0,expr=0,f=0,gesture=0,view=0,number=None):
    breath=1+.016*math.sin(f*.41)
    def p(i,j):return (x+i*h,y+j*h*breath)
    def el(i,j,r,k,c,w=2):
        u,v=p(i,j);a.oval(u,v,r*h,k*h,c,w)
    def sh(pts,c,w=2):a.shape([p(*pt) for pt in pts],c,w)
    def ln(pts,c=INK,w=2):a.line([p(*pt) for pt in pts],c,w)
    el(0,.01,.23,.033,'#678278',0)
    for side in (-1,1):
        tube(a,[p(side*.09,-.30),p(side*.12,-.17),p(side*.15,-.051)],max(3,int(h*.068)),'#46546b')
        el(side*.15+.028,-.028,.072,.036,WHITE)
    sh([(-.17,-.55),(-.11,-.62),(.11,-.62),(.17,-.55),(.198,-.29),(-.18,-.29)],kit)
    sh([(-.164,-.53),(-.12,-.45),(-.09,-.34),(.18,-.31),(.19,-.293),(-.17,-.293)],'#533b60',0)
    ln([(-.069,-.601),(0,-.565),(.069,-.601)],WHITE,3)
    if number:
        u,v=p(0,-.446);a.txt(u,v,str(number),max(10,int(h*.13)),maxw=h*.20)
    hand=(.25+.07*gesture,-.42-.16*gesture)
    for side in (-1,1):
        target=hand if side==1 else (-.22,-.37)
        tube(a,[p(side*.15,-.54),p(side*.212,-.47),p(*target)],max(3,int(h*.06)),kit)
        for k in (-1,0,1):el(target[0]+k*.015,target[1]+.010,.012,.020,YELLOW)
        el(target[0]-.025,target[1]-.016,.014,.016,YELLOW)
    for s in (-1,1):el(s*.169,-.782,.046,.048,YELLOW)
    el(0,-.784,.18,.172,YELLOW)
    sh([(-.174,-.792),(-.159,-.708),(-.093,-.64),(.063,-.637),(.074,-.645),(-.08,-.657),(-.128,-.722)],SHADOW,0)
    flutter=.013*math.sin(f*.55)
    if cut%4==0:
        sh([(-.174,-.826),(-.163,-.925),(-.095,-.96),(-.017,-.974-flutter),(.08,-.956),(.15,-.926),(.176,-.846),(.078,-.881),(-.04,-.904)],hair)
    elif cut%4==1:
        sh([(-.177,-.822),(-.161,-.927),(-.141,-.960),(-.088,-.947),(-.041,-.984-flutter),(.004,-.962),(.067,-.988),(.104,-.960),(.151,-.945),(.176,-.838),(.087,-.875),(-.06,-.869)],hair)
    elif cut%4==2:
        for i in range(7):
            el(-.142+i*.047,-.918+(i%2)*.020,.050,.053,hair)
    else:
        el(0,-.908,.177,.064,hair);ln([(-.16,-.87),(.17,-.87)],kit,4)
    if cut in (3,5,7):
        sh([(-.157,-.737),(-.13,-.669),(-.065,-.617),(.054,-.62),(.139,-.651),(.16,-.738),(.098,-.693),(-.076,-.691)],hair,0)
    vx=.036*view
    for side in (-1,1):
        u=side*.067+vx
        if f and f%31 in (23,24):ln([(u-.04,-.788),(u+.037,-.788)],INK,3)
        else:
            el(u,-.789,.049,.051 if expr==1 else .043,WHITE)
            el(u+.016+math.sin(f*.23)*.008,-.791,.015,.022,INK,0)
        ln([(u-.037,-.85),(u,-.858-.012*expr),(u+.036,-.847)],INK,2)
    el(.01+vx,-.751,.028,.021,YELLOW)
    if expr==1 or gesture>.78:el(.01+vx,-.690,.034,.038,INK)
    else:ln([(-.048+vx,-.706),(-.014+vx,-.687),(.035+vx,-.689),(.074+vx,-.717)],INK,3)
    return p(*hand)
def icon(a,k,x,y,r,f=0):
    gold='#ffd353';red='#ee765d';blue='#6daec3';green='#6aba90'
    def p(u,v):return x+u*r,y+v*r
    def line(pts,c=INK,w=3):a.line([p(*q) for q in pts],c,w)
    def poly(pts,c):a.shape([p(*q) for q in pts],c)
    def box(q,c):a.box((*p(*q[:2]),*p(*q[2:])),c,max(4,int(r*.13)))
    def el(u,v,s,t,c,w=2):a.oval(*p(u,v),r*s,r*t,c,w)
    if k=='ball':
        el(0,0,.92,.92,WHITE)
        pts=[(math.cos(j*math.tau/5+f*.08)*.33,math.sin(j*math.tau/5+f*.08)*.33) for j in range(5)]
        poly(pts,INK)
        for u,v in pts:line([(u,v),(u*2.7,v*2.7)],INK,3)
    elif k=='net':
        box((-.98,-.65,.98,.70),green)
        for j in [-.63,-.31,0,.31,.63]:line([(j,-.61),(j,.66)],WHITE)
        for j in [-.29,.04,.37]:line([(-.96,j),(.96,j)],WHITE)
        line([(-.98,.70),(-.98,-.65),(.98,-.65),(.98,.70)],INK,7)
        line([(-.98,.70),(-.98,-.65),(.98,-.65),(.98,.70)],WHITE,4)
    elif k=='cup':
        el(-.56,-.39,.31,.34,gold);el(.56,-.39,.31,.34,gold)
        poly([(-.65,-.67),(.65,-.67),(.39,.03),(.13,.25),(.13,.49),(.51,.55),(.52,.75),(-.53,.75),(-.53,.56),(-.13,.49),(-.13,.25),(-.38,.03)],gold)
        line([(-.42,-.50),(-.26,-.12)],WHITE,5)
    elif k in ('clipboard','tag','card','score','screen'):
        if k=='clipboard':
            box((-.65,-.87,.65,.87),'#bd7753');box((-.52,-.65,.52,.71),WHITE);box((-.26,-.95,.26,-.67),gold)
            for i in (-.37,-.08,.22,.48):line([(-.35,i),(.34,i)],blue)
        elif k in ('score','screen'):
            box((-.97,-.66,.97,.66),INK);box((-.82,-.50,.82,.39),blue)
            if k=='score':
                for i in (-.36,.36):box((i-.23,-.27,i+.23,.23),gold)
            else:
                poly([(-.45,-.29),(.47,-.29),(.23,.23),(-.24,.23)],green)
        else:
            box((-.61,-.84,.62,.86),gold if k=='card' else red);el(.32,-.53,.10,.10,WHITE)
    elif k in ('door','ladder','bench'):
        if k=='door':
            box((-.57,-.95,.57,.95),'#a16c59');box((-.43,-.78,.41,.81),'#ca8d65');el(.26,.09,.08,.08,gold)
        elif k=='ladder':
            for j in (-.46,.46):line([(j,-.86),(j,.91)],INK,10)
            for v in [-.67,-.31,.04,.39,.71]:line([(-.43,v),(.43,v)],gold,8)
        else:
            box((-.92,-.42,.91,.15),gold);line([(-.61,.14),(-.65,.75)],INK,7);line([(.61,.14),(.65,.75)],INK,7)
    elif k in ('boot','shirt'):
        if k=='shirt':poly([(-.90,-.55),(-.45,-.76),(-.22,-.74),(0,-.53),(.22,-.74),(.45,-.76),(.90,-.55),(.66,-.13),(.44,-.23),(.44,.77),(-.44,.77),(-.44,-.23),(-.66,-.13)],blue)
        else:
            poly([(-.69,-.74),(.05,-.65),(.19,-.16),(.74,-.05),(.91,.21),(.79,.52),(-.65,.56)],red)
            for j in (-.34,-.14,.06):line([(j,-.28),(j+.13,-.17)],WHITE)
            for j in (-.45,.02,.50):line([(j,.48),(j,.66)],INK,6)
    elif k in ('clock','globe'):
        el(0,0,.84,.84,blue if k=='globe' else WHITE)
        if k=='clock':
            box((-.22,-1.03,.22,-.76),gold);theta=f*.17-1.6
            line([(0,0),(.54*math.cos(theta),.54*math.sin(theta))],red,6)
            line([(0,0),(-.32,.19)],INK,5)
        else:
            el(0,0,.42,.79,blue);line([(-.82,0),(.82,0)],WHITE)
            poly([(-.63,-.35),(-.18,-.56),(.16,-.33),(-.11,.02),(.06,.32),(-.41,.63)],green)
    elif k=='coffee':
        el(.62,-.13,.36,.33,gold);poly([(-.69,-.44),(.62,-.44),(.43,.58),(-.51,.58)],WHITE);el(-.04,-.43,.64,.20,'#8e5747')
    elif k=='whistle':
        el(-.29,.17,.54,.50,blue);box((-.22,-.35,.90,.17),gold);el(-.35,.20,.16,.17,INK)
    elif k=='horseshoe':
        el(0,-.04,.76,.83,INK);el(0,-.04,.69,.76,gold);el(0,-.07,.38,.50,WHITE);a.d.rectangle((*p(-.36,-.86),*p(.35,-.28)),fill=WHITE)
    else:icon(a,'ball',x,y,r,f)

def burst(a,x,y,rx,ry,fill,num=18):
    a.shape([(x+math.cos(i*math.tau/(num*2))*rx*(1 if i%2==0 else .85),
              y+math.sin(i*math.tau/(num*2))*ry*(1 if i%2==0 else .85)) for i in range(num*2)],fill,3)
def wrap(s,width=18):
    lines=['']
    for w in s.split():
        if lines[-1] and len(lines[-1])+len(w)+1>width:lines.append('')
        lines[-1]=(lines[-1]+' '+w).strip()
    return lines
