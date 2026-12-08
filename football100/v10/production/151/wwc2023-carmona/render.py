#!/usr/bin/env python3
"""Pair Olga Carmona's two winners with the original 22 August team reception."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
BASE = runpy.run_path(str(PRODUCTION/'178'/'render.py'))
line, backdrop, stamp = (BASE[s] for s in ('line','backdrop','stamp'))
BRAND = PRODUCTION.parents[1]/'brand/portrait/aboutfootball_corner_badge.png'
SOURCE = ROOT/'media/moncloa-reception-original.mp4'
PORTRAIT = ROOT/'media/olga-moncloa-photo-original.jpg'
TEAM = ROOT/'media/spain-moncloa-team-photo-original.jpg'
ASSET = ROOT/'art/carmona-original-rgba.png'
W, H, FPS = 1080, 1920, 24
PW, PH, PY = 1080, 608, 400
TOTAL = 708
OVERLAYS = [('cover',0,14),('reception context',14,27),('comic accent',446,483)]
INK, WHITE, GOLD = (24,16,22), (253,247,233), (255,209,82)
LANCZOS = Image.Resampling.LANCZOS
TITLE = 'TWO WINNING GOALS. ONE LEFT-BACK.'


def cuts():
    windows = [
        (0, 59, 119.2, 'Olga smiles and poses with her medal'),
        (59, 112, 21.05, 'Olga stands next to Salma and Ivana'),
        (112, 184, 57.75, 'Olga and team-mates in the front row'),
        (184, 251, 108.65, 'Olga speaks with the sunlight in her eyes'),
        (251, 313, 24.65, 'Olga listens with the front row'),
        (313, 375, 68.95, 'Ivana holds the trophy and Olga is in the line'),
        (375, 443, 122.1, 'Olga walks towards camera wearing the medal'),
        (443, 512, 130.45, 'Olga on the move in the foreground'),
        (512, 573, 80.45, 'Ivana holds the World Cup up close'),
        (573, 633, 112.6, 'Olga smiles and her team is further back'),
        (633, TOTAL, 72.05, 'Squad and trophy on the Moncloa steps'),
    ]
    return [dict(first=a,end=b,source_in=s,source_out=round(s+(b-a)/FPS,6),scene=label)
            for a,b,s,label in windows]


@lru_cache(maxsize=7)
def open_image(path):
    with Image.open(path) as src:
        return ImageOps.exif_transpose(src).copy()


def photographs():
    og = open_image(PORTRAIT).convert('RGB').crop((1007,326,1638,1334))
    group = open_image(TEAM).convert('RGB').crop((252,216,1036,750))
    return og,group


def poster(scale):
    # Larger source panels stay photographic. The two action captions are also readable when viewed on a phone.
    og, squad = photographs()
    c = Image.new('RGB',(1080*scale,1920*scale),INK)
    d = ImageDraw.Draw(c)

    def xy(box):
        return tuple(v*scale for v in box)

    for k in range(0,1920,8):
        u=k/1920
        d.rectangle(xy((0,k,1080,k+8)),fill=(round(90-63*u),round(17-8*u),round(27-11*u)))
    for a in range(-140,1180,67):
        d.line((xy((a,0)),xy((a+160,1600))),fill=(93,26,34),width=scale)
    d.ellipse(xy((312,389,1269,1502)),fill=(166,32,45))
    d.ellipse(xy((378,455,1203,1436)),outline=(234,107,66),width=3*scale)
    d.line(xy((58,468,1020,468)),fill=GOLD,width=3*scale)
    c.paste(ImageOps.fit(og,xy((643,932)),method=LANCZOS,centering=(.38,.35)),xy((58,506)))
    d.rectangle(xy((57,505,701,1439)),outline=WHITE,width=2*scale)
    c.paste(ImageOps.fit(squad,xy((480,366)),method=LANCZOS,centering=(.44,.55)),xy((544,1063)))
    d.rectangle(xy((543,1062,1025,1430)),outline=WHITE,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(xy((247,67)),LANCZOS)
    c.paste(badge,xy((54,90)),badge)
    line(d,58*scale,218*scale,'TWO WINNING',112*scale,WHITE,970*scale,3*scale,'lm')
    line(d,58*scale,334*scale,'GOALS. ONE',120*scale,WHITE,969*scale,3*scale,'lm')
    line(d,58*scale,410*scale,'LEFT-BACK.',74*scale,GOLD,900*scale,2*scale,'lm')
    line(d,752*scale,593*scale,'89′',136*scale,GOLD,260*scale,6*scale,'lm')
    line(d,752*scale,675*scale,'SWEDEN',36*scale,WHITE,263*scale,2*scale,'lm',False)
    line(d,752*scale,825*scale,'29′',136*scale,GOLD,260*scale,6*scale,'lm')
    line(d,752*scale,907*scale,'ENGLAND',36*scale,WHITE,263*scale,2*scale,'lm',False)
    line(d,58*scale,1568*scale,'OLGA CARMONA',104*scale,WHITE,980*scale,3*scale,'lm')
    line(d,60*scale,1676*scale,'2023 WOMEN’S WORLD CUP',38*scale,GOLD,940*scale,2*scale,'lm',False)
    return c


def styled_caption(voice):
    tokens=[w for beat in voice['beats'] for w in beat['words']]
    matches=[('TWO','WINNERS'),('FIVE','DAYS'),('SAME','LEFT-BACK'),('OLGA','CARMONA'),
             ('HAD','JUST'),('MADE','IT'),('IN','THE'),('A','MINUTE','LATER'),
             ('HIT','ONE'),('WITH','HER','LEFT'),('EIGHTY-NINE','MINUTES'),('SPAIN\'S','FIRST','FINAL'),
             ('AGAINST','ENGLAND'),('ON','THE','OVERLAP'),('TWENTY-NINE','MINUTES'),
             ('SAME','LEFT','FOOT'),('AND','THIS','IS'),('HER','BACK'),('IN','MADRID'),
             ('WITH','THE','MEDAL'),('FROM','SPAIN\'S'),('WOMEN\'S','WORLD','CUP')]
    aliases={'ONE-ONE':'1–1','EIGHTY-NINE MINUTES':'89′','TWENTY-NINE MINUTES':'29′','ONE-NIL':'1–0'}
    i=0
    values=[]
    while i<len(tokens):
        n = next((len(m) for m in matches if m==tuple(x['word'].strip('.,!?').upper()
                                                      for x in tokens[i:i+len(m)])),1)
        w=tokens[i:i+n]
        start,end=round(w[0]['start']*FPS),round(w[-1]['end']*FPS)
        text=' '.join(k['word'].upper() for k in w)
        shown=text.strip('.,!?')
        values.append((start,max(start+1,end),text,aliases.get(shown,shown)))
        i+=n
    return values


def camera(s):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(s['source_in']),'-i',str(SOURCE),
                     '-vf',f'fps={FPS},scale={PW}:{PH}:flags=lanczos','-map','0:v:0','-an',
                     '-frames:v',str(s['end']-s['first']),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)


@lru_cache(maxsize=1)
def opening_photo():
    photo,_=photographs()
    return ImageOps.fit(photo,(360,344),method=LANCZOS,centering=(.44,.16))


def overlays(canvas,i):
    d=ImageDraw.Draw(canvas)
    if i<14:
        canvas.paste(opening_photo(),(38,28))
        line(d,434,118,'TWO WINNERS.',77,WHITE,601,8,'lm')
        line(d,434,223,'ONE LEFT-BACK.',60,GOLD,601,7,'lm')
    if i<27:
        line(d,440 if i<14 else 540,344,'MADRID · TEAM RECEPTION',31,WHITE,611,4,
             'lm' if i<14 else 'mm',False)
    if 446<=i<483:
        progress=(i-446)/36
        d.rounded_rectangle((154,1250,925,1776),radius=34,fill=(50,19,30),outline=GOLD,width=3)
        line(d,545,1312,'ILLUSTRATED FINISH',30,WHITE,560,3,italic=False)
        hero=open_image(ASSET).convert('RGBA').crop((0,0,1199,642))
        w=563+round(34*progress)
        hero=hero.resize((w,round(hero.height*w/hero.width)),LANCZOS)
        canvas.paste(hero,(177+round(20*progress),1417-round(12*progress)),hero)
        q=max(0,(progress-.12)/.88)
        for j in range(4):
            x=598+round((242*q)*(1-j*.12))
            y=1556+round(35*q)-j*3
            width=23-j*4
            d.line((x-width,y,x+width,y),fill=GOLD if j==0 else (170,58,51),width=7-j)
        d.line([(790,1463),(882,1463),(882,1573)],fill=WHITE,width=5)
        d.line([(806,1478),(868,1478),(868,1560)],fill=(181,121,96),width=2)


def render_silent(outfile,shots,captions):
    command=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18',
             '-pix_fmt','yuv420p','-threads','4',str(outfile)]
    starts=[a for a,*_ in captions]
    with sp.Popen(command,stdin=sp.PIPE) as writer:
        for i,s in enumerate(shots,1):
            bg=None
            with camera(s) as source:
                for n in range(s['first'],s['end']):
                    raw=source.stdout.read(PW*PH*3)
                    assert len(raw)==PW*PH*3,s
                    view=Image.frombytes('RGB',(PW,PH),raw)
                    if bg is None:
                        bg=backdrop(view)
                    frame=bg.copy()
                    frame.paste(view,(0,PY))
                    overlays(frame,n)
                    cue=bisect_right(starts,n)-1
                    if n>=14 and cue>=0:
                        a,b,_,word=captions[cue]
                        if a<=n<max(a+3,b+2):
                            colour=GOLD if word in {'89′','29′','1–1','1–0','CARMONA'} else WHITE
                            line(ImageDraw.Draw(frame),540,1114,word,154 if colour==GOLD else 140,colour,969,14)
                    writer.stdin.write(frame.tobytes())
                source.stdout.close()
                assert source.wait()==0
            print(f'{i:02}/{len(shots)} {s["first"]}–{s["end"]}',flush=True)
        writer.stdin.close()
        assert writer.wait()==0


def main():
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=94)
    shots=cuts()
    voice=json.loads((ROOT/'151-voice-timing.json').read_text())
    subs=styled_caption(voice)
    entry=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
           for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'151.srt').write_text('\n'.join(entry),encoding='utf-8')
    data=dict(fps=FPS,frames=TOTAL,shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'151-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    sound=runpy.run_path(str(PRODUCTION/'167'/'sound.py'))['render_mix_layers']
    sound.__globals__.update(ROOT=ROOT,BEAT=60/123)
    events=[('cross',264,292,'89′'),('finish',449,483,'29′'),('outro',505,538,'SPAIN 1–0 ENGLAND'),
            ('red',631,665,'FIRST WORLD CUP')]
    bed=sound([dict(scene=k,start_frame=a,end_frame=b,headline=t) for k,a,b,t in events],FPS,TOTAL/FPS)
    new_bed=ROOT/'151-music-and-foley.wav'
    bed.replace(new_bed)
    (ROOT/'167-sound-cues.tsv').replace(ROOT/'151-sound-cues.tsv')
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'151-voice.wav'),
                '-i',str(new_bed),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.66[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
                '-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
                str(ROOT/'151-olga-carmona.mp4')],check=True)


if __name__=='__main__':
    main()
