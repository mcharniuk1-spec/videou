#!/usr/bin/env python3
"""Cut three original Islington parade cameras for About Football."""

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
CAMERAS = {'netty':'wiRRrPBQyWs','miki':'I8teqaTVAeY','laquarn':'gVl-JOq49uw'}
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 718
ART_START, ART_END = 329, 357
HERO_START, HERO_END = 505, 523
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END), ('portrait', HERO_START, HERO_END)]
WHITE, GOLD, GREEN = (251, 249, 238), (255, 215, 83), (77, 212, 123)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0, 40, 'miki', 1381.72, 'The Champions 25/26 open bus passes the crowd in red smoke'),
        (40, 79, 'netty', 1.24, 'The crowd and red flare haze spread down an Islington street'),
        (79, 116, 'laquarn', 239.91, 'A supporter in Islington shows his Budapest final scarf'),
        (116, 153, 'laquarn', 319.71, 'The camera turns towards the champions banners at Emirates Stadium'),
        (153, 191, 'miki', 632.42, 'Flags rise beside the stewarded road before the bus'),
        (191, 230, 'netty', 20.43, 'Fans in red cross an Islington intersection'),
        (230, 268, 'netty', 60.22, 'The walking camera turns towards the Parade Route sign'),
        (268, 306, 'miki', 930.76, 'Behind the barriers the crowd sings and raises scarves'),
        (306, 346, 'laquarn', 209.07, 'Supporters pack the path beside the trees'),
        (346, 386, 'netty', 379.68, 'The packed street moves south through the Islington junction'),
        (386, 424, 'miki', 1364.36, 'The first visible red double-decker reaches the junction'),
        (424, 460, 'miki', 1385.03, 'The official Champions 25/26 bus passes close enough to read its lettering'),
        (460, 501, 'laquarn', 321.58, 'The champions banner at the Emirates comes back into view'),
        (501, 540, 'miki', 1387.46, 'The title bus stays in the camera window under the separate dated Lewis-Skelly portrait'),
        (540, 577, 'netty', 180.41, 'A different Islington corner is filled with waving supporters'),
        (577, 615, 'miki', 1395.67, 'A red championship bus passes with the crowd reaching up'),
        (615, 654, 'miki', 1421.68, 'The view follows a further parade bus through the same red smoke'),
        (654, 695, 'netty', 622.31, 'Flags and supporters as the crowd fills the street near Islington'),
        (695, TOTAL, 'miki', 1260.24, 'The fans wave and smile together beside the parade barriers'),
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
    atlas = open_image(ART / 'arsenal-atlas.png').convert('RGBA')
    regions = ((0,0,532,724),(532,0,1177,724),(1178,0,1524,724),(1525,0,2172,724))
    result=[]
    for box in regions:
        piece=atlas.crop(box)
        alpha=piece.getchannel('A').point(lambda x: round(max(0,(x-24)/231)*255))
        piece.putalpha(alpha)
        result.append(piece.crop(alpha.getbbox()))
    return result


@lru_cache(maxsize=1)
def photos():
    myles=open_image(MEDIA/'myles-2025.jpg').convert('RGB')
    group=open_image(MEDIA/'1_arsenal_crystal_palace_epl_champions_2026.jpg').convert('RGB')
    return myles,group


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),(18,15,22)); d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(54-30*q),round(14+3*q),round(23-3*q)))
    for u in range(-400,1200,73):
        d.line((xy((u,230)),xy((u+640,1720))),fill=(99,34,41),width=2*scale)
    stadium=figures()[3].copy()
    stadium.thumbnail(xy((620,460)),P)
    c.paste(stadium,xy((427,1248)),stadium)
    myles,group=photos()
    for photo, box, centre in [
        (group,(46,476,988,664),(.50,.32)),
        (myles,(48,1022,497,527),(.50,.08)),
    ]:
        x,y,w,h=box
        fitted=ImageOps.fit(photo,xy((w,h)),P,centering=centre)
        c.paste(fitted,xy((x,y)))
        d.rectangle(xy((x-2,y-2,x+w+2,y+h+2)),outline=GOLD,width=3*scale)
    line(d,1020*scale,1100*scale,'TROPHY LIFT · 24 MAY 2026',34*scale,WHITE,440*scale,4*scale,'rm',False)
    line(d,61*scale,1510*scale,'MYLES LEWIS-SKELLY',44*scale,WHITE,477*scale,6*scale,'lm')
    line(d,59*scale,1587*scale,'PORTRAIT · 23 JUL 2025',32*scale,WHITE,479*scale,4*scale,'lm',False)
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(xy((245,60)),P)
    c.paste(badge,xy((53,73)),badge)
    line(d,53*scale,258*scale,'THEY LOST THE FINAL.',111*scale,WHITE,974*scale,8*scale,'lm')
    line(d,52*scale,396*scale,'LONDON TURNED RED.',118*scale,GOLD,981*scale,8*scale,'lm')
    line(d,586*scale,1230*scale,'22 YEARS',118*scale,GOLD,443*scale,7*scale,'lm')
    line(d,56*scale,1720*scale,'ARSENAL · PREMIER LEAGUE CHAMPIONS',43*scale,GOLD,960*scale,5*scale,'lm',False)
    return c


def styled_caption(voice):
    words=[w.copy() for beat in voice['beats'] for w in beat['words']]
    for i,w in reversed(list(enumerate(words))):
        if w['word'].startswith("'"):
            words[i-1]['word']+=w['word']
            words[i-1]['end']=w['end']
            words.pop(i)
    joins=('ARSENAL LOST','ON PENALTIES','THE NEXT DAY','NORTH LONDON','TURNED RED','PARIS WON','THE CHAMPIONS LEAGUE',
           'FOUR THREE','ON SATURDAY','ARSENAL HAD','ALREADY WON','THE LEAGUE','WHEN CITY','DREW AT','IT WAS',
           'THEIR FIRST','LEAGUE TITLE','IN TWENTY TWO YEARS','ON SUNDAY','THE TROPHY','WENT THROUGH','THE FIVE MILE LOOP',
           'STARTED AND','ENDED AT','THE EMIRATES','MYLES LEWIS-SKELLY','JOINED ARSENAL','AT EIGHT','HE WAS NINETEEN',
           'ON THE BUS','THE LAST TIME','ARSENAL WON','THE LEAGUE',"HE HADN'T EVEN",'BEEN BORN')
    aliases={'FOUR THREE':'4–3 PSG','IN TWENTY TWO YEARS':'22 YEARS','THE FIVE MILE LOOP':'5 MILES',
             'AT EIGHT':'AGE 8','HE WAS NINETEEN':'AGE 19'}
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


@lru_cache(maxsize=2)
def opening_photo():
    photo,_=photos()
    return ImageOps.fit(photo,(440,524),P,centering=(.5,.04))


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        photo=opening_photo()
        canvas.paste(photo,(321,1205))
        draw.rectangle((319,1203,763,1731),outline=GOLD,width=3)
        line(draw,540,149,'ARSENAL LOST',125,WHITE,969,10)
        line(draw,540,295,'THEN LONDON TURNED RED',95,GOLD,970,9)
        line(draw,540,1782,'LEWIS-SKELLY · JULY 2025 PHOTO',30,WHITE,700,4,italic=False)
    if 14<=i<40:
        line(draw,540,350,'ISLINGTON · 31 MAY 2026',34,WHITE,800,4,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        bus,fan,cup,_=(x.copy() for x in figures())
        bus.thumbnail((332,338),P);fan.thumbnail((269,300),P);cup.thumbnail((142,235),P)
        canvas.paste(bus,(116+round(111*q),1377-round(8*q)),bus)
        canvas.paste(fan,(618,1390-round(19*q)),fan)
        canvas.paste(cup,(479,1555-round(192*q)),cup)
    if HERO_START<=i<HERO_END:
        photo=opening_photo()
        canvas.paste(photo,(322,1204))
        draw.rectangle((320,1202,763,1730),outline=GOLD,width=3)
        line(draw,540,1784,'JULY 2025 PHOTO',28,WHITE,600,4,italic=False)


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
    emphasis = {'4–3 PSG','22 YEARS','5 MILES','AGE 8','AGE 19','TURNED RED','BEEN BORN'}
    return line(draw,x,1102,value,158 if value in emphasis else size,GOLD if value in emphasis else WHITE,width,outline)


def main():
    for factor,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(factor).save(ROOT/name,quality=95)
    for name,piece in zip(('parade-bus','scarf-supporter','trophy','north-london'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'124-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'124.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'124-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.25[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'124-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'124-arsenal-22-years.mp4')],check=True)


if __name__=='__main__':
    main()
