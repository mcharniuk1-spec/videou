#!/usr/bin/env python3
"""Build a vertical documentary about Ronaldo Nazário’s return to Cruzeiro."""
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
SOURCES = {'ceremony':'almg-ceremony-camera.mp4','fans':'mineirao-2015.webm'}
W,H,FPS,TOTAL=1080,1920,24,756
FILTER='fps=24,scale=1080:608:flags=lanczos'
ART_START,ART_END=237,269
OVERLAYS=[('hook',0,14),('comic accent',ART_START,ART_END)]
WHITE,GOLD=(253,250,242),(255,224,118)
P=Image.Resampling.LANCZOS
WIDE_CROP=(0,0,W,608)
CEREMONY='MINAS GERAIS / MAR 2024'
ARCHIVE='MINEIRÃO ARCHIVE / 2015'


def timeline():
    # The right side of the camera picture always includes the original station/campaign mark.
    windows=[
        (0,31,'ceremony',4.24,(132,0,1080,608),'Ronaldo walks directly towards the ALMG camera'),
        (31,59,'ceremony',137.30,(390,0,1080,560),'Ronaldo looks down at his prepared speech, tight'),
        (59,88,'fans',23.00,(134,0,1080,608),'A supporter draped in a Cruzeiro flag approaches Mineirão'),
        (88,116,'ceremony',6.32,WIDE_CROP,'Ronaldo receives the printed honour between Tadeu and Cleiton'),
        (116,146,'ceremony',76.25,(295,0,1080,584),'Ronaldo watches the proceedings at the chamber desk'),
        (146,173,'fans',38.82,(190,0,1080,608),'Cruzeiro supporters gather outside Mineirão'),
        (173,204,'ceremony',143.08,(307,0,1080,608),'Ronaldo stands with notes at the lectern'),
        (204,234,'ceremony',172.15,(175,0,1080,599),'Ronaldo looks up as he turns a page of his 2024 remarks'),
        (234,269,'fans',44.92,(82,0,1080,608),'Cruzeiro fans walk and wave outside the stadium'),
        (269,295,'ceremony',150.06,(134,0,1080,608),'Two audience members watch and react from the benches'),
        (295,323,'ceremony',170.12,(345,0,1080,599),'Ronaldo flips pages during his speech'),
        (323,353,'ceremony',9.82,WIDE_CROP,'Ronaldo looks down at the plaque he is holding'),
        (353,384,'ceremony',167.02,(380,0,1080,539),'Ronaldo steps back and turns a page'),
        (384,410,'ceremony',176.35,(153,0,1080,608),'Blue-shirted Cruzeiro guest in the ALMG audience'),
        (410,438,'ceremony',154.65,WIDE_CROP,'Side camera on Ronaldo speaking with original name subtitle'),
        (438,468,'fans',72.23,(92,0,1080,608),'Cruzeiro fans raise their arms in the curved stand'),
        (468,497,'ceremony',178.54,(223,0,1080,608),'Cruzeiro guest and other audience members in the chamber'),
        (497,528,'ceremony',174.20,(235,0,1080,582),'Ronaldo briefly looks up from the lectern'),
        (528,557,'ceremony',184.16,(300,0,1080,560),'Ronaldo reads in the chamber, centred realistic medium'),
        (557,583,'ceremony',14.39,WIDE_CROP,'Guests in the chamber listen to a speech'),
        (583,615,'ceremony',2.73,WIDE_CROP,'Opening procession: Ronaldo and Cleiton in the centre aisle'),
        (615,644,'ceremony',185.57,(224,0,1080,560),'Ronaldo at the lectern raises his face between sentences'),
        (644,674,'ceremony',8.34,WIDE_CROP,'The honouree lifts his plaque for the official photo'),
        (674,702,'ceremony',146.30,(341,0,1080,608),'Low and wide across benches to Ronaldo at the lectern'),
        (702,730,'ceremony',138.80,(412,0,1080,582),'Ronaldo shifts gaze off his prepared remarks'),
        (730,TOTAL,'ceremony',79.48,(360,0,1080,600),'Ronaldo looks towards the audience at his own homecoming honour'),
    ]
    shots=[]
    for first,end,camera,source_in,crop,scene in windows:
        x0,y0,x1,y1=crop
        height=4*round(W*(y1-y0)/(x1-x0)/4)
        top=325 if first==0 else (203 if height>740 else 275)
        shots.append(dict(first=first,end=end,camera=camera,source_in=source_in,
                          source_out=round(source_in+(end-first)/FPS,6),scene=scene,
                          stamp=ARCHIVE if camera=='fans' else CEREMONY,
                          native_crop=crop,picture_window=(0,top,W,height)))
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
    atlas=image(ART/'r9-cruzeiro-atlas.png')
    boxes={
        'teenage-r9': ((2,0,630,668),((0,0),(627,0),(627,288),(551,302),(508,621),(334,667),(0,667))),
        'older-r9': ((593,0,1199,613),((0,315),(70,254),(102,2),(600,0),(605,610),(0,610))),
        'football': ((1238,176,1535,476),None),
        'promotion-arrow': ((2,647,499,920),((0,260),(6,254),(35,187),(142,113),(226,107),(324,4),(490,0),(489,121),(319,181),(252,229),(153,223),(10,272))),
        'contract-scroll': ((41,836,519,1024),((0,80),(134,31),(322,18),(490,0),(477,187),(0,187))),
        'mineirao-illustration': ((570,655,1531,1014),None),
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

    poster=Image.new('RGB',px(W,H),(8,15,34))
    field=ImageOps.fit(elements()['mineirao-illustration'].convert('RGB'),px(1080,944),method=P)
    poster.paste(field,px(0,976))
    bottom=Image.new('RGBA',px(W,500),(4,7,22,0))
    shade=ImageDraw.Draw(bottom)
    for y in range(bottom.height):
        shade.line((0,y,bottom.width,y),fill=(6,12,30,round(227*y/bottom.height)))
    poster.paste(bottom,px(0,1420),bottom)
    badge=image(BRAND).copy()
    badge.thumbnail(px(275,65),P)
    poster.paste(badge,px(48,64),badge)
    dr=ImageDraw.Draw(poster)
    dr.rectangle(px(45,458,1034,1268),fill=(24,43,75),outline=GOLD,width=3*scale)
    lead=image(ROOT/'qa/poster-walk-in.jpg').crop((114,0,1920,1020)).convert('RGB')
    lead=ImageOps.fit(lead,px(979,798),method=P,centering=(.05,.14))
    poster.paste(lead,px(50,464))
    award=image(ROOT/'qa/poster-award.jpg').convert('RGB')
    award.thumbnail(px(471,271),P)
    dx,dy=557,1107
    dr.rectangle(px(dx-3,dy-3,dx+475,dy+269),outline=GOLD,width=4*scale)
    poster.paste(award,px(dx,dy))
    line(dr,49*scale,284*scale,'HE CAME BACK',155*scale,WHITE,974*scale,10*scale,'lm')
    line(dr,49*scale,413*scale,'TO BUY IT.',188*scale,GOLD,962*scale,12*scale,'lm')
    line(dr,48*scale,1316*scale,'RONALDO NAZÁRIO',64*scale,WHITE,505*scale,6*scale,'lm')
    line(dr,52*scale,1407*scale,'CRUZEIRO',82*scale,GOLD,540*scale,7*scale,'lm')
    line(dr,50*scale,1587*scale,'56 GOALS',114*scale,WHITE,955*scale,9*scale,'lm')
    line(dr,50*scale,1754*scale,'THEN 90% OWNERSHIP',103*scale,GOLD,953*scale,9*scale,'lm')
    return poster


def caption_cues(voice):
    words=[w for section in voice['beats'] for w in section['words']]
    joins=('RONALDO LEFT','AS A TEENAGER','HE CAME BACK','TO BUY IT','THE BRAZILIAN STRIKER','MADE HIS','PRO DEBUT',
           'AT SIXTEEN','FIFTY-SIX GOALS','IN FIFTY-EIGHT GAMES','THEN EUROPE','CAME CALLING','NEARLY THREE','DECADES LATER',
           'HE TOOK A','NINETY PER CENT','IN THE','FOOTBALL COMPANY','WERE STUCK','IN BRAZIL’S','SECOND TIER','IN TWENTY TWENTY-TWO',
           'THEY WON','BEATING VASCO','THREE NIL','MINAS GERAIS','MADE HIM','AN HONORARY CITIZEN','THE CLUB','THAT GAVE','HIM A START',
           'GAVE HIM','A REASON','TO COME HOME')
    alias={'AT SIXTEEN':'AT 16','FIFTY-SIX GOALS':'56 GOALS','IN FIFTY-EIGHT GAMES':'IN 58 GAMES',
           'NINETY PER CENT':'90%','IN TWENTY TWENTY-TWO':'IN 2022','THREE NIL':'3–0'}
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
    pulse=4*t*(1-t)
    sprites=elements()
    inks=ImageDraw.Draw(layer)
    inks.line((234,346,871,304),fill=(218,190,103,138),width=6)
    for name,box,position in [
        ('teenage-r9',(310,313),(49+int(35*t),66)),
        ('older-r9',(261,266),(755,115-int(42*pulse))),
        ('football',(71,71),(324+int(354*t),250-int(116*pulse))),
    ]:
        sprite=sprites[name].copy()
        sprite.thumbnail(box,P)
        layer.paste(sprite,position,sprite)
    return layer


def add_screen_text(frame,n,shot,cues,starts):
    dr=ImageDraw.Draw(frame)
    if n<14:
        line(dr,540,113,'RONALDO CAME BACK',100,WHITE,978,10)
        line(dr,540,244,'TO BUY IT.',165,GOLD,968,11)
        return
    if shot['camera']=='fans' or (n<88 or 323<=n<353 or 468<=n<497 or 583<=n<644):
        line(dr,540,143,shot['stamp'],37,WHITE,954,4,italic=False)
    if ART_START<=n<ART_END:
        cel=comic_layer(n)
        frame.paste(cel,(0,1320),cel)
    i=bisect_right(starts,n)-1
    if i<0:
        return
    a,b,_,label=cues[i]
    if n>=max(a+3,b+2):
        return
    key={'RONALDO LEFT','AT 16','56 GOALS','IN 58 GAMES','90%','SECOND TIER','PROMOTION','3–0','TO COME HOME'}
    ink=GOLD if label in key else WHITE
    line(dr,540,1078,label,155 if label in key else 142,ink,962,12)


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
    for name,time in [('poster-walk-in.jpg','4.83'),('poster-award.jpg','6.91')]:
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',time,'-i',str(MEDIA/SOURCES['ceremony']),
                '-frames:v','1',str(ROOT/'qa'/name)],check=True)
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
    voice=json.loads((ROOT/'101-voice-timing.json').read_text())
    cues=caption_cues(voice)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,cues[i][0] if i<len(cues) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(cues,1)]
    (ROOT/'101.srt').write_text('\n'.join(entries),encoding='utf-8')
    e=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
           active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'101-edl.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n')
    story=json.loads((ROOT/'story.json').read_text())
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,cues)
        filters=('[1:a]volume=1.16,pan=stereo|c0=c0|c1=c0[v];[2:a]volume=1.08[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'101-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',str(TOTAL/FPS),'-movflags','+faststart',
                '-metadata',f'title={story["title"]}',str(ROOT/'101-ronaldo-cruzeiro.mp4')],check=True)


if __name__=='__main__':
    main()
