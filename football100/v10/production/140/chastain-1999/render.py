#!/usr/bin/env python3
"""Assemble the 1999 Chastain documentary short from WHTV originals."""
from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT=Path(__file__).resolve().parent
PRODUCTION=ROOT.parents[1]
BASE=runpy.run_path(str(PRODUCTION/'178/render.py'))
EDIT=runpy.run_path(str(PRODUCTION/'151/wwc2023-carmona/render.py'))
line,stamp=(BASE[k] for k in ('line','stamp'))
open_image=EDIT['open_image']
render_silent=EDIT['render_silent']
W,H,FPS=1080,1920,24
PY,PH=300,810
TOTAL=768
ART_START,ART_END=541,569
OVERLAYS=[('cover',0,14),('white house context',14,21),('locker context',105,122),('comic accent',ART_START,ART_END)]
BRAND=PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
ASSET=ROOT/'art/chastain-cels-original.png'
SOURCES={
    'locker':ROOT/'media/whtv-1999-rose-bowl-locker.mp4',
    'meeting':ROOT/'media/whtv-1999-white-house-meeting.mp4',
    'lawn':ROOT/'media/whtv-1999-world-cup-reception.webm',
}
P=Image.Resampling.LANCZOS
WHITE,GOLD,INK=(253,249,239),(255,216,108),(13,22,44)
SCARLET=(184,32,55)
TITLE='SHE TOOK THE WORLD CUP PENALTY WITH HER OTHER FOOT'


def cuts():
    windows=[
        (0,54,'meeting',223.28,'Brandi Chastain in lavender waits, then shakes hands'),
        (54,105,'meeting',235.22,'Chastain seen clearly again across the State Dining Room'),
        (105,154,'locker',153.33,'U.S. locker room after the Rose Bowl final'),
        (154,205,'locker',182.18,'U.S. team members in yellow with champions’ medals'),
        (205,253,'locker',16.12,'China players in their Rose Bowl locker room after the final'),
        (253,305,'locker',121.00,'China players in red emerge from a group after the match'),
        (305,348,'locker',198.95,'Back to the champions in the U.S. dressing room'),
        (348,396,'locker',204.40,'Yellow-shirted U.S. players after the match, shot among the media'),
        (396,433,'locker',218.17,'U.S. players and spectators in the locker room'),
        (433,485,'meeting',409.72,'Clear moving medium shot of Briana Scurry in white'),
        (485,541,'meeting',240.82,'Scurry’s greeting in the State Dining Room'),
        (541,592,'locker',266.68,'The actual match-day locker room begins to cheer under the illustration'),
        (592,625,'locker',269.21,'Hands shoot into the air in the U.S. locker room'),
        (625,674,'meeting',412.75,'Scurry with a team-mate during the 19 July visit'),
        (674,726,'lawn',1806.52,'Carla Overbeck and the champions approach for the jersey presentation'),
        (726,TOTAL,'lawn',1815.32,'The champions and their presentation on the South Lawn'),
    ]
    return [dict(first=a,end=b,camera=c,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,c,s,label in windows]


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(SOURCES[shot['camera']]),'-vf','fps=24,scale=1080:810:flags=lanczos',
                     '-map','0:v:0','-an','-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24',
                     '-f','rawvideo','-'],stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas=open_image(ASSET).convert('RGBA')
    split=620
    assert atlas.size==(1536,1024) and atlas.getpixel((split,10))[3]==0
    left=atlas.crop((0,0,split,atlas.height))
    right=atlas.crop((split,0,atlas.width,atlas.height))
    cels=[]
    for cel in (left,right):
        # Suppress the translucent glow emitted beyond the solid character outline.
        alpha=cel.getchannel('A').point(lambda value:round(max(0,(value-85)/170)*255))
        cel.putalpha(alpha)
        cels.append(cel.crop(alpha.getbbox()))
    return tuple(cels)


def portrait(archive_id,box,size):
    source=open_image(ROOT/'media'/f'{archive_id}-original.jpg').convert('RGB')
    l,t,r,b=box
    crop=source.crop((round(l*source.width),round(t*source.height),round(r*source.width),round(b*source.height)))
    return ImageOps.fit(crop,size,method=P,centering=(.5,.34))


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),INK)
    d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(17+13*q),round(23+2*q),round(43+12*q)))
    d.polygon([xy((630,401)),xy((1080,443)),xy((1080,1280)),xy((738,1150))],fill=(77,26,52))
    for i in range(-220,1480,58):
        d.line((xy((i,410)),xy((i-325,1460))),fill=(47,51,78),width=scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((247,67)),P)
    c.paste(badge,xy((53,52)),badge)
    line(d,54*scale,164*scale,'1999 WOMEN’S WORLD CUP FINAL',38*scale,GOLD,976*scale,2*scale,'lm',False)
    line(d,49*scale,258*scale,'HER OTHER FOOT.',111*scale,WHITE,990*scale,4*scale,'lm')
    line(d,51*scale,375*scale,'THE WORLD CUP.',112*scale,GOLD,986*scale,5*scale,'lm')
    c.paste(portrait('P74327-29',(.53,.19,.88,.92),xy((572,784))),xy((51,445)))
    d.rectangle(xy((49,443,625,1231)),outline=WHITE,width=3*scale)
    c.paste(portrait('P74327-35',(.015,.23,.345,.95),xy((384,501))),xy((644,446)))
    d.rectangle(xy((642,444,1030,949)),outline=WHITE,width=3*scale)
    line(d,54*scale,1271*scale,'BRANDI CHASTAIN',34*scale,WHITE,568*scale,1*scale,'lm',False)
    line(d,644*scale,984*scale,'BRIANA SCURRY',27*scale,WHITE,386*scale,1*scale,'lm',False)
    strike=figures()[1].copy()
    strike.thumbnail(xy((343,393)),P)
    c.paste(strike,xy((678,1028)),strike)
    line(d,56*scale,1362*scale,'USA 5–4 CHINA',104*scale,WHITE,730*scale,5*scale,'lm')
    line(d,58*scale,1441*scale,'ON PENALTIES',39*scale,GOLD,710*scale,3*scale,'lm',False)
    full=open_image(ROOT/'media/P74337-20-original.jpg').convert('RGB')
    full=ImageOps.fit(full,xy((969,321)),method=P,centering=(.5,.37))
    c.paste(full,xy((55,1504)))
    d.rectangle(xy((53,1502,1026,1827)),outline=WHITE,width=3*scale)
    line(d,57*scale,1881*scale,'WHITE HOUSE RECEPTION · 19 JULY 1999',29*scale,GOLD,960*scale,1*scale,'lm',False)
    return c


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    phrases=[('BRANDI','CHASTAIN'),('RIGHT','FOOT'),('WORLD','CUP'),('THE','LEFT'),('HIT','THE','BAR'),
             ('THE','SAME','GOALKEEPER'),('MONTHS','EARLIER'),('NIL','NIL'),
             ('ONE','HUNDRED','AND','TWENTY','MINUTES'),('BRIANA','SCURRY'),('THIRD','KICK'),
             ('UP','STEPPED'),('LEFT','FOOT'),('TOP','CORNER'),('FIVE','FOUR'),
             ('NINE','DAYS','LATER'),('WHITE','HOUSE')]
    aliases={'NIL NIL':'0–0','ONE HUNDRED AND TWENTY MINUTES':'120 MINUTES','FIVE FOUR':'5–4'}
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
    return portrait('P74327-29',(.56,.185,.88,.73),(349,217))


def overlays(canvas,i):
    d=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(31,17))
        line(d,411,83,'HER OTHER',78,WHITE,636,9,'lm')
        line(d,411,179,'FOOT.',126,GOLD,638,10,'lm')
        badge=open_image(BRAND).convert('RGBA')
        badge.thumbnail((214,52),P)
        canvas.paste(badge,(44,1290),badge)
    if i<21:
        line(d,540,271,'WHITE HOUSE · 19 JULY 1999',34,WHITE,980,7,italic=False)
    if 105<=i<122:
        line(d,540,271,'ROSE BOWL AFTERMATH · 10 JULY 1999',34,WHITE,980,7,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        d.rounded_rectangle((126,1350,954,1803),radius=30,fill=(16,25,55),outline=SCARLET,width=5)
        line(d,541,1396,'LEFT-FOOT PENALTY · ILLUSTRATED',29,WHITE,720,3,italic=False)
        d.line([(736,1548),(884,1548),(884,1718)],fill=WHITE,width=6)
        d.line([(758,1567),(864,1567),(864,1700)],fill=(144,137,156),width=3)
        cel=figures()[0 if q<.38 else 1].copy()
        cel.thumbnail((356,340),P)
        canvas.paste(cel,(169+round(84*q),1771-cel.height),cel)
        p=max(0,(q-.36)/.64)
        x,y=549+round(307*p),1701-round(143*p)
        for j in range(3):
            sx=x-12-j*21
            d.line((sx-18,y+3*j,sx,y+3*j),fill=(234-31*j,171-24*j,73+4*j),width=6)
        d.ellipse((x-13,y-13,x+13,y+13),fill=WHITE,outline=GOLD,width=2)
        d.polygon([(x,y-6),(x+6,y-2),(x+4,y+6),(x-4,y+6),(x-6,y-2)],fill=INK)


def comic_caption(draw,x,y,value,size,col,width,outline):
    col=GOLD if value in {'0–0','120 MINUTES','LEFT FOOT','5–4','BRIANA SCURRY'} else WHITE
    return line(draw,x,1196,value,149 if col==GOLD else size,col,width,outline)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,figure in zip(('run','left-strike'),figures()):
        figure.save(ROOT/'art'/f'chastain-{name}.png')
    shots=cuts()
    timing=json.loads((ROOT/'140-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'140.srt').write_text('\n'.join(entries),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,PY,W,PH],shots=shots,
              archive='10 July Rose Bowl locker rooms and 19 July White House reception',
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'140-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(PRODUCTION/'167/sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/116)
    effects=[('red',199,220,'THE LEFT'),('header',244,262,'CROSSBAR'),('cross',454,477,'SAVE'),
             ('finish',555,573,'FIRST LEFT-FOOT PENALTY'),('outro',583,607,'5–4')]
    bed=sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in effects],FPS,TOTAL/FPS)
    new_bed=ROOT/'140-music-and-foley.wav'
    bed.replace(new_bed)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'140-sound-cues.tsv')
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption,
                                    PW=W,PH=PH,PY=PY)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'140-voice.wav'),
                '-i',str(new_bed),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.61[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'140-chastain-other-foot.mp4')],check=True)


if __name__=='__main__':
    main()
