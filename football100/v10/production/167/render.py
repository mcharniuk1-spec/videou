#!/usr/bin/env python3
"""Episode 167 assembly with intact awards footage and separate comic scenes."""

import argparse
import json
from functools import lru_cache
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image,ImageDraw,ImageOps

ROOT=Path(__file__).resolve().parent
ART=ROOT/'art'
BRAND=ROOT.parents[2]/'brand'/'portrait'
SOURCE=ROOT/'media/white-house-ceremony-480p.webm'
CORE=runpy.run_path(str(ROOT.parent/'176'/'render.py'))
label,box,at,rgba,caption=(CORE[x] for x in ('label','box','at','rgba','caption'))
W,H,FPS=1080,1920,24
PW,PH=940,528
NAVY=(8,16,30)
GOLD=(250,196,75)
ICE=(135,209,243)
RED=(233,76,80)
P=Image.Resampling.LANCZOS
PHOTOS={
    'yamal':('yamal-20260719.jpg','LAMINE YAMAL',(.43,.34)),
    'messi':('messi-20260719.jpg','LIONEL MESSI',(.30,.33)),
    'ferran':('ferran-20260719.jpg','FERRAN TORRES',(.49,.26)),
}


@lru_cache(maxsize=3)
def base(scale=1):
    layer=ImageOps.fit(rgba(ART/'stadium.png'),(W*scale,H*scale),method=P)
    tint=Image.new('RGBA',layer.size,(2,11,26,145))
    return Image.alpha_composite(layer,tint).convert('RGB')


def logo(canvas,scale=1):
    at(canvas,rgba(BRAND/'aboutfootball_corner_badge.png'),(62,95,242,65),scale)


def source_label(draw,category,scale=1):
    label(draw,62,218,category,26,GOLD,width=860,bold=False,scale=scale)
    draw.rectangle(tuple(round(i*scale) for i in (62,251,936,255)),fill=GOLD)


@lru_cache(maxsize=16)
def photograph(key,width,height,scale):
    name,_,centering=PHOTOS[key]
    return ImageOps.fit(rgba(ROOT/'media'/name),(width*scale,height*scale),method=P,centering=centering)


def panel(canvas,key,x,y,width,height,scale=1):
    draw=ImageDraw.Draw(canvas)
    border=RED if key!='messi' else ICE
    box(draw,(x-3,y-3,x+width+3,y+height+3),border,scale=scale)
    canvas.paste(photograph(key,width,height,scale),(x*scale,y*scale))
    box(draw,(x,y+height-60,x+width,y+height),NAVY,scale=scale)
    label(draw,x+15,y+height-29,PHOTOS[key][1],30,width=width-30,scale=scale)


def poster(scale):
    canvas=base(scale).copy();draw=ImageDraw.Draw(canvas)
    logo(canvas,scale)
    label(draw,926,127,'ABOUTFOOTBALL.UK',23,GOLD,anchor='rm',scale=scale)
    source_label(draw,'WORLD CUP FINAL  /  19 JUL 2026',scale)
    label(draw,59,335,'MESSI VS YAMAL?',108,width=884,scale=scale)
    label(draw,62,434,'FERRAN WON THE FINAL.',67,GOLD,width=880,scale=scale)
    panel(canvas,'messi',62,505,420,528,scale)
    panel(canvas,'yamal',503,505,420,528,scale)
    panel(canvas,'ferran',62,1055,861,348,scale)
    box(draw,(62,1431,923,1560),GOLD,scale=scale)
    label(draw,78,1498,'106′',118,NAVY,width=305,scale=scale)
    label(draw,902,1470,'SPAIN 1–0 ARGENTINA',35,NAVY,anchor='rm',width=503,scale=scale)
    label(draw,901,1522,'AFTER EXTRA TIME',26,NAVY,anchor='rm',width=470,bold=False,scale=scale)
    label(draw,62,1597,'EXACT FINAL PHOTOS · BRYAN BERLIN / WIKIPORTRAITS · CC BY-SA 4.0',19,GOLD,width=860,bold=False,scale=scale)
    return canvas


def screen(category):
    canvas=base().copy();draw=ImageDraw.Draw(canvas)
    logo(canvas);source_label(draw,category)
    return canvas,draw


def documentary(shot,image):
    canvas,draw=screen('POST-MATCH CEREMONY  /  19 JUL 2026')
    label(draw,61,361,shot['headline'],75,width=885)
    label(draw,63,429,shot['detail'],29,GOLD,width=877,bold=False)
    x,y=62,527
    box(draw,(x-4,y-4,x+PW+4,y+PH+4),GOLD)
    canvas.paste(image,(x,y))
    label(draw,63,1094,'THE WHITE HOUSE  /  ORIGINAL FIELD-LEVEL CAMERA',25,GOLD,width=875,bold=False)
    label(draw,63,1141,'WORLD CUP FINAL AWARDS  /  EAST RUTHERFORD',21,ICE,width=875,bold=False)
    return canvas


def static_card(shot):
    key=shot['scene']
    if key=='outro':
        canvas,draw=screen('ABOUT FOOTBALL')
        at(canvas,rgba(BRAND/'aboutfootball_lockup_stacked.png'),(264,423,522,376))
        label(draw,531,906,'ABOUTFOOTBALL.UK',58,GOLD,anchor='mm')
        label(draw,534,1020,'WHAT DECIDED THE FINAL?',41,anchor='mm',width=910)
        return canvas
    canvas,draw=screen('MATCH PHOTO  /  19 JUL 2026')
    _,name,_=PHOTOS[key]
    label(draw,62,352,name,76,width=898)
    panel(canvas,key,65,461,855,650)
    label(draw,65,1156,'BRYAN BERLIN / WIKIPORTRAITS · CC BY-SA 4.0',25,GOLD,bold=False,width=850)
    label(draw,65,1302,shot['headline'],61,width=856)
    return canvas


def prepare_layers():
    folder=ART/'cels'; folder.mkdir(exist_ok=True)
    for filename,names in [('actors.png',('yamal','messi','nico','ferran')),
                           ('props.png',('ball','goal','red',None))]:
        atlas=rgba(ART/filename);w,h=atlas.size
        for i,name in enumerate(names):
            if not name:continue
            x,y=i%2*w//2,i//2*h//2
            x1,y1=(i%2+1)*w//2,(i//2+1)*h//2
            layer=atlas.crop((x,y,x1,y1))
            bounds=layer.getchannel('A').getbbox()
            assert bounds,(filename,name)
            layer.crop(bounds).save(folder/f'{name}.png')


@lru_cache(maxsize=36)
def cel(name,height):
    im=rgba(ART/'cels'/f'{name}.png')
    return im.resize((round(height*im.width/im.height),height),P)


def place(canvas,name,x,y,height,rotation=0):
    im=cel(name,int(height))
    if rotation:im=im.rotate(rotation,Image.Resampling.BICUBIC,expand=True)
    canvas.paste(im,(round(x-im.width/2),round(y-im.height/2)),im)


def motion(key,q):
    canvas,draw=screen('COMIC RECONSTRUCTION  /  WORLD CUP FINAL')
    if key=='red':
        place(canvas,'red',503,694,288,int(18-24*q))
        label(draw,64,396,'90+3′',132,GOLD)
        label(draw,64,947,'SECOND YELLOW',77,width=870)
        label(draw,64,1059,'ENZO FERNÁNDEZ',51,width=805)
        label(draw,64,1200,'ARGENTINA DOWN TO TEN',47,ICE,width=820)
        return canvas
    if key=='build':
        place(canvas,'yamal',299+72*q,1016,595,int(-6+11*q))
        x,y=359+523*q,1263-54*q
        headline='YAMAL KEEPS IT ALIVE'
        detail='THE BALL GOES WIDE TO PEDRO PORRO'
    elif key=='cross':
        place(canvas,'goal',636,898,297)
        x,y=917-491*q,1223-555*q+342*q*q
        headline='PEDRO PORRO CROSSES'
        detail='THE DELIVERY FINDS NICO WILLIAMS'
    elif key=='header':
        place(canvas,'nico',581-32*q,978-56*q,576,round(-10+18*q))
        x,y=826-623*q,1040-574*q+441*q*q
        headline='NICO HEADS IT BACK'
        detail='FERRAN TORRES IS IN THE MIDDLE'
    else:
        place(canvas,'goal',365,817,395)
        place(canvas,'ferran',697-68*q,1047-20*q,595,int(-7+13*q))
        x,y=650-329*q,1190-493*q
        headline='106′  FERRAN TORRES'
        detail='LEFT FOOT · UNDER THE BAR'
    for i in range(1,6):
        dx=i*18 if key!='build' else -i*18
        draw.ellipse((x+dx-7,y+6*i-7,x+dx+7,y+6*i+7),fill=GOLD)
    place(canvas,'ball',x,y,70,round(q*260))
    label(draw,58,381,headline,73,width=891)
    box(draw,(62,1334,928,1424),NAVY)
    label(draw,82,1378,detail,36,GOLD,width=820)
    return canvas


def timeline(timing):
    out=[]
    edges=[round(x['start']*FPS) for x in timing['beats']]+[round(timing['duration']*FPS)]
    def word(index,token):
        return round(next(z['start'] for z in timing['beats'][index]['words'] if z['word']==token)*FPS)
    def take(key,a,b,title='',detail='',source=None):
        assert a<b,(key,a,b)
        row=dict(scene=key,start_frame=a,end_frame=b,headline=title,detail=detail)
        if source is not None:row.update(source_in=source,source_out=round(source+(b-a)/FPS,4))
        out.append(row)
    def live(a,b,title,detail,source):
        take('ceremony',a,b,title,detail,source)
    take('poster',0,30)
    cut=word(0,'Then')
    live(30,cut,'MESSI’S ARGENTINA','THE RUNNERS-UP RECEIVE THEIR MEDALS',547.35)
    live(cut,edges[1],'SPAIN ON THE PODIUM','THE FINAL WAS SETTLED IN EXTRA TIME',1032.2)
    photo_cut=word(1,'Emiliano Martínez');cut=word(1,'At')
    take('yamal',edges[1],photo_cut,'YAMAL’S EARLY SHOT')
    live(photo_cut,cut,'LAMINE YAMAL','SPAIN’S NO. 19 AT THE CEREMONY',879.4)
    live(cut,edges[2],'0–0 AFTER 90','THE FINAL WENT TO EXTRA TIME',563.8)
    live(edges[2],edges[3],'FERRAN CAME ON AT 62′','SUBSTITUTION DURING THE MATCH',787.7)
    cut=word(3,'Argentina')
    take('red',edges[3],cut)
    live(cut,edges[4],'ARGENTINA PLAYED WITH TEN','SECOND YELLOW IN ADDED TIME',573.4)
    first=word(4,'Pedro Porro');second=word(4,'Nico')
    take('build',edges[4],first);take('cross',first,second);take('header',second,edges[5])
    cut=word(5,'Torres')
    live(edges[5],cut,'106′ · THE WINNER','FERRAN TORRES, SPAIN',1044.4)
    take('finish',cut,edges[6])
    cut=word(6,'Spain')
    take('messi',edges[6],cut,'MESSI’S 117′ SHOT BLOCKED')
    live(cut,edges[7],'SPAIN 1–0 ARGENTINA','FULL TIME AFTER EXTRA TIME',1062.35)
    cut=word(7,'It')+round(.45*(edges[8]-edges[7]))
    take('ferran',edges[7],cut,'HIS FIRST GOAL OF THE TOURNAMENT')
    live(cut,edges[8],'SPAIN’S SECOND WORLD CUP','THE ACTUAL TROPHY LIFT',1066.4)
    cut=word(8,'More')
    live(edges[8],cut,'WHAT DECIDED THE FINAL?','SPAIN CELEBRATES THE TITLE',1074.2)
    take('outro',cut,edges[9])
    assert all(a['end_frame']==b['start_frame'] for a,b in zip(out,out[1:]))
    return out


MOTION={'red','build','cross','header','finish'}


def reader(start,length):
    return sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(start),'-i',str(SOURCE),'-map','0:v:0','-an',
                     '-vf',f'fps={FPS},scale={PW}:{PH}:flags=lanczos','-frames:v',str(length),'-pix_fmt','rgb24',
                     '-f','rawvideo','-'],stdout=sp.PIPE)


def encode(shots, groups, silent):
    command=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
             '-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
             '-threads','4',str(silent)]
    starts=[group[0]['start'] for group in groups]
    opening=poster(1)
    with sp.Popen(command,stdin=sp.PIPE) as writer:
        for i,shot in enumerate(shots,1):
            a,b,key=(shot[x] for x in ('start_frame','end_frame','scene'))
            capture=reader(shot['source_in'],b-a) if 'source_in' in shot else None
            moving=key in MOTION
            folder=ART/'motion'/f'{i:02}-{key}'
            if moving:folder.mkdir(parents=True,exist_ok=True)
            if not capture and not moving:fixed=opening if key=='poster' else static_card(shot)
            audit={a,(a+b)//2,b-1}
            try:
                for n in range(a,b):
                    if capture:
                        raw=capture.stdout.read(PW*PH*3)
                        if len(raw)!=PW*PH*3:raise RuntimeError(f'Original source ended at frame {n}')
                        canvas=documentary(shot,Image.frombytes('RGB',(PW,PH),raw))
                    elif moving:
                        canvas=motion(key,(n-a)/max(1,b-a-1))
                        canvas.resize((540,960),Image.Resampling.BOX).save(folder/f'{n-a:04}.png',compress_level=2)
                    else:
                        canvas=fixed.copy()
                    if key!='poster':caption(canvas,n/FPS,groups,starts)
                    writer.stdin.write(canvas.tobytes())
                    if n in audit:canvas.resize((270,480),P).save(ROOT/'qa'/f'{i:02}-{key}-{n:04}.jpg',quality=87)
            finally:
                if capture:
                    capture.stdout.close()
                    if capture.wait()!=0:raise RuntimeError(f'Source decode failed in shot {i}')
            print(f'{i:02}/{len(shots)} {key}',flush=True)
        writer.stdin.close()
        if writer.wait()!=0:raise RuntimeError('Picture did not encode')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--poster-only',action='store_true')
    args=ap.parse_args()
    poster(1).save(ROOT/'poster.jpg',quality=92,subsampling=0)
    poster(2).save(ROOT/'poster-4k.jpg',quality=95,subsampling=0)
    if args.poster_only:return
    prepare_layers()
    timing=json.loads((ROOT/'167-voice-timing.json').read_text())
    shots=timeline(timing)
    duration=shots[-1]['end_frame']/FPS
    groups=CORE['caption_groups'](timing)
    doc={'fps':FPS,'duration':duration,'source':'media/white-house-ceremony-480p.webm','shots':shots}
    (ROOT/'167-edit-timeline.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
    srt=ROOT/'167.srt';srt.write_text(srt.read_text().upper())
    from sound import render_mix_layers
    bed=render_mix_layers(shots,FPS,duration)
    silent=ROOT/'167-picture.mp4'
    encode(shots,groups,silent)
    samples=round(48_000*duration)
    filters=('[1:a]pan=stereo|c0=c0|c1=c0[speech];[speech][2:a]amix=inputs=2:normalize=0,'
             'loudnorm=I=-14:TP=-1.5:LRA=8,'
             f'aresample=48000,apad=whole_len={samples},atrim=end_sample={samples},asetpts=N/SR/TB[a]')
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(silent),'-i',str(ROOT/'167-voice.wav'),'-i',str(bed),
            '-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags',
            '+faststart',str(ROOT/'167-upload.mp4')],check=True)
    silent.unlink()


if __name__=='__main__':main()
