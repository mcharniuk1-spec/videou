#!/usr/bin/env python3
"""Assemble Dated Real Madrid signing footage, the original comic inserts and narration."""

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
SOURCE=ROOT/'media/realmadrid-original.webm'
CORE=runpy.run_path(str(ROOT.parent/'176'/'render.py'))
label,box,at,rgba,caption=(CORE[x] for x in ('label','box','at','rgba','caption'))
W,H,FPS=1080,1920,24
PW,PH=944,531
NAVY=(9,15,28)
GOLD=(255,200,94)
PALE=(222,211,197)
P=Image.Resampling.LANCZOS


@lru_cache(maxsize=3)
def base(scale=1):
    layer=ImageOps.fit(rgba(ART/'trophy-room.png'),(W*scale,H*scale),method=P)
    tint=Image.new('RGBA',layer.size,(8,13,28,144))
    return Image.alpha_composite(layer,tint).convert('RGB')


def logo(canvas,scale=1):
    at(canvas,rgba(BRAND/'aboutfootball_corner_badge.png'),(62,95,250,67),scale)


def source_label(draw,headline,scale=1):
    label(draw,62,221,headline,27,GOLD,width=860,bold=False,scale=scale)
    draw.rectangle(tuple(round(i*scale) for i in (62,250,935,254)),fill=GOLD)


def cover_image(canvas,filename,x,y,width,scale):
    assert width%16==0
    height=width*9//16
    box(ImageDraw.Draw(canvas),(x-3,y-3,x+width+3,y+height+3),GOLD,scale=scale)
    at(canvas,rgba(ROOT/'media'/filename),(x,y,width,height),scale)


def poster(scale):
    canvas=base(scale).copy();draw=ImageDraw.Draw(canvas)
    logo(canvas,scale)
    label(draw,933,129,'ABOUTFOOTBALL.UK',23,GOLD,anchor='rm',scale=scale)
    source_label(draw,'THE REAL MADRID SIGNING  /  7 NOV 2016',scale)
    label(draw,58,309,'RONALDO HELD UP',94,width=874,scale=scale)
    label(draw,59,404,'A 2021 SHIRT.',105,GOLD,width=871,scale=scale)
    cover_image(canvas,'ronaldo-2021-shirt.png',62,472,864,scale)
    cover_image(canvas,'ronaldo-florentino-signing.png',62,982,416,scale)
    label(draw,62,1240,'RONALDO & FLORENTINO PÉREZ',19,GOLD,width=416,bold=False,scale=scale)
    label(draw,510,1035,'HE LEFT MADRID',52,width=415,scale=scale)
    label(draw,510,1127,'IN 2018.',97,GOLD,width=412,scale=scale)
    label(draw,510,1207,'1 YEAR 8 MONTHS AFTER SIGNING',22,width=416,bold=False,scale=scale)
    box(draw,(62,1280,926,1442),GOLD,scale=scale)
    label(draw,80,1357,'€100M',98,NAVY,width=441,scale=scale)
    label(draw,901,1337,'JUVENTUS FEE',38,NAVY,anchor='rm',width=414,scale=scale)
    label(draw,901,1389,'BEFORE EXTRAS',25,NAVY,anchor='rm',width=406,bold=False,scale=scale)
    label(draw,62,1491,'REAL MADRID · TWO 7 NOV 2016 FRAMES · CC BY 3.0',20,GOLD,width=860,bold=False,scale=scale)
    return canvas


def screen(category):
    canvas=base().copy();draw=ImageDraw.Draw(canvas)
    logo(canvas);source_label(draw,category)
    return canvas,draw


def documentary(shot,source_picture):
    canvas,draw=screen('ORIGINAL SIGNING FILM  /  7 NOV 2016')
    label(draw,61,356,shot['headline'],75,width=885)
    label(draw,63,426,shot['detail'],29,GOLD,width=877,bold=False)
    x,y=62,516
    box(draw,(x-4,y-4,x+PW+4,y+PH+4),GOLD)
    canvas.paste(source_picture,(x,y))
    label(draw,65,1087,'REAL MADRID  /  OFFICIAL CLUB CAMERA  /  CC BY 3.0',25,GOLD,width=895,bold=False)
    if shot['metric']:
        box(draw,(62,1160,936,1330),NAVY)
        label(draw,78,1227,shot['metric'],59,GOLD,width=822)
        label(draw,78,1283,shot['metric_detail'],27,PALE,width=823,bold=False)
    return canvas


def prepare_layers():
    bounds={'ronaldo':(0,0),'perez':(1,0),'pen':(2,0),'shirt':(0,1),'cup':(1,1),'calendar':(2,1)}
    folder=ART/'cels';folder.mkdir(exist_ok=True)
    atlas=rgba(ART/'cels-atlas.png');w,h=atlas.size
    # The generated atlas has translucent white backplates. Only the higher alpha cels enter the scene.
    transfer=[max(0,min(255,round((x-222)*255/25))) for x in range(256)]
    for key,(col,row) in bounds.items():
        x,y=col*w//3,row*h//2
        layer=atlas.crop((x,y,(col+1)*w//3,(row+1)*h//2))
        layer.putalpha(layer.getchannel('A').point(transfer))
        bb=layer.getchannel('A').getbbox()
        assert bb,key
        if key=='cup':
            layer=layer.crop((bb[0],bb[1],bb[0]+355,bb[3]))
            bb=layer.getchannel('A').getbbox()
        layer.crop(bb).save(folder/f'{key}.png')
    story=rgba(ART/'storyboard.png')
    w,h=story.size
    for i,name in enumerate(('ink','deal','calendar')):
        story.crop((0,i*h//3,w,(i+1)*h//3)).convert('RGB').save(folder/f'strip-{name}.jpg',quality=96)


@lru_cache(maxsize=64)
def cel(name,height):
    im=rgba(ART/'cels'/f'{name}.png')
    return im.resize((round(height*im.width/im.height),height),P)


def place(canvas,name,x,y,height,rotation=0):
    im=cel(name,int(height))
    if rotation:im=im.rotate(rotation,Image.Resampling.BICUBIC,expand=True)
    canvas.paste(im,(round(x-im.width/2),round(y-im.height/2)),im)


@lru_cache(maxsize=6)
def strip(name):
    im=rgba(ART/'cels'/f'strip-{name}.jpg')
    return im.resize((890,round(890*im.height/im.width)),P)


def comic(key,q):
    canvas,draw=screen('COMIC INSERT  /  CONTRACT TIMELINE')
    if key=='cup':
        label(draw,61,424,'TWO EUROPEAN TITLES',80,width=878)
        place(canvas,'cup',290,940,round(375+30*min(1,q*2)),round(5-8*q))
        place(canvas,'cup',727,961,round(351+48*q),round(-6+6*q))
        label(draw,286,1249,'2017',99,GOLD,anchor='mm')
        label(draw,729,1249,'2018',99,GOLD,anchor='mm')
        label(draw,507,1342,'REAL MADRID · CHAMPIONS LEAGUE',31,anchor='mm',width=852)
        return canvas

    frame=strip(key)
    box(draw,(61,515,958,521+frame.height),GOLD)
    canvas.paste(frame,(65,519))
    if key=='ink':
        label(draw,60,388,'THE DEAL RAN TO 2021',81,width=875)
        place(canvas,'pen',765,1123-28*q,265,round(-11+15*q))
        label(draw,72,1098,'7 NOV 2016',55,GOLD,width=535)
        label(draw,73,1183,'SIGNED IN MADRID',33,width=555)
        place(canvas,'perez',533,1265,155,round(-5+4*q))
    elif key=='deal':
        label(draw,60,388,'JUVENTUS AGREED A FEE',76,width=871)
        box(draw,(63,1010,929,1350),NAVY)
        label(draw,69,1154,'€100M',157,GOLD,width=646)
        label(draw,73,1284,'BEFORE ADDITIONAL COSTS',42,width=825)
        place(canvas,'ronaldo',813,1112+24*(1-q),240,round(4*(1-q)))
    else:
        label(draw,60,388,'THE CONTRACT CLOCK',77,width=875)
        place(canvas,'calendar',827,1149-21*q,186,round(-7+13*q))
        label(draw,71,1094,'1 YEAR 8 MONTHS',75,GOLD,width=620)
        label(draw,73,1170,'FROM SIGNING TO TRANSFER',32,width=637)
        label(draw,72,1289,'NOV 2016',38,GOLD,width=316)
        label(draw,591,1289,'JUL 2018',38,GOLD,width=313)
        place(canvas,'shirt',834,1266,100,round(10-12*q))
        draw.line((84,1351,880,1351),fill=PALE,width=7)
        pos=84+round(796*q);draw.line((84,1351,pos,1351),fill=GOLD,width=12)
        draw.ellipse((pos-14,1337,pos+14,1365),fill=GOLD)
    return canvas


def timeline(timing):
    shots=[]
    edges=[round(b['start']*FPS) for b in timing['beats']]+[round(timing['duration']*FPS)]
    def at_word(index,text):
        return round(next(w['start'] for w in timing['beats'][index]['words'] if w['word']==text)*FPS)
    def shot(key,a,b,title='',detail='',source=None,metric='',metric_detail=''):
        assert a<b,(key,a,b)
        rec=dict(scene=key,start_frame=a,end_frame=b,headline=title,detail=detail,metric=metric,metric_detail=metric_detail)
        if source is not None:rec.update(source_in=source,source_out=round(source+(b-a)/FPS,4))
        shots.append(rec)
    shot('poster',0,30)
    shot('archive',30,edges[1],'LOOK AT THE SHIRT','THE NUMBER IS THE CONTRACT YEAR',40.09)
    cut=at_word(1,'contract')
    shot('archive',edges[1],cut,'REAL MADRID RENEWAL','THE DEAL WAS DUE TO RUN TO SUMMER 2021',10.7)
    shot('ink',cut,edges[2])
    cut=at_word(2,'Florentino Pérez,')
    shot('archive',edges[2],cut,'THE SIGNATURE','CRISTIANO RONALDO SIGNS THE EXTENSION',2.7)
    shot('archive',cut,edges[3],'FLORENTINO PÉREZ','REAL MADRID’S PRESIDENT BESIDE RONALDO',6.05)
    shot('archive',edges[3],edges[4],'AGE 31 AT THE SIGNING','RONALDO’S STATED AMBITION',14.0,'PLAY TO 41','REPORTED AT THE NOVEMBER 2016 PRESS CONFERENCE')
    cut=at_word(4,'He')
    shot('archive',edges[4],cut,'THE HANDSHAKE','TWO MORE EUROPEAN TITLES WOULD FOLLOW',20.0)
    shot('cup',cut,edges[5])
    cut=at_word(5,'Juventus')
    shot('archive',edges[5],cut,'THE NEXT CHAPTER','THE TRANSFER WAS ANNOUNCED ON 10 JULY 2018',23.12)
    shot('deal',cut,edges[6])
    cut=at_word(6,'That')
    shot('calendar',edges[6],cut)
    shot('archive',cut,edges[7],'HE LEFT IN 2018','THE SHIRT IN THIS ARCHIVE STILL SAYS 2021',35.12)
    cut=at_word(7,'More')
    shot('archive',edges[7],cut,'WHICH SHIRT NUMBER STICKS?','CRISTIANO RONALDO AND FLORENTINO PÉREZ',31.72)
    shot('poster',cut,edges[8])
    assert all(a['end_frame']==b['start_frame'] for a,b in zip(shots,shots[1:]))
    return shots


MOTION={'ink','cup','deal','calendar'}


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
            folder=ROOT/'frames'/f'{i:02}-{key}'
            if moving:folder.mkdir(parents=True,exist_ok=True)
            review={a,(a+b)//2,b-1}
            try:
                for n in range(a,b):
                    if capture:
                        raw=capture.stdout.read(PW*PH*3)
                        if len(raw)!=PW*PH*3:raise RuntimeError(f'Original source ended at frame {n}')
                        canvas=documentary(shot,Image.frombytes('RGB',(PW,PH),raw))
                    elif moving:
                        canvas=comic(key,(n-a)/max(1,b-a-1))
                        canvas.resize((540,960),Image.Resampling.BOX).save(folder/f'{n-a:04}.png',compress_level=2)
                    else:
                        canvas=opening.copy()
                    if key!='poster':caption(canvas,n/FPS,groups,starts)
                    writer.stdin.write(canvas.tobytes())
                    if n in review:canvas.resize((270,480),P).save(ROOT/'qa'/f'{i:02}-{key}-{n:04}.jpg',quality=87)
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
    timing=json.loads((ROOT/'138-voice-timing.json').read_text())
    shots=timeline(timing)
    duration=shots[-1]['end_frame']/FPS
    groups=CORE['caption_groups'](timing)
    doc={'fps':FPS,'duration':duration,'source':'media/realmadrid-original.webm','shots':shots}
    (ROOT/'138-edit-timeline.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
    srt=ROOT/'138.srt';srt.write_text(srt.read_text().upper())
    from sound import render_mix_layers
    bed=render_mix_layers(shots,FPS,duration)
    silent=ROOT/'138-picture.mp4'
    encode(shots,groups,silent)
    samples=round(48_000*duration)
    filters=('[1:a]pan=stereo|c0=c0|c1=c0[speech];[speech][2:a]amix=inputs=2:normalize=0,'
             'loudnorm=I=-14:TP=-1.5:LRA=8,'
             f'aresample=48000,apad=whole_len={samples},atrim=end_sample={samples},asetpts=N/SR/TB[a]')
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(silent),'-i',str(ROOT/'138-voice.wav'),'-i',str(bed),
            '-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags',
            '+faststart',str(ROOT/'138-upload.mp4')],check=True)
    silent.unlink()


if __name__=='__main__':main()
