"""Frame renderer using independently sourced film, photos and an episode-specific edit map."""

import bisect
from functools import lru_cache
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys

from PIL import Image, ImageDraw, ImageOps

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
STYLE=runpy.run_path(str(HERE.parent/'026/render.py'))
OVER=STYLE['OVER']
MARK=STYLE['MARK']
SHADE=STYLE['SHADE']
TEXT=STYLE['word']
BADGE=STYLE['badge']
CAPTION=STYLE['caption']
ALPHA_CROP=STYLE['ALPHA_CROP']
CURVE=STYLE['bezier']
W,H,FPS=1080,1920,24
SIZE=(W,H)
NAVY,AMBER,CYAN,PAPER,PINK='#0d1b32','#ffc247','#75f5ed','#fafdff','#ef87a8'
ART={'corner','passing','bow'}
PHOTOS={'ronaldinho':('RONALDINHO','17 JUN 2019',(.48,.26)),
        'donati':('GIULIO DONATI','10 AUG 2014',(.54,.18)),
        'stadium':('STADIO BRUNO BENELLI','12 AUG 2014',(.50,.37))}
SOURCE_BOX=(44,596,992,558)

def read(name):
    return json.loads((HERE/name).read_text())

@lru_cache(maxsize=30)
def image(name):
    return ImageOps.exif_transpose(Image.open(HERE/name)).convert('RGBA')

@lru_cache(maxsize=5)
def backdrop(size):
    return ImageOps.fit(image('art/stadium.png'),size,Image.Resampling.LANCZOS)

@lru_cache(maxsize=25)
def base_photo(key,size):
    im=image('media/'+('benelli' if key=='stadium' else key)+'.jpg')
    return ImageOps.fit(im,size,Image.Resampling.LANCZOS,centering=PHOTOS[key][2])

def photo(key,size,zoom=1.0,shift=0):
    base=base_photo(key,size)
    if zoom==1.0:
        return base.copy()
    w,h=size
    l,t=(w-w/zoom)/2,(h-h/zoom)/2
    dx=max(-l,min(l,shift*w))
    return base.resize(size,Image.Resampling.BICUBIC,box=(l+dx,t,w-l+dx,h-t))

def poster(scale):
    s=lambda a:round(a*scale)
    dims=(s(W),s(H))
    im=backdrop(dims).copy()
    OVER(im,SHADE(dims,230,240,73),(0,0))
    draw=ImageDraw.Draw(im)
    def t(x,y,txt,size=36,col=PAPER,maximum=925,sub=False):
        TEXT(draw,s(x),s(y),txt,s(size),col,s(maximum),sub)
    MARK(im,s(58),s(181),s(78),s(33))
    t(56,265,'SERIE C  /  RAVENNA  /  15 NOV 2026',36,CYAN,882,True)
    t(50,350,'11 YEARS AWAY.',94)
    t(50,473,'45 MINUTES BACK.',88,AMBER)
    for x,key,border,margin in [(56,'ronaldinho',CYAN,477),(577,'donati',PINK,389)]:
        tile=s(margin),s(645)
        px=photo(key,tile,1.02)
        OVER(px,SHADE(tile,0,234,0),(0,0))
        OVER(im,px,(s(x),s(640)))
        draw.rounded_rectangle((s(x),s(640),s(x+margin),s(1285)),s(7),outline=border,width=s(3))
        t(x+15,1170,PHOTOS[key][0],33,maximum=margin-30)
        t(x+15,1228,'ARCHIVE  /  '+PHOTOS[key][1],24,border,margin-30,True)
    t(55,1357,'46 YEARS OLD',63,CYAN)
    draw.line((s(56),s(1463),s(970),s(1463)),fill=PINK,width=s(3))
    t(55,1499,'RAVENNA 2–0 FORLÌ',55,AMBER)
    return im.convert('RGB')

def header(im,tier,when):
    draw=ImageDraw.Draw(im)
    MARK(im,52,180,69,32)
    TEXT(draw,53,253,'RAVENNA  /  SERIE C',30,CYAN,secondary=True)
    BADGE(draw,54,313,tier,CYAN,26)
    draw.line((54,392,960,392),fill='#4e5e80',width=2)
    draw.line((54,392,54+round(906*min(1,when/53)),392),fill=PINK,width=4)
    return draw

def lower(draw,beat):
    draw.rectangle((0,1298,W,H),fill=NAVY)
    draw.line((54,1335,950,1335),fill='#75f5ed',width=3)
    TEXT(draw,53,1367,beat['headline'],58,width=922)
    TEXT(draw,54,1450,beat['detail'],30,AMBER,secondary=True,width=914)

def tile_photo(im,key,x,y,w,h,p,mark=True):
    img=photo(key,(w,h),1.0+.056*p,.016*p)
    OVER(img,SHADE((w,h),0,166,0),(0,0))
    OVER(im,img,(x,y))
    draw=ImageDraw.Draw(im)
    draw.rectangle((x,y,x+w,y+h),outline=CYAN,width=3)
    if mark:
        TEXT(draw,x+15,y+h-99,PHOTOS[key][0],32,width=w-30)
        TEXT(draw,x+15,y+h-51,PHOTOS[key][1]+'  /  ARCHIVE',24,CYAN,secondary=True,width=w-30)

def document_scene(kind,beat,p,time):
    im=backdrop(SIZE).copy()
    OVER(im,SHADE(SIZE,235,248,78),(0,0))
    draw=header(im,'REAL PHOTO  /  ARCHIVE',time)
    if kind in ('pair','website','result'):
        for x,key in [(53,'ronaldinho'),(518,'donati')]:
            tile_photo(im,key,x,470,431,700,p)
        if kind=='result':
            TEXT(draw,56,1207,'2–0  /  FULL TIME',44,AMBER)
        if kind=='website':
            TEXT(draw,56,1207,'ABOUTFOOTBALL.UK',54,AMBER)
    else:
        height=635 if kind=='stadium' else 830
        y=505 if kind=='stadium' else 440
        tile_photo(im,kind,53,y,943,height,p)
    lower(draw,beat)
    return im

def extract():
    mappings={
        'ronaldinho':(3,2,('ready','step','contact','follow','bow')),
        'donati':(3,1,('donati-ready','donati-header','donati-land')),
        'ball':(1,1,('ball',))
    }
    for k,(cols,rows,names) in mappings.items():
        sheet=image(f'art/{k}.png')
        for n,name in enumerate(names):
            x,y=n%cols,n//cols
            rect=(round(sheet.width*x/cols),round(sheet.height*y/rows),
                  round(sheet.width*(x+1)/cols),round(sheet.height*(y+1)/rows))
            ALPHA_CROP(sheet.crop(rect)).save(HERE/'art/sprites'/f'{name}.png')

@lru_cache(maxsize=140)
def scaled_pose(name,height):
    im=image(f'art/sprites/{name}.png')
    return im.resize((round(height*im.width/im.height),height),Image.Resampling.BICUBIC)

def pose(im,name,height,x,y,rotation=0):
    item=scaled_pose(name,height)
    if rotation:
        item=item.rotate(rotation,resample=Image.Resampling.BICUBIC,expand=True)
    OVER(im,item,(x-item.width/2,y-item.height/2))

def animation(kind,beat,p,time):
    im=backdrop(SIZE).copy()
    OVER(im,SHADE(SIZE,220,236,14),(0,0))
    draw=header(im,'AI ILLUSTRATION',time)
    if kind=='corner':
        BADGE(draw,54,445,'19 MIN  /  SCHEMATIC')
        pose(im,['ready','step','contact','follow','bow'][min(3,int(p*6.7))],443,214+130*p,1033)
        tag='donati-ready' if p<.45 else 'donati-header' if p<.76 else 'donati-land'
        pose(im,tag,376,773+24*p,1020-110*math.sin(math.pi*p))
        k=max(0,min(1,(p-.27)/.64))
        trajectory=((394,1125),(554,523),(742,622),(838,930))
        points=[CURVE(trajectory,max(0,k-n*.023)) for n in range(11,-1,-1)]
        draw.line(points,fill=CYAN,width=9)
        x,y=CURVE(trajectory,k)
        pose(im,'ball',round(72-22*k),x,y,-k*270)
        if p>.76:
            BADGE(draw,654,700,'MARTELLI SAVES',AMBER,28)
    elif kind=='passing':
        BADGE(draw,54,445,'36 MIN  /  PASSING SEQUENCE')
        pts=((224,1068),(567,926),(822,948),(996,835))
        pose(im,'ready' if p<.19 else 'follow',338,190+12*p,1028)
        pose(im,'donati-ready' if p<.58 else 'donati-land',317,802+17*p,1031)
        for i,col in enumerate((PINK,CYAN,AMBER)):
            a,b=pts[i],pts[i+1]
            reading=max(0,min(1,p*3.58-i))
            if reading==0:
                break
            x=a[0]+reading*(b[0]-a[0])
            y=a[1]+reading*(b[1]-a[1])
            draw.line((*a,x,y),fill=col,width=9)
            if reading<1 or i==2:
                pose(im,'ball',49,x,y,-p*273)
        labels=[(51,1125,'RONALDINHO'),(391,956,'LONARDI'),(736,1152,'DONATI')]
        for i,(x,y,label) in enumerate(labels):
            if p>.16*i:
                BADGE(draw,x,y,label,(PINK,CYAN,AMBER)[i],24)
    else:
        BADGE(draw,54,445,'HALF-TIME  /  SCHEMATIC')
        pose(im,'ready' if p<.22 else 'bow',545,445+83*p,988+48*math.sin(math.pi*p))
        TEXT(draw,634,750,'45',147,AMBER,width=312)
        TEXT(draw,641,894,'MINUTES',43,CYAN,width=320,secondary=True)
    draw.line((55,1260,55+round(885*p),1260),fill=PINK,width=4)
    lower(draw,beat)
    return im

def motion_frame(source,beat,t,caption):
    im=backdrop(SIZE).copy()
    OVER(im,SHADE(SIZE,238,244,56),(0,0))
    draw=header(im,'MATCH ARCHIVE  /  EDITORIAL REVIEW',t)
    x,y,w,h=SOURCE_BOX
    draw.rectangle((x-3,y-3,x+w+3,y+h+3),outline=CYAN,width=3)
    OVER(im,source,(x,y))
    BADGE(draw,52,503,caption+'  /  15 NOV 2026',AMBER,27)
    lower(draw,beat)
    return im

def allocate(recipe,timing):
    results=[]
    beats=timing['beats']
    end=math.ceil((timing['seconds']+.85)*FPS)
    for n,plan in enumerate(recipe['beats']):
        start=round(beats[n]['start']*FPS)
        limit=round(beats[n+1]['start']*FPS) if n+1<len(beats) else end
        for item in plan:
            size=round(item['seconds']*FPS) if 'seconds' in item else limit-start
            assert size>0 and start+size<=limit,(n,item,start,size,limit)
            chunks=math.ceil(size/84)
            assert chunks==1 or item['kind'] not in ART|{'motion'}
            previous=start
            for i in range(chunks):
                last=start+round((i+1)*size/chunks)
                results.append((previous,last,n,item))
                previous=last
            start+=size
        assert start==limit
    return results

def read_motion(source,start,duration):
    _,_,w,h=SOURCE_BOX
    proc=subprocess.Popen(['ffmpeg','-v','error','-ss',str(start),'-i',str(source),
        '-vf',f'fps={FPS},scale={w}:{h},format=rgb24','-an','-frames:v',str(duration),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    for i in range(duration):
        data=proc.stdout.read(w*h*3)
        if len(data)!=w*h*3:
            raise OSError('Incomplete input archive frame')
        yield Image.frombytes('RGB',(w,h),data).convert('RGBA')
    proc.stdout.close()
    if proc.wait():
        raise OSError('Source decode failed')

def render(art_poster):
    project, recipe, timing, alignment=[read(p) for p in ('render-plan.json','picture-recipe.json','voice-beat-timing.json','voice-words.json')]
    source=PROJECT/recipe['source']['file']
    cut=allocate(recipe,timing)
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),
       '-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','5','-pix_fmt','yuv420p',
       '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(HERE/'video-silent.mp4')],stdin=subprocess.PIPE)
    groups=alignment['groups']
    starts=[group[0]['s'] for group in groups]
    book=[]
    for a,b,n,shot in cut:
        kind=shot['kind']
        beat=project['beats'][n]
        if kind=='motion':
            moving=read_motion(source,shot['source_in'],b-a)
        if kind in ART:
            folder=HERE/'frames'/kind
            folder.mkdir(exist_ok=True)
        for frame_num in range(a,b):
            t=frame_num/FPS
            p=(frame_num-a)/max(1,b-a-1)
            if kind=='poster':
                im=art_poster.convert('RGBA')
            elif kind in ART:
                im=animation(kind,beat,p,t)
                im.convert('RGB').save(folder/f'{frame_num-a:04d}.png',compress_level=1)
            elif kind=='motion':
                im=motion_frame(next(moving),beat,t,shot['label'])
            else:
                im=document_scene(kind,beat,p,t)
            idx=bisect.bisect_right(starts,t)-1
            if kind!='poster' and idx>=0 and t<groups[idx][-1]['e']+.12:
                CAPTION(im,groups[idx],t)
            rgb=im.convert('RGB')
            if frame_num==a+(b-a)//2:
                rgb.resize((270,480),Image.Resampling.BICUBIC).save(HERE/'qa'/f'{a:04d}-{kind}.jpg',quality=90)
            proc.stdin.write(rgb.tobytes())
        if kind=='motion':
            for _ in moving:
                raise RuntimeError('Unexpected archive frame')
        item={'first':a,'end':b,'beat':n+1,'visual':kind,'source_type':
              'real_motion' if kind=='motion' else 'ai_illustration' if kind in ART else 'real_photo'}
        if kind=='motion':
            item.update(source=recipe['source']['file'],source_in=shot['source_in'],
                        source_out=round(shot['source_in']+(b-a)/FPS,4),motion_label=shot['label'],
                        release=recipe['source']['status'])
        print(a,b,kind,flush=True)
        book.append(item)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('Picture encode exit')
    (HERE/'025-edl.json').write_text(json.dumps({'fps':FPS,'total_frames':book[-1]['end'],'shots':book},indent=2)+'\n')

def main():
    cover=poster(1)
    cover.save(HERE/'poster.png')
    poster(2).save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    if '--poster' not in sys.argv:
        extract()
        render(cover)

if __name__=='__main__':
    main()
