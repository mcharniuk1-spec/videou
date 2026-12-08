#!/usr/bin/env python3
"""Cut Real Madrid’s original Cibeles camera into the 2017 parade story."""
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
PRODUCTION=ROOT.parents[1]
EDIT=runpy.run_path(str(PRODUCTION/'151/wwc2023-carmona/render.py'))
BASE=runpy.run_path(str(PRODUCTION/'178/render.py'))
line,stamp=(BASE[k] for k in ('line','stamp'))
open_image=EDIT['open_image']
render_silent=EDIT['render_silent']
SOURCE=ROOT/'media/real-madrid-cibeles-original.mp4'
BRAND=PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
ASSET=ROOT/'art/cibeles-original-rgba.png'
W,H,FPS=1080,1920,24
TOTAL=816
OVERLAYS=[('cover',0,14),('parade context',14,30),('comic accent',659,699)]
TITLE='REAL MADRID WON EUROPE. THEN THEY DRESSED A STATUE.'
WHITE,GOLD,INK=(252,249,237),(255,210,100),(15,22,42)
P=Image.Resampling.LANCZOS


def cuts():
    windows=[
        (0,63,87.05,'Ramos lifts the trophy beside Marcelo above Cibeles'),
        (63,117,75.8,'Cibeles and the CHAMP12NS display'),
        (117,177,18.42,'Champions bus approaches with the cup at the front'),
        (177,227,68.25,'Cristiano Ronaldo calls to the crowd'),
        (227,291,47.02,'Ramos, Marcelo and the cup on the bus'),
        (291,349,70.54,'Madrid players with the 12 on their commemorative shirts'),
        (349,421,30.05,'Crowds line the route around Cibeles'),
        (421,480,83.17,'The crowd waits at the fountain'),
        (480,539,33.73,'The open-top bus reaches the square in confetti'),
        (539,576,78.39,'Ramos and Marcelo walk up together'),
        (576,606,90.68,'The cup is held overhead'),
        (606,659,98.38,'The captains place the colours around the statue'),
        (659,701,102.2,'Ramos leans in next to Cibeles and Marcelo'),
        (701,758,104.06,'Ramos and Marcelo stand over the dressed statue'),
        (758,TOTAL,108.12,'The bus thanks Madrid supporters on the way out'),
    ]
    return [dict(first=a,end=b,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,s,label in windows]


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),INK)
    d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        u=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(19+16*u),round(36-13*u),round(65-16*u)))
    for a in range(-260,1450,51):
        d.line((xy((a,430)),xy((a-320,1710))),fill=(33,61,97),width=scale)
    d.ellipse(xy((428,1028,1237,1837)),fill=(38,61,102),outline=GOLD,width=2*scale)
    cel=open_image(ASSET).convert('RGBA')
    cel.thumbnail(xy((465,465)),P)
    c.paste(cel,xy((611,1044)),cel)
    c.paste(open_image(ROOT/'media/still-dressed-cibeles.jpg').resize(xy((976,549)),P),xy((52,475)))
    d.rectangle(xy((50,473,1030,1026)),outline=WHITE,width=3*scale)
    c.paste(open_image(ROOT/'media/still-ronaldo.jpg').resize(xy((581,327)),P),xy((52,1066)))
    d.rectangle(xy((50,1064,635,1395)),outline=WHITE,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((247,67)),P)
    c.paste(badge,xy((52,75)),badge)
    line(d,52*scale,199*scale,'REAL MADRID  ·  2017',33*scale,GOLD,972*scale,2*scale,'lm',False)
    line(d,52*scale,288*scale,'THEY DRESSED',109*scale,WHITE,970*scale,3*scale,'lm')
    line(d,52*scale,394*scale,'A STATUE.',126*scale,GOLD,970*scale,3*scale,'lm')
    line(d,52*scale,1492*scale,'12TH EUROPEAN CUP',89*scale,WHITE,977*scale,3*scale,'lm')
    line(d,56*scale,1587*scale,'4–1 IN CARDIFF',63*scale,GOLD,970*scale,3*scale,'lm')
    return c


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    matches=[('REAL','MADRID'),('THEIR','CAPTAINS'),('A','STATUE'),('JUNE','THIRD'),
             ('CRISTIANO','RONALDO'),('SCORED','TWICE'),('EUROPEAN','CUP'),('FIRST','TIME'),
             ('CHAMPIONS','LEAGUE'),('NEXT','DAY'),('OPEN-TOP','BUS'),
             ('RAMOS','AND','MARCELO'),('THE','TROPHY'),('THE','SCARF'),('AND','FLAG'),
             ('WHY','A','FOUNTAIN'),('WITH','THEIR','FANS')]
    aliases={'FOUR-ONE':'4–1','TWELFTH':'12TH','JUNE THIRD':'3 JUNE'}
    i=0
    values=[]
    while i<len(tokens):
        n=next((len(m) for m in matches if m==tuple(x['word'].strip('.,!?').upper()
                                                    for x in tokens[i:i+len(m)])),1)
        w=tokens[i:i+n]
        start,end=round(w[0]['start']*FPS),round(w[-1]['end']*FPS)
        text=' '.join(k['word'].upper() for k in w)
        shown=text.strip('.,!?')
        values.append((start,max(start+1,end),text,aliases.get(shown,shown)))
        i+=n
    return values


@lru_cache(maxsize=1)
def opening_photo():
    photo=open_image(ROOT/'media/still-ramos-marcelo.jpg').convert('RGB')
    # Preserve the whole licensed camera still, including the club's corner mark.
    return photo.resize((486,273),P)


def overlays(canvas,i):
    d=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(25,35))
        line(d,550,111,'DRESSED',83,WHITE,483,8,'lm')
        line(d,550,210,'A STATUE.',90,GOLD,483,8,'lm')
    if i<30:
        line(d,550 if i<14 else 540,352,'MADRID · 4 JUNE 2017',32,WHITE,500,4,
             'lm' if i<14 else 'mm',False)
    if 659<=i<699:
        q=(i-659)/39
        shape=open_image(ASSET).convert('RGBA')
        w=381+round(73*min(1,q*2.7))
        shape=shape.resize((w,round(w*shape.height/shape.width)),P)
        canvas.paste(shape,((W-w)//2+round(33*q),1285+round(12*q)),shape)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    shots=cuts()
    voice=json.loads((ROOT/'147-voice-timing.json').read_text())
    subs=styled_caption(voice)
    entry=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
           for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'147.srt').write_text('\n'.join(entry),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'147-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(PRODUCTION/'167/sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/128)
    effects=[('cross',254,275,'4–1'),('red',292,326,'12TH'),
             ('header',480,515,'BUS'),('outro',583,606,'TROPHY'),('red',664,695,'CIBELES')]
    bed=sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in effects],FPS,TOTAL/FPS)
    new_bed=ROOT/'147-music-and-foley.wav'
    bed.replace(new_bed)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'147-sound-cues.tsv')
    render_silent.__globals__.update(SOURCE=SOURCE,overlays=overlays,WHITE=WHITE,GOLD=GOLD)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'147-voice.wav'),
                '-i',str(new_bed),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.66[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'147-cibeles-duodecima.mp4')],check=True)


if __name__=='__main__':
    main()
