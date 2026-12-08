#!/usr/bin/env python3
"""Edit Italy's 2021 team reception into a documentary about the final penalty."""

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
line, stamp = (BASE[k] for k in ('line', 'stamp'))
open_image, render_silent = (EDIT[k] for k in ('open_image', 'render_silent'))
BRAND = PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
SOURCES = {'arrival-awards': 'palazzo-full.mp4', 'speech-edit': 'palazzo-draghi.mp4'}
PORTRAIT = ROOT/'media/donnarumma-bulgaria-2021.jpg'
CAPTAIN = ROOT/'media/chiellini-quirinale-2021.jpg'
ASSET = ROOT/'art/goalkeeper-atlas.png'
W, H, FPS = 1080, 1920, 24
TOTAL = 852
ART_START, ART_END = 487, 522
OVERLAYS = [('cover', 0, 14), ('reception context', 14, 33), ('comic accent', ART_START, ART_END)]
TITLE = "DONNARUMMA SAVED THE LAST PENALTY. THEN HE REALISED THEY'D WON."
WHITE, GOLD, INK = (247, 248, 238), (255, 216, 111), (8, 24, 49)
P = Image.Resampling.LANCZOS


def cuts():
    full, speech = 'arrival-awards', 'speech-edit'
    windows = [
        (0, 73, full, 2019.65, 'Donnarumma stands alongside his team with the European trophy'),
        (73, 127, full, 1796.12, 'Donnarumma walks to the award, named by the original announcer'),
        (127, 180, full, 13.95, 'Supporters raise their phones as the Italy bus arrives'),
        (180, 236, speech, 64.15, 'Original elevated angle of the Palazzo Chigi courtyard'),
        (236, 291, full, 174.35, 'The street arrival beside the Italy team bus'),
        (291, 348, full, 1799.32, 'Donnarumma turns towards his own team on the stage'),
        (348, 401, speech, 219.28, 'Coach Roberto Mancini and team-mates applaud'),
        (401, 453, full, 312.00, 'The European Championship trophy on its official courtyard stand'),
        (453, 487, full, 121.90, 'Actual crowd cameras and the team near the entrance'),
        (487, 542, full, 2004.55, 'The silver trophy at the team presentation under the illustrated save'),
        (542, 599, full, 2022.88, 'Donnarumma is applauding in the row behind the cup'),
        (599, 652, speech, 224.23, 'Award ceremony cutaway to the seated team applauding'),
        (652, 705, full, 2014.99, 'Italy and the trophy come together in the official group photo'),
        (705, 765, full, 1958.82, 'Chiellini and Mancini display the Italy shirt at the reception'),
        (765, 805, full, 47.93, 'Handheld cameras and fans lift their hands outside the Palace'),
        (805, TOTAL, full, 2025.4, 'Trophy and players, including Donnarumma, complete the homecoming'),
    ]
    return [dict(first=a, end=b, camera=source, source_in=s, source_out=round(s+(b-a)/FPS, 6), scene=scene)
            for a,b,source,s,scene in windows]


def camera(shot):
    source = ROOT/'media'/SOURCES[shot['camera']]
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(source),'-vf','fps=24,scale=1080:608:flags=lanczos','-map','0:v:0','-an',
                     '-frames:v',str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ASSET).convert('RGBA')
    assert atlas.size == (2172, 724) and atlas.getpixel((1305, 15))[3] == 0
    layers = []
    for left,right in ((0,1308),(1308,1650),(1650,2172)):
        cel = atlas.crop((left,0,right,724))
        clean = cel.getchannel('A').point(lambda alpha: round(max(0,(alpha-60)/195)*255))
        cel.putalpha(clean)
        layers.append(cel.crop(clean.getbbox()))
    return tuple(layers)


def poster(scale):
    canvas = Image.new('RGB',(W*scale,H*scale),INK)
    draw = ImageDraw.Draw(canvas)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        p = y/H
        draw.rectangle(xy((0,y,W,y+8)),fill=(round(14+6*p),round(32+21*p),round(58+34*p)))
    for i in range(-360, 1400, 52):
        draw.line((xy((i,510)),xy((i+387,1900))),fill=(30,72,113),width=scale)
    for x, colour in [(50,(72,172,111)), (94,WHITE), (138,(231,83,78))]:
        draw.rounded_rectangle(xy((x,160,x+37,169)),radius=3*scale,fill=colour)
    badge = open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((250,66)),P)
    canvas.paste(badge,xy((53,57)),badge)
    line(draw,49*scale,264*scale,'THE SAVE.',151*scale,WHITE,985*scale,4*scale,'lm')
    line(draw,50*scale,395*scale,'THEN IT SANK IN.',115*scale,GOLD,984*scale,5*scale,'lm')
    don = ImageOps.fit(open_image(PORTRAIT).convert('RGB'),xy((608,792)),method=P,centering=(.5,.20))
    ch = ImageOps.fit(open_image(CAPTAIN).convert('RGB'),xy((438,649)),method=P,centering=(.57,.34))
    canvas.paste(don,xy((51,525)))
    draw.rectangle(xy((50,524,660,1318)),outline=WHITE,width=3*scale)
    canvas.paste(ch,xy((591,665)))
    draw.rectangle(xy((590,664,1030,1315)),outline=GOLD,width=3*scale)
    line(draw,57*scale,1365*scale,'DONNARUMMA · MAR 2021',35*scale,WHITE,510*scale,2*scale,'lm',False)
    line(draw,610*scale,1365*scale,'CHIELLINI · 12 JUL 2021',29*scale,WHITE,420*scale,2*scale,'lm',False)
    art = figures()[0].copy()
    art.thumbnail(xy((729,405)),P)
    canvas.paste(art,xy((320,1463)),art)
    line(draw,48*scale,1523*scale,'3–2',125*scale,GOLD,300*scale,5*scale,'lm')
    line(draw,55*scale,1619*scale,'ON PENS',40*scale,WHITE,285*scale,2*scale,'lm',False)
    line(draw,50*scale,1713*scale,'53 YEARS',85*scale,WHITE,513*scale,6*scale,'lm')
    line(draw,52*scale,1818*scale,'EURO 2020 FINAL',36*scale,GOLD,480*scale,3*scale,'lm',False)
    return canvas


def styled_caption(voice):
    tokens = [w for beat in voice['beats'] for w in beat['words']]
    phrases = ('HE SAVED', 'THE PENALTY', 'THAT WON', 'THE EUROS', 'FOR A BEAT', "HE DIDN'T CELEBRATE",
               'TWENTY TWENTY-ONE', 'AND ENGLAND', 'WERE LEVEL', 'EXTRA TIME', 'GIANLUIGI DONNARUMMA',
               'JADON SANCHO', 'JORDAN PICKFORD', 'KEPT ENGLAND ALIVE', 'BY SAVING', 'FROM JORGINHO',
               'UP STEPPED', 'BUKAYO SAKA', 'SAVED AGAIN', 'HE TOLD SKY', 'HE ONLY REALISED', "THEY'D WON",
               'HIS TEAMMATES', 'RAN TOWARDS HIM', 'ON PENALTIES', "ITALY'S FIRST", 'EUROPEAN TITLE',
               'IN FIFTY-THREE YEARS','WELCOMED THE', 'CHAMPIONS HOME','THE NEXT DAY')
    groups = [tuple(x.split()) for x in phrases]
    aliases = {'TWENTY TWENTY-ONE':'2021', 'THREE-TWO':'3–2', 'IN FIFTY-THREE YEARS':'53 YEARS'}
    result, i = [], 0
    while i < len(tokens):
        n = next((len(p) for p in groups if p == tuple(x['word'].strip('.,!?:').upper()
                                                        for x in tokens[i:i+len(p)])),1)
        words = tokens[i:i+n]
        first, end = round(words[0]['start']*FPS),round(words[-1]['end']*FPS)
        speech = ' '.join(x['word'].upper() for x in words)
        display = speech.strip('.,!?:')
        result.append((first, max(first+1,end), speech, aliases.get(display,display)))
        i += n
    return result


@lru_cache(maxsize=1)
def opening_photo():
    return ImageOps.fit(open_image(PORTRAIT).convert('RGB'),(354,292),method=P,centering=(.5,.11))


def overlays(canvas,i):
    draw = ImageDraw.Draw(canvas)
    if i < 14:
        canvas.paste(opening_photo(),(38,33))
        line(draw,435,92,'THE SAVE.',100,WHITE,594,8,'lm')
        line(draw,435,199,'THEN IT',97,WHITE,594,8,'lm')
        line(draw,435,293,'SANK IN.',89,GOLD,594,8,'lm')
        badge = open_image(BRAND).convert('RGBA')
        badge.thumbnail((214,52),P)
        canvas.paste(badge,(42,1251),badge)
    if i < 33:
        line(draw,540,369,'ROME · 12 JULY 2021 · THE NEXT DAY',31,WHITE,994,7,italic=False)
    if ART_START <= i < ART_END:
        q = (i-ART_START)/(ART_END-ART_START-1)
        draw.rounded_rectangle((76,1262,992,1774),radius=33,fill=(10,31,53),outline=GOLD,width=3)
        line(draw,537,1310,'ILLUSTRATED SAVE',28,WHITE,835,4,italic=False)
        hero,ball,net = (cel.copy() for cel in figures())
        hero.thumbnail((528,320),P)
        ball.thumbnail((112,112),P)
        net.thumbnail((171,186),P)
        canvas.paste(net,(785,1410),net)
        canvas.paste(hero,(127+round(149*q),1460-round(60*q)),hero)
        f = q/.54 if q < .54 else 1-(q-.54)*.6
        canvas.paste(ball,(778-round(95*f),1486+round(q*24)),ball)


def comic_caption(draw,x,y,value,size,col,width,outline):
    focus = {'THE PENALTY','BUKAYO SAKA','GIANLUIGI DONNARUMMA','SAVED AGAIN','3–2','53 YEARS'}
    return line(draw,x,1102,value,152 if value in focus else size,GOLD if value in focus else WHITE,width,outline)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name, figure in zip(('keeper','ball','goal-trophy'),figures()):
        figure.save(ROOT/'art'/f'{name}.png')
    shots = cuts()
    timing = json.loads((ROOT/'149-voice-timing.json').read_text())
    subs = styled_caption(timing)
    entries = [f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
               for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'149.srt').write_text('\n'.join(entries),encoding='utf-8')
    data = dict(fps=FPS,frames=TOTAL,full_archive_window=[0,400,W,608],shots=shots,
                archive='12 July 2021 Italy team reception, filmed by Palazzo Chigi',
                active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'149-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound = runpy.run_path(str(PRODUCTION/'167/sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/124)
    effects = [('cross',18,48,'THE PENALTY'),('finish',285,312,'SANCHO'),('header',371,407,'PICKFORD'),
               ('finish',495,516,'SAKA SAVE'),('outro',647,670,'3–2'),('red',734,760,'53 YEARS')]
    new_bed = ROOT/'149-music-and-foley.wav'
    sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in effects],FPS,TOTAL/FPS).replace(new_bed)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'149-sound-cues.tsv')
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent = Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'149-voice.wav'),'-i',str(new_bed),
                '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=.61[b];'
                '[v][b]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.52:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'149-donnarumma-last-penalty.mp4')],check=True)


if __name__ == '__main__':
    main()
