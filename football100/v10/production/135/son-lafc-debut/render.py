#!/usr/bin/env python3
"""Build a vertical document about Son Heung-min’s debut decision and penalty."""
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
SOURCES={'unveiling':'lafc-son-introduction.mp4'}
W,H,FPS,TOTAL=1080,1920,24,702
FILTER='fps=24,scale=1080:608:flags=lanczos'
ART_START,ART_END=418,450
NATIVE_SEGMENT=1719.42
VOICE_OFFSET=1.5
OVERLAYS=[('hook',0,14),('comic accent',ART_START,ART_END)]
WHITE,GOLD=(251,250,242),(253,211,113)
P=Image.Resampling.LANCZOS
WIDE_CROP=(0,0,W,608)
CEREMONY='LAFC UNVEILING / 6 AUG 2025'


def timeline():
    # Maintain the genuine embedded LAFC mark in the upper-right source corner.
    windows=[
        (0,34,NATIVE_SEGMENT,(273,0,1080,509),'Son at the microphone says I’m here to win'),
        (34,62,2754.21,(260,0,1080,608),'Son holds up his new number seven shirt in Los Angeles'),
        (62,90,2620.13,(226,0,1080,510),'Club executives applaud as the player smiles'),
        (90,118,1670.74,(312,0,1080,508),'Tight head and shoulders as Son listens'),
        (118,146,2572.63,(196,0,1080,510),'The new signing poses with Bennett Rosenthal and John Thorrington'),
        (146,174,327.16,(134,0,1080,525),'The arrival walk across the real press conference stage'),
        (174,203,2731.86,(255,0,1080,567),'Son lifts the jersey on the club stage'),
        (203,232,1002.77,(185,0,1080,524),'The city’s mayor greets Son as he stands'),
        (232,261,1756.40,(180,0,1080,531),'Son answers a reporter from the centre of the panel'),
        (261,287,2588.26,(230,0,1080,529),'LAFC officials stand beside its new number seven'),
        (287,317,2394.80,(251,0,1080,514),'Son answers an English question in close-up'),
        (317,346,2600.77,(264,0,1080,531),'Different angle of Son smiling with the shirt and officials'),
        (346,373,1725.41,(299,0,1080,490),'Son smiles and looks up from the microphone'),
        (373,402,2645.31,WIDE_CROP,'The photographers gather while Son displays the shirt'),
        (402,430,1680.03,(280,0,1080,515),'Son speaks over the timestamped unveiling backdrop'),
        (430,456,2703.15,(260,0,1080,589),'Son turns the shirt to the cameras underneath the football animation'),
        (456,485,1850.47,(311,0,1080,524),'Close camera of Son listening to press questions'),
        (485,514,2667.02,WIDE_CROP,'The panel and club staff regroup'),
        (514,543,2471.48,(280,0,1080,513),'Son raises the microphone during the question period'),
        (543,574,2564.87,(227,0,1080,520),'Son and the executives align for the jersey photos'),
        (574,603,1730.35,(318,0,1080,507),'A tighter lens on Son’s lively answer'),
        (603,631,2736.02,(246,0,1080,596),'Son adjusts both hands on the actual jersey'),
        (631,659,2767.53,(167,0,1080,586),'The new player bows towards the photographers as he departs'),
        (659,TOTAL,2756.45,(266,0,1080,608),'Son finishes on his number seven shirt and smile'),
    ]
    shots=[]
    for first,end,start,crop,scene in windows:
        x0,y0,x1,y1=crop
        height=4*round(W*(y1-y0)/(x1-x0)/4)
        top=318 if first==0 else (246 if height>630 else 292)
        shots.append(dict(first=first,end=end,camera='unveiling',source_in=start,
                          source_out=round(start+(end-first)/FPS,6),scene=scene,
                          stamp=CEREMONY,native_crop=crop,picture_window=(0,top,W,height)))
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
    atlas=image(ART/'son-lafc-atlas.png')
    boxes={
        'son-running': ((20,0,602,688),None),
        'son-spurs': ((625,0,1275,576),((0,0),(612,0),(625,382),(649,400),(647,574),(0,574))),
        'football': ((1262,145,1510,384),None),
        'silver-cup': ((42,693,291,1014),None),
        'run-arrow': ((315,795,571,940),None),
        'stadium-illustration': ((626,623,1531,1015),None),
    }
    sprites={}
    for name,(bounds,polygon) in boxes.items():
        cell=atlas.crop(bounds)
        if polygon is not None:
            from PIL import ImageChops
            mask=Image.new('L',cell.size)
            ImageDraw.Draw(mask).polygon(polygon,fill=255)
            cell.putalpha(ImageChops.multiply(cell.getchannel('A'),mask))
        sprites[name]=cell.crop(cell.getchannel('A').getbbox())
    return sprites


def draw_poster(scale):
    def px(*v):
        return tuple(round(x*scale) for x in v)

    poster=Image.new('RGB',px(W,H),(12,14,20))
    field=ImageOps.fit(elements()['stadium-illustration'].convert('RGB'),px(1080,1004),method=P)
    poster.paste(field,px(0,916))
    bottom=Image.new('RGBA',px(W,580),(5,5,8,0))
    shade=ImageDraw.Draw(bottom)
    for y in range(bottom.height):
        shade.line((0,y,bottom.width,y),fill=(6,10,14,round(227*y/bottom.height)))
    poster.paste(bottom,px(0,1340),bottom)
    badge=image(BRAND).copy()
    badge.thumbnail(px(275,65),P)
    poster.paste(badge,px(48,64),badge)
    dr=ImageDraw.Draw(poster)
    dr.rectangle(px(42,435,1038,1225),fill=(25,28,33),outline=GOLD,width=3*scale)
    face=image(ROOT/'qa/son-cover-frame.jpg').crop((285,0,1280,720)).convert('RGB')
    face=ImageOps.fit(face,px(987,780),method=P,centering=(.98,.01))
    poster.paste(face,px(47,440))
    bouanga=image(MEDIA/'denis-bouanga-2024.jpg').convert('RGB')
    bouanga=ImageOps.fit(bouanga,px(288,322),method=P,centering=(.50,.24))
    dr.rectangle(px(737,1094,1035,1426),outline=GOLD,width=4*scale)
    poster.paste(bouanga,px(741,1098))
    line(dr,880*scale,1462*scale,'BOUANGA / 2024',36*scale,WHITE,302*scale,5*scale,italic=False)
    line(dr,51*scale,238*scale,'SON CAME ON.',155*scale,WHITE,1010*scale,10*scale,'lm')
    line(dr,48*scale,372*scale,'HE CHANGED IT.',146*scale,GOLD,955*scale,11*scale,'lm')
    line(dr,52*scale,1303*scale,'SON HEUNG-MIN',77*scale,WHITE,690*scale,6*scale,'lm')
    line(dr,53*scale,1403*scale,'LAFC UNVEILING / 6 AUG 2025',40*scale,GOLD,653*scale,4*scale,'lm',False)
    line(dr,50*scale,1587*scale,'61′ ON  /  81′  2–2',125*scale,WHITE,974*scale,9*scale,'lm')
    line(dr,54*scale,1754*scale,'MLS DEBUT IN CHICAGO',92*scale,GOLD,966*scale,9*scale,'lm')
    return poster


def caption_cues(voice):
    words=[w for section in voice['beats'] for w in section['words']]
    joins=('AFTER TEN YEARS','AT SPURS','SON LEFT','WITH THE TROPHY','HE HAD CAPTAINED','THEM TO',
           'THREE DAYS AFTER','THIS INTRODUCTION','HE CAME OFF','THE BENCH','FOR LAFC','AT SIXTY-ONE MINUTES','IN CHICAGO',
           'CHICAGO WENT','TWO ONE UP','THEN THEY HIT','THE POST','LA BROKE','THE OTHER WAY','NATHAN ORDAZ',
           'SENT SON THROUGH','HE WENT DOWN','VAR CONFIRMED','THE FOUL','AT EIGHTY-ONE','DENIS BOUANGA',
           'BURIED THE PENALTY','TWO TWO','SON DIDN’T SCORE','HE STILL CHANGED','THE GAME')
    alias={'AFTER TEN YEARS':'AFTER 10 YEARS','THREE DAYS AFTER':'3 DAYS AFTER',
           'AT SIXTY-ONE MINUTES':'61′','TWO ONE UP':'2–1 UP','AT EIGHTY-ONE':'81′','TWO TWO':'2–2'}
    groups=[tuple(x.split()) for x in joins]
    i=0
    cues=[(0,19,"I'M HERE","I’M HERE"),(19,34,'TO WIN.','TO WIN')]
    while i<len(words):
        n=next((len(t) for t in groups if t==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in words[i:i+len(t)])),1)
        seg=words[i:i+n]
        a,b=(round(v*FPS) for v in (seg[0]['start']+VOICE_OFFSET,seg[-1]['end']+VOICE_OFFSET))
        talk=' '.join(x['word'].upper() for x in seg)
        shown=talk.strip('.,!?:')
        cues.append((a,max(a+2,b),talk,alias.get(shown,shown)))
        i+=n
    return cues


def comic_layer(frame):
    layer=Image.new('RGBA',(W,430))
    t=(frame-ART_START)/(ART_END-ART_START-1)
    s=elements()
    path=ImageDraw.Draw(layer)
    path.line((115,325,812,328,903,240,1000,240),fill=(228,194,108,159),width=7)
    path.line((918,117,918,338,1020,338),fill=(244,239,213,167),width=6)
    for name,box,position in [
        ('son-running',(262,278),(82+int(215*t),52)),
        ('run-arrow',(187,101),(552+int(60*t),185)),
        ('football',(64,64),(380+int(401*t),250-int(95*4*t*(1-t)))),
    ]:
        sprite=s[name].copy()
        sprite.thumbnail(box,P)
        layer.paste(sprite,position,sprite)
    return layer


def add_screen_text(frame,n,shot,cues,starts):
    dr=ImageDraw.Draw(frame)
    if n<14:
        line(dr,540,121,'SON CAME ON AT 61′.',118,WHITE,1000,10)
        line(dr,540,255,'THEN HE CHANGED IT.',111,GOLD,985,11)
        return
    if n<71 or 146<=n<174 or 346<=n<373:
        line(dr,540,156,shot['stamp'],37,WHITE,952,4,italic=False)
    if ART_START<=n<ART_END:
        cel=comic_layer(n)
        frame.paste(cel,(0,1320),cel)
    idx=bisect_right(starts,n)-1
    if idx<0:
        return
    a,b,_,label=cues[idx]
    if n>=max(a+3,b+2):
        return
    metrics={'TO WIN','AFTER 10 YEARS','61′','2–1 UP','THE POST','VAR CONFIRMED','81′','2–2','THE GAME'}
    ink=GOLD if label in metrics else WHITE
    line(dr,540,1033,label,156 if label in metrics else 143,ink,962,12)


def one_frame(bg, view, shot):
    canvas=bg.copy()
    x,y,width,height=shot['picture_window']
    focus=view.crop(shot['native_crop']).resize((width,height),P)
    canvas.paste(focus,(x,y))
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
    source=MEDIA/SOURCES['unveiling']
    for name,time in [('son-cover-frame.jpg','2754.7'),('son-staff-photo.jpg','2601.9')]:
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',time,'-i',str(source),
                '-frames:v','1',str(ROOT/'qa'/name)],check=True)
    native=ROOT/'135-native-speech.wav'
    sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',str(NATIVE_SEGMENT),'-i',str(source),
            '-t','1.31','-vn','-af','highpass=f=105,afade=t=out:st=1.22:d=0.09,loudnorm=I=-16:TP=-3:LRA=6,aresample=44100',
            '-ac','1',str(native)],check=True)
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
    voice=json.loads((ROOT/'135-voice-timing.json').read_text())
    cues=caption_cues(voice)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,cues[i][0] if i<len(cues) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(cues,1)]
    (ROOT/'135.srt').write_text('\n'.join(entries),encoding='utf-8')
    e=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
           active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'135-edl.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n')
    story=json.loads((ROOT/'story.json').read_text())
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,cues)
        filters=('[1:a]volume=1.14,pan=stereo|c0=c0|c1=c0,adelay=1500:all=1[narration];'
                 '[2:a]volume=0.95[b];[3:a]volume=1.22,pan=stereo|c0=c0|c1=c0[mic];'
                 '[narration][b][mic]amix=inputs=3:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'135-voice.wav'),
                '-i',str(bed),'-i',str(native),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',str(TOTAL/FPS),'-movflags','+faststart',
                '-metadata',f'title={story["title"]}',str(ROOT/'135-son-lafc-debut.mp4')],check=True)


if __name__=='__main__':
    main()
