#!/usr/bin/env python3
"""Assemble episode 155 with full-frame Lusa footage and source-timed captions."""

import argparse
import json
from functools import lru_cache
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'art'
BRAND = ROOT.parents[2] / 'brand' / 'portrait'
SOURCE = ROOT / 'media' / 'lusa-20230322-original.webm'
SHARED = runpy.run_path(str(ROOT.parent / '176' / 'render.py'))
label, at, box, rgba, caption = (SHARED[name] for name in ('label','at','box','rgba','caption'))
P = Image.Resampling.LANCZOS
W,H,FPS = 1080,1920,24
PW,PH = 928,522
NAVY = (6,15,28)
GOLD = (251,194,81)
CREAM = (255,246,233)
PALE = (182,202,210)
QUOTE_SECONDS = 119/FPS


@lru_cache(maxsize=3)
def background(scale=1):
    canvas = ImageOps.fit(rgba(ART/'portugal-stadium.png'), (W*scale,H*scale), method=P)
    tint = Image.new('RGBA',canvas.size,(2,11,26,125))
    return Image.alpha_composite(canvas,tint).convert('RGB')


def logo(canvas, scale=1):
    at(canvas,rgba(BRAND/'aboutfootball_corner_badge.png'),(58,100,258,69),scale)


def caption_source(draw, title, *, scale=1):
    label(draw,62,222,title,27,GOLD,width=860,scale=scale,bold=False)
    draw.rectangle(tuple(round(i*scale) for i in (62,251,920,255)),fill=GOLD)


def poster(scale):
    canvas = background(scale).copy()
    draw = ImageDraw.Draw(canvas)
    logo(canvas,scale)
    label(draw,908,135,'ABOUTFOOTBALL.UK',23,GOLD,anchor='rm',scale=scale)
    caption_source(draw,'PORTUGAL  /  THE DECISION  /  MARCH 2023',scale=scale)
    label(draw,60,319,'RONALDO ALMOST',99,width=871,scale=scale)
    label(draw,60,435,'QUIT PORTUGAL.',98,width=870,scale=scale)
    box(draw,(60,518,932,1012),GOLD,scale=scale)
    at(canvas,rgba(ROOT/'media/lusa-20230322-still.png'),(64,522,864,486),scale)
    label(draw,64,1037,'PRESS CONFERENCE  /  22 MAR 2023  /  AGÊNCIA LUSA',21,GOLD,width=855,bold=False,scale=scale)
    photo = rgba(ROOT/'media/martinez-20260331.jpg')
    at(canvas,photo,(65,1090,190,285),scale)
    box(draw,(65,1335,255,1404),NAVY,scale=scale)
    label(draw,72,1355,'ROBERTO MARTÍNEZ',20,width=174,scale=scale)
    label(draw,72,1383,'ARCHIVE  /  31 MAR 2026',14,GOLD,width=175,scale=scale,bold=False)
    label(draw,297,1124,'HIS NEXT CAP',50,width=620,scale=scale)
    label(draw,297,1203,'BROKE A RECORD.',59,width=627,scale=scale)
    box(draw,(294,1242,925,1426),GOLD,scale=scale)
    label(draw,315,1323,'197',139,NAVY,width=300,scale=scale)
    label(draw,899,1287,'MEN’S',32,NAVY,width=310,anchor='rm',scale=scale)
    label(draw,899,1330,'CAPS RECORD',31,NAVY,width=310,anchor='rm',scale=scale)
    label(draw,899,1374,'23 MAR 2023',25,NAVY,width=300,anchor='rm',bold=False,scale=scale)
    label(draw,65,1472,'PORTUGAL  4–0  LIECHTENSTEIN  /  RONALDO 51′ + 63′',28,GOLD,width=857,scale=scale)
    label(draw,65,1509,'LUSA · CC BY 3.0  /  BRYAN BERLIN · WIKIPORTRAITS · CC BY-SA 4.0',18,PALE,width=851,bold=False,scale=scale)
    return canvas


def save_posters():
    poster(1).save(ROOT/'poster.jpg',quality=95,subsampling=0)
    poster(2).save(ROOT/'poster-4k.jpg',quality=95,subsampling=0)


def shifted_captions(timing, insertion):
    groups = []
    anchor = insertion/FPS
    for i,beat in enumerate(timing['beats']):
        offset = QUOTE_SECONDS if i else 0
        words = [{**word,'start':word['start']+offset,'end':word['end']+offset} for word in beat['words']]
        groups.extend(words[j:j+3] for j in range(0,len(words),3))
        if i == 0:
            groups.extend([
                [{'word':'I WON’T LIE.','start':anchor+.02,'end':anchor+1.23}],
                [{'word':'IN LIFE,','start':anchor+1.97,'end':anchor+2.99}],
                [{'word':'YOU HAVE TO WEIGH','start':anchor+3.03,'end':anchor+4.03}],
                [{'word':'EVERYTHING UP.','start':anchor+4.03,'end':anchor+QUOTE_SECONDS-.04}],
            ])
    return groups


def srt_time(seconds):
    seconds,millis = divmod(round(seconds*1000),1000)
    mins,seconds = divmod(seconds,60)
    return f'00:{mins:02}:{seconds:02},{millis:03}'


def write_captions(groups):
    chunks = []
    for i,group in enumerate(groups,1):
        words = ' '.join(word['word'] for word in group).upper()
        chunks.append(f'{i}\n{srt_time(group[0]["start"])} --> {srt_time(group[-1]["end"])}\n{words}\n')
    (ROOT/'155.srt').write_text('\n'.join(chunks)+'\n')


def plan(timing):
    edges = [round(row['start']*FPS)+(119 if i else 0) for i,row in enumerate(timing['beats'])]
    total = round(timing['duration']*FPS)+119
    edges.append(total)
    timeline = []

    def shot(key,start,end,*,source=None,text='',category=''):
        assert start < end,(key,start,end)
        row = dict(scene=key,start_frame=start,end_frame=end,text=text,category=category)
        if source is not None:
            row['source_in'] = source
            row['source_out'] = round(source+(end-start)/FPS,4)
        timeline.append(row)

    def word(index,token):
        beat = timing['beats'][index]
        match = next(w for w in beat['words'] if w['word'] == token)
        return round(match['start']*FPS)+(119 if index else 0)

    ins = edges[1]-119
    shot('poster',0,30)
    shot('press',30,ins,source=120.52,text='CRISTIANO RONALDO',category='THE DECISION')
    shot('quote',ins,edges[1],source=0.0,text='HE WEIGHED HIS OPTIONS',category='ORIGINAL PORTUGUESE AUDIO')
    split = min(edges[1]+round(2.95*FPS),word(1,'After'))
    shot('press',edges[1],split,source=5.0,text='MARCH 2023',category='THE DECISION')
    shot('training',split,edges[2],source=9.5,text='AFTER THE WORLD CUP EXIT',category='THE DECISION')
    split = edges[2]+round((edges[3]-edges[2])*.49)
    shot('training',edges[2],split,source=35.9,text='HE SPOKE WITH HIS FAMILY',category='THE DECISION')
    shot('training',split,edges[3],source=50.4,text='HE CHOSE TO STAY',category='THE DECISION')
    split = edges[3]+round((edges[4]-edges[3])*.58)
    shot('martinez',edges[3],split)
    shot('training',split,edges[4],source=66.2,text='A NEW COACH, A NEW CYCLE',category='THE RETURN')
    split = word(4,'Cap')
    shot('training',edges[4],split,source=111.1,text='THE FINAL SESSION BEFORE LIECHTENSTEIN',category='THE RETURN')
    shot('walk',split,edges[5])
    split = word(5,"men's")
    shot('training',edges[5],split,source=74.4,text='THE RECORD TO BEAT  /  196',category='THE RETURN')
    shot('cap',split,edges[6])
    split = word(6,'Ronaldo')
    shot('score',edges[6],split)
    shot('strike',split,edges[7])
    split = word(7,'two')
    shot('press',edges[7],split,source=124.15,text='2023 PRESS CONFERENCE',category='CAREER CONTEXT')
    shot('retired',split,edges[8])
    split = word(8,'More')
    shot('training',edges[8],split,source=80.7,text='WOULD YOU HAVE STAYED?',category='THE DECISION')
    shot('outro',split,edges[9])
    assert all(a['end_frame']==b['start_frame'] for a,b in zip(timeline,timeline[1:]))
    return timeline,ins


def screen(category):
    canvas = background().copy()
    draw = ImageDraw.Draw(canvas)
    logo(canvas)
    caption_source(draw,category)
    return canvas,draw


def documentary(shot,source_picture):
    key=shot['scene']
    canvas,draw=screen(shot['category'])
    label(draw,62,360,'CRISTIANO RONALDO' if key in {'quote','press'} else 'PORTUGAL TRAINING',62,width=880)
    label(draw,64,424,'CIDADE DO FUTEBOL  /  22 MAR 2023',25,GOLD,bold=False)
    x,y=62,523
    box(draw,(x-3,y-3,x+PW+3,y+PH+3),GOLD)
    canvas.paste(source_picture,(x,y))
    label(draw,64,1083,'AGÊNCIA LUSA  /  CC BY 3.0',25,GOLD,bold=False)
    label(draw,64,1230,shot['text'],63,width=886)
    return canvas


def static_card(key):
    labels={'martinez':'THE NEW COACH','cap':'THE MEN’S INTERNATIONAL RECORD',
            'score':'EURO 2024 QUALIFYING  /  23 MAR 2023',
            'retired':'PORTUGAL CAREER  /  RETIRED IN 2026','outro':'ABOUT FOOTBALL'}
    canvas,draw=screen(labels[key])
    if key=='martinez':
        pic=rgba(ROOT/'media/martinez-20260331.jpg')
        at(canvas,pic,(260,416,480,720))
        label(draw,63,344,'ROBERTO MARTÍNEZ',67,width=883)
        label(draw,64,1177,'ARCHIVE  /  PORTUGAL  /  31 MAR 2026',27,GOLD,bold=False)
        label(draw,64,1218,'BRYAN BERLIN · WIKIPORTRAITS · CC BY-SA 4.0',23,PALE,bold=False)
    elif key=='cap':
        label(draw,65,543,'196 → 197',152,GOLD,width=860)
        label(draw,67,741,'BADER AL-MUTAWA TO RONALDO',42,width=849)
        label(draw,67,801,'23 MAR 2023  /  PORTUGAL V LIECHTENSTEIN',26,bold=False)
        label(draw,67,901,'FIFA  /  MEN’S INTERNATIONAL APPEARANCES',23,GOLD,bold=False)
    elif key=='score':
        label(draw,62,502,'PORTUGAL',71)
        label(draw,60,745,'4–0',223,GOLD,width=700)
        label(draw,62,945,'LIECHTENSTEIN',71,width=852)
        label(draw,67,1055,'RONALDO 51′ PENALTY  /  63′ FREE KICK',35,GOLD,width=840)
    elif key=='retired':
        label(draw,64,506,'234',195,GOLD,width=690)
        label(draw,72,661,'CAPS',59)
        label(draw,64,925,'146',195,GOLD,width=690)
        label(draw,72,1080,'GOALS',59)
        label(draw,72,1180,'FIFA CAREER TOTALS',28,PALE,bold=False)
    else:
        at(canvas,rgba(BRAND/'aboutfootball_lockup_stacked.png'),(270,440,510,367))
        label(draw,520,925,'ABOUTFOOTBALL.UK',54,GOLD,anchor='mm')
        label(draw,520,1065,'MORE FOOTBALL STORIES',29,anchor='mm',bold=False)
    return canvas


def prepare_cels():
    cels=ART/'cels'
    cels.mkdir(exist_ok=True)
    splitter=SHARED['split_attacking_cels']
    splitter.__globals__['ART']=ART
    splitter('ronaldo-cels.png',('ronaldo-seat','ronaldo-walk','ronaldo-kick'))
    props=rgba(ART/'cap-props.png')
    w,h=props.size
    for name,(col,row) in zip(('mic','tickets','ball','goal'),((0,0),(1,0),(0,1),(1,1))):
        cel=props.crop((col*w//2,row*h//2,(col+1)*w//2,(row+1)*h//2))
        cel.crop(cel.getchannel('A').getbbox()).save(cels/f'{name}.png')


@lru_cache(maxsize=24)
def cel(name,height):
    pic=rgba(ART/'cels'/f'{name}.png')
    return pic.resize((round(height*pic.width/pic.height),height),P)


def center(canvas,name,x,y,height,rotation=0):
    pic=cel(name,height)
    if rotation:
        pic=pic.rotate(rotation,Image.Resampling.BICUBIC,expand=True)
    canvas.paste(pic,(round(x-pic.width/2),round(y-pic.height/2)),pic)


def motion(key,q):
    canvas,draw=screen('COMIC RECONSTRUCTION  /  23 MAR 2023')
    if key=='walk':
        center(canvas,'ronaldo-walk',490+59*q,973,round(529+88*q))
        center(canvas,'tickets',767,579-47*q,226,round(8-9*q))
        label(draw,62,391,'THE NEXT CAP',71,width=850)
        box(draw,(62,1280,920,1377),NAVY)
        label(draw,83,1329,'197TH APPEARANCE FOR PORTUGAL',37,GOLD,width=810)
    else:
        is_penalty=q<.53
        progress=min(1,q/.53) if is_penalty else (q-.53)/.47
        center(canvas,'goal',376,841,377)
        center(canvas,'ronaldo-kick',675-49*progress,1038,520)
        x=614-308*progress
        y=1180-242*progress-(92 if not is_penalty else 37)*4*progress*(1-progress)
        center(canvas,'ball',x,y,69,round(275*progress))
        if progress>.16:
            for i in range(1,5):
                radius=5-i/2
                px=x+12*i
                py=y+10*i
                draw.ellipse((px-radius,py-radius,px+radius,py+radius),fill=GOLD)
        label(draw,64,378,'TWO GOALS ON RECORD NIGHT',54,width=852)
        box(draw,(62,1280,920,1377),NAVY)
        label(draw,82,1329,'51′ PENALTY' if is_penalty else '63′ FREE KICK',41,GOLD,width=810)
    return canvas


def frame_reader(start,length):
    return sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(start),'-i',str(SOURCE),
                     '-map','0:v:0','-an','-vf',f'fps={FPS},scale={PW}:{PH}:flags=lanczos',
                     '-frames:v',str(length),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)


def encode(shots,groups,picture):
    commands=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
              '-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','4',str(picture)]
    starts=[group[0]['start'] for group in groups]
    opening=poster(1)
    with sp.Popen(commands,stdin=sp.PIPE) as writer:
        for i,shot in enumerate(shots,1):
            start,end,key=(shot[x] for x in ('start_frame','end_frame','scene'))
            length=end-start
            reader=frame_reader(shot['source_in'],length) if 'source_in' in shot else None
            moving=key in {'walk','strike'}
            folder=ART/'motion'/f'{i:02}-{key}'
            if moving:
                folder.mkdir(parents=True,exist_ok=True)
            if not reader and not moving:
                fixed=opening if key=='poster' else static_card(key)
            check_frames={start, start+length//2, end-1}
            try:
                for n in range(start,end):
                    if reader:
                        raw=reader.stdout.read(PW*PH*3)
                        if len(raw)!=PW*PH*3:
                            raise RuntimeError(f'Source ended during shot {i} frame {n}')
                        canvas=documentary(shot,Image.frombytes('RGB',(PW,PH),raw))
                    elif moving:
                        canvas=motion(key,(n-start)/max(1,length-1))
                        canvas.resize((540,960),Image.Resampling.BOX).save(folder/f'{n-start:04}.png',compress_level=2)
                    else:
                        canvas=fixed.copy()
                    if key!='poster':
                        caption(canvas,n/FPS,groups,starts)
                    writer.stdin.write(canvas.tobytes())
                    if n in check_frames:
                        canvas.resize((270,480),P).save(ROOT/'qa'/f'{i:02}-{key}-{n:04}.jpg',quality=87)
            finally:
                if reader:
                    reader.stdout.close()
                    if reader.wait()!=0:
                        raise RuntimeError(f'Source decode failed in shot {i}')
            print(f'{i:02}/{len(shots)} {key}',flush=True)
        writer.stdin.close()
        if writer.wait()!=0:
            raise RuntimeError('Picture did not encode')


def mix_audio(quote_at,bed,duration):
    a=quote_at/FPS
    samples=round(48_000*duration)
    filters=(f'[0:a]atrim=end={a},asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=c0|c1=c0[v0];'
             f'[1:a]atrim=start=0:end={QUOTE_SECONDS},asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=c0|c1=c0,'
             f'volume=-2dB,afade=t=out:st={QUOTE_SECONDS-.08}:d=0.08[q];'
             f'[0:a]atrim=start={a},asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=c0|c1=c0[v1];'
             '[v0][q][v1]concat=n=3:v=0:a=1[d];[d][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=8,'
             f'aresample=48000,apad=whole_len={samples},atrim=end_sample={samples},asetpts=N/SR/TB[a]')
    output=ROOT/'155-final-mix.wav'
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(ROOT/'155-voice.wav'),'-i',str(SOURCE),'-i',str(bed),
            '-filter_complex',filters,'-map','[a]','-c:a','pcm_s16le',str(output)],check=True)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--poster-only',action='store_true')
    args=parser.parse_args()
    save_posters()
    if args.poster_only:
        return
    prepare_cels()
    timing=json.loads((ROOT/'155-voice-timing.json').read_text())
    shots,quote_at=plan(timing)
    duration=shots[-1]['end_frame']/FPS
    assert 45<=duration<=58,duration
    groups=shifted_captions(timing,quote_at)
    write_captions(groups)
    (ROOT/'155-edit-timeline.json').write_text(json.dumps({'fps':FPS,'duration':duration,'quote_at':quote_at/FPS,'shots':shots},indent=2)+'\n')
    from sound import render_mix_layers
    bed=render_mix_layers(shots,FPS,duration)
    picture=ROOT/'155-picture.mp4'
    encode(shots,groups,picture)
    audio=mix_audio(quote_at,bed,duration)
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(picture),'-i',str(audio),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',
            str(ROOT/'155-upload.mp4')],check=True)
    picture.unlink()


if __name__=='__main__':
    main()
