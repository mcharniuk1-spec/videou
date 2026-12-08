#!/usr/bin/env python3
"""Build a vertical documentary Short from three verified Madrid club cameras."""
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
BASE = runpy.run_path(str(PRODUCTION / '178/render.py'))
line, stamp, backdrop = (BASE[item] for item in ('line', 'stamp', 'backdrop'))
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
MEDIA, ART = ROOT / 'media', ROOT / 'art'
SOURCES = {'signing': '2t1GmEtHA-A.mp4', 'interview': 'n6i2E9xAVJE.mp4',
           'training': 'ImXnXNS9xv8.mp4'}
W, H, FPS, TOTAL = 1080, 1920, 24, 696
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
ART_START, ART_END = 375, 405
PHOTO_START, PHOTO_END = 478, 494
OVERLAYS = [('hook', 0, 14), ('comic accent', ART_START, ART_END),
            ('photo', PHOTO_START, PHOTO_END)]
WHITE, GOLD = (252, 249, 242), (255, 227, 128)
P = Image.Resampling.LANCZOS
MARK = (952, 14, 1050, 108)
MARK_POS = (961, 10)
WIDE_CROP = (0, 0, W, 608)


def timeline():
    # Tight crops follow the action. Dates separate the camera from the event it illustrates.
    windows = [
        (0, 29, 'signing', 13.02, (210, 0, 790, 499), 'Kroos and Pérez after the contract', 'MADRID / 2016'),
        (29, 59, 'training', 23.00, (562, 4, 1019, 557), 'The squad joins the ball session beside the training ground', 'MADRID TRAINING / 2021'),
        (59, 90, 'interview', 40.14, (226, 2, 694, 486), 'Kroos answers a question in the club room', 'MADRID INTERVIEW / 2021'),
        (90, 118, 'signing', 45.52, (251, 0, 838, 516), 'Closer angle on Kroos holding the new jersey', 'MADRID / 2016'),
        (118, 150, 'interview', 55.26, (171, 4, 655, 486), 'Kroos recalls arriving after winning the World Cup', 'MADRID INTERVIEW / 2021'),
        (150, 177, 'training', 36.22, (445, 7, 1078, 586), 'Players warm up near a football net', 'MADRID TRAINING / 2021'),
        (177, 205, 'signing', 3.47, (166, 0, 874, 530), 'Kroos and Pérez hand over the signing paperwork', 'MADRID / 2016'),
        (205, 235, 'signing', 7.07, (113, 142, 839, 582), 'Closer angle as Kroos turns a contract page', 'MADRID / 2016'),
        (235, 264, 'signing', 21.45, (160, 122, 925, 572), 'Madrid presents a commemorative gift', 'MADRID / 2016'),
        (264, 290, 'signing', 27.01, (150, 0, 893, 557), 'Kroos holds the gift beside Pérez', 'MADRID / 2016'),
        (290, 319, 'training', 71.19, WIDE_CROP, 'A football fills the foreground in front of the drill', 'MADRID TRAINING / 2021'),
        (319, 346, 'interview', 185.86, (206, 3, 706, 505), 'Kroos smiles during the retrospective', 'MADRID INTERVIEW / 2021'),
        (346, 375, 'training', 78.05, (134, 194, 873, 607), 'Low camera on a player touching the ball', 'MADRID TRAINING / 2021'),
        (375, 405, 'training', 86.38, (70, 0, 1024, 608), 'Players work through a drill, beneath an illustrative corner', 'MADRID TRAINING / 2021'),
        (405, 433, 'training', 103.22, (244, 0, 1020, 608), 'Angle towards the training goal', 'MADRID TRAINING / 2021'),
        (433, 462, 'training', 111.05, (197, 15, 1031, 597), 'Behind the net in a practice drill', 'MADRID TRAINING / 2021'),
        (462, 494, 'signing', 37.94, (103, 10, 982, 573), 'Kroos and Pérez stand before Madrid’s trophy display', 'MADRID / 2016'),
        (494, 525, 'signing', 35.18, (188, 0, 937, 600), 'Kroos and Pérez set up for the 2022 jersey photo', 'MADRID / 2016'),
        (525, 553, 'interview', 199.08, (307, 7, 806, 497), 'Kroos glances towards the interviewer', 'MADRID INTERVIEW / 2021'),
        (553, 580, 'interview', 165.53, (201, 0, 703, 492), 'Kroos looks up as he speaks about football', 'MADRID INTERVIEW / 2021'),
        (580, 609, 'training', 53.26, (12, 0, 838, 608), 'Madrid’s squad moves through a footwork drill', 'MADRID TRAINING / 2021'),
        (609, 638, 'signing', 15.77, (177, 2, 868, 565), 'Kroos and Pérez shake hands', 'MADRID / 2016'),
        (638, 668, 'interview', 95.34, (296, 12, 772, 499), 'Kroos in the club interview room', 'MADRID INTERVIEW / 2021'),
        (668, TOTAL, 'signing', 48.57, (240, 0, 896, 558), 'Signing portrait of Kroos and Pérez with the shirt', 'MADRID / 2016'),
    ]
    shots = []
    for a, b, owner, start, crop, scene, label in windows:
        x0, y0, x1, y1 = crop
        height = 4 * round(W * (y1-y0)/(x1-x0)/4)
        top = 202 if height > 800 else 268
        shot = dict(first=a, end=b, camera=owner, source_in=start,
                    source_out=round(start+(b-a)/FPS, 6), scene=scene, stamp=label,
                    native_crop=crop, picture_window=(0, top, W, height))
        if crop != WIDE_CROP:
            shot.update(original_mark_box=MARK, original_mark_position=MARK_POS)
        shots.append(shot)
    return shots


def decode(shot):
    path = MEDIA / SOURCES[shot['camera']]
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(path),'-vf',FILTER,'-map','0:v:0','-an','-frames:v',
                     str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=10)
def image(path):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


@lru_cache(maxsize=1)
def elements():
    atlas = image(ART/'kroos-corner-atlas.png')
    boxes = {'kroos-corner': (1,1,580,613), 'carvajal-header': (774,0,1311,598),
             'ball': (38,721,285,979), 'flag': (300,630,466,1024),
             'medal': (469,707,711,993), 'stadium-tunnel': (775,606,1536,1024)}
    out = {}
    for name, rect in boxes.items():
        cell = atlas.crop(rect)
        alpha = cell.getchannel('A').point([max(0,min(255,round((x-52)*255/202))) for x in range(256)])
        cell.putalpha(alpha)
        out[name] = cell.crop(alpha.getbbox())
    return out


def draw_poster(scale):
    def px(*v):
        return tuple(round(x*scale) for x in v)

    card = Image.new('RGB',px(W,H),(12,17,30))
    art = elements()
    tunnel = ImageOps.fit(art['stadium-tunnel'].convert('RGB'),px(1080,682),method=P)
    card.paste(tunnel,px(0,1238))
    dr = ImageDraw.Draw(card)
    badge = image(BRAND).copy()
    badge.thumbnail(px(275,65),P)
    card.paste(badge,px(48,64),badge)
    first = image(ROOT/'qa/kroos-signing-portrait.jpg').convert('RGB').crop((396,28,1440,1013))
    award = image(MEDIA/'comunidad-madrid-2025-kroos.jpg').convert('RGB').crop((1615,145,3020,1830))
    panels=((first,44,545,.43,'KROOS AND PÉREZ / 2016'),(award,613,423,.67,'KROOS / MADRID HONOUR, 2025'))
    for src,x,w,cx,label in panels:
        real = ImageOps.fit(src,px(w,682),method=P,centering=(cx,.24))
        card.paste(real,px(x,478))
        dr.rectangle(px(x-2,476,x+w+2,1162),outline=GOLD,width=2*scale)
        line(dr,(x+14)*scale,1128*scale,label,35*scale,WHITE,(w-28)*scale,4*scale,'lm',False)
    line(dr,49*scale,243*scale,'HE CHOSE MADRID.',137*scale,WHITE,967*scale,9*scale,'lm')
    line(dr,50*scale,369*scale,'HE LEFT ON TOP.',149*scale,GOLD,967*scale,10*scale,'lm')
    crest_source = image(ROOT/'qa/kroos-signing-portrait.jpg')
    crest = crest_source.crop((1694, 25, 1870, 192)).convert('RGB').resize(px(88,84),P)
    card.paste(crest,px(497,484))
    carvajal=image(MEDIA/'teixidor-carvajal-2024.jpg').crop((2910,1170,3690,1910)).convert('RGB')
    carvajal=ImageOps.fit(carvajal,px(257,261),method=P,centering=(.5,.4))
    card.paste(carvajal,px(788,1305))
    dr.rectangle(px(786,1303,1047,1568),outline=GOLD,width=2*scale)
    line(dr,915*scale,1587*scale,'CARVAJAL / JUL 2024',32*scale,WHITE,260*scale,4*scale,italic=False)
    line(dr,81*scale,1430*scale,'6',234*scale,GOLD,400*scale,12*scale,'lm')
    line(dr,268*scale,1441*scale,'EUROPEAN CUPS',90*scale,WHITE,487*scale,8*scale,'lm')
    line(dr,81*scale,1608*scale,'HIS LAST MADRID MATCH.',70*scale,WHITE,691*scale,7*scale,'lm')
    line(dr,540*scale,1782*scale,'2–0 AT WEMBLEY  /  2024',77*scale,GOLD,943*scale,8*scale)
    return card


def caption_cues(voice):
    words=[w for section in voice['beats'] for w in section['words']]
    joins=('TONI KROOS','HE WANTED','HIS CLUB CAREER','TO END','HE CAME TO','IN TWENTY FOURTEEN',
           'DAYS AFTER','WINNING THE','WORLD CUP','TWO YEARS LATER','HE SIGNED AGAIN','HE SAID',
           'TO FINISH HERE','THEN CAME','HIS LAST MATCH','FOR MADRID','SEVENTY-FOUR MINUTES IN',
           'HIS CORNER','FOUND DANI CARVAJAL','MADRID WON','TWO NIL','EUROPEAN CUPS','FOR KROOS',
           'FIVE IN WHITE','HE PLAYED','ONE MORE','FOR GERMANY','BUT AT MADRID','HE WENT OUT','ON TOP')
    alias={'IN TWENTY FOURTEEN':'IN 2014','SEVENTY-FOUR MINUTES IN':'74′','TWO NIL':'2–0','SIX':'6'}
    groups=[tuple(x.split()) for x in joins]
    i=0
    cues=[]
    while i<len(words):
        n=next((len(t) for t in groups if t==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in words[i:i+len(t)])),1)
        seg=words[i:i+n]
        a,b=(round(v*FPS) for v in (seg[0]['start'],seg[-1]['end']))
        talk=' '.join(x['word'].upper() for x in seg)
        shown=talk.strip('.,!?:')
        cues.append((a,max(a+2,b),talk,alias.get(shown,shown)))
        i+=n
    return cues


def comic_layer(frame):
    layer=Image.new('RGBA',(W,430))
    t=(frame-ART_START)/(ART_END-ART_START-1)
    art=elements()
    ink=ImageDraw.Draw(layer)
    pieces=[('kroos-corner',190,230,63+round(t*49),156),('flag',65,202,48,153),
            ('carvajal-header',255,278,738,154-round(95*4*t*(1-t)))]
    for name,w,h,x,y in pieces:
        cel=art[name].copy()
        cel.thumbnail((w,h),P)
        layer.paste(cel,(x,y),cel)
    ball=art['ball'].copy()
    ball.thumbnail((57,57),P)
    x=234+round(580*t)
    y=313-round(269*4*t*(1-t))
    ink.line((max(168,x-75),y+46,x+4,y+29),fill=(*GOLD,200),width=7)
    layer.paste(ball,(x,y),ball)
    return layer


@lru_cache(maxsize=1)
def photo():
    source=image(MEDIA/'comunidad-madrid-2024-06-02.jpg').convert('RGB')
    return ImageOps.contain(source,(623,390),P)


def add_screen_text(frame,n,shot,cues,starts):
    dr=ImageDraw.Draw(frame)
    if n<14:
        line(dr,540,192,'HE CHOSE MADRID.',125,WHITE,975,10)
        line(dr,540,357,'HE LEFT ON TOP.',147,GOLD,975,10)
        return
    line(dr,540,146,shot['stamp'],37,WHITE,954,4,italic=False)
    if ART_START<=n<ART_END:
        cel=comic_layer(n)
        frame.paste(cel,(0,1320),cel)
    if PHOTO_START<=n<PHOTO_END:
        still=photo()
        x=(W-still.width)//2
        frame.paste(still,(x,1250))
        dr.rectangle((x-2,1248,x+still.width+2,1252+still.height),outline=GOLD,width=3)
        line(dr,540,1686,'HOMECOMING / 2 JUN 2024',40,WHITE,890,4,italic=False)
    idx=bisect_right(starts,n)-1
    if idx<0:
        return
    a,b,_,label=cues[idx]
    if n>=max(a+3,b+2):
        return
    emphasised={'IN 2014','WORLD CUP','WEMBLEY','74′','HIS CORNER','2–0','6','EUROPEAN CUPS','ON TOP'}
    ink=GOLD if label in emphasised else WHITE
    size=156 if label in emphasised else 144
    line(dr,540,1065,label,size,ink,970,13)


def one_frame(bg, view, shot):
    canvas=bg.copy()
    x,y,width,height=shot['picture_window']
    focus=view.crop(shot['native_crop']).resize((width,height),P)
    canvas.paste(focus,(x,y))
    if 'original_mark_box' in shot:
        canvas.paste(view.crop(MARK),MARK_POS)
    return canvas


def render_silent(output,shots,cues):
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18',
         '-pix_fmt','yuv420p','-threads','4',str(output)]
    starts=[a for a,*_ in cues]
    with sp.Popen(cmd,stdin=sp.PIPE) as writer:
        for index,shot in enumerate(shots,1):
            bg=None
            with decode(shot) as reader:
                for n in range(shot['first'],shot['end']):
                    raw=reader.stdout.read(W*608*3)
                    assert len(raw)==W*608*3,shot
                    native=Image.frombytes('RGB',(W,608),raw)
                    if bg is None:
                        bg=backdrop(native)
                    frame=one_frame(bg,native,shot)
                    add_screen_text(frame,n,shot,cues,starts)
                    writer.stdin.write(frame.tobytes())
                reader.stdout.close()
                assert reader.wait()==0
            print(f'{index:02}/{len(shots)} {shot["first"]}–{shot["end"]}',flush=True)
        writer.stdin.close()
        assert writer.wait()==0


def main():
    sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss','13.42','-i',str(MEDIA/SOURCES['signing']),
            '-frames:v','1',str(ROOT/'qa/kroos-signing-portrait.jpg')],check=True)
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        draw_poster(scale).save(ROOT/name,quality=95)
    for name,cel in elements().items():
        cel.save(ART/f'{name}.png')
    out=ART/'frames'
    out.mkdir(exist_ok=True)
    for n in range(ART_START,ART_END):
        comic_layer(n).save(out/f'{n:04}.png',optimize=True)
    (out/'timing.json').write_text(json.dumps(dict(first=ART_START,end=ART_END,fps=FPS,output_box=[0,1320,1080,1750]),indent=2)+'\n')
    shots=timeline()
    voice=json.loads((ROOT/'114-voice-timing.json').read_text())
    cues=caption_cues(voice)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,cues[i][0] if i<len(cues) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(cues,1)]
    (ROOT/'114.srt').write_text('\n'.join(entries),encoding='utf-8')
    e=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
           active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'114-edl.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n')
    story=json.loads((ROOT/'story.json').read_text())
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,cues)
        filters=('[1:a]volume=1.16,pan=stereo|c0=c0|c1=c0[v];[2:a]volume=1.08[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'114-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',str(TOTAL/FPS),'-movflags','+faststart',
                '-metadata',f'title={story["title"]}',str(ROOT/'114-kroos-finish-at-madrid.mp4')],check=True)


if __name__=='__main__':
    main()
