#!/usr/bin/env python3
"""Build a vertical documentary about Hulk’s scoring double for Atlético."""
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
SOURCES={'ceremony':'almg-hulk-original.mp4'}
W,H,FPS,TOTAL=1080,1920,24,756
FILTER='fps=24,scale=1080:608:flags=lanczos'
ART_START,ART_END=352,384
NATIVE_START=690
NATIVE_SOURCE=1186.63
OVERLAYS=[('hook',0,14),('comic accent',ART_START,ART_END)]
WHITE,GOLD=(254,250,242),(253,215,123)
P=Image.Resampling.LANCZOS
WIDE_CROP=(0,0,W,608)
CEREMONY='MINAS GERAIS / JULY 2022'


def timeline():
    # The upper-left institutional brand remains in each native crop. The intact
    # programme lower third is visible in the occasional full-context cut.
    windows=[
        (0,30,1179.78,(0,0,752,417),'A smiling Hulk pauses while speaking to the chamber'),
        (30,60,1034.15,(0,0,798,413),'The footballer walks towards the presentation with two officials'),
        (60,88,1163.07,(0,0,718,418),'Hulk addresses the audience with microphone in hand'),
        (88,116,1067.05,WIDE_CROP,'The audience rises and applauds around the award'),
        (116,145,1199.72,(0,0,782,417),'Hulk changes his expression as he speaks'),
        (145,173,1043.75,(0,0,806,417),'The honouree joins the group in front of the chamber'),
        (173,203,1217.85,(0,0,734,417),'A closer lens holds on Hulk at the lectern'),
        (203,232,388.45,(0,0,836,415),'Black-and-white supporters across the chamber'),
        (232,261,1231.92,(0,0,745,415),'Hulk looks up to the benches while talking'),
        (261,292,1106.17,(0,0,819,415),'Hulk and Ulysses Gomes stand side by side near the plaque'),
        (292,322,1245.26,(0,0,712,407),'Hulk gestures to the guests'),
        (322,352,1192.08,(0,0,802,418),'A staff member adjusts Hulk’s microphone during his speech'),
        (352,384,1286.42,(0,0,790,415),'Hulk looks towards the audience, supporting the scoring graphic'),
        (384,413,1262.55,(0,0,738,415),'Hulk speaking to a different part of the room'),
        (413,443,1098.20,(0,0,795,416),'Side view of the presentation group as they reposition'),
        (443,472,1252.30,(0,0,746,415),'Hulk glances back to the microphone between phrases'),
        (472,503,1138.00,WIDE_CROP,'Atlético guests in black-and-white shirts before Hulk speaks'),
        (503,535,1276.06,(0,0,735,420),'Tight shot of the forward at the mic'),
        (535,564,1145.30,(0,0,794,416),'Hulk prepares to address the assembly from the lectern'),
        (564,597,1072.63,(0,0,818,412),'Supporters applaud at the July 2022 civic honour'),
        (597,628,1109.06,WIDE_CROP,'The civic presentation with Hulk at the centre of the group'),
        (628,659,1174.66,(0,0,764,420),'Hulk looks to one side of the chamber during the speech'),
        (659,690,1300.09,(0,0,766,413),'He pauses and smiles before looking back to the audience'),
        (690,TOTAL,NATIVE_SOURCE,(0,0,750,414),'Original speech and camera in sync, Hulk smiles and says here we go'),
    ]
    shots=[]
    for first,end,start,crop,scene in windows:
        x0,y0,x1,y1=crop
        height=4*round(W*(y1-y0)/(x1-x0)/4)
        top=329 if first==0 else (236 if height>630 else 292)
        shots.append(dict(first=first,end=end,camera='ceremony',source_in=start,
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
    atlas=image(ART/'hulk-dual-atlas.png')
    boxes={
        'hulk-player': ((35,0,648,603),((0,0),(612,0),(612,175),(570,236),(543,344),(558,480),(494,595),(0,602))),
        'hulk-at-honour': ((608,0,1177,602),((75,0),(568,0),(568,599),(0,599),(0,262),(12,224),(58,178))),
        'football': ((1201,130,1511,449),None),
        'silver-cup': ((60,601,222,1020),None),
        'gold-cup': ((266,704,566,1017),None),
        'stadium-illustration': ((603,619,1530,1017),None),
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

    poster=Image.new('RGB',px(W,H),(13,15,20))
    field=ImageOps.fit(elements()['stadium-illustration'].convert('RGB'),px(1080,983),method=P)
    poster.paste(field,px(0,937))
    bottom=Image.new('RGBA',px(W,580),(5,5,8,0))
    shade=ImageDraw.Draw(bottom)
    for y in range(bottom.height):
        shade.line((0,y,bottom.width,y),fill=(6,10,14,round(227*y/bottom.height)))
    poster.paste(bottom,px(0,1340),bottom)
    badge=image(BRAND).copy()
    badge.thumbnail(px(275,65),P)
    poster.paste(badge,px(48,64),badge)
    dr=ImageDraw.Draw(poster)
    dr.rectangle(px(42,435,1038,1247),fill=(25,28,33),outline=GOLD,width=3*scale)
    lead=image(MEDIA/'hulk-and-plaque-2022.jpg').crop((323,130,1040,747)).convert('RGB')
    lead=ImageOps.fit(lead,px(987,803),method=P,centering=(.5,.20))
    poster.paste(lead,px(47,440))
    keno=image(MEDIA/'keno-2018.jpg').crop((560,77,1225,839)).convert('RGB')
    keno=ImageOps.fit(keno,px(300,343),method=P,centering=(.55,.18))
    dr.rectangle(px(727,1074,1035,1426),outline=GOLD,width=4*scale)
    poster.paste(keno,px(731,1078))
    line(dr,881*scale,1463*scale,'KENO / 2018 ARCHIVE',35*scale,WHITE,302*scale,5*scale,italic=False)
    line(dr,50*scale,238*scale,'HULK WON BOTH.',148*scale,WHITE,975*scale,10*scale,'lm')
    line(dr,50*scale,366*scale,'TOP SCORED IN BOTH.',123*scale,GOLD,960*scale,11*scale,'lm')
    line(dr,52*scale,1316*scale,'ATLÉTICO MINEIRO',67*scale,WHITE,654*scale,6*scale,'lm')
    line(dr,53*scale,1411*scale,'HULK / JULY 2022',43*scale,GOLD,590*scale,4*scale,'lm',False)
    line(dr,52*scale,1587*scale,'19 LEAGUE GOALS',114*scale,WHITE,959*scale,9*scale,'lm')
    line(dr,52*scale,1754*scale,'8 CUP GOALS',110*scale,GOLD,953*scale,9*scale,'lm')
    return poster


def caption_cues(voice):
    words=[w for section in voice['beats'] for w in section['words']]
    joins=('HULK WON','TWO TROPHIES','HE TOPPED','BOTH SCORING CHARTS','WERE TWO DOWN','AT BAHIA',
           'PULLED ONE BACK','KENO SCORED','A FIFTY-YEAR','LEAGUE TITLE WAIT','WAS OVER',
           'HULK FINISHED','NINETEEN LEAGUE GOALS','IN THE CUP','HE SCORED','IN BOTH LEGS','OF THE FINAL',
           'THE FIRST PLAYER','IN BRAZIL','TO WIN BOTH','TOP SCORER','IN BOTH','IN ONE SEASON',
           'AT HIS','MINAS GERAIS','HE JOKED','PLAYING IN FRONT','OF EIGHTY THOUSAND','WAS EASIER','THAN GIVING','THIS SPEECH')
    alias={'TWO TROPHIES':'2 TROPHIES','WERE TWO DOWN':'2–0 DOWN','A FIFTY-YEAR':'50 YEARS',
           'NINETEEN LEAGUE GOALS':'19 LEAGUE GOALS','EIGHT':'8','OF EIGHTY THOUSAND':'80,000 PEOPLE'}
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
    cues.extend([(690,706,'RIGHT.','RIGHT'),(706,735,'HERE WE GO.','HERE WE GO')])
    return cues


def comic_layer(frame):
    layer=Image.new('RGBA',(W,430))
    t=(frame-ART_START)/(ART_END-ART_START-1)
    pulse=4*t*(1-t)
    sprites=elements()
    inks=ImageDraw.Draw(layer)
    inks.line((190,348,948,340),fill=(234,194,108,170),width=6)
    placements=[('hulk-player',(252,260),(69+int(35*t),70)),
                ('hulk-at-honour',(247,271),(809,100-int(55*pulse))),
                ('silver-cup',(119,217),(456,175-int(115*pulse))),
                ('gold-cup',(182,165),(580,194-int(93*pulse))),
                ('football',(69,69),(256+int(128*t),283-int(135*pulse)))]
    for name,box,position in placements:
        sprite=sprites[name].copy()
        sprite.thumbnail(box,P)
        layer.paste(sprite,position,sprite)
    return layer


def add_screen_text(frame,n,shot,cues,starts):
    dr=ImageDraw.Draw(frame)
    if n<14:
        line(dr,540,121,'HULK WON BOTH.',127,WHITE,1010,10)
        line(dr,540,257,'TOP SCORED IN BOTH.',109,GOLD,987,10)
        return
    if n<60 or 534<=n<597 or 690<=n<717:
        line(dr,540,155,shot['stamp'],37,WHITE,954,4,italic=False)
    if ART_START<=n<ART_END:
        cel=comic_layer(n)
        frame.paste(cel,(0,1320),cel)
    i=bisect_right(starts,n)-1
    if i<0:
        return
    a,b,_,label=cues[i]
    if n>=max(a+3,b+2):
        return
    key={'2 TROPHIES','2–0 DOWN','50 YEARS','19 LEAGUE GOALS','8','THE FIRST PLAYER','TOP SCORER','80,000 PEOPLE','HERE WE GO'}
    ink=GOLD if label in key else WHITE
    line(dr,540,1040,label,154 if label in key else 141,ink,962,12)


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
    source=MEDIA/SOURCES['ceremony']
    native=ROOT/'110-native-speech.wav'
    sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',str(NATIVE_SOURCE),'-i',str(source),
            '-t','1.72','-vn','-af','highpass=f=110,afade=t=out:st=1.60:d=0.12,loudnorm=I=-17:TP=-3:LRA=6,aresample=44100',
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
    voice=json.loads((ROOT/'110-voice-timing.json').read_text())
    cues=caption_cues(voice)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,cues[i][0] if i<len(cues) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(cues,1)]
    (ROOT/'110.srt').write_text('\n'.join(entries),encoding='utf-8')
    e=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
           active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'110-edl.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n')
    story=json.loads((ROOT/'story.json').read_text())
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,cues)
        filters=('[1:a]volume=1.16,pan=stereo|c0=c0|c1=c0[narration];'
                 '[2:a]volume=0.88[bed];[3:a]volume=1.16,pan=stereo|c0=c0|c1=c0,adelay=28750:all=1[lecture];'
                 '[narration][bed][lecture]amix=inputs=3:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'110-voice.wav'),
                '-i',str(bed),'-i',str(native),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',str(TOTAL/FPS),'-movflags','+faststart',
                '-metadata',f'title={story["title"]}',str(ROOT/'110-hulk-double.mp4')],check=True)


if __name__=='__main__':
    main()
