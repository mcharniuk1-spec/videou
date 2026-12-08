#!/usr/bin/env python3
"""Assemble Di María's Benfica return from the original Lusa camera."""
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
PRODUCTION=ROOT.parents[1]
BASE=runpy.run_path(str(PRODUCTION/'178/render.py'))
EDIT=runpy.run_path(str(PRODUCTION/'151/wwc2023-carmona/render.py'))
line,stamp=(BASE[k] for k in ('line','stamp'))
open_image,render_silent=(EDIT[k] for k in ('open_image','render_silent'))
BRAND=PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
SOURCE=ROOT/'media/lusa-di-maria-benfica-2023.webm'
PORTRAIT=ROOT/'media/still-di-maria-23s.jpg'
ASSET=ROOT/'art/di-maria-cels-original.png'
W,H,FPS=1080,1920,24
TOTAL=780
ART_START,ART_END=443,474
OVERLAYS=[('cover',0,14),('presentation context',14,29),('comic accent',ART_START,ART_END)]
TITLE='HE LEFT BENFICA AT 22. HE CAME BACK A WORLD CHAMPION.'
WHITE,GOLD,INK=(254,248,237),(255,210,101),(19,16,36)
SCARLET=(192,37,57)
P=Image.Resampling.LANCZOS


def cuts():
    windows=[
        (0,59,3.98,'The actual player in Benfica red, with the original Lusa name strip'),
        (59,115,19.40,'Di María looks up to the crowd as he speaks'),
        (115,154,10.12,'Speaking in front of the bilingual Benfica welcome backdrop'),
        (154,203,21.88,'His identity and the welcome banner fill the same real shot'),
        (203,254,13.50,'Di María moves forward with the microphone'),
        (254,310,25.50,'Movement and natural expressions in the original speech'),
        (310,353,32.20,'The player looks towards spectators to his right'),
        (353,399,35.42,'Di María turns and continues addressing fans'),
        (399,443,38.50,'He nods as he talks about the return'),
        (443,492,41.60,'The actual speech continues behind the illustrated motif'),
        (492,540,45.10,'Tighter natural camera framing of Di María speaking'),
        (540,585,48.20,'Di María, still at the original red backdrop, smiles and speaks'),
        (585,633,50.30,'He faces the public and raises his free hand'),
        (633,679,52.70,'The camera registers his genuine expression'),
        (679,728,54.95,'Di María gestures in his original return announcement'),
        (728,TOTAL,28.10,'Final genuine close framing of the player in his red scarf'),
    ]
    return [dict(first=a,end=b,camera='presentation',source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,s,label in windows]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(SOURCE),'-vf','fps=24,scale=1080:608:flags=lanczos','-map','0:v:0','-an',
                     '-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'],
                    stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas=open_image(ASSET).convert('RGBA')
    assert atlas.size==(1536,1024) and atlas.getpixel((720,10))[3]==0
    cels=[]
    for box in ((0,0,720,1024),(720,0,1536,1024)):
        cel=atlas.crop(box)
        alpha=cel.getchannel('A').point(lambda value:round(max(0,(value-85)/170)*255))
        cel.putalpha(alpha)
        cels.append(cel.crop(alpha.getbbox()))
    return tuple(cels)


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),INK)
    d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(26+25*q),round(17+3*q),round(40+6*q)))
    for i in range(-200,1400,49):
        d.line((xy((i,460)),xy((i-360,1910))),fill=(70,32,55),width=scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((247,67)),P)
    c.paste(badge,xy((53,52)),badge)
    line(d,53*scale,164*scale,'ÁNGEL DI MARÍA · BENFICA',36*scale,GOLD,975*scale,2*scale,'lm',False)
    line(d,48*scale,257*scale,'HE LEFT AT 22.',117*scale,WHITE,990*scale,4*scale,'lm')
    line(d,49*scale,375*scale,'BACK A WORLD CHAMPION.',94*scale,GOLD,982*scale,5*scale,'lm')
    real=open_image(PORTRAIT).convert('RGB').crop((572,0,1911,1080))
    c.paste(real.resize(xy((976,787)),P),xy((52,447)))
    d.rectangle(xy((50,445,1030,1236)),outline=WHITE,width=3*scale)
    line(d,55*scale,1281*scale,'BENFICA PRESENTATION · 6 JULY 2023',31*scale,WHITE,970*scale,2*scale,'lm',False)
    d.ellipse(xy((613,1334,1064,1785)),fill=(106,30,51),outline=SCARLET,width=4*scale)
    hero=figures()[1].copy()
    hero.thumbnail(xy((360,442)),P)
    c.paste(hero,xy((652,1374)),hero)
    line(d,56*scale,1421*scale,'13 YEARS',105*scale,WHITE,586*scale,4*scale,'lm')
    line(d,55*scale,1523*scale,'LATER.',115*scale,GOLD,581*scale,5*scale,'lm')
    line(d,56*scale,1655*scale,'2010   /   2023',60*scale,WHITE,568*scale,4*scale,'lm')
    line(d,56*scale,1778*scale,'LISBON',48*scale,GOLD,568*scale,3*scale,'lm',False)
    return c


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    phrases=[('WORLD','CHAMPION'),('THIRTEEN','YEARS'),('ÁNGEL','DI','MARÍA'),('DI','MARÍA'),
             ('CHAMPIONS','LEAGUE'),('WORLD','CUP','FINAL'),('EUROPEAN','CAREER'),('WITH','HIS','HEART'),
             ('A','MONTH','LATER'),('BROKE','THE','DEADLOCK'),('PORTUGUESE','SUPER','CUP'),
             ('TWO','NIL'),('FIRST','TROPHY'),('BACK','HOME')]
    aliases={'TWENTY-TWO':'22','THIRTEEN YEARS':'13 YEARS','TWO NIL':'2–0'}
    result=[]
    i=0
    while i<len(tokens):
        n=next((len(p) for p in phrases if p==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in tokens[i:i+len(p)])),1)
        w=tokens[i:i+n]
        start,end=round(w[0]['start']*FPS),round(w[-1]['end']*FPS)
        speech=' '.join(k['word'].upper() for k in w)
        shown=speech.strip('.,!?:')
        result.append((start,max(start+1,end),speech,aliases.get(shown,shown)))
        i+=n
    return result


@lru_cache(maxsize=1)
def opening_photo():
    return open_image(PORTRAIT).crop((670,13,1878,817)).resize((396,264),P)


def overlays(canvas,i):
    d=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(31,35))
        line(d,460,86,'HE LEFT AT 22.',67,WHITE,597,8,'lm')
        line(d,458,160,'BACK A WORLD',70,GOLD,592,9,'lm')
        line(d,455,233,'CHAMPION.',87,GOLD,593,10,'lm')
        badge=open_image(BRAND).convert('RGBA')
        badge.thumbnail((214,52),P)
        canvas.paste(badge,(44,1220),badge)
    if i<29:
        line(d,540,370,'BENFICA PRESENTATION · 6 JULY 2023',31,WHITE,989,7,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        d.rounded_rectangle((142,1255,937,1766),radius=37,fill=(32,19,44),outline=SCARLET,width=5)
        line(d,542,1310,'ILLUSTRATION',27,WHITE,716,4,italic=False)
        centre=(533,1517)
        radius=71+round(111*q)
        d.ellipse((centre[0]-radius,centre[1]-radius,centre[0]+radius,centre[1]+radius),outline=(155,47,63),width=6)
        cel=figures()[0 if q<.38 else 1].copy()
        cel.thumbnail((410,366),P)
        canvas.paste(cel,(549-cel.width//2,1372-round(13*q)),cel)
        for k in range(4):
            x=269+round(k*160+24*q)
            y=1698-round(76*q)-31*(k%2)
            d.line((x-5,y,x+5,y),fill=GOLD,width=2)
            d.line((x,y-5,x,y+5),fill=GOLD,width=2)


def comic_caption(draw,x,y,value,size,col,width,outline):
    col=GOLD if value in {'22','13 YEARS','WORLD CHAMPION','WITH HIS HEART','2–0'} else WHITE
    return line(draw,x,1114,value,153 if col==GOLD else size,col,width,outline)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,figure in zip(('gesture','heart'),figures()):
        figure.save(ROOT/'art'/f'di-maria-{name}.png')
    shots=cuts()
    timing=json.loads((ROOT/'148-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'148.srt').write_text('\n'.join(entries),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              archive='6 July 2023 Benfica public presentation, recorded by Agência Lusa',
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'148-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(PRODUCTION/'167/sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/121)
    effects=[('red',30,46,'22'),('outro',74,97,'WORLD CHAMPION'),('cross',120,145,'13 YEARS'),
             ('finish',454,477,'HEART'),('header',532,551,'DEADLOCK'),('outro',651,676,'2–0')]
    layer=sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in effects],FPS,TOTAL/FPS)
    music=ROOT/'148-music-and-foley.wav'
    layer.replace(music)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'148-sound-cues.tsv')
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'148-voice.wav'),
                '-i',str(music),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.61[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'148-di-maria-benfica-return.mp4')],check=True)


if __name__=='__main__':
    main()
