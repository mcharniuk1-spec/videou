#!/usr/bin/env python3
"""Edit the original 1 June 2025 PSG trophy reception into the Doué short."""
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
EDIT = runpy.run_path(str(PRODUCTION / '151/wwc2023-carmona/render.py'))
line, stamp = (BASE[k] for k in ('line', 'stamp'))
open_image, render_silent = (EDIT[k] for k in ('open_image', 'render_silent'))
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
SOURCE = ROOT / 'media/elysee-psg-2025-original.mp4'
PORTRAIT = ROOT / 'media/doue-st-etienne-20250330-pate-kroute.png'
CEREMONY_STILL = ROOT / 'media/still-elysee-1167.jpg'
ASSET = ROOT / 'art/doue-cels-original.png'
W, H, FPS = 1080, 1920, 24
TOTAL = 768
ART_START, ART_END = 399, 432
OVERLAYS = [('cover', 0, 14), ('reception context', 14, 30), ('comic accent', ART_START, ART_END)]
TITLE = 'THE 19-YEAR-OLD BEHIND PSG’S RECORD 5–0 FINAL'
WHITE, GOLD, INK = (251, 248, 239), (255, 215, 103), (11, 16, 40)
SCARLET = (186, 36, 65)
P = Image.Resampling.LANCZOS


def cuts():
    windows = [
        (0, 53, 1162.44, 'Captain Marquinhos steadies the trophy; Doué and Hakimi alongside'),
        (53, 102, 1170.28, 'Marquinhos lifting the cup for the group picture'),
        (102, 151, 1154.02, 'Doué smiling lower right as the team crouches together'),
        (151, 195, 1158.15, 'Doué and Hakimi close together in the team group'),
        (195, 248, 1166.52, 'Doué and Hakimi in the champions group; Marquinhos with the cup'),
        (248, 303, 1173.22, 'Hakimi and the team clap around Marquinhos'),
        (303, 348, 1128.42, 'The presidential address finishes and players applaud'),
        (348, 389, 1188.42, 'The PSG squad and guests assemble in front of the trophy'),
        (389, 426, 1150.09, 'The newly crowned champions and their medals gather beside the trophy'),
        (426, 477, 1178.15, 'At this later point in the reception, PSG are joined by guests'),
        (477, 530, 1195.92, 'The audience photographs the assembled champions'),
        (530, 583, 1183.25, 'Champions League medals and the captain with the trophy in the foreground'),
        (583, 632, 1146.23, 'Players move to huddle for a photo'),
        (632, 682, 1216.52, 'Real cup in motion; Marquinhos moves with it through his teammates'),
        (682, 725, 1175.65, 'Marquinhos holds the genuine European Cup front and centre'),
        (725, TOTAL, 1134.10, 'Marquinhos takes hold of the trophy in front of his teammates'),
    ]
    return [dict(first=a, end=b, camera='reception', source_in=s,
                 source_out=round(s+(b-a)/FPS, 6), scene=scene)
            for a,b,s,scene in windows]


def camera(shot):
    return sp.Popen(['ffmpeg', '-hide_banner', '-v', 'error', '-threads', '3', '-ss', str(shot['source_in']),
                     '-i', str(SOURCE), '-vf', 'fps=24,scale=1080:608:flags=lanczos', '-map', '0:v:0', '-an',
                     '-frames:v', str(shot['end']-shot['first']), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                    stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ASSET).convert('RGBA')
    split = 653
    assert atlas.size == (1535, 1024) and atlas.getpixel((split,10))[3] == 0
    left = atlas.crop((0,0,split,atlas.height))
    right = atlas.crop((split,0,atlas.width,atlas.height))
    return tuple(cel.crop(cel.getchannel('A').getbbox()) for cel in (left,right))


def poster(scale):
    c=Image.new('RGB',(W*scale,H*scale),INK)
    d=ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        u=y/H
        d.rectangle(xy((0,y,W,y+8)),fill=(round(15+9*u),round(21+7*u),round(42+31*u)))
    for i in range(-255,1500,52):
        d.line((xy((i,430)),xy((i-410,1480))),fill=(47,53,92),width=scale)
    d.ellipse(xy((574,433,1338,1197)),fill=(72,34,72),outline=SCARLET,width=4*scale)
    d.arc(xy((621,482,1291,1152)),190,340,fill=(178,40,67),width=4*scale)
    figure=figures()[1].copy()
    figure.thumbnail(xy((480,620)),P)
    c.paste(figure,xy((592,613)),figure)
    genuine=open_image(PORTRAIT).convert('RGB')
    genuine=ImageOps.fit(genuine,xy((592,779)),method=P,centering=(.5,.32))
    c.paste(genuine,xy((54,438)))
    d.rectangle(xy((52,436,648,1219)),outline=WHITE,width=3*scale)
    scene=open_image(CEREMONY_STILL).convert('RGB').resize(xy((968,544)),P)
    c.paste(scene,xy((56,1298)))
    d.rectangle(xy((54,1296,1026,1844)),outline=WHITE,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((247,67)),P)
    c.paste(badge,xy((53,61)),badge)
    line(d,54*scale,164*scale,'PARIS SAINT-GERMAIN · 2025',34*scale,GOLD,967*scale,2*scale,'lm',False)
    line(d,51*scale,252*scale,'THE TEEN BEHIND',101*scale,WHITE,985*scale,4*scale,'lm')
    line(d,49*scale,371*scale,'THAT 5–0',153*scale,GOLD,974*scale,6*scale,'lm')
    line(d,688*scale,499*scale,'2 GOALS',54*scale,WHITE,343*scale,4*scale,'lm')
    line(d,688*scale,566*scale,'1 ASSIST',54*scale,GOLD,343*scale,4*scale,'lm')
    line(d,54*scale,1259*scale,'DÉSIRÉ DOUÉ · MARCH 2025',30*scale,WHITE,968*scale,1*scale,'lm',False)
    line(d,56*scale,1880*scale,'MARQUINHOS, HAKIMI & PSG · PARIS · 1 JUNE 2025',23*scale,GOLD,969*scale,1*scale,'lm',False)
    return c


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    matches=[('FIVE','NIL'),('EUROPEAN','CUP'),('FINAL','WIN'),('NINETEEN-YEAR-OLD',),
             ('FIRST','THREE'),('DÉSIRÉ','DOUÉ'),('TWELVE','MINUTES'),('SQUARES','IT'),
             ('DEFLECTS','IN'),('PUTS','HIM','THROUGH'),('BOTTOM','CORNER'),
             ('TWO','GOALS'),('AN','ASSIST'),('CHAMPIONS','LEAGUE'),('THE','NEXT','DAY'),('IN','PARIS')]
    aliases={'FIVE NIL':'5–0','NINETEEN-YEAR-OLD':'19-YEAR-OLD','TWELVE MINUTES':'12′',
             'TWENTY':'20′','SIXTY-THREE':'63′','TWO GOALS':'2 GOALS','AN ASSIST':'1 ASSIST'}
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
    return ImageOps.fit(open_image(PORTRAIT),(338,315),method=P,centering=(.5,.14))


def comic_caption(draw,x,y,value,size,col,width,outline):
    if value in {'5–0','12′','20′','63′','2 GOALS','1 ASSIST','DÉSIRÉ DOUÉ'}:
        col=GOLD
    return line(draw,x,y,value,size,col,width,outline)


def overlays(canvas,i):
    d=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(31,20))
        line(d,402,117,'THE TEEN BEHIND',66,WHITE,657,8,'lm')
        line(d,400,232,'THAT 5–0',125,GOLD,651,10,'lm')
        badge=open_image(BRAND).convert('RGBA')
        badge.thumbnail((214,52),P)
        canvas.paste(badge,(42,1129),badge)
    if i<30:
        line(d,540,370,'PSG CELEBRATION · PARIS · 1 JUNE 2025',31,WHITE,989,7,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        d.rounded_rectangle((131,1246,950,1771),radius=37,fill=(16,25,55),outline=SCARLET,width=5)
        line(d,541,1300,'63′ · ILLUSTRATED FINISH',30,WHITE,737,2,italic=False)
        d.line([(737,1596),(885,1596),(885,1687)],fill=WHITE,width=5)
        d.line([(757,1612),(868,1612),(868,1674)],fill=(135,96,98),width=2)
        player=figures()[0 if q<.43 else 1].copy()
        player.thumbnail((391,394),P)
        x=178+round(116*min(q/.70,1))
        canvas.paste(player,(x,1747-player.height),player)
        p=max(0,(q-.40)/.60)
        bx=548+round(310*p)
        by=1665-round(47*4*p*(1-p))
        for j in range(3):
            sx=bx-20-j*20
            d.line((sx-18,by+2*j,sx,by+2*j),fill=(234-31*j,171-24*j,73+4*j),width=6)
        d.ellipse((bx-14,by-14,bx+14,by+14),fill=WHITE,outline=GOLD,width=2)
        d.polygon([(bx,by-7),(bx+7,by-2),(bx+4,by+6),(bx-4,by+6),(bx-7,by-2)],fill=INK)


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,figure in zip(('run','strike'),figures()):
        figure.save(ROOT/'art'/f'doue-{name}.png')
    shots=cuts()
    voice=json.loads((ROOT/'137-voice-timing.json').read_text())
    subs=styled_caption(voice)
    entry=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
           for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'137.srt').write_text('\n'.join(entry),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,shots=shots,
              archive='Original 1 June 2025 Élysée reception, not match footage',
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'137-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(PRODUCTION/'167/sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/124)
    effects=[('outro',6,18,'5–0'),('cross',229,253,'12′'),('header',315,333,'20′'),
             ('finish',412,435,'63′'),('outro',674,695,'TROPHY')]
    bed=sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in effects],FPS,TOTAL/FPS)
    new_bed=ROOT/'137-music-and-foley.wav'
    bed.replace(new_bed)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'137-sound-cues.tsv')
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'137-voice.wav'),
                '-i',str(new_bed),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.61[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'137-doue-first-ucl.mp4')],check=True)


if __name__=='__main__':
    main()
