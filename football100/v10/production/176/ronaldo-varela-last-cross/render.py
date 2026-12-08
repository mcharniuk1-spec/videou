#!/usr/bin/env python3
"""Cut LUSA's Manaus pre-match and Campinas training cameras for episode 176."""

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
CAMERAS = {'campinas-18': 'kvUxcWb8IKs', 'campinas-12': 'V1RFN7GrRCs', 'manaus': 'BADZCT-nbH0'}
FILTER = 'fps=24,scale=1080:594:flags=lanczos,pad=1080:608:0:7:color=black'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 768
ART_START, ART_END = 530, 561
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD, GREEN = (251, 249, 238), (255, 215, 83), (77, 212, 123)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0, 44, 'campinas-18', 34.18, 'Football passes between players at open training, Campinas 18 June'),
        (44, 82, 'campinas-18', 25.13, 'Crowd runs across the frame on the close, panning Campinas stand camera'),
        (82, 124, 'campinas-18', 50.12, 'Close training camera tracks Portugal jerseys and loose footballs'),
        (124, 166, 'campinas-18', 30.13, 'Fans carry a Cristiano Ronaldo poster at Campinas'),
        (166, 207, 'campinas-18', 19.46, 'The Campinas grandstand is full four days before the USA match'),
        (207, 249, 'campinas-18', 41.16, 'Portugal train with the public behind them'),
        (249, 292, 'manaus', 23.00, 'Outside the stadium in Manaus on matchday'),
        (292, 334, 'manaus', 65.51, 'Portuguese supporters hold their scarves up before the match'),
        (334, 372, 'manaus', 26.36, 'The USA flag unfurls outside the ground before kick-off'),
        (372, 410, 'manaus', 89.08, 'United States supporters holding a flag in the street'),
        (410, 449, 'manaus', 29.92, 'Pre-match Portuguese group in the street, camera from across the pavement'),
        (449, 490, 'manaus', 36.14, 'Portugal supporter raises his arm beside a megaphone before kick-off'),
        (490, 530, 'campinas-18', 55.33, 'Archive practice at Campinas, where Portugal prepared for Manaus'),
        (530, 569, 'campinas-18', 61.15, 'Wide native training view behind the original cross illustration'),
        (569, 607, 'manaus', 70.34, 'Matchday fans cheering for Portugal before kick-off'),
        (607, 646, 'manaus', 4.18, 'A supporter points and talks into the LUSA microphone before the match'),
        (646, 689, 'campinas-12', 10.77, 'First Campinas open training: Brazil and Portugal flags'),
        (689, 731, 'manaus', 78.72, 'Supporters in red being interviewed on matchday before kick-off'),
        (731, TOTAL, 'campinas-12', 56.53, 'Portugal’s training ground: the squad holds a banner thanking Campinas'),
    ]
    return [dict(first=a,end=b,camera=c,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=scene)
            for a,b,c,s,scene in windows]


def camera(shot):
    source = MEDIA / f'{CAMERAS[shot["camera"]]}.mp4'
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(source),'-vf',FILTER,'-map','0:v:0','-an','-frames:v',
                     str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'football-atlas.png').convert('RGBA')
    regions = ((0,0,749,724),(750,0,1283,724),(1650,32,1933,325),(1375,290,2172,724))
    result = []
    for pos, box in enumerate(regions):
        piece=atlas.crop(box)
        alpha=piece.getchannel('A')
        if pos==3:
            ImageDraw.Draw(alpha).rectangle((258,0,560,39),fill=0)
        alpha=alpha.point(lambda x: round(max(0,(x-24)/231)*255))
        piece.putalpha(alpha)
        result.append(piece.crop(alpha.getbbox()))
    return result


@lru_cache(maxsize=1)
def photos():
    ron=open_image(MEDIA/'ronaldo-2013.jpg').convert('RGB')
    var=open_image(MEDIA/'varela-2013.jpg').convert('RGB').crop((203,15,524,471))
    return ron,var


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),(18,15,22)); d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(36-19*q),round(14+21*q),round(24-5*q)))
    for u in range(-400,1200,73):
        d.line((xy((u,230)),xy((u+640,1720))),fill=(74,34,41),width=2*scale)
    stadium=figures()[3].copy()
    stadium.thumbnail(xy((1065,615)),P)
    c.paste(stadium,xy((27,1174)),stadium)
    left,right=photos()
    for photo, box, name, centre in [
        (left,(45,478,644,744),'RONALDO',(.51,.32)),
        (right,(700,588,330,595),'VARELA',(.50,.26)),
    ]:
        x,y,w,h=box
        fitted=ImageOps.fit(photo,xy((w,h)),P,centering=centre)
        c.paste(fitted,xy((x,y)))
        d.rectangle(xy((x-2,y-2,x+w+2,y+h+2)),outline=GOLD,width=3*scale)
        line(d,(x+15)*scale,(y+h-43)*scale,name,50*scale,WHITE,(w-30)*scale,6*scale,'lm')
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(xy((245,60)),P)
    c.paste(badge,xy((53,73)),badge)
    line(d,54*scale,258*scale,'ONE LAST',150*scale,WHITE,970*scale,10*scale,'lm')
    line(d,52*scale,396*scale,'RONALDO CROSS',115*scale,WHITE,981*scale,8*scale,'lm')
    line(d,53*scale,1378*scale,'90+5′',205*scale,GOLD,944*scale,14*scale,'lm')
    line(d,58*scale,1532*scale,'PORTUGAL 2–2 USA',81*scale,WHITE,958*scale,8*scale,'lm')
    line(d,60*scale,1650*scale,'2014 WORLD CUP · MANAUS',40*scale,GOLD,940*scale,4*scale,'lm',False)
    line(d,60*scale,1730*scale,'PLAYER PHOTOS · 10 JUN 2013',33*scale,WHITE,950*scale,4*scale,'lm',False)
    return c


def styled_caption(voice):
    words=[w for beat in voice['beats'] for w in beat['words']]
    joins=('PORTUGAL HAD','SECONDS LEFT','CRISTIANO RONALDO','HAD ONE','LAST CROSS','THESE FANS','HAD COME',
           'TO SEE HIM','IN CAMPINAS','EVEN AFTER','GERMANY BEAT PORTUGAL','FOUR NIL','IN MANAUS','SCORED FIRST',
           'JERMAINE JONES','THEN CLINT DEMPSEY','PUT THE','UNITED STATES','TWO ONE UP','PORTUGAL WERE',
           'SECONDS FROM','GOING OUT','SWUNG IT IN','FROM THE RIGHT','SILVESTRE VARELA','HEADED IT HOME',
           'IN THE FIFTH MINUTE OF STOPPAGE TIME','TWO TWO','PORTUGAL STAYED','IN THE RACE','FOR NOW')
    aliases={'FOUR NIL':'4–0','TWO ONE UP':'2–1 USA','IN THE FIFTH MINUTE OF STOPPAGE TIME':'90+5′',
             'TWO TWO':'2–2'}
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
def opening_photos():
    ronaldo,varela=photos()
    return (ImageOps.fit(ronaldo,(428,545),P,centering=(.51,.39)),
            ImageOps.fit(varela,(286,482),P,centering=(.50,.25)))


def team_flags(d):
    x,y=420,1180
    d.rectangle((x,y,x+72,y+47),fill=(196,28,40))
    d.rectangle((x,y,x+28,y+47),fill=(36,121,73))
    d.ellipse((x+15,y+9,x+40,y+37),outline=GOLD,width=3)
    d.rectangle((x+24,y+18,x+31,y+29),fill=WHITE)
    x=584
    d.rectangle((x,y,x+72,y+47),fill=WHITE)
    for k in range(7):
        d.rectangle((x,y+round(k*47/7),x+72,y+round(k*47/7)+3),fill=(175,35,55))
    d.rectangle((x,y,x+28,y+25),fill=(37,58,99))
    for k in range(3):
        for j in range(4):
            d.ellipse((x+4+j*5,y+4+k*6,x+6+j*5,y+6+k*6),fill=WHITE)


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        ronaldo,varela=opening_photos()
        canvas.paste(ronaldo,(134,1166));canvas.paste(varela,(590,1229))
        draw.rectangle((132,1164,564,1713),outline=GOLD,width=3)
        draw.rectangle((588,1227,878,1713),outline=WHITE,width=3)
        line(draw,540,156,'ONE LAST CROSS',116,WHITE,967,10)
        line(draw,540,296,'90+5′',103,GOLD,662,9)
        line(draw,540,1770,'PLAYER PHOTOS · JUN 2013',32,WHITE,700,4,italic=False)
    if 14<=i<44:
        line(draw,540,347,'CAMPINAS · JUN 2014',32,WHITE,760,4,italic=False)
    if 249<=i<292:
        line(draw,540,348,'MANAUS · BEFORE KICK-OFF',31,WHITE,835,4,italic=False)
    if 490<=i<530:
        line(draw,540,348,'PORTUGAL TRAINING',31,WHITE,835,4,italic=False)
    if 569<=i<646:
        line(draw,540,348,'MANAUS · BEFORE KICK-OFF',31,WHITE,835,4,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        ronaldo,varela,ball,_=(x.copy() for x in figures())
        ronaldo.thumbnail((331,329),P); varela.thumbnail((278,322),P); ball.thumbnail((57,57),P)
        canvas.paste(ronaldo,(112+round(22*q),1361),ronaldo)
        canvas.paste(varela,(640,1410-round(71*q)),varela)
        bx,by=385+round(291*q),1536-round(156*q)-round(99*q*(1-q))
        for k in range(3):
            draw.line((bx-7-28*k,by+26+11*k,bx-38-48*k,by+36+13*k),
                      fill=GOLD if k%2==0 else GREEN,width=7-k)
        canvas.paste(ball,(bx,by),ball)
    if 642<=i<661:
        team_flags(draw)


def save_comic_frames():
    frame_dir=ART/'frames'
    frame_dir.mkdir(exist_ok=True)
    viewport=(0,1300,W,1800)
    for i in range(ART_START,ART_END):
        c=Image.new('RGBA',(W,H))
        overlays(c,i)
        c.crop(viewport).save(frame_dir/f'{i:04d}.png',optimize=True)
    cue=dict(first=ART_START,end=ART_END,fps=FPS,output_box=viewport,alpha='RGBA')
    (frame_dir/'timing.json').write_text(json.dumps(cue,indent=2)+'\n')


def comic_caption(draw,x,y,value,size,col,width,outline):
    emphasis = {'4–0','2–1 USA','90+5′','2–2','LAST CROSS','SILVESTRE VARELA','FOR NOW'}
    return line(draw,x,1102,value,158 if value in emphasis else size,GOLD if value in emphasis else WHITE,width,outline)


def main():
    for factor,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(factor).save(ROOT/name,quality=95)
    for name,piece in zip(('ronaldo-cross','varela-header','ball','stadium'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'176-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'176.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,407,W,594],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'176-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.25[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'176-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'176-ronaldo-varela-last-cross.mp4')],check=True)


if __name__=='__main__':
    main()
