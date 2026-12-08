#!/usr/bin/env python3
"""Build the real-camera first Short about Mourinho's 2025 Benfica return."""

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
SOURCES = {'benfica-press': 'benfica-press.mp4', 'benfica-training': 'benfica-training.mp4'}
TITLE = 'MOURINHO LEFT BENFICA AFTER 11 GAMES. HE CAME BACK 25 YEARS LATER.'
W,H,FPS,TOTAL = 1080,1920,24,761
ART_START, ART_END = 405,437
OVERLAYS = [('cover',0,14),('comic accent',ART_START,ART_END)]
WHITE, GOLD, RED = (255,247,239), (255,210,98), (187,37,48)
P = Image.Resampling.LANCZOS


def cuts():
    p, t = 'benfica-press', 'benfica-training'
    shots = [
        (0,50,p,2717.23,'Rui Costa and Mourinho smile and embrace holding the real scarf'),
        (50,99,p,2754.45,'Close post-unveiling exchange between Mourinho and Costa'),
        (99,146,t,3.04,'Mourinho enters the training complex in white Benfica kit'),
        (146,190,p,150.16,'Mourinho listening to questions at the 2025 unveiling'),
        (190,232,t,6.85,'Mourinho walks past the Benfica Campus wall with Mário Branco'),
        (232,270,p,900.10,'2025 Mourinho answers questions and recalls returning 25 years later'),
        (270,307,p,36.03,'2025 wide press angle with both Mourinho and Costa during the 2000 retrospective'),
        (307,350,p,1150.62,'Mourinho responds at the 2025 press desk'),
        (350,397,t,22.94,'Players emerge from the campus towards the training ground'),
        (397,439,t,127.10,'Mourinho turns toward the original first-session players'),
        (439,487,t,140.28,'Benfica players work with the ball and Mourinho watches behind them'),
        (487,541,t,8.88,'The returning coach walks down the club training access route'),
        (541,582,p,2713.40,'Rui Costa opens the personalised red scarf'),
        (582,630,p,2720.45,'Mourinho takes his side of the scarf; its question becomes visible'),
        (630,663,p,2725.10,'Both men turn to each other holding the actual printed quote'),
        (663,697,t,16.25,'Mourinho directs the first session in front of the club crest'),
        (697,728,t,53.42,'Benfica players run drills at the same first session'),
        (728,TOTAL,t,128.95,'Mourinho gestures to his coaching staff on the pitch'),
    ]
    return [dict(first=a,end=b,camera=c,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,c,s,label in shots]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                    '-i',str(MEDIA / SOURCES[shot['camera']]),'-vf','fps=24,scale=1080:608:flags=lanczos',
                    '-map','0:v:0','-an','-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24',
                    '-f','rawvideo','-'],stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'mourinho-atlas.png').convert('RGBA')
    assert atlas.size == (2172,724) and atlas.getpixel((615,10))[3] == 0
    rows = []
    for left,right in ((0,615),(615,1375),(1375,2172)):
        piece=atlas.crop((left,0,right,724))
        alpha=piece.getchannel('A').point(lambda a: round(max(0,(a-45)/210)*255))
        piece.putalpha(alpha)
        rows.append(piece.crop(alpha.getbbox()))
    return tuple(rows)


def source_stills():
    sources=[('benfica-press',2755.30,'mourinho-rui-costa-2025-09-18'),
             ('benfica-press',2723.10,'mourinho-benfica-scarf-2025-09-18'),
             ('benfica-training',16.65,'mourinho-training-2025-09-18')]
    for camera,t,name in sources:
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',str(t),'-i',str(MEDIA / SOURCES[camera]),
                '-frames:v','1','-q:v','2',str(MEDIA / (name+'.jpg'))],check=True)


def poster(scale):
    canvas=Image.new('RGB',(W*scale,H*scale),(18,12,22))
    draw=ImageDraw.Draw(canvas)

    def px(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        draw.rectangle(px((0,y,W,y+8)),fill=(round(70-42*q),round(17-6*q),round(32-9*q)))
    for a in range(-400,1300,85):
        draw.line((px((a,0)),px((a+740,1919))),fill=(77,26,38),width=2*scale)
    hero,cups,stadium=(a.copy() for a in figures())
    stadium.thumbnail(px((958,545)),P)
    canvas.paste(stadium,px((63,1285)),stadium)
    cups.thumbnail(px((299,268)),P)
    canvas.paste(cups,px((691,1324)),cups)
    draw.line(px((66,490,1016,490)),fill=GOLD,width=3*scale)
    duo=open_image(MEDIA/'mourinho-rui-costa-2025-09-18.jpg').convert('RGB')
    scarf=open_image(MEDIA/'mourinho-benfica-scarf-2025-09-18.jpg').convert('RGB')
    field=open_image(MEDIA/'mourinho-training-2025-09-18.jpg').convert('RGB')
    # Full still panels retain broadcaster and club marks. All three are actual same-day frame grabs.
    canvas.paste(duo.resize(px((984,553)),P),px((48,511)))
    draw.rectangle(px((47,510,1033,1065)),outline=WHITE,width=3*scale)
    canvas.paste(scarf.resize(px((588,330)),P),px((47,991)))
    draw.rectangle(px((46,991,636,1322)),outline=GOLD,width=3*scale)
    canvas.paste(field.resize(px((428,241)),P),px((602,1108)))
    draw.rectangle(px((601,1107,1031,1350)),outline=WHITE,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(px((248,64)),P)
    canvas.paste(badge,px((54,63)),badge)
    draw.rounded_rectangle(px((900,71,1016,128)),radius=8*scale,fill=(238,239,231))
    draw.rectangle(px((904,75,947,124)),fill=(17,111,63))
    draw.rectangle(px((947,75,1012,124)),fill=(204,43,59))
    draw.ellipse(px((937,89,956,111)),fill=(253,200,58),outline=(139,36,49),width=2*scale)
    line(draw,49*scale,231*scale,'11 GAMES.',161*scale,WHITE,970*scale,7*scale,'lm')
    line(draw,45*scale,397*scale,'25 YEARS.',184*scale,GOLD,984*scale,8*scale,'lm')
    line(draw,54*scale,1465*scale,'MOURINHO',119*scale,WHITE,905*scale,6*scale,'lm')
    line(draw,57*scale,1587*scale,'BACK AT BENFICA',74*scale,GOLD,917*scale,5*scale,'lm')
    line(draw,62*scale,1748*scale,'18 SEPTEMBER 2025',34*scale,WHITE,916*scale,2*scale,'lm',False)
    return canvas


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    phrases=("LEFT BENFICA","AFTER ELEVEN GAMES","IT TOOK","TWENTY-FIVE YEARS","TO GET","HIM BACK",
             "IN TWO THOUSAND","HIS FIRST GAME","AS A","HEAD COACH","WAS A LOSS","AT BOAVISTA","HIS LAST",
             "A THREE-NIL DERBY","WIN OVER SPORTING","BY THE TIME","HE CAME BACK","HE'D WON THE",
             "CHAMPIONS LEAGUE TWICE","FIRST WITH PORTO","THEN WITH INTER","IN TWENTY TWENTY-FIVE",
             "RUI COSTA","HANDED HIM","A SCARF","IT ASKED","WHAT COACH","SAYS NO","TO BENFICA",
             "THAT SAME DAY","HE LED HIS","FIRST TRAINING SESSION")
    aliases={'AFTER ELEVEN GAMES':'11 GAMES','TWENTY-FIVE YEARS':'25 YEARS','IN TWO THOUSAND':'2000',
             'A THREE-NIL DERBY':'3–0 DERBY','HE\'D WON THE':"HE’D WON",'CHAMPIONS LEAGUE TWICE':'2 UCL TITLES',
             'FIRST WITH PORTO':'PORTO','THEN WITH INTER':'INTER','IN TWENTY TWENTY-FIVE':'2025'}
    groups=[tuple(x.split()) for x in phrases]
    result=[]
    i=0
    while i<len(tokens):
        n=next((len(p) for p in groups if p==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in tokens[i:i+len(p)])),1)
        words=tokens[i:i+n]
        a,b=round(words[0]['start']*FPS),round(words[-1]['end']*FPS)
        spoken=' '.join(x['word'].upper() for x in words)
        shown=spoken.strip('.,!:')
        result.append((a,max(a+1,b),spoken,aliases.get(shown,shown)))
        i+=n
    return result


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        line(draw,540,119,'MOURINHO',148,WHITE,963,11)
        line(draw,540,274,'11 GAMES. 25 YEARS.',112,GOLD,973,9)
        badge=open_image(BRAND).convert('RGBA')
        badge.thumbnail((214,52),P)
        canvas.paste(badge,(52,1265),badge)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        hero,cups,_=(cel.copy() for cel in figures())
        hero.thumbnail((275,336),P)
        cups.thumbnail((378,278),P)
        canvas.paste(hero,(256+round(31*q),1425-round(63*q)),hero)
        canvas.paste(cups,(496+round(105*q),1474-round(91*q)),cups)


def comic_caption(draw,x,y,value,size,col,width,outline):
    emph={'MOURINHO','11 GAMES','25 YEARS','2000','3–0 DERBY','2 UCL TITLES','2025','SAYS NO'}
    return line(draw,x,1107,value,153 if value in emph else size,GOLD if value in emph else WHITE,width,outline)


def main():
    source_stills()
    for factor,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(factor).save(ROOT/name,quality=95)
    for name,piece in zip(('mourinho-coach','two-trophies','lisbon-stand'),figures()):
        piece.save(ART/f'{name}.png')
    shots=cuts()
    timing=json.loads((ROOT/'160-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'160.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              archive='18 September 2025 official SL Benfica presentation and first training',
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'160-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(ROOT/'sound.py'))['mix']
    new_bed=sound(TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'160-voice.wav'),'-i',str(new_bed),
                '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=.66[b];'
                '[v][b]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'160-mourinho-benfica-25-years.mp4')],check=True)


if __name__=='__main__':
    main()
