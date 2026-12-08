#!/usr/bin/env python3
"""Produce Mertens's honorary-citizenship story from the original Naples public camera."""

from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
BASE = runpy.run_path(str(PRODUCTION/'178/render.py'))
EDIT = runpy.run_path(str(PRODUCTION/'151/wwc2023-carmona/render.py'))
line, stamp = (BASE[k] for k in ('line','stamp'))
open_image, render_silent = (EDIT[k] for k in ('open_image','render_silent'))
BRAND = PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
SOURCE = ROOT/'media/napoli-mertens-original.mp4'
PORTRAIT = ROOT/'media/mertens-manfredi-2025-06-06.jpg'
AWARD = ROOT/'media/mertens-manfredi-certificate-2025-06-06.jpg'
ASSET = ROOT/'art/mertens-atlas.png'
W,H,FPS,TOTAL = 1080,1920,24,717
ART_START,ART_END = 200,233
FLAG_START,FLAG_END = 103,120
OVERLAYS = [('cover',0,14),('Belgium flag',FLAG_START,FLAG_END),('neo-synthwave accent',ART_START,ART_END)]
TITLE = 'NAPLES CALLED HIM CIRO. THEN THE CITY MADE IT OFFICIAL.'
WHITE, ICE, GOLD = (247,247,254), (105,242,255), (255,215,146)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0,59,125.06,'Mertens signs the citizenship book beside mayor Manfredi and smiles'),
        (59,103,278.68,'The actual striker turns towards Manfredi on the public dais'),
        (103,147,10.05,'Mertens speaks at the lectern with his real name in the source'),
        (147,190,84.13,'He walks towards the front of the Sala dei Baroni'),
        (190,236,117.81,'Mertens answers the press outside the ceremony'),
        (236,289,63.90,'Handheld pan of the applauding crowd'),
        (289,333,21.64,'Mertens lifts his gaze during his own speech'),
        (333,380,151.18,'Overhead view of the packed press across the Castel Nuovo doorway'),
        (380,427,213.26,'Original close view of Mertens answering the press'),
        (427,473,282.13,'Mertens grins at Manfredi in the original close-up'),
        (473,519,36.57,'Mertens speaks into the municipal lectern microphone'),
        (519,563,79.18,'Manfredi holds the certificate beside Mertens and the original Riccardo Limongi byline'),
        (563,607,51.25,'Authentic applause for the civic honour'),
        (607,645,130.44,'Mertens finishes signing the book as the mayor applauds'),
        (645,678,298.02,'Original camera pulls back across the engraved civic award'),
        (678,TOTAL,25.29,'The real Mertens at the lectern closes the story'),
    ]
    return [dict(first=a,end=b,camera='napoli-webtv',source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,s,label in windows]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                    '-i',str(SOURCE),'-vf','fps=24,scale=1080:608:flags=lanczos','-map','0:v:0','-an',
                    '-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ASSET).convert('RGBA')
    assert atlas.size==(2172,724) and atlas.getpixel((565,100))[3]==0
    layers=[]
    for left,right in ((0,569),(569,1200),(1200,2172)):
        cel=atlas.crop((left,0,right,724))
        alpha=cel.getchannel('A').point(lambda a: round(max(0,(a-54)/201)*255))
        cel.putalpha(alpha)
        layers.append(cel.crop(alpha.getbbox()))
    return tuple(layers)


def poster(scale):
    canvas=Image.new('RGB',(W*scale,H*scale),(11,12,37))
    draw=ImageDraw.Draw(canvas)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,7):
        u=y/H
        draw.rectangle(xy((0,y,W,y+7)),fill=(round(18+26*u),round(21-12*u),round(48+28*u)))
    draw.ellipse(xy((366,175,1250,1061)),outline=(57,154,204),width=10*scale)
    draw.ellipse(xy((380,191,1236,1044)),outline=(78,225,249),width=2*scale)
    for i in range(-400,1300,52):
        draw.line((xy((i,1196)),xy((i+382,1915))),fill=(56,39,109),width=2*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((248,64)),P)
    canvas.paste(badge,xy((53,56)),badge)
    for x,c in [(751,(65,179,128)),(818,WHITE),(885,(235,87,111))]:
        draw.rounded_rectangle(xy((x,85,x+58,95)),radius=3*scale,fill=c)
    line(draw,49*scale,219*scale,'NAPLES CALLED',108*scale,WHITE,974*scale,5*scale,'lm')
    line(draw,47*scale,362*scale,'HIM CIRO.',177*scale,ICE,974*scale,7*scale,'lm')
    main=open_image(PORTRAIT).convert('RGB').crop((572,0,1280,720))
    main=ImageOps.fit(main,xy((650,684)),method=P,centering=(.78,.04))
    group=open_image(AWARD).convert('RGB').resize(xy((545,307)),P)
    canvas.paste(main,xy((51,489)))
    draw.rectangle(xy((50,488,702,1174)),outline=ICE,width=3*scale)
    canvas.paste(group,xy((473,873)))
    draw.rectangle(xy((472,872,1019,1181)),outline=GOLD,width=3*scale)
    line(draw,51*scale,1238*scale,'DRIES MERTENS · 6 JUNE 2025',32*scale,WHITE,946*scale,3*scale,'lm',False)
    hero,ball,pitch=(piece.copy() for piece in figures())
    pitch.thumbnail(xy((684,367)),P)
    hero.thumbnail(xy((425,458)),P)
    ball.thumbnail(xy((204,117)),P)
    canvas.paste(pitch,xy((433,1523)),pitch)
    canvas.paste(hero,xy((724,1311)),hero)
    canvas.paste(ball,xy((538,1473)),ball)
    line(draw,43*scale,1450*scale,'148',200*scale,ICE,531*scale,8*scale,'lm')
    line(draw,54*scale,1574*scale,'NAPOLI GOALS',54*scale,WHITE,570*scale,5*scale,'lm')
    line(draw,54*scale,1749*scale,'HONORARY',57*scale,WHITE,557*scale,4*scale,'lm')
    line(draw,54*scale,1823*scale,'CITIZEN.',79*scale,GOLD,556*scale,5*scale,'lm')
    return canvas


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    phrases=('NAPLES CALLED','HIM CIRO','THEN THE CITY','MADE IT OFFICIAL','BELGIAN WINGER','DRIES MERTENS',
             'CAME FROM PSV','THEN NAPOLI','MOVED HIM','UP FRONT','HE SCORED','THIRTY-FOUR GOALS','IN ONE SEASON',
             'THAT MATCHED','HIS FIRST THREE','SEASONS COMBINED','HE LEFT NAPOLI','WITH A CLUB-RECORD',
             'ONE HUNDRED AND FORTY-EIGHT GOALS','THREE YEARS LATER','NAPLES MADE HIM','AN HONORARY CITIZEN',
             'HE SAID','THE CITY','TAUGHT HIM','WHAT IT MEANT','TO FEEL AT HOME')
    groups=[tuple(x.split()) for x in phrases]
    aliases={'THIRTY-FOUR GOALS':'34 GOALS','ONE HUNDRED AND FORTY-EIGHT GOALS':'148 GOALS',
             'AN HONORARY CITIZEN':'HONORARY CITIZEN','TO FEEL AT HOME':'AT HOME'}
    result=[]
    i=0
    while i<len(tokens):
        n=next((len(p) for p in groups if p==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in tokens[i:i+len(p)])),1)
        words=tokens[i:i+n]
        first,end=round(words[0]['start']*FPS),round(words[-1]['end']*FPS)
        speech=' '.join(x['word'].upper() for x in words)
        shown=speech.strip('.,!?:')
        result.append((first,max(first+1,end),speech,aliases.get(shown,shown)))
        i+=n
    return result


@lru_cache(maxsize=1)
def opening_photo():
    original=open_image(PORTRAIT).convert('RGB').crop((584,0,1280,700))
    return ImageOps.fit(original,(366,294),method=P,centering=(.65,.016))


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(42,36))
        line(draw,461,100,'NAPLES',109,WHITE,554,8,'lm')
        line(draw,459,190,'CALLED HIM',82,WHITE,555,8,'lm')
        line(draw,457,290,'CIRO.',132,ICE,557,9,'lm')
        badge=open_image(BRAND).convert('RGBA')
        badge.thumbnail((214,52),P)
        canvas.paste(badge,(42,1251),badge)
    if FLAG_START<=i<FLAG_END:
        draw.rounded_rectangle((473,1182,607,1266),radius=15,fill=(229,231,249),outline=(10,13,35),width=4)
        for x,c in [(480,(23,20,24)),(520,(255,213,0)),(560,(229,40,52))]:
            draw.rectangle((x,1190,x+40,1258),fill=c)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        hero,ball,pitch=(cel.copy() for cel in figures())
        hero.thumbnail((275,349),P)
        ball.thumbnail((166,106),P)
        pitch.thumbnail((776,438),P)
        canvas.paste(pitch,(141,1300),pitch)
        canvas.paste(hero,(189+round(294*q),1378-round(89*q)),hero)
        canvas.paste(ball,(408+round(q*309),1492-round(111*q)),ball)


def comic_caption(draw,x,y,value,size,col,width,outline):
    emph={'HIM CIRO','UP FRONT','34 GOALS','148 GOALS','HONORARY CITIZEN','AT HOME'}
    return line(draw,x,1102,value,161 if value in emph else size,ICE if value in emph else WHITE,width,outline)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,figure in zip(('mertens','ball','half-pitch'),figures()):
        figure.save(ROOT/'art'/f'{name}.png')
    shots=cuts()
    timing=json.loads((ROOT/'161-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'161.srt').write_text('\n'.join(entries),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              archive='6 June 2025 honorary citizenship ceremony, WebTV Comune di Napoli',
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'161-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    new_bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'161-voice.wav'),'-i',str(new_bed),
                '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=.66[b];'
                '[v][b]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'161-naples-called-him-ciro.mp4')],check=True)


if __name__=='__main__':
    main()
