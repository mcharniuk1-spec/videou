#!/usr/bin/env python3
"""Cut CanalGov's July 2023 pitch cameras into the Marta Short."""

from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
BASE = runpy.run_path(str(PRODUCTION / '178/render.py'))
EDITOR = runpy.run_path(str(PRODUCTION / '151/wwc2023-carmona/render.py'))
line, stamp = (BASE[k] for k in ('line', 'stamp'))
open_image, render_silent = (EDITOR[k] for k in ('open_image', 'render_silent'))
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
MEDIA, ART = ROOT / 'media', ROOT / 'art'
STORY = json.loads((ROOT / 'story.json').read_text())
SOURCE = MEDIA / 'canalgov-2023-07-01.mp4'
SOURCE_PHOTO = MEDIA / 'marta-and-lula-2023-07-01-original.jpg'
W, H, FPS, TOTAL = 1080, 1920, 24, 708
ART_START, ART_END = 43, 74
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD, GREEN = (251, 252, 240), (255, 218, 74), (60, 184, 110)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0, 39, 1540.17, 'Marta steadies the football, Lula on the left, and teammates surround them'),
        (39, 79, 1560.77, 'The reverse camera follows Marta carrying the ball'),
        (79, 117, 1533.78, 'Marta steps out from the front line of players to the ball'),
        (117, 144, 1548.62, 'Marta turns back towards the applauding players'),
        (144, 184, 486.94, 'Brasília ground, stands and the moving delegation'),
        (184, 222, 567.00, 'From the near camera, players assemble for the group picture'),
        (222, 257, 588.54, 'Players arrange the front row beside coach Pia Sundhage'),
        (257, 293, 655.02, 'The first-party camera shows the black number-ten shirt lifted for Lula'),
        (293, 328, 1298.71, 'Lula talks to the group on the grass, field camera close to the microphone'),
        (328, 365, 1125.58, 'The camera from the other side sees the team around the microphone'),
        (365, 404, 1543.14, 'Marta with the ball gestures back towards the squad'),
        (404, 439, 773.89, 'Players and visitors reposition after the group picture'),
        (439, 480, 906.71, 'The side camera sees people listening and the Mané Garrincha stands'),
        (480, 517, 1476.18, 'The microphone passes through the front row of Brazilian players'),
        (517, 556, 987.35, 'The players’ expressions behind the microphone from the reverse field camera'),
        (556, 593, 669.13, 'A genuine yellow team shirt is unfolded in front of the squad'),
        (593, 631, 1516.75, 'The reverse field camera follows the team applauding'),
        (631, 671, 1553.06, 'Players applaud around Marta and her football'),
        (671, TOTAL, 1565.48, 'Marta holds onto the football as the team closes in around her'),
    ]
    return [dict(first=a,end=b,camera='training',source_in=s,source_out=round(s+(b-a)/FPS,6),scene=scene)
            for a,b,s,scene in windows]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(SOURCE),'-vf','fps=24,scale=1080:608:flags=lanczos','-map','0:v:0','-an',
                     '-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24',
                     '-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'marta-atlas.png').convert('RGBA')
    regions = ((0,0,656,724),(710,0,1285,409),(710,410,1285,724),(1305,0,2172,724))
    result = []
    for box in regions:
        piece=atlas.crop(box)
        alpha=piece.getchannel('A').point(lambda a: round(max(0,(a-24)/231)*255))
        piece.putalpha(alpha)
        result.append(piece.crop(alpha.getbbox()))
    return result


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),(12,23,21)); d=ImageDraw.Draw(c)

    def px(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        d.rectangle(px((0,y,W,y+8)),fill=(round(12+4*q),round(32-9*q),round(28-6*q)))
    for u in range(-250,1320,76):
        d.line((px((u,290)),px((u+380,1660))),fill=(30,72,48),width=2*scale)
    stadium = figures()[3].copy()
    stadium.thumbnail(px((840,700)),P)
    c.paste(stadium,px((237,1128)),stadium)
    photo = open_image(SOURCE_PHOTO).convert('RGB')
    size=px((980,684))
    c.paste(photo.resize(size,P),px((50,525)))
    d.rectangle(px((48,523,1031,1210)),outline=GOLD,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(px((245,60)),P)
    c.paste(badge,px((51,73)),badge)
    line(d,53*scale,239*scale,"MARTA’S SIXTH",136*scale,WHITE,970*scale,9*scale,'lm')
    line(d,48*scale,394*scale,'2023 WORLD CUP',127*scale,GOLD,981*scale,8*scale,'lm')
    line(d,53*scale,1328*scale,'17 GOALS',114*scale,WHITE,907*scale,8*scale,'lm')
    line(d,52*scale,1492*scale,'BRAZIL 2027',127*scale,GOLD,946*scale,9*scale,'lm')
    line(d,63*scale,1640*scale,'FIRST TIME IN SOUTH AMERICA',37*scale,WHITE,950*scale,5*scale,'lm',False)
    return c


def styled_caption(voice):
    words=[w.copy() for beat in voice['beats'] for w in beat['words']]
    for i,w in reversed(list(enumerate(words))):
        if w['word'].startswith("'"):
            words[i-1]['word']+=w['word']
            words[i-1]['end']=w['end']
            words.pop(i)
    phrasing = ('SEVENTEEN WORLD CUP GOALS','AND AT','WAS GOING','TO HER','SIXTH TOURNAMENT',
                'THIS WAS',"BRAZIL'S TRAINING SESSION",'IN BRASÍLIA','IN JULY TWENTY TWENTY-THREE',
                'BEHIND THE SEND-OFF','A BIGGER PLAN','BRAZIL WANTED','TO HOST','THE NEXT ONE',
                'PLAYED THREE GAMES','THAT SUMMER','THE FOLLOWING MAY',"BRAZIL'S BID",'WENT TO A VOTE',
                'BRAZIL WON','A HUNDRED AND NINETEEN TO SEVENTY-EIGHT','IN TWENTY TWENTY-SEVEN',
                'SOUTH AMERICA','WOMEN\'S WORLD CUP','FOR THE','FIRST TIME')
    aliases={'SEVENTEEN WORLD CUP GOALS':'17 GOALS','THIRTY-SEVEN':'AGE 37','SIXTH TOURNAMENT':'6TH WORLD CUP',
             'IN JULY TWENTY TWENTY-THREE':'JULY 2023','PLAYED THREE GAMES':'3 GAMES',
             'THE FOLLOWING MAY':'MAY 2024','A HUNDRED AND NINETEEN TO SEVENTY-EIGHT':'119–78',
             'IN TWENTY TWENTY-SEVEN':'2027'}
    groups=[tuple(x.split()) for x in phrasing]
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
def badge():
    plate=open_image(BRAND).convert('RGBA')
    plate.thumbnail((200,48),P)
    return plate


@lru_cache(maxsize=1)
def opening_photo():
    return open_image(SOURCE_PHOTO).convert('RGB').resize((707,494),P)


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        cover_photo=opening_photo()
        canvas.paste(cover_photo,(187,1194))
        draw.rectangle((184,1191,895,1691),outline=GOLD,width=3)
        line(draw,540,156,"MARTA’S SIXTH",123,WHITE,987,10)
        line(draw,540,299,'2023 WORLD CUP',116,GOLD,971,9)
        canvas.paste(badge(),(52,1748),badge())
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        hero,ball,_,_=(x.copy() for x in figures())
        hero.thumbnail((304,327),P);ball.thumbnail((76,76),P)
        x,y=311+round(q*65),1399-round(q*26)
        canvas.paste(hero,(x,y),hero)
        bx,by=608+round(156*q),1580-round(72*q)
        for k in range(4):
            draw.line((bx-7-26*k,by+40+8*k,bx-41-49*k,by+38+8*k),fill=GOLD if k%2==0 else GREEN,width=6-k)
        canvas.paste(ball,(bx,by),ball)


def comic_caption(draw,x,y,value,size,col,width,outline):
    emphasis = {'17 GOALS','AGE 37','6TH WORLD CUP','MARTA','MAY 2024','119–78','2027','FIRST TIME'}
    return line(draw,x,1102,value,158 if value in emphasis else size,GOLD if value in emphasis else WHITE,width,outline)


def main():
    for factor,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(factor).save(ROOT/name,quality=95)
    for name,piece in zip(('marta-player','ball','boot','stadium'),figures()):
        piece.save(ART/f'{name}.png')
    shots=cuts()
    timing=json.loads((ROOT/'175-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'175.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'175-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.40[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'175-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'175-marta-sixth-world-cup.mp4')],check=True)


if __name__=='__main__':
    main()
