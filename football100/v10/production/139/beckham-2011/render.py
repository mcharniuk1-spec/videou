#!/usr/bin/env python3
"""Cut two same-day public-domain archives to tell Beckham’s first MLS Cup story."""
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT=Path(__file__).resolve().parent
PRODUCTION=ROOT.parents[1]
EDIT=runpy.run_path(str(PRODUCTION/'151/wwc2023-carmona/render.py'))
BASE=runpy.run_path(str(PRODUCTION/'178/render.py'))
line,stamp=(BASE[k] for k in ('line','stamp'))
open_image=EDIT['open_image']
render_silent=EDIT['render_silent']
SOURCES={
    'ceremony':ROOT/'media/white-house-2012-ceremony-original.mp4',
    'clinic':ROOT/'media/white-house-2012-clinic-excerpt.mp4',
}
BRAND=PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
ASSET=ROOT/'art/beckham-original-rgba.png'
W,H,FPS=1080,1920,24
TOTAL=768
OVERLAYS=[('cover',0,14),('reception context',14,29),('comic accent',284,324)]
TITLE='THE HEADER THAT WON BECKHAM HIS FIRST MLS CUP.'
WHITE,GOLD,INK=(252,249,237),(255,211,97),(13,22,44)
P=Image.Resampling.LANCZOS


def cuts():
    windows=[
        (0,57,'ceremony',142.54,'David Beckham and Landon Donovan side close-up'),
        (57,115,'clinic',32.82,'David Beckham appears and starts introducing himself'),
        (115,181,'ceremony',3.80,'Wide shot with the actual MLS Cup in the foreground'),
        (181,227,'ceremony',96.90,'Robbie Keane beside Barack Obama'),
        (227,282,'ceremony',192.11,'Beckham and Donovan listening to the ceremony'),
        (282,324,'clinic',42.12,'Beckham gestures while speaking to invited students'),
        (324,368,'ceremony',110.52,'Keane to the left of the podium'),
        (368,420,'clinic',7.80,'Donovan addresses the group'),
        (420,464,'ceremony',330.88,'The players move forward for the presentation'),
        (464,512,'ceremony',333.90,'Donovan and the jersey, with Beckham beside him'),
        (512,544,'ceremony',345.60,'The original MLS Cup and the champions'),
        (544,593,'ceremony',350.80,'Presentation participants gather for the group portrait'),
        (593,641,'ceremony',22.80,'Keane, Donovan and Beckham visible in the East Room'),
        (641,688,'ceremony',359.20,'The Galaxy pose with their third MLS Cup'),
        (688,727,'clinic',57.42,'Beckham talks to football fans at the team visit'),
        (727,TOTAL,'ceremony',366.25,'Final group portrait with the cup and shirt'),
    ]
    return [dict(first=a,end=b,camera=c,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,c,s,label in windows]


def camera(shot):
    source=SOURCES[shot['camera']]
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(source),'-vf','fps=24,scale=1080:608:flags=lanczos','-map','0:v:0','-an',
                     '-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),INK)
    d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        u=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(18+5*u),round(32-9*u),round(71-18*u)))
    for a in range(-260,1450,51):
        d.line((xy((a,430)),xy((a-320,1710))),fill=(30,57,102),width=scale)
    d.ellipse(xy((417,421,1401,1405)),fill=(33,66,123),outline=GOLD,width=2*scale)
    model=open_image(ASSET).convert('RGBA')
    model.thumbnail(xy((623,757)),P)
    c.paste(model,xy((506,630)),model)
    becks=open_image(ROOT/'media/beckham-2012-kunal-shah-original.jpg').convert('RGB')
    c.paste(ImageOps.fit(becks,xy((629,629)),method=P,centering=(.40,.33)),xy((52,472)))
    d.rectangle(xy((50,470,683,1103)),outline=WHITE,width=3*scale)
    c.paste(open_image(ROOT/'media/still-2012-player-trio.jpg').resize(xy((960,540)),P),xy((59,1166)))
    d.rectangle(xy((57,1164,1021,1708)),outline=WHITE,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((247,67)),P)
    c.paste(badge,xy((52,75)),badge)
    line(d,52*scale,199*scale,'BECKHAM’S FIRST MLS CUP',37*scale,GOLD,975*scale,2*scale,'lm',False)
    line(d,52*scale,291*scale,'ONE HEADER.',114*scale,WHITE,970*scale,3*scale,'lm')
    line(d,52*scale,401*scale,'ONE CUP.',117*scale,GOLD,970*scale,3*scale,'lm')
    line(d,757*scale,563*scale,'72′',123*scale,GOLD,252*scale,4*scale,'lm')
    line(d,758*scale,664*scale,'1–0',64*scale,WHITE,248*scale,3*scale,'lm')
    line(d,55*scale,1130*scale,'BECKHAM · LA GALAXY, MAY 2012',24*scale,WHITE,714*scale,2*scale,'lm',False)
    line(d,57*scale,1754*scale,'KEANE · DONOVAN · BECKHAM',35*scale,GOLD,960*scale,2*scale,'lm',False)
    line(d,56*scale,1810*scale,'WHITE HOUSE · 15 MAY 2012',25*scale,WHITE,970*scale,1*scale,'lm',False)
    return c


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    matches=[('DAVID',"BECKHAM'S"),('MLS','CUP'),('ONE','HEADER'),('NOVEMBER','TWENTY','ELEVEN'),
             ('NIL','NIL'),('SEVENTY-SECOND','MINUTE'),('ROBBIE','KEANE'),('LANDON','DONOVAN'),
             ('SLIPS','IT','THROUGH'),('CHIPS','IT','IN'),('ONE','NIL'),('THE',"GALAXY'S",'THIRD'),
             ('THE','FOLLOWING','MAY'),('ALL','THREE'),('WHITE','HOUSE'),('THREE','PLAYERS'),
             ('ONE','GOAL'),('FREE','KICKS')]
    aliases={'NIL NIL':'0–0','SEVENTY-SECOND MINUTE':'72′','ONE NIL':'1–0',
             'NOVEMBER TWENTY ELEVEN':'NOV 2011'}
    i=0
    values=[]
    while i<len(tokens):
        n=next((len(m) for m in matches if m==tuple(x['word'].strip('.,!?').upper()
                                                    for x in tokens[i:i+len(m)])),1)
        w=tokens[i:i+n]
        start,end=round(w[0]['start']*FPS),round(w[-1]['end']*FPS)
        speech=' '.join(k['word'].upper() for k in w)
        shown=speech.strip('.,!?')
        values.append((start,max(start+1,end),speech,aliases.get(shown,shown)))
        i+=n
    return values


@lru_cache(maxsize=1)
def opening_photo():
    photo=open_image(ROOT/'media/beckham-2012-kunal-shah-original.jpg')
    return ImageOps.fit(photo,(438,320),method=P,centering=(.43,.25))


def overlays(canvas,i):
    d=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(29,25))
        line(d,510,108,'ONE HEADER.',65,WHITE,548,8,'lm')
        line(d,510,214,'ONE CUP.',97,GOLD,552,8,'lm')
    if i<29:
        line(d,513 if i<14 else 540,367,'WHITE HOUSE · MAY 2012',28,WHITE,533,4,
             'lm' if i<14 else 'mm',False)
    if 284<=i<324:
        q=(i-284)/39
        d.rounded_rectangle((138,1234,941,1796),radius=34,fill=(16,25,57),outline=GOLD,width=3)
        line(d,540,1290,'BECKHAM’S FLICK-ON · ILLUSTRATED',25,WHITE,661,3,italic=False)
        figure=open_image(ASSET).convert('RGBA')
        w=333+round(21*min(1,q*3))
        figure=figure.resize((w,round(w*figure.height/figure.width)),P)
        canvas.paste(figure,(199+round(26*q),1352),figure)
        movement=max(0,(q-.2)/.8)
        x=441+round(384*movement)
        y=1440+round(165*movement-74*4*movement*(1-movement))
        for n in range(4):
            width=21-n*4
            d.line((x-47-n*23,y+5+n*3,x-47-n*23+width,y+5+n*3),fill=(255-n*33,209-n*24,94+n*8),width=6)
        d.ellipse((x-15,y-15,x+15,y+15),fill=WHITE,outline=GOLD,width=3)
        d.polygon([(x,y-8),(x+8,y-2),(x+5,y+7),(x-5,y+7),(x-8,y-2)],fill=INK)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    shots=cuts()
    voice=json.loads((ROOT/'139-voice-timing.json').read_text())
    subs=styled_caption(voice)
    entry=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
           for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'139.srt').write_text('\n'.join(entry),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,shots=shots,
              clinic_source_section='Requested original 565–630 seconds, local remux time in EDL',
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'139-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(PRODUCTION/'167/sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/119)
    effects=[('red',228,244,'72′'),('header',286,319,'FLICK'),('cross',330,351,'PASS'),
             ('finish',394,421,'CHIP'),('outro',425,449,'1–0')]
    bed=sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in effects],FPS,TOTAL/FPS)
    new_bed=ROOT/'139-music-and-foley.wav'
    bed.replace(new_bed)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'139-sound-cues.tsv')
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'139-voice.wav'),
                '-i',str(new_bed),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.66[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'139-beckham-first-mls-cup.mp4')],check=True)


if __name__=='__main__':
    main()
