#!/usr/bin/env python3
"""Build episode 108 from Agência LUSA’s original Portugal tournament preparation cameras."""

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
SOURCES = {'kika':MEDIA/'kika.webm','sendoff':MEDIA/'sendoff.webm'}
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 708
ART_START, ART_END = 452, 489
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD, RED = (252, 249, 242), (255, 221, 110), (247, 91, 87)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0, 38, 'kika', 118.92, 'Kika smiles at LUSA on the training pitch before the tournament'),
        (38, 74, 'sendoff', 45.87, 'The Portugal women gather on stage prior to departing for the finals'),
        (74, 110, 'kika', 56.72, 'Kika turns back to the interviewer in the afternoon sunlight'),
        (110, 144, 'sendoff', 68.13, 'A Portugal captain hands over a red national shirt at Belém'),
        (144, 183, 'kika', 12.01, 'Kika speaks near the Portugal banner'),
        (183, 220, 'sendoff', 74.04, 'The official first-tournament send-off presents the squad shirt'),
        (220, 257, 'kika', 7.79, 'Close pitchside portrait of Kika during the July camp'),
        (257, 296, 'sendoff', 31.32, 'Wide native camera follows players filing onto the raised platform'),
        (296, 330, 'sendoff', 48.96, 'Camera comes closer to the front line of the Portugal women'),
        (330, 371, 'kika', 26.72, 'Kika nods and speaks to the LUSA journalist'),
        (371, 409, 'sendoff', 61.94, 'Portrait perspective of a Portugal player carrying the shirt'),
        (409, 447, 'sendoff', 52.13, 'A close pan across the Portuguese first-team squad'),
        (447, 486, 'kika', 97.64, 'Kika faces forward during the pre-tournament interview'),
        (486, 525, 'sendoff', 82.96, 'Players and officials handle the football and scarf at the send-off'),
        (525, 564, 'kika', 44.86, 'Kika gestures beside the training grass'),
        (564, 600, 'sendoff', 55.46, 'The Portugal squad in team gear as they assemble'),
        (600, 637, 'sendoff', 88.16, 'Native video of the send-off group, football and scarf'),
        (637, 674, 'kika', 106.66, 'Kika listens and answers at the edge of the training pitch'),
        (674, TOTAL, 'kika', 122.62, 'Kika looks back and smiles during the build-up interview'),
    ]
    return [dict(first=a,end=b,camera=c,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=scene)
            for a,b,c,s,scene in windows]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(SOURCES[shot['camera']]),'-vf',FILTER,'-map','0:v:0','-an','-frames:v',
                     str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'football-atlas.png').convert('RGBA')
    regions = ((0,0,637,724),(646,0,1136,724),(1167,276,1332,448),
               (1415,0,2172,386),(1341,419,2172,717))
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
    kika=open_image(MEDIA/'kika-2023.jpg').convert('RGB')
    ronaldo=open_image(MEDIA/'ronaldo-2006.jpg').convert('RGB')
    return kika, ronaldo


def poster(scale):
    image=Image.new('RGB',(W*scale,H*scale),(18,15,22))
    draw=ImageDraw.Draw(image)

    def px(*v):
        return tuple(x*scale for x in v)

    for y in range(0,H,8):
        q=y/H
        draw.rectangle(px(0,y,W,y+8),fill=(round(19+23*q),round(49-31*q),round(42-8*q)))
    for u in range(-400,1300,81):
        draw.line((px(u,174),px(u+640,1800)),fill=(44,84,66),width=2*scale)
    stadium=figures()[4].resize(px(1080,384),P)
    image.paste(stadium,px(0,1536),stadium)
    kika,ronaldo=photos()
    for photo, box in [(kika,(51,481,978,550)),(ronaldo,(647,1054,379,582))]:
        x,y,w,h=box
        image.paste(ImageOps.contain(photo,px(w,h),P),(x*scale,y*scale))
        draw.rectangle(px(x-2,y-2,x+w+2,y+h+2),outline=GOLD,width=3*scale)
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(px(247,66),P)
    image.paste(badge,px(51,78),badge)
    line(draw,52*scale,254*scale,'KIKA SCORED',149*scale,WHITE,970*scale,9*scale,'lm')
    line(draw,50*scale,397*scale,'YOUNGER THAN RONALDO',91*scale,WHITE,981*scale,8*scale,'lm')
    line(draw,68*scale,995*scale,'KIKA NAZARETH · PORTUGAL 2023',42*scale,WHITE,850*scale,5*scale,'lm',False)
    line(draw,64*scale,1218*scale,'20',220*scale,GOLD,556*scale,11*scale,'lm')
    line(draw,70*scale,1340*scale,'YEARS, 8 MONTHS',54*scale,WHITE,549*scale,6*scale,'lm')
    line(draw,70*scale,1441*scale,'PORTUGAL 2–0 VIETNAM',46*scale,WHITE,549*scale,5*scale,'lm')
    line(draw,652*scale,1687*scale,'RONALDO · 2006',43*scale,WHITE,379*scale,5*scale,'lm',False)
    line(draw,64*scale,1805*scale,'2023 WOMEN’S WORLD CUP',69*scale,WHITE,953*scale,7*scale,'lm')
    return image

def styled_caption(voice):
    words=[w for beat in voice['beats'] for w in beat['words']]
    joins=('KIKA NAZARETH','AT A','WORLD CUP','YOUNGER THAN','CRISTIANO RONALDO',"MEN'S TOURNAMENT",
           'KIKA WAS','PORTUGAL LOST','THEIR OPENING GAME','TWENTY TWENTY-THREE',"WOMEN'S WORLD CUP",'THEN CAME',
           'TELMA ENCARNAÇÃO','SEVENTH MINUTE','THEN SHE','PLAYED KIKA THROUGH','TWENTY-FIRST MINUTE','TWO NIL',
           'PORTUGAL HAD','THEIR FIRST','AND KIKA','GAVE TELMA','CREDIT FOR','THE PASS')
    aliases={'TWENTY-ONE':'21 YEARS','TWENTY':'20 YEARS','TWENTY TWENTY-THREE':'2023','SEVENTH MINUTE':'7′',
             'TWENTY-FIRST MINUTE':'21′','TWO NIL':'2–0'}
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
def opening_ronaldo():
    return ImageOps.contain(photos()[1],(230,354),P)


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        x,y=743,1233
        canvas.paste(opening_ronaldo(),(x,y))
        draw.rectangle((x-2,y-2,x+232,y+356),outline=GOLD,width=3)
        line(draw,857,1617,'RONALDO · 2006',29,WHITE,242,3,italic=False)
        line(draw,540,168,'KIKA SCORED',132,WHITE,959,9)
        line(draw,540,302,'YOUNGER THAN RONALDO',91,GOLD,954,8)
        line(draw,132,1324,'20',200,GOLD,492,11,'lm')
        line(draw,133,1455,'YEARS OLD',57,WHITE,520,5,'lm')
    if 14<=i<66:
        line(draw,540,347,'2023 WORLD CUP BUILD-UP',35,WHITE,885,4,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        kika,telma,ball,goal,_=(x.copy() for x in figures())
        kika.thumbnail((250,360),P); telma.thumbnail((182,303),P)
        ball.thumbnail((51,51),P); goal.thumbnail((249,143),P)
        canvas.paste(telma,(116,1382),telma)
        canvas.paste(kika,(442+round(21*q),1351),kika)
        canvas.paste(goal,(729,1489),goal)
        p=min(1.,q/.50)
        r=max(0.,(q-.50)/.50)
        bx=246+round(274*p)+round(278*r)
        by=1590-round(16*p+61*r+55*r*(1-r))
        for k in range(3):
            draw.line((bx-7-25*k,by+23+7*k,bx-41-47*k,by+26+7*k),fill=GOLD if k%2==0 else RED,width=8-k)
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
    emphasis = {'YOUNGER THAN','CRISTIANO RONALDO','21 YEARS','20 YEARS','TELMA ENCARNAÇÃO','7′','21′','2–0','THEIR FIRST','THE PASS'}
    return line(draw,x,1102,value,156 if value in emphasis else size,GOLD if value in emphasis else WHITE,width,outline)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,piece in zip(('kika-kick','telma-pass','ball','goal','stadium'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'108-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'108.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'108-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.22[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'108-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'108-kika-world-cup-first-win.mp4')],check=True)


if __name__=='__main__':
    main()
