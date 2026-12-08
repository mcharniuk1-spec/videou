"""Render 026 with intact local archive film, documentary photos, and neo-synthwave art."""

import bisect
from functools import lru_cache
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent/'101/render.py'))
OVER = BASE['over']
SHADE = BASE['shaded']
MARK = BASE['mark']
ALPHA_CROP = BASE['alpha_crop']
W,H,FPS = 1080,1920,24
SIZE = W,H
INK, CYAN, AMBER, PINK, PAPER, GHOST = '#0d1b32', '#75f5ed', '#ffc247', '#ef87a8', '#fafdff', '#bdcce6'
FONT_ROOT = HERE.parent/'029/fonts'
MOTION = PROJECT/'footage/026/c0.mp4'
PORTRAIT = {
    'ronaldinho': ('RONALDINHO', '17 JUN 2019', (.47,.32)),
    'seaman': ('DAVID SEAMAN', '2012', (.54,.27)),
    'beckham': ('DAVID BECKHAM', '21 JUN 2002  /  SHIZUOKA', (.50,.50)),
    'ecopa': ('SHIZUOKA STADIUM', '21 MAR 2003', (.50,.32))
}
INSERTS = {'flight','aim','red'}
LOGO = PROJECT/'brand/aboutfootball-youtube-avatar.png'

@lru_cache(maxsize=250)
def typeface(size, secondary=False):
    f = ImageFont.truetype(str(FONT_ROOT/('Rajdhani-Bold.ttf' if secondary else 'Orbitron.ttf')),size)
    if not secondary:
        f.set_variation_by_axes([800])
    return f

def word(draw, x, y, value, size=48, colour=PAPER, width=890, secondary=False):
    f = typeface(size, secondary)
    while f.getlength(value)>width and size>14:
        size -= 2
        f = typeface(size, secondary)
    draw.text((x,y),value,font=f,fill=colour)
    return math.ceil(f.getlength(value))

def badge(draw,x,y,value,colour=CYAN,size=29):
    length = typeface(size,True).getlength(value)
    draw.rounded_rectangle((x,y,x+length+32,y+size+14),6,fill=INK,outline=colour,width=2)
    word(draw,x+16,y+5,value,size,colour,secondary=True)

@lru_cache(maxsize=30)
def open_image(relative):
    return ImageOps.exif_transpose(Image.open(HERE/relative)).convert('RGBA')

@lru_cache(maxsize=6)
def ground(size):
    return ImageOps.fit(open_image('art/stadium.png'),size,Image.Resampling.LANCZOS)

@lru_cache(maxsize=30)
def photo_base(key, size):
    im = open_image(f'media/{key}.jpg')
    _,_,centering = PORTRAIT[key]
    return ImageOps.fit(im,size,Image.Resampling.LANCZOS,centering=centering)

def photo(key, size, zoom=1, dx=0):
    base = photo_base(key,size)
    if zoom == 1:
        return base.copy()
    w,h=size
    l,t=(w-w/zoom)/2,(h-h/zoom)/2
    delta = max(-l,min(l,dx*w))
    return base.resize(size,Image.Resampling.BICUBIC,box=(l+delta,t,w-l+delta,h-t))

def poster(scale):
    w,h = W*scale,H*scale
    canvas=ground((w,h)).copy()
    OVER(canvas,SHADE((w,h),245,247,64),(0,0))
    draw=ImageDraw.Draw(canvas)
    s=lambda n:n*scale
    def text(x,y,value,size=48,colour=PAPER,max_width=970,sub=False):
        word(draw,s(x),s(y),value,s(size),colour,s(max_width),sub)
    MARK(canvas,s(57),s(181),s(79),s(33))
    text(55,268,'WORLD CUP QUARTER-FINAL  /  21 JUN 2002',37,CYAN,sub=True)
    text(48,335,'HE AIMED AT',102)
    text(48,456,'THE OTHER SIDE.',101,AMBER)
    for x,key,border in [(55,'ronaldinho',CYAN),(536,'seaman',PINK)]:
        tile=(s(445),s(655))
        im=photo(key,tile,1.04)
        OVER(im,SHADE(tile,0,234,0),(0,0))
        OVER(canvas,im,(s(x),s(610)))
        draw.rounded_rectangle((s(x),s(610),s(x+445),s(1264)),s(7),outline=border,width=s(3))
        text(x+17,1144,PORTRAIT[key][0],34,max_width=410)
        text(x+17,1198,'ARCHIVE  /  '+PORTRAIT[key][1],29,border,max_width=405,sub=True)
    for x,value,caption,col in [(55,'35+','YARDS',CYAN),(373,'50 MIN','GOAL',AMBER),(691,'57 MIN','RED CARD',PINK)]:
        draw.rounded_rectangle((s(x),s(1322),s(x+286),s(1478)),s(7),fill=INK,outline=col,width=s(3))
        text(x+19,1340,value,62,col,max_width=242)
        text(x+20,1415,caption,29,max_width=234,sub=True)
    text(56,1523,'ENGLAND 1–2 BRAZIL',44)
    return canvas.convert('RGB')

def extract():
    root=HERE/'art/sprites'
    filename_grid={
        'ronaldinho': (3,2,('ready','step','contact','follow','watch')),
        'seaman': (3,1,('set','backpedal','stretch')),
        'ball': (1,1,('ball',))
    }
    for file,(cols,rows,names) in filename_grid.items():
        sheet=open_image(f'art/{file}.png')
        for n,name in enumerate(names):
            x,y=n%cols,n//cols
            box=(round(sheet.width*x/cols),round(sheet.height*y/rows),
                 round(sheet.width*(x+1)/cols),round(sheet.height*(y+1)/rows))
            if name == 'follow':
                box = (0, 512, 530, 1024)
            elif name == 'watch':
                box = (532, 507, 1024, 1024)
            ALPHA_CROP(sheet.crop(box)).save(root/f'{name}.png')

@lru_cache(maxsize=140)
def scaled_pose(name,height):
    im=open_image(f'art/sprites/{name}.png')
    return im.resize((round(height*im.width/im.height),height),Image.Resampling.BICUBIC)

def pose(canvas,name,height,x,y,rotation=0):
    im=scaled_pose(name,height)
    if rotation:
        im=im.rotate(rotation,resample=Image.Resampling.BICUBIC,expand=True)
    OVER(canvas,im,(x-im.width/2,y-im.height/2))

def header(canvas,kind="",time=0):
    draw=ImageDraw.Draw(canvas)
    MARK(canvas,55,181,70,31)
    word(draw,56,253,'WORLD CUP 2002   //   QF 57',31,CYAN,secondary=True)
    if kind:
        badge(draw,56,306,kind)
    draw.line((55,380,963,380),fill='#6882a5',width=2)
    if time:
        draw.line((55,380,int(55+908*min(time/47.5,1.0)),380),fill=CYAN,width=4)
    return draw

def lower(draw,beat,tag="",variant=""):
    draw.rectangle((0,1325,1080,1920),fill=INK)
    draw.line((54,1340,950,1340),fill=CYAN if variant!="red" else PINK,width=4)
    word(draw,55,1369,beat['headline'],58,width=900)
    word(draw,55,1451,beat['detail'],30,AMBER,secondary=True)
    if tag:
        word(draw,55,1285,tag,29,CYAN,width=900,secondary=True)

def photos(name,beat,p,time):
    canvas=ground(SIZE).copy()
    OVER(canvas,SHADE(SIZE,249,250,109),(0,0))
    badge_text='REAL PHOTO  /  ARCHIVE'
    if name=='beckham':
        badge_text='REAL MATCH PHOTO'
    draw=header(canvas,badge_text,time)
    if name in ('pair','cta'):
        for x,key,colour in [(55,'ronaldinho',CYAN),(519,'seaman',PINK)]:
            panel=(435,775)
            im=photo(key,panel,1.00+.03*p,.012*p)
            OVER(im,SHADE(panel,0,215,8),(0,0))
            OVER(canvas,im,(x,442))
            draw.rectangle((x,442,x+435,1217),outline=colour,width=3)
            word(draw,x+17,1085,PORTRAIT[key][0],30,width=400)
            word(draw,x+17,1136,'ARCHIVE  /  '+PORTRAIT[key][1],26,colour,secondary=True,width=405)
        if name=='cta':
            word(draw,56,1232,'ABOUTFOOTBALL.UK',54,AMBER)
    else:
        height=610 if name in ('beckham','ecopa') else 825
        y=505 if height<700 else 418
        box=(900,height)
        im=photo(name,box,1.0+.06*p,.015*p)
        if name=='seaman':
            OVER(im,SHADE(box,12,100,0),(0,0))
        OVER(canvas,im,(56,y))
        draw.rectangle((56,y,956,y+height),outline=CYAN,width=3)
        if name == 'beckham':
            draw.rounded_rectangle((544,587,910,784),8,outline=AMBER,width=5)
            badge(draw,559,790,'STADIUM SCREEN',AMBER,26)
        label=PORTRAIT[name]
        word(draw,56,y+height+15,label[0]+'  /  '+label[1],27,CYAN,secondary=True,width=900)
    lower(draw,beat)
    return canvas

def lerp(a,b,p):
    return a+(b-a)*p

def bezier(points,p):
    n=1-p
    return tuple(n**3*a+3*n*n*p*b+3*n*p*p*c+p**3*d for a,b,c,d in zip(*points))

def animation(name,beat,p,time):
    canvas=ground(SIZE).copy()
    OVER(canvas,SHADE(SIZE,241,247,45),(0,0))
    draw=header(canvas,'AI ILLUSTRATION',time)
    badge(draw,55,419,
          {'flight':'BALL FLIGHT  /  SCHEMATIC','aim':'AIM  /  SCHEMATIC','red':'MATCH TIMELINE'}[name])
    if name in ('flight','aim'):
        if name=='flight':
            stage=min(4,int(p*6.8))
            runner=['ready','step','contact','follow','watch'][stage]
            kstage='set' if p<.35 else 'backpedal' if p<.66 else 'stretch'
            pose(canvas,kstage,360,770+158*p,980-108*math.sin(math.pi*p))
            pose(canvas,runner,478,220+118*min(p,.8),997)
            fly=max(0,min(1,(p-.26)/.67))
            curve=((371,1120),(558,505),(874,510),(998,1022))
            for i in range(13,0,-1):
                q=max(0,fly-.019*i)
                a=bezier(curve,max(0,q-.019))
                b=bezier(curve,q)
                draw.line((*a,*b),fill=CYAN if i>5 else AMBER,width=5+int((14-i)*.60))
            x,y=bezier(curve,fly)
            pose(canvas,'ball',round(72-35*fly),x,y,-fly*240)
            if p>.67:
                word(draw,58,760,'50 MIN',130,AMBER)
        else:
            pose(canvas,'watch' if p>=.39 else 'ready',475,246+27*p,990-8*math.sin(math.pi*p))
            pose(canvas,'set' if p<.48 else 'backpedal',395,791+29*p,966-13*math.sin(math.pi*p))
            origin=(355,1160)
            for xend,yend,colour,title in [(930,1004,CYAN,'AIM'),(985,1059,AMBER,'GOAL')]:
                curve=(origin,(478,852),(725,yend-94),(xend,yend))
                for i in range(22):
                    if i/22>p or (i%2 and title=='AIM'):
                        continue
                    a=bezier(curve,i/22)
                    b=bezier(curve,(i+1)/22)
                    draw.line((*a,*b),fill=colour,width=7)
                if p>.63:
                    badge(draw,xend-160,yend-108 if title=='AIM' else yend+20,title,colour)
    else:
        pose(canvas,'watch' if p<.5 else 'ready',490,299+35*p,972)
        for k,colour,when in [(0,AMBER,'50 MIN'),(1,PINK,'57 MIN')]:
            x=546+190*k
            y=650
            if k and p<.22:
                continue
            draw.rounded_rectangle((x,y,x+170,y+135),10,fill=INK,outline=colour,width=4)
            word(draw,x+22,y+29,when,51,colour,width=130)
        if p>.28:
            inset=round(34*max(0,.60-p))
            draw.rounded_rectangle((762+inset,856+inset,915-inset,1072-inset),11,fill='#bb2c59',outline=PINK,width=5)
            word(draw,785,925,'RED',46,PAPER,width=116)
    draw.line((55,1297,956,1297),fill='#344763',width=2)
    draw.line((55,1297,55+round(901*p),1297),fill=PINK if name=='red' else CYAN,width=4)
    lower(draw,beat,variant=name)
    return canvas

def archive_frame(image,beat,time,context):
    canvas=image.copy()
    # The 4:3 image area is preserved. Graphics are confined to the already blurred wrapper bars.
    draw=ImageDraw.Draw(canvas)
    draw.rectangle((0,0,W,538),fill=INK)
    header(canvas,'2002 MATCH ARCHIVE',time)
    badge(draw,55,467,context,AMBER)
    lower(draw,beat)
    return canvas

def caption(canvas,group,time):
    text=' '.join(entry['w'].upper() for entry in group)
    size=55
    f=typeface(size,True)
    while f.getlength(text)>850:
        size-=2
        f=typeface(size,True)
    draw=ImageDraw.Draw(canvas)
    x,y=57,1502
    draw.rounded_rectangle((43,1492,74+round(f.getlength(text)),1579),10,fill='#050c1b')
    for entry in group:
        formatted=entry['w'].upper()
        draw.text((x,y),formatted,font=f,fill=AMBER if entry['s']<=time<=entry['e'] else PAPER)
        x+=f.getlength(formatted+' ')

def schedule(timing):
    end=math.ceil((timing['seconds']+.85)*FPS)
    starts=[round(row['start']*FPS) for row in timing['beats']]
    a,b,c,d,e,f,g,h=starts
    # Lengths are selected explicitly in source time. Hold stills 3.5 s or less.
    return [
        (a,14,'poster',0,None),(14,72,'match',0,(7.03,'BRAZIL CELEBRATE')),
        (72,b,'ronaldinho',0,None),(b,b+75,'ecopa',1,None),(b+75,b+141,'ronaldinho',1,None),
        (b+141,b+197,'match',1,(10.13,'SEAMAN  /  AFTER THE GOAL')),(b+197,c,'seaman',1,None),
        (c,c+58,'match',2,(.30,'SEAMAN  /  AFTER THE GOAL')),(c+58,c+135,'flight',2,None),
        (c+135,d,'match',2,(3.48,'BRAZIL CELEBRATE')),(d,e,'beckham',3,None),
        (e,e+65,'ronaldinho',4,None),(e+65,e+126,'aim',4,None),(e+126,f,'seaman',4,None),
        (f,g,'red',5,None),(g,g+76,'pair',6,None),(g+76,h,'ecopa',6,None),
        (h,h+54,'pair',7,None),(h+54,end,'cta',7,None)
    ]

def raw_motion(start,length):
    proc=subprocess.Popen(['ffmpeg','-v','error','-ss',str(start),'-i',str(MOTION),
       '-vf','fps=24,format=rgb24','-an','-frames:v',str(length),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    for _ in range(length):
        data=proc.stdout.read(W*H*3)
        if len(data)!=W*H*3:
            raise OSError('Incomplete archive frame')
        yield Image.frombytes('RGB',SIZE,data).convert('RGBA')
    proc.stdout.close()
    if proc.wait():
        raise OSError('Archive decode exit')

def encode(plan,timing,align,p1080):
    path=HERE/'video-silent.mp4'
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24',
        '-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','5','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    groups=align['groups']
    starts=[group[0]['s'] for group in groups]
    book=[]
    for first,last,name,n,archive in schedule(timing):
        assert first < last, (first,last,name)
        beat=plan['beats'][n]
        if name in INSERTS:
            (HERE/'frames'/name).mkdir(exist_ok=True)
        if archive:
            motion=raw_motion(archive[0],last-first)
        for frame_num in range(first,last):
            time=frame_num/FPS
            p=(frame_num-first)/max(1,last-first-1)
            if name=='poster':
                im=p1080.convert('RGBA')
            elif archive:
                im=archive_frame(next(motion),beat,time,archive[1])
            elif name in INSERTS:
                im=animation(name,beat,p,time)
                im.convert('RGB').save(HERE/'frames'/name/f'{frame_num-first:04d}.png',compress_level=1)
            else:
                im=photos(name,beat,p,time)
            key=bisect.bisect_right(starts,time)-1
            if name!='poster' and key>=0 and time<groups[key][-1]['e']+.12:
                caption(im,groups[key],time)
            rgb=im.convert('RGB')
            if first+(last-first)//2==frame_num:
                rgb.resize((270,480),Image.Resampling.BICUBIC).save(HERE/'qa'/f'{first:04d}-{name}.jpg',quality=90)
            proc.stdin.write(rgb.tobytes())
        if archive:
            for _ in motion:
                raise RuntimeError('Unexpected archive frame')
        row={'first':first,'end':last,'beat':n+1,'visual':name,'source_type':
             ('local_match_excerpt' if archive else 'ai_illustration' if name in INSERTS else 'archive_photo')}
        if archive:
            row.update(source='footage/026/c0.mp4', time_in=archive[0],time_out=round(archive[0]+(last-first)/FPS,4),
                       description=archive[1],source_picture='full 4:3 active picture preserved')
        book.append(row)
        print(f'{first}–{last} {name}',flush=True)
    proc.stdin.close()
    if proc.wait():
        raise OSError('Master encoder exit')
    (HERE/'026-edl.json').write_text(json.dumps({'fps':FPS,'total_frames':book[-1]['end'],'shots':book},indent=2)+'\n')

def main():
    p1080=poster(1)
    p1080.save(HERE/'poster.png')
    poster(2).save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    if '--poster' in sys.argv:
        return
    extract()
    data=[json.loads((HERE/file).read_text()) for file in ('render-plan.json','voice-beat-timing.json','voice-words.json')]
    encode(*data,p1080)

if __name__=='__main__':
    main()
