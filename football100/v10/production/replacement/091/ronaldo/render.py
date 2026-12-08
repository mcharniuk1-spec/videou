"""Belém archival short with independently licensed source audio and labelled comic inserts."""

import json
from functools import lru_cache
import math
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
COMMON = runpy.run_path(str(HERE.parent/'render.py'))
OVER, SHADE, MARK, WORD, LABEL = (COMMON[k] for k in ('OVER','SHADE','MARK','WORD','LABEL'))
text, footer = COMMON['text'], COMMON['footer']
INK, GOLD, PAPER, RED, CYAN = '#0c1a31', '#f8bf3e', '#fffdeb', '#f45f61', '#95e3e1'
SIZE = 1080,1920
ART = {'awards','winner','debt'}


@lru_cache(maxsize=30)
def asset(path):
    with Image.open(HERE/path) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


@lru_cache(maxsize=6)
def ground(size, kind='stadium'):
    im=ImageOps.fit(asset(f'art/{kind}.png'),size,Image.Resampling.LANCZOS)
    OVER(im,SHADE(size,238,248,37 if kind=='pitch' else 92),(0,0))
    return im


@lru_cache(maxsize=30)
def portrait(name, size):
    im=asset(f'media/{name}.jpg')
    choices = {
        'ronaldo':(292,33,547,371),
        'cavaco':(369,30,748,412),
        'palace':(104,24,752,453)
    }
    return ImageOps.fit(im.crop(choices[name]),size,Image.Resampling.LANCZOS,centering=(.5,.20))


def tile(im,name,x,y,w,h,scale,border):
    px=portrait(name,(w,h)).copy()
    OVER(px,SHADE((w,h),0,240,0),(0,0))
    OVER(im,px,(x,y))
    d=ImageDraw.Draw(im)
    s=lambda a:round(a*scale)
    d.rectangle((x,y,x+w,y+h),outline=border,width=s(4))
    titles={'ronaldo':'CRISTIANO RONALDO','cavaco':'CAVACO SILVA','palace':'CEREMONY AT BELÉM'}
    text(d,x+s(14),y+h-s(86),titles[name],s(29),PAPER,w-s(30),True)
    text(d,x+s(14),y+h-s(43),'20 JAN 2014  /  LUSA FRAME',s(23),border,w-s(30),True)


def poster(scale):
    s=lambda n:round(n*scale)
    im=ground((s(1080),s(1920))).copy()
    d=ImageDraw.Draw(im)
    MARK(im,s(53),s(162),s(78),s(32))
    text(d,s(55),s(251),'CRISTIANO RONALDO  /  JANUARY 2014',s(35),CYAN,s(900),True)
    text(d,s(51),s(320),'2 HONOURS.',s(115),PAPER,s(916))
    text(d,s(51),s(458),'7 DAYS.',s(135),GOLD,s(916))
    tile(im,'ronaldo',s(54),s(631),s(487),s(686),scale,GOLD)
    tile(im,'cavaco',s(563),s(631),s(390),s(325),scale,CYAN)
    tile(im,'palace',s(563),s(971),s(390),s(346),scale,CYAN)
    d.rounded_rectangle((s(55),s(1363),s(955),s(1496)),s(7),fill=INK,outline=GOLD,width=s(4))
    text(d,s(72),s(1383),'HE STILL WANTED THE WORLD CUP.',s(42),PAPER,s(850))
    text(d,s(72),s(1450),'13 JAN BALLON D’OR  /  20 JAN BELÉM',s(25),CYAN,s(854),True)
    return im.convert('RGB')


@lru_cache(maxsize=1)
def cover():
    return poster(1)


def layout(label,t,art='stadium',when='BELÉM  /  20 JAN 2014'):
    im=ground(SIZE,art).copy()
    d=ImageDraw.Draw(im)
    MARK(im,52,159,70,31)
    text(d,54,242,when,37,CYAN,936,True)
    LABEL(d,54,308,label,PAPER,INK,30)
    d.line((54,391,952,391),fill='#587282',width=2)
    d.line((54,391,54+round(898*min(t/48.3,1)),391),fill=GOLD,width=5)
    return im,d


def motion_frame(source, source_config, beat,t,label):
    im,d=layout('REAL CEREMONY FOOTAGE  /  AGÊNCIA LUSA',t)
    x,y,w,h=source_config['box']
    d.rectangle((x-3,y-3,x+w+3,y+h+3),outline=CYAN,width=3)
    OVER(im,source,(x,y))
    LABEL(d,55,515,label,GOLD,INK,31)
    text(d,55,1196,'AGÊNCIA LUSA  /  CC BY 3.0',31,CYAN,920,True)
    if label.startswith('BELÉM INSIGNIA'):
        beat={'headline':'THE BELÉM INSIGNIA.','detail':'PORTUGUESE NATIONAL HONOUR  /  20 JAN 2014'}
    elif 'ORIGINAL PORTUGUESE' in label:
        beat={'headline':'“THAT WOULD BE A DREAM.”','detail':'RONALDO  /  TRANSLATED FROM PORTUGUESE'}
    footer(d,beat)
    return im


def document(kind,beat,t):
    if kind=='cover':
        return cover().convert('RGBA')
    assert kind=='table'
    im,d=layout('GROUP G  /  FINAL TABLE EXTRACT',t,'pitch','BRAZIL  /  26 JUN 2014')
    d.rounded_rectangle((54,488,957,1172),9,fill=INK,outline=CYAN,width=4)
    for x,label in ((77,'TEAM'),(589,'POINTS'),(766,'GOAL DIFF.')):
        text(d,x,525,label,38,CYAN,173,True)
    for i,(team,pts,gd,color) in enumerate((
        ('UNITED STATES','4','0',PAPER),('PORTUGAL','4','−3',GOLD)
    )):
        y=647+i*195
        d.line((75,y-28,933,y-28),fill='#3d5f73',width=3)
        text(d,75,y,team,48,color,474)
        text(d,612,y,pts,72,color,120)
        text(d,791,y,gd,72,color,143)
    text(d,76,1080,'USA ADVANCED  /  PORTUGAL ELIMINATED',37,CYAN,845,True)
    footer(d,beat)
    return im


def extract():
    mappings={'ronaldo-field':('ready','strike','follow'),'ronaldo-suit':('suit',),
              'awards':('golden-ball','insignia'),'ball':('ball',)}
    crop_path=HERE/'art/sprite-crops.json'
    boxes=json.loads(crop_path.read_text()) if crop_path.exists() else {}
    for key,names in mappings.items():
        sheet=asset(f'art/{key}.png')
        for n,name in enumerate(names):
            split=(round(sheet.width*n/len(names)),0,round(sheet.width*(n+1)/len(names)),sheet.height)
            box=boxes.get(name,{}).get('box',split)
            suppress=boxes.get(name,{}).get('erase',[])
            raw=sheet.copy()
            alpha=raw.getchannel('A')
            for region in suppress:
                ImageDraw.Draw(alpha).rectangle(region,fill=0)
            raw.putalpha(alpha)
            raw=raw.crop(box)
            alpha=raw.getchannel('A').point(lambda a: 0 if a<32 else min(255,round((a-32)*255/223)))
            raw.putalpha(alpha)
            raw.crop(alpha.getbbox()).save(HERE/'art/sprites'/f'{name}.png')


@lru_cache(maxsize=90)
def sprite(name,h):
    im=asset(f'art/sprites/{name}.png')
    return im.resize((round(h*im.width/im.height),h),Image.Resampling.BICUBIC)


def pose(canvas,name,h,x,y,angle=0):
    im=sprite(name,h)
    if angle:
        im=im.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    OVER(canvas,im,(x-im.width/2,y-im.height/2))


def scene(kind,beat,p,t):
    im,d=layout('AI ILLUSTRATION  /  ANALYSIS',t,
                'stadium' if kind=='awards' else 'pitch',
                'AWARD PRESENTATION  /  13 JAN 2014' if kind=='awards' else 'BRAZIL  /  JUNE 2014')
    if kind=='awards':
        LABEL(d,53,446,'SECOND BALLON D’OR',GOLD,INK,33)
        pose(im,'suit',512,253,986-22*p)
        pose(im,'golden-ball',449,695,937-round(52*math.sin(math.pi*p)))
        text(d,561,1190,'2008  /  2013',47,GOLD,379)
        if p>.36:
            text(d,54,1196,'MESSI / RIBÉRY',32,CYAN,427,True)
    elif kind=='winner':
        LABEL(d,53,446,'80 MIN  /  PORTUGAL v GHANA',GOLD,INK,33)
        name='ready' if p<.29 else 'strike' if p<.61 else 'follow'
        pose(im,name,478,280+108*p,999-32*math.sin(math.pi*p))
        k=max(0,min(1,(p-.27)/.65))
        path=((377,1119),(533,962),(706,951),(945,974))
        arc=[COMMON['BASE']['CURVE'](path,max(0,k-n*.036)) for n in range(10,-1,-1)]
        d.line(arc,fill=GOLD,width=7)
        bx,by=arc[-1]
        pose(im,'ball',round(67-13*k),bx,by,-308*p)
        if p>.70:
            LABEL(d,656,646,'2–1 PORTUGAL',CYAN,INK,34)
    else:
        LABEL(d,53,446,'OPENING MATCH  /  16 JUN',GOLD,INK,32)
        d.rounded_rectangle((54,682,951,1121),10,fill=INK,outline=GOLD,width=4)
        text(d,79,734,'GERMANY',46,PAPER,340)
        text(d,625,734,'PORTUGAL',43,PAPER,298)
        text(d,268,848,'4–0',140,GOLD,520)
        width=round(568*min(1,p*1.1))
        d.rectangle((166,1068,166+width,1083),fill=RED)
        text(d,54,1170,'GOAL DIFFERENCE BECAME DECISIVE',35,CYAN,902,True)
    d.line((54,1281,54+round(898*p),1281),fill=GOLD,width=5)
    footer(d,beat)
    return im


def main():
    cover().save(HERE/'poster.png')
    poster(2).save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    extract()
    render=COMMON['render']
    render.__globals__.update(HERE=HERE,ART=ART,motion_frame=motion_frame,
                              document=document,cover=cover,scene=scene)
    render()
    path=HERE/'091-edl.json'
    book=json.loads(path.read_text())
    for shot in book['shots']:
        if shot['visual']=='table':
            shot['source_type']='score_graphic'
    path.write_text(json.dumps(book,indent=2)+'\n')


if __name__=='__main__':
    main()
