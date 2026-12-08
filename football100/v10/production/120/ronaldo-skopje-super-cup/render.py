#!/usr/bin/env python3
"""Cut two Real Madrid original cameras and one short original animated accent."""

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
SOURCES = {'training': 'bjWDGx6Kd_0.mp4', 'dressing-room': 'd04JmvTk6VU.mp4'}
TITLE = STORY['title']
W, H, FPS, TOTAL = 1080, 1920, 24, 774
ART_START, ART_END = 87, 119
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD = (248, 248, 255), (153, 239, 251)
PURPLE = (211, 121, 251)
P = Image.Resampling.LANCZOS
CEL_X1, CEL_X2 = 843, 1330
STILLS = [
    ('training', 36.57, 'ronaldo-2017-08-05'),
    ('dressing-room', 3.80, 'marcelo-2017-08-08'),
    ('dressing-room', 14.72, 'modric-2017-08-08'),
]


def cuts():
    windows = [
        (0, 51, 'training', 36.15, 'Ronaldo moves forward with the ball in the 5 August training drill'),
        (51, 87, 'training', 1.10, 'Ronaldo walks onto the actual training pitch and looks over his shoulder'),
        (87, 126, 'training', 41.48, 'Ronaldo runs onto a pass; short graphic accent for the reported cheer below'),
        (126, 158, 'training', 32.60, 'Ronaldo turns to meet the ball with teammates'),
        (158, 197, 'training', 5.14, 'Squad conditioning in the first session back'),
        (197, 240, 'training', 9.10, 'Wider group session on the training ground'),
        (240, 278, 'training', 24.00, 'Focused ball work in the same full-squad session'),
        (278, 321, 'training', 27.20, 'Ronaldo works through the ball drills with his teammates'),
        (321, 369, 'training', 38.75, 'The returning forward breaks into a sprint'),
        (369, 403, 'training', 49.60, 'Football and boots in a tight original-camera view'),
        (403, 444, 'dressing-room', 14.35, 'Modrić poses with the trophy in Skopje'),
        (444, 478, 'dressing-room', 18.18, 'The medal-wearing Madrid group arranges themselves for a picture with the cup'),
        (478, 508, 'dressing-room', 20.30, 'Same-date movement around the trophy with medals visible'),
        (508, 544, 'dressing-room', 26.10, 'Marcelo and teammates gather behind the trophy'),
        (544, 585, 'dressing-room', 2.45, 'Marcelo grins and lifts the trophy'),
        (585, 623, 'dressing-room', 11.30, 'Keylor Navas holds the trophy and his medal'),
        (623, 666, 'dressing-room', 54.45, 'Players set up the celebratory tunnel, no source voices or music'),
        (666, 707, 'dressing-room', 60.50, 'Marcelo leads a real dressing-room celebration'),
        (707, 743, 'dressing-room', 23.00, 'The Madrid team holds up the actual Super Cup for a group shot'),
        (743, TOTAL, 'dressing-room', 46.15, 'The players celebrate together after the match')
    ]
    return [
        dict(first=a, end=b, camera=camera, source_in=s, source_out=round(s+(b-a)/FPS, 6), scene=scene)
        for a,b,camera,s,scene in windows
    ]


def camera(shot):
    return sp.Popen([
        'ffmpeg', '-hide_banner', '-v', 'error', '-threads', '3', '-ss', str(shot['source_in']),
        '-i', str(MEDIA / SOURCES[shot['camera']]), '-vf', 'fps=24,scale=1080:608:flags=lanczos',
        '-map', '0:v:0', '-an', '-frames:v', str(shot['end']-shot['first']), '-pix_fmt', 'rgb24',
        '-f', 'rawvideo', '-'
    ], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'ronaldo-atlas.png').convert('RGBA')
    assert atlas.size == (2172, 724)
    rows = []
    for left,right in ((0,CEL_X1),(CEL_X1,CEL_X2),(CEL_X2,2172)):
        piece = atlas.crop((left,0,right,724))
        alpha = piece.getchannel('A').point(lambda a: round(max(0,(a-45)/210)*255))
        piece.putalpha(alpha)
        rows.append(piece.crop(alpha.getbbox()))
    return tuple(rows)


def source_stills():
    for source,t,name in STILLS:
        sp.run([
            'ffmpeg', '-hide_banner', '-v', 'error', '-y', '-ss', str(t), '-i', str(MEDIA / SOURCES[source]),
            '-frames:v', '1', '-q:v', '2', str(MEDIA / (name+'.jpg'))
        ], check=True)


def poster(scale):
    canvas = Image.new('RGB',(W*scale,H*scale),(11,14,39))
    draw = ImageDraw.Draw(canvas)

    def px(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        draw.rectangle(px((0,y,W,y+8)),fill=(round(13+18*q),round(17+4*q),round(47+22*q)))
    for a in range(-400,1300,91):
        draw.line((px((a,0)),px((a+680,1919))),fill=(63,40,82),width=2*scale)
    _,_,stadium=(a.copy() for a in figures())
    stadium.thumbnail(px((1040,597)),P)
    canvas.paste(stadium,px((39,1208)),stadium)
    # This primary framed portrait and both insets retain the complete original corners.
    for name,x,y,w,h,edge in (
        ('ronaldo-2017-08-05',42,460,996,560,WHITE),
        ('marcelo-2017-08-08',42,1045,321,181,GOLD),
        ('modric-2017-08-08',378,1045,321,181,WHITE),
        ('skopje-2017-08-08-photo',714,1045,324,243,GOLD)
    ):
        photo = open_image(MEDIA / f'{name}.jpg').convert('RGB')
        canvas.paste(photo.resize(px((w,h)),P),px((x,y)))
        draw.rectangle(px((x-1,y-1,x+w+1,y+h+1)),outline=edge,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(px((252,63)),P)
    canvas.paste(badge,px((51,64)),badge)
    line(draw,49*scale,212*scale,"RONALDO AT 83′",133*scale,WHITE,970*scale,8*scale,'lm')
    line(draw,44*scale,375*scale,'BIGGEST CHEER',129*scale,GOLD,997*scale,8*scale,'lm')
    line(draw,52*scale,1510*scale,'MADRID 2–1',117*scale,WHITE,760*scale,8*scale,'lm')
    line(draw,58*scale,1651*scale,'MAN UNITED',101*scale,GOLD,939*scale,6*scale,'lm')
    line(draw,61*scale,1768*scale,'UEFA SUPER CUP · 2017',41*scale,WHITE,926*scale,3*scale,'lm',False)
    return canvas


def styled_caption(voice):
    tokens = [w.copy() for beat in voice['beats'] for w in beat['words']]
    for i,word in reversed(list(enumerate(tokens))):
        if word['word'].startswith("'"):
            tokens[i-1]['word'] += word['word']
            tokens[i-1]['end'] = word['end']
            tokens.pop(i)
    phrases = (
        "CAME ON","IN THE","EIGHTY-THIRD MINUTE","UEFA SAID","IT WAS","THE BIGGEST CHEER","OF THE NIGHT",
        "THREE DAYS EARLIER","THESE WERE","HIS FIRST DRILLS","BACK WITH THE","FULL MADRID SQUAD",
        "IN SKOPJE","HIS OLD CLUB","MANCHESTER UNITED","WERE WAITING","SO WAS","JOSÉ MOURINHO",
        "AND ISCO","PUT MADRID","TWO UP","PULLED ONE BACK","THE TWO-ONE WIN","WAS MADRID'S",
        "FOURTH SUPER CUP","THE LAST TEAM","TO RETAIN IT","NINETEEN NINETY","AND HERE'S WHERE",
        "MADRID TOOK","THE TROPHY NEXT",
    )
    aliases = {
        "EIGHTY-THIRD MINUTE":"83′","THE BIGGEST CHEER":"BIGGEST CHEER","THREE DAYS EARLIER":"3 DAYS EARLIER",
        "THE TWO-ONE WIN":"2–1","FOURTH SUPER CUP":"4TH SUPER CUP","NINETEEN NINETY":"1990",
        "HIS FIRST DRILLS":"FIRST DRILLS","THE TROPHY NEXT":"THE TROPHY",
    }
    groups = [tuple(x.split()) for x in phrases]
    result = []
    i = 0
    while i < len(tokens):
        n = next((len(p) for p in groups if p == tuple(
            x['word'].strip('.,!?:').upper() for x in tokens[i:i+len(p)]
        )), 1)
        words = tokens[i:i+n]
        a = round(words[0]['start']*FPS)
        b = round(words[-1]['end']*FPS)
        spoken = ' '.join(x['word'].upper() for x in words)
        shown = spoken.strip('.,!:')
        result.append((a,max(a+1,b),spoken,aliases.get(shown,shown)))
        i += n
    return result


@lru_cache(maxsize=1)
def brand():
    badge = open_image(BRAND).convert('RGBA')
    badge.thumbnail((214,52),P)
    return badge


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i < 14:
        line(draw,540,121,"RONALDO AT 83′",134,WHITE,980,11)
        line(draw,540,269,'VS MAN UNITED',95,GOLD,971,8)
        canvas.paste(brand(),(52,1265),brand())
    if ART_START <= i < ART_END:
        q = (i-ART_START)/(ART_END-ART_START-1)
        hero,_,_ = (cel.copy() for cel in figures())
        hero.thumbnail((314,346),P)
        hx, hy = 340+round(19*q), 1406-round(39*q)
        canvas.paste(hero,(hx,hy),hero)
        x, y = 636+round(14*q), 1527-round(29*q)
        for j in range(4):
            radius = round((52 + 39*j) * (0.85 + .25*q))
            draw.arc((x-radius,y-radius,x+radius,y+radius),-48,48,fill=PURPLE if j%2 else GOLD,width=5)



def comic_caption(draw,x,y,value,size,col,width,outline):
    emph = {"RONALDO","83′","BIGGEST CHEER","MANCHESTER UNITED","2–1","4TH SUPER CUP","1990"}
    return line(draw,x,1107,value,153 if value in emph else size,GOLD if value in emph else WHITE,width,outline)


def main():
    source_stills()
    for factor,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(factor).save(ROOT/name,quality=95)
    for name,piece in zip(('ronaldo-run','skopje-stadium'),(figures()[0],figures()[2])):
        piece.save(ART/f'{name}.png')
    shots = cuts()
    timing = json.loads((ROOT/'120-voice-timing.json').read_text())
    subs = styled_caption(timing)
    entries = [
        f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
        for i,(a,b,txt,_) in enumerate(subs,1)
    ]
    (ROOT/'120.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit = dict(
        fps=FPS, frames=TOTAL, full_archive_window=[0,400,W,608], shots=shots,
        active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS]
    )
    (ROOT/'120-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    sound = runpy.run_path(str(ROOT/'sound.py'))['mix']
    new_bed = sound(TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent = Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        length = TOTAL/FPS
        filters = (
            '[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=.66[b];'
            '[v][b]amix=inputs=2:duration=longest:normalize=0,'
            'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]'
        )
        sp.run([
            'ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'120-voice.wav'),
            '-i',str(new_bed),'-filter_complex',filters,
            '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
            '-t',f'{length:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
            str(ROOT/'120-ronaldo-skopje-biggest-cheer.mp4')
        ],check=True)


if __name__ == '__main__':
    main()
