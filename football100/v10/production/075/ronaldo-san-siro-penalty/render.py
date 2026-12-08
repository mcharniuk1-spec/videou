#!/usr/bin/env python3
"""Build episode 075 from Real Madrid’s original Madrid homecoming camera."""

from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
BASE = runpy.run_path(str(PRODUCTION / '178/render.py'))
EDITOR = runpy.run_path(str(PRODUCTION / '151/wwc2023-carmona/render.py'))
line, stamp = (BASE[k] for k in ('line', 'stamp'))
open_image, render_silent = (EDITOR[k] for k in ('open_image', 'render_silent'))
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
MEDIA, ART = ROOT / 'media', ROOT / 'art'
SOURCE = MEDIA / 'bernabeu-2016.webm'
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 732
ART_START, ART_END = 476, 513
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD, RED = (252, 248, 238), (255, 216, 92), (225, 59, 80)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0, 42, 127.18, 'Cristiano Ronaldo smiling on the Puerta del Sol balcony'),
        (42, 82, 2.88, 'Ronaldo makes his way past photographers after leaving the team bus'),
        (82, 119, 30.07, 'A first-row profile of Ronaldo between his teammates inside Madrid City Hall'),
        (119, 157, 125.02, 'Supporters packed into Puerta del Sol'),
        (157, 188, 5.08, 'Low club camera follows the trophy as Ramos descends from the coach'),
        (188, 228, 7.72, 'Sergio Ramos approaches the welcome party at City Hall'),
        (228, 264, 120.04, 'Ramos and Ronaldo applaud the official reception'),
        (264, 297, 76.50, 'Supporters surround the Real Madrid bus'),
        (297, 333, 42.37, 'Touchline-style close pan along Madrid’s suited squad'),
        (333, 368, 14.56, 'Zinédine Zidane greets the Madrid mayor by the stairs'),
        (368, 405, 81.55, 'High angle on the bus and walls of supporters outside'),
        (405, 443, 68.10, 'Club staff present a white Real Madrid shirt'),
        (443, 476, 90.13, 'Ramos holds the silver cup while walking past the club camera'),
        (476, 513, 150.16, 'Supporters in Puerta del Sol during the original penalty illustration'),
        (513, 551, 145.85, 'Ronaldo and his teammates appear shoulder to shoulder on the balcony'),
        (551, 586, 123.04, 'Wide native angle shows the champions above the Campeones banner'),
        (586, 624, 128.98, 'Ramos raises the silver trophy to the crowd'),
        (624, 663, 142.14, 'Wide Puerta del Sol crowd as evening lights come on'),
        (663, 698, 84.92, 'Ramos carries the trophy and waves across the press line'),
        (698, TOTAL, 154.28, 'The champions wave at supporters from their Madrid balcony'),
    ]
    return [dict(first=a,end=b,camera='madrid',source_in=s,source_out=round(s+(b-a)/FPS,6),scene=scene)
            for a,b,s,scene in windows]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(SOURCE),'-vf',FILTER,'-map','0:v:0','-an','-frames:v',
                     str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'football-atlas.png').convert('RGBA')
    regions = ((0,0,686,724),(689,0,1007,724),(1022,218,1304,505),
               (1338,0,2172,387),(1291,407,2172,724))
    transfer=[max(0,min(255,round((x-55)*255/190))) for x in range(256)]
    result=[]
    for box in regions:
        piece=atlas.crop(box)
        alpha=piece.getchannel('A').point(transfer)
        piece.putalpha(alpha)
        result.append(piece.crop(alpha.getbbox()))
    return result


@lru_cache(maxsize=1)
def photos():
    ronaldo=open_image(MEDIA/'ronaldo-madrid-2016.jpg').convert('RGB')
    juanfran=open_image(MEDIA/'juanfran-2013.jpg').convert('RGB').crop((540,205,1510,1570))
    return ronaldo, juanfran


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),(18,15,22)); d=ImageDraw.Draw(c)
    def xy(box):
        return tuple(v*scale for v in box)
    for y in range(0,H,8):
        q=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(42-28*q),round(21+2*q),round(30+7*q)))
    for u in range(-400,1300,81):
        d.line((xy((u,174)),xy((u+640,1800))),fill=(77,41,54),width=2*scale)
    stadium=figures()[4].copy()
    stadium=stadium.resize(xy((1061,386)),P)
    c.paste(stadium,xy((8,1485)),stadium)
    ronaldo,juanfran=photos()
    for photo, box, centre in [(ronaldo,(49,480,984,554),(.5,.5)),
                              (juanfran,(650,1075,381,536),(.5,.42))]:
        x,y,w,h=box
        c.paste(ImageOps.fit(photo,xy((w,h)),P,centering=centre),xy((x,y)))
        d.rectangle(xy((x-2,y-2,x+w+2,y+h+2)),outline=GOLD,width=3*scale)
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(xy((247,66)),P)
    c.paste(badge,xy((51,78)),badge)
    line(d,52*scale,254*scale,'ONE KICK LEFT',133*scale,WHITE,970*scale,9*scale,'lm')
    line(d,48*scale,392*scale,'FOR RONALDO',142*scale,WHITE,982*scale,8*scale,'lm')
    line(d,65*scale,989*scale,'RONALDO · MADRID, 29 MAY 2016',40*scale,WHITE,885*scale,4*scale,'lm',False)
    line(d,671*scale,1519*scale,'JUANFRAN',58*scale,WHITE,333*scale,6*scale,'lm')
    line(d,674*scale,1574*scale,'ATLÉTICO · SEP 2013',26*scale,WHITE,333*scale,4*scale,'lm',False)
    line(d,65*scale,1218*scale,'5–3',234*scale,GOLD,556*scale,11*scale,'lm')
    line(d,69*scale,1367*scale,'ON PENALTIES',69*scale,WHITE,556*scale,6*scale,'lm')
    line(d,68*scale,1670*scale,'2016 CHAMPIONS LEAGUE FINAL',48*scale,WHITE,942*scale,6*scale,'lm',False)
    line(d,68*scale,1772*scale,'REAL MADRID v ATLÉTICO MADRID',33*scale,GOLD,942*scale,4*scale,'lm',False)
    return c


def styled_caption(voice):
    words=[w for beat in voice['beats'] for w in beat['words']]
    joins=('ONE PENALTY','HIT THE POST','CRISTIANO RONALDO','GOT THE','LAST KICK','THIS WAS MADRID',
           'THE NEXT DAY','AT THE SAN SIRO','SERGIO RAMOS','HAD PUT REAL','THEN JUANFRAN','CROSSED FOR',
           'ONE ALL','EXTRA TIME','CHANGED NOTHING','IN THE SHOOTOUT','THE FIRST','SEVEN PENALTIES',
           'WENT IN','HIT THE BASE','OF THE POST','NOW RONALDO','COULD END IT','WITH ONE KICK','HE SCORED',
           'FIVE THREE','ON PENALTIES','MADRID BROUGHT HOME','EUROPEAN CUP','NUMBER ELEVEN')
    aliases={'ONE ALL':'1–1','SEVEN PENALTIES':'7 PENALTIES','FIVE THREE':'5–3','NUMBER ELEVEN':'NO. 11'}
    groups=[tuple(x.split()) for x in joins]
    result=[]
    i=0
    while i<len(words):
        n=next((len(t) for t in groups if t==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in words[i:i+len(t)])),1)
        segment=words[i:i+n]
        a,b=round(segment[0]['start']*FPS),round(segment[-1]['end']*FPS)
        spoken=' '.join(x['word'].upper() for x in segment)
        shown=spoken.strip('.,!?:')
        result.append((a,max(a+1,b),spoken,aliases.get(shown,shown)))
        i+=n
    return result


@lru_cache(maxsize=1)
def opening_juanfran():
    return ImageOps.fit(photos()[1],(230,318),P,centering=(.5,.4))


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        x,y=730,1269
        canvas.paste(opening_juanfran(),(x,y))
        draw.rectangle((x-2,y-2,x+232,y+320),outline=GOLD,width=3)
        line(draw,844,1553,'JUANFRAN',36,WHITE,216,3)
        line(draw,842,1614,'ATLÉTICO · 2013',24,WHITE,245,3,italic=False)
        line(draw,540,157,'THE LAST KICK',127,WHITE,965,10)
        line(draw,524,297,'RONALDO',108,GOLD,800,9)
        line(draw,110,1322,'5–3',192,GOLD,550,13,'lm')
        line(draw,112,1433,'ON PENALTIES',62,WHITE,550,7,'lm')
    if 14<=i<66:
        line(draw,540,348,'MADRID · THE NEXT DAY',38,WHITE,842,4,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        _,juanfran,ball,goal,_=(x.copy() for x in figures())
        juanfran.thumbnail((190,407),P); ball.thumbnail((57,57),P); goal.thumbnail((448,247),P)
        canvas.paste(goal,(514,1455),goal)
        canvas.paste(juanfran,(124,1335+round(10*q)),juanfran)
        up=min(q/.55,1)
        rebound=max(0,(q-.55)/.45)
        bx=381+round(111*up)-round(75*rebound)
        by=1639-round(19*up)+round(36*rebound)
        for k in range(3):
            draw.line((bx-7-25*k,by+25+7*k,bx-40-40*k,by+29+7*k),fill=GOLD if k%2==0 else RED,width=8-k)
        if .47<q<.74:
            for xx,yy in ((520,1640),(541,1619),(556,1660)):
                draw.line((511,1655,xx,yy),fill=GOLD,width=7)
        canvas.paste(ball,(bx,by),ball)


def save_comic_frames():
    frame_dir=ART/'frames'
    frame_dir.mkdir(exist_ok=True)
    viewport=(0,1300,W,1770)
    for i in range(ART_START,ART_END):
        c=Image.new('RGBA',(W,H))
        overlays(c,i)
        c.crop(viewport).save(frame_dir/f'{i:04d}.png',optimize=True)
    cue=dict(first=ART_START,end=ART_END,fps=FPS,output_box=viewport,alpha='RGBA')
    (frame_dir/'timing.json').write_text(json.dumps(cue,indent=2)+'\n')


def comic_caption(draw,x,y,value,size,col,width,outline):
    emphasis = {'HIT THE POST','LAST KICK','1–1','7 PENALTIES','JUANFRAN','OF THE POST','HE SCORED','5–3','NO. 11'}
    return line(draw,x,1102,value,156 if value in emphasis else size,GOLD if value in emphasis else WHITE,width,outline)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,piece in zip(('ronaldo-kick','juanfran-reaction','ball','goal','stadium'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'075-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'075.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'075-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.22[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'075-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'075-ronaldo-san-siro-penalty.mp4')],check=True)


if __name__=='__main__':
    main()
