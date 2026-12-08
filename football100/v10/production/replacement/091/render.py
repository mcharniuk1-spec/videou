"""Frame the authentic sources and add separately labelled comic analysis."""

import bisect
from functools import lru_cache
import json
import math
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
PROD = HERE.parents[1]
COMIC = runpy.run_path(str(PROD / '101/render.py'))
BASE = runpy.run_path(str(PROD / '025/render.py'))
OVER, SHADE, MARK, WORD, LABEL = (COMIC[k] for k in ('over', 'shaded', 'mark', 'line', 'label'))
CAPTION = BASE['CAPTION']
ART = {'save', 'sendingoff', 'woodwork'}
W, H, FPS = 1080, 1920, 24
SIZE = W, H
INK, GOLD, PAPER, MINT, RED = '#0c1a31', '#ffd24a', '#fffdeb', '#a8efd1', '#ff5967'
PHOTOS = {
    'neymar': ('NEYMAR', '04 AUG 2016', (.48, .19)),
    'khune-2010': ('ITUMELENG KHUNE', '2010 FILE PHOTO', (.55, .42)),
    'gabriel': ('GABRIEL JESUS', '04 AUG 2016', (.43, .055)),
}


def read(path):
    return json.loads((HERE / path).read_text())


@lru_cache(maxsize=32)
def asset(path):
    with Image.open(HERE / path) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


@lru_cache(maxsize=6)
def ground(size, mode):
    path = 'art/pitch.png' if mode == 'pitch' else 'art/stadium.png'
    im = ImageOps.fit(asset(path), size, Image.Resampling.LANCZOS)
    OVER(im, SHADE(size, 240, 235, 31 if mode == 'pitch' else 72), (0, 0))
    return im


@lru_cache(maxsize=18)
def photo(key, size):
    im = asset(f'media/{key}.jpg')
    if key == 'khune-2010':
        im = im.crop((480, 58, 1568, 1090))
    if key == 'gabriel':
        im = im.crop((720, 105, 2210, 1770))
    return ImageOps.fit(im, size, Image.Resampling.LANCZOS, centering=PHOTOS[key][2])


def text(draw, x, y, value, size=48, colour=PAPER, width=948, lightweight=False):
    WORD(draw, (x, y), value, size, colour, width=width, narrow=lightweight)


def tile(canvas, x, y, w, h, key, colour, multiplier=1):
    im = photo(key, (w,h)).copy()
    OVER(im, SHADE((w,h), 0, 238, 0), (0,0))
    OVER(canvas, im, (x,y))
    d = ImageDraw.Draw(canvas)
    s = lambda a: round(a*multiplier)
    d.rectangle((x,y,x+w,y+h),outline=colour,width=s(4))
    text(d, x+s(16), y+h-s(83), PHOTOS[key][0], s(31), PAPER, w-s(32), True)
    text(d, x+s(16), y+h-s(41), PHOTOS[key][1], s(24), colour, w-s(32), True)


def poster(scale):
    s = lambda n: round(n*scale)
    im = ground((s(W),s(H)), 'stadium').copy()
    d = ImageDraw.Draw(im)
    MARK(im,s(53),s(162),s(78),s(32))
    text(d,s(55),s(256),'04 AUG 2016  /  RIO OLYMPICS',s(35),MINT,s(900),True)
    text(d,s(51),s(322),'10 MEN.',s(133),PAPER,s(912))
    text(d,s(51),s(460),'STILL 0–0.',s(129),GOLD,s(916))
    tile(im,s(54),s(635),s(484),s(646),'neymar',GOLD,scale)
    tile(im,s(565),s(635),s(392),s(316),'khune-2010',MINT,scale)
    tile(im,s(565),s(965),s(392),s(316),'gabriel',GOLD,scale)
    for x,value,caption,col in [(55,'59 MIN','MVALA SENT OFF',RED),(529,'69 MIN','JESUS HIT POST',MINT)]:
        d.rounded_rectangle((s(x),s(1331),s(x+428),s(1474)),s(7),fill=INK,outline=col,width=s(4))
        text(d,s(x+17),s(1342),value,s(56),col,s(383))
        text(d,s(x+20),s(1418),caption,s(27),PAPER,s(385),True)
    text(d,s(56),s(1512),'BRAZIL  /  SOUTH AFRICA',s(41),PAPER,s(915),True)
    return im.convert('RGB')


@lru_cache(maxsize=1)
def cover():
    return poster(1)


def layout(label,t,mode='stadium',final=False):
    im=ground(SIZE,mode).copy()
    d=ImageDraw.Draw(im)
    MARK(im,52,159,70,31)
    text(d,54,242,'RIO 2016  /  20 AUG 2016' if final else 'BRASÍLIA  /  04 AUG 2016',35,MINT,932,True)
    LABEL(d,54,307,label,PAPER,INK,30)
    d.line((54,391,952,391),fill='#587282',width=2)
    d.line((54,391,54+round(898*min(t/46.3,1)),391),fill=GOLD,width=5)
    return im,d


def footer(d,beat):
    d.rectangle((0,1322,W,H),fill=INK)
    d.line((54,1347,950,1347),fill=MINT,width=3)
    text(d,52,1372,beat['headline'],55,PAPER,932)
    text(d,54,1463,beat['detail'],30,GOLD,934,True)


def motion_frame(source, source_config, beat,t,label):
    im,d=layout('REAL MATCH-DAY FILM  /  FAN CAMERA',t)
    x,y,w,h=source_config['box']
    d.rectangle((x-3,y-3,x+w+3,y+h+3),outline=MINT,width=3)
    OVER(im,source,(x,y))
    if source_config['title'].startswith('Fans'):
        LABEL(d,55,472,label,GOLD,INK,25)
        text(d,55,1231,'RODRIGOGOMESONETWO  /  CC BY-SA 4.0',26,MINT,910,True)
        if label == 'PRE-MATCH IN BRASÍLIA':
            pose(im,'neymar-poise',288,890,1031)
            text(d,789,1190,'ILLUSTRATION',22,MINT,208,True)
    else:
        LABEL(d,55,515,label,GOLD,INK,31)
        text(d,55,1215,'RODRIGOGOMESONETWO  /  CC BY-SA 4.0',29,MINT,910,True)
    if label == 'NEYMAR’S FREE KICK':
        beat = {'headline':'NEYMAR DELIVERS.', 'detail':'BRAZIL v SOUTH AFRICA / 04 AUG 2016'}
    footer(d,beat)
    return im


def document(kind,beat,t):
    if kind=='cover':
        return cover().convert('RGBA')
    if kind=='journey':
        im,d=layout('FIRST TWO GAMES AND FINAL',t,final=True)
        for i,(date, opponent, score) in enumerate((
            ('04 AUG','SOUTH AFRICA','0–0'),('07 AUG','IRAQ','0–0'),('20 AUG','GERMANY','5–4 PENS')
        )):
            y = 486 + 214*i
            d.rounded_rectangle((53,y,953,y+179),8,fill=INK,outline=GOLD if i==2 else MINT,width=3)
            text(d,71,y+22,date,29,MINT,227,True)
            text(d,71,y+74,opponent,43,PAPER,556)
            text(d,615,y+60,score,51,GOLD if i==2 else PAPER,291)
    elif kind in ('gold','gold-detail'):
        im,d=layout('REAL FINAL PHOTO  /  BRAZIL v GERMANY',t,final=True)
        ref=asset('media/gold.jpg')
        x,y,w,h=44,564,992,659
        if kind=='gold-detail':
            focus=PHOTO_GOLD_DETAIL
            ref=ref.crop(focus)
        item=ImageOps.contain(ref,(w,h),Image.Resampling.LANCZOS)
        uy=y+round((h-item.height)/2)
        ux=x+round((w-item.width)/2)
        OVER(im,item,(ux,uy))
        d.rectangle((ux,uy,ux+item.width,uy+item.height),outline=GOLD,width=3)
        text(d,54,1240,'FERNANDO FRAZÃO / AGÊNCIA BRASIL',30,MINT,915,True)
    else:
        im,d=layout('REAL FILE PHOTOGRAPH' if kind=='khune' else 'REAL MATCH PHOTOGRAPH',t)
        tile(im,194,449,681,769,'khune-2010' if kind=='khune' else 'gabriel',MINT)
        if kind=='khune':
            text(d,54,1233,'UHLSPORT  /  CC BY-SA 3.0',29,MINT,922,True)
        else:
            text(d,54,1233,'ANDRE BORGES / AGÊNCIA BRASÍLIA',29,MINT,922,True)
    footer(d,beat)
    return im


PHOTO_GOLD_DETAIL=(565,85,2360,1825)


def extract():
    mappings = {
        'neymar': ('neymar-poise','neymar-cut','neymar-strike'),
        'khune': ('khune-set','khune-save'),
        'jesus': ('jesus-run','jesus-hit','jesus-down'),
        'props': ('ball','red-card','post'),
    }
    cuts_path=HERE/'art/sprite-crops.json'
    boxes=read('art/sprite-crops.json') if cuts_path.exists() else {}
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


@lru_cache(maxsize=80)
def sprite(name,height):
    im=asset(f'art/sprites/{name}.png')
    return im.resize((round(height*im.width/im.height),height),Image.Resampling.BICUBIC)


def pose(canvas,name,height,x,y,angle=0):
    im=sprite(name,height)
    if angle:
        im=im.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    OVER(canvas,im,(x-im.width/2,y-im.height/2))


def scene(kind,beat,p,t):
    im,d=layout('AI ILLUSTRATION  /  RECONSTRUCTION',t,'pitch')
    if kind=='save':
        LABEL(d,53,443,'28 MIN  /  NEYMAR CUTS IN',GOLD,INK,33)
        name='neymar-poise' if p<.21 else 'neymar-cut' if p<.62 else 'neymar-strike'
        pose(im,name,486,259+114*p,980-19*p)
        k=max(0,min(1,(p-.32)*1.59))
        trajectory=((324,1150),(518,844),(655,689),(864,814))
        arc=[BASE['CURVE'](trajectory,max(0,k-n*.032)) for n in range(10,-1,-1)]
        d.line(arc,fill=GOLD,width=7)
        ball_x,ball_y=arc[-1]
        pose(im,'ball',58,ball_x,ball_y,-312*p)
        pose(im,'khune-set' if p<.55 else 'khune-save',388 if p<.55 else 242,
             800-91*max(0,(p-.55)*2.1),958-98*math.sin(math.pi*p))
        if p>.71:
            LABEL(d,594,1119,'KHUNE SAVES',MINT,INK,34)
    elif kind=='sendingoff':
        LABEL(d,53,443,'SECOND YELLOW  /  MOTHOBI MVALA',GOLD,INK,32)
        pose(im,'red-card',round(465+14*math.sin(math.pi*p)),322,878-27*p,-12+10*p)
        text(d,553,740,'59',134,RED,381)
        text(d,556,907,'MINUTES',46,PAPER,360,True)
        if p>.30:
            text(d,556,1012,'11 → 10',72,MINT,374)
    else:
        LABEL(d,53,443,'69 MIN  /  GABRIEL JESUS',GOLD,INK,32)
        name='jesus-run' if p<.31 else 'jesus-hit' if p<.69 else 'jesus-down'
        pose(im,name,455 if p<.69 else 405,285+84*p,988+26*p)
        pose(im,'post',532,871,891)
        hit=max(0,min(1,(p-.22)*2.17))
        ball_x=446+382*hit-174*max(0,(p-.68)*3.125)
        ball_y=1127-67*hit
        d.line((max(451,ball_x-77),ball_y+13,ball_x,ball_y),fill=MINT,width=7)
        pose(im,'ball',63,ball_x,ball_y,354*p)
        if p>.67:
            LABEL(d,688,645,'OFF THE POST',MINT,INK,33)
    d.line((53,1280,53+round(898*p),1280),fill=GOLD,width=5)
    footer(d,beat)
    return im


def read_motion(clip,start,count):
    _,_,w,h=clip['box']
    proc=subprocess.Popen(['ffmpeg','-v','error','-ss',str(start),'-i',str(HERE/clip['file']),
        '-vf',f'fps={FPS},scale={w}:{h},format=rgb24','-an','-frames:v',str(count),
        '-f','rawvideo','-'],stdout=subprocess.PIPE)
    assert proc.stdout
    for _ in range(count):
        raw=proc.stdout.read(w*h*3)
        if len(raw)!=w*h*3:
            raise OSError('Incomplete archive frame')
        yield Image.frombytes('RGB',(w,h),raw).convert('RGBA')
    proc.stdout.close()
    if proc.wait():
        raise OSError('Source decode failed')


def render():
    story,recipe,timing,align=[read(p) for p in ('render-plan.json','picture-recipe.json','voice-beat-timing.json','voice-words.json')]
    allocate=BASE['allocate']
    allocate.__globals__['ART']=ART
    cuts=allocate(recipe,timing)
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),
       '-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','5','-pix_fmt','yuv420p',
       '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',
       str(HERE/'video-silent.mp4')],stdin=subprocess.PIPE)
    groups=align['groups']
    starts=[group[0]['s'] for group in groups]
    book=[]
    for a,b,n,shot in cuts:
        kind=shot['kind']
        beat=story['beats'][n]
        item={'first':a,'end':b,'beat':n+1,'visual':kind,
              'source_type':'ai_illustration' if kind in ART else 'real_photo'}
        if kind=='motion':
            clip=recipe['sources'][shot['clip']]
            moving=read_motion(clip,shot['source_in'],b-a)
            item.update(source_type='real_motion',clip=shot['clip'],source_file=clip['file'],
                        source_in=shot['source_in'],source_out=round(shot['source_in']+(b-a)/FPS,4),
                        source_box=clip['box'],label=shot['label'],licence=clip['licence'])
        if kind in ART:
            folder=HERE/'frames'/kind
            folder.mkdir(exist_ok=True)
        for frame_num in range(a,b):
            t=frame_num/FPS
            p=(frame_num-a)/max(1,b-a-1)
            if kind=='poster':
                im=cover().convert('RGBA')
            elif kind in ART:
                im=scene(kind,beat,p,t)
                im.convert('RGB').save(folder/f'{frame_num-a:04d}.png',compress_level=1)
            elif kind=='motion':
                im=motion_frame(next(moving),clip,beat,t,shot['label'])
            else:
                im=document(kind,beat,t)
            idx=bisect.bisect_right(starts,t)-1
            if kind!='poster' and idx>=0 and t<groups[idx][-1]['e']+.12:
                CAPTION(im,groups[idx],t)
            rgb=im.convert('RGB')
            if frame_num==a+(b-a)//2:
                rgb.resize((270,480),Image.Resampling.BICUBIC).save(HERE/'qa'/f'{a:04d}-{kind}.jpg',quality=90)
            proc.stdin.write(rgb.tobytes())
        if kind=='motion':
            assert not list(moving)
        if kind=='journey':
            item['source_type']='score_graphic'
        print(a,b,kind,flush=True)
        book.append(item)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('Picture encode exit')
    (HERE/'091-edl.json').write_text(json.dumps({'fps':FPS,'total_frames':book[-1]['end'],'shots':book},indent=2)+'\n')


def main():
    cover().save(HERE/'poster.png')
    poster(2).save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    extract()
    render()


if __name__=='__main__':
    main()
