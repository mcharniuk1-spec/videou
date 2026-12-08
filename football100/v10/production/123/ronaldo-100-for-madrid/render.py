"""Build the portrait cut from the Real Madrid’s original 2018 club film."""

from functools import lru_cache
import json
from math import ceil, pi, sin
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
OUT = HERE / 'export'
CAMERA = 'real-madrid-club-camera.mkv'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/one-club-shirt.png'
GOLD, CREAM, DARK = '#ffe27f', '#fffdf8', '#281d48'
NATIVE = (0, 1288, 1080, 608)

# Crop may be stationary or pan between two different horizontal centres.
# Full 16:9 retains original producer mark, time cards, and source geometry throughout.
SHOTS = [
 (0, None, None, 'Opening genuine Ronaldo and Marcelo portraits from the specific fixture'),
 (10, 22.48, (429, 501, 0, 580, 511), 'Cristiano Ronaldo walks through the tunnel in headphones'),
 (41, 287.03, (370, 409, 0, 550, 525), 'Cristiano Ronaldo on the pitch in his warm-up jacket'),
 (67, 29.93, (810, 617, 10, 587, 486), 'Marcelo arrives alongside Casemiro'),
 (95, 6.37, (527, 535, 0, 599, 490), 'Bernabéu corridors and club photographs on match day'),
 (126, 15.18, (523, 520, 0, 608, 562), 'Genuine walk out of the empty player tunnel before kickoff'),
 (158, 298.02, (489, 489, 20, 608, 600), 'Paris and Madrid crest boards on the pitch before kickoff'),
 (188, 308.42, (514, 514, 0, 573, 610), 'Madrid supporters sing on original pre-match camera'),
 (219, 131.88, (560, 347, 1, 567, 522), 'Toni Kroos walks into the stadium on the club camera'),
 (246, 156.30, (640, 655, 0, 608, 552), 'Ronaldo runs up to a ball in the original warm-ups'),
 (274, 147.50, (475, 512, 46, 608, 560), 'Low independent club view of warm-up ball and pitch'),
 (308, 335.65, (545, 545, 0, 573, 590), 'Supporters hold up scarves before kickoff'),
 (338, 11.14, (585, 585, 36, 593, 545), 'Packed kit and shirts ready in the club dressing room'),
 (361, 21.08, (470, 444, 8, 598, 589), 'Ronaldo enters from the end of the player corridor'),
 (390, 293.22, (508, 536, 30, 605, 535), 'Madrid squad still in warm-up kit on the stadium side'),
 (422, 250.10, (568, 558, 12, 608, 600), 'Genuine club warm-up kick and short passing movement'),
 (452, 265.28, (425, 568, 17, 608, 540), 'Ball moves in the air as the squad warms up'),
 (482, 282.72, (581, 580, 70, 608, 590), 'Warm-up close-up: boots and ball at grass level'),
 (513, 278.70, (642, 537, 12, 608, 590), 'Club camera shows drills in front of the packed stands'),
 (543, 164.03, (720, 669, 0, 608, 510), 'Ronaldo moves towards the ball during pre-match warm-up'),
 (572, 285.55, (466, 572, 28, 608, 543), 'Ball and orange boots on the original camera before kickoff'),
 (604, 31.42, (755, 493, 4, 595, 550), 'Authentic Marcelo close in the players’ entrance'),
 (633, 187.19, (310, 245, 0, 608, 480), 'Marcelo and teammates in the pre-match drills'),
 (662, 316.12, (508, 511, 0, 608, 578), 'Scarves and chants before the match on the home club camera'),
 (692, 331.94, (514, 508, 21, 608, 578), 'Madrid supporters display their club colours'),
 (712, 338.00, (470, 532, 0, 608, 550), 'Last crowd wave before launch of the knockout first leg'),
]

DISPLAY = [
 ('100',2), ('CHAMPIONS LEAGUE GOALS',3), ('FOR ONE CLUB',3), ('CRISTIANO RONALDO',2), ('WAS THE FIRST',3),
 ('PSG',3), ('WENT AHEAD',2), ('IN MADRID',2), ('THROUGH ADRIEN RABIOT',3), ('JUST BEFORE',2), ('HALF TIME',2),
 ('RONALDO STEPPED UP',3), ('FOR A PENALTY',3), ('HE SCORED',2), ('100',2), ('FOR REAL MADRID',3), ('ALONE',1),
 ('BUT IT WAS',3), ('STILL 1–1',3), ('IN THE',2), ('83RD MINUTE',2), ('THE KEEPER',2), ('PUSHED OUT',2),
 ('MARCO ASENSIO’S CROSS',3), ('RONALDO TURNED',2), ('IT IN',2), ('101',4), ('THEN MARCELO',2), ('MADE IT 3–1',3),
 ('TWO LATE GOALS',3), ('GAVE MADRID',2), ('THE FIRST LEG',3),
]
EMPHASIS = {'100','FOR ONE CLUB','WAS THE FIRST','PSG','WENT AHEAD','FOR A PENALTY','HE SCORED','FOR REAL MADRID','ALONE',
            'STILL 1–1','83RD MINUTE','101','THEN MARCELO','MADE IT 3–1','THE FIRST LEG'}
FACTS = [(10,66,'BEFORE KICK-OFF · 14 FEB 2018'),(188,219,'BEFORE KICK-OFF'),(240,305,'PRE-MATCH WARM-UP'),(308,338,'BEFORE KICK-OFF'),(422,513,'PRE-MATCH WARM-UP'),(662,692,'BEFORE KICK-OFF')]


def load(name):
    return json.loads((HERE / name).read_text())


def backdrop(source, size=(W, H)):
    return Image.blend(SOFT_BACKGROUND(source, size), Image.new('RGB', size, DARK), .25)


@lru_cache(maxsize=6)
def photo(name):
    with Image.open(HERE / 'media' / name) as original:
        return ImageOps.exif_transpose(original).convert('RGB')


def cover(scale):
    hero = photo('ronaldo-tunnel-photo.jpg')
    marcelo = photo('marcelo-tunnel-photo.jpg')
    stadium = photo('bernabeu-photo.jpg')
    crowd = photo('bernabeu-supporters-cover.jpg')
    canvas = backdrop(crowd, (W*scale, H*scale))
    d=ImageDraw.Draw(canvas)
    def shape(points, colour):
        d.polygon([(x*scale,y*scale) for x,y in points],fill=colour)
    def title(words,x,y,pixels,width,ink=CREAM):
        TITLE(d,words,x*scale,y*scale,pixels*scale,ink,max_width=width*scale)
    def panel(pic,box):
        x,y,w,h=box
        ready=ImageOps.fit(pic,(w*scale,h*scale),Image.Resampling.LANCZOS)
        d.rectangle(((x-5)*scale,(y-5)*scale,(x+w+5)*scale,(y+h+5)*scale),fill=GOLD)
        canvas.paste(ready,(x*scale,y*scale))
    shape([(0,141),(1080,23),(1080,1148),(0,1280)],'#24134b')
    shape([(0,1210),(1080,1045),(1080,1091),(0,1255)],'#6d4ba8')
    panel(hero.crop((562,55,1238,884)),(45,180,618,772))
    panel(marcelo.crop((805,22,1315,927)),(707,344,330,607))
    title('CRISTIANO RONALDO',350,916,62,584)
    title('MARCELO',872,912,48,310)
    wide=ImageOps.contain(stadium,(544*scale,305*scale),Image.Resampling.LANCZOS)
    canvas.paste(wide,(269*scale,980*scale))
    shape([(0,1330),(1080,1129),(1080,1488),(0,1679)],'#362062')
    title('100',537,1403,300,840,GOLD)
    title('FOR ONE CLUB',538,1628,138,995)
    title('MADRID v PSG · 2018',538,1725,49,840)
    with Image.open(BADGE) as brand:
        mark=brand.convert('RGBA').resize((336*scale,90*scale),Image.Resampling.LANCZOS)
    canvas.paste(mark,(372*scale,1773*scale),mark)
    return canvas


def motion(camera, start, count, crop):
    ff = subprocess.Popen(['ffmpeg','-v','error','-threads','3','-ss',str(start),'-i',str(HERE/'media'/camera),
        '-an','-vf','fps=24,scale=1080:608:flags=lanczos,format=rgb24','-frames:v',str(count),'-f','rawvideo','-'], stdout=subprocess.PIPE)
    size = 1080*608*3
    for index in range(count):
        data = ff.stdout.read(size)
        if len(data) != size:
            raise RuntimeError(f'Incomplete source trim {camera}@{start}')
        source = Image.frombytes('RGB',(1080,608),data)
        frame = backdrop(source)
        x1,x2,top,bottom,width=crop
        ratio=index / max(1,count-1)
        centre=round(x1+(x2-x1)*ratio)
        left=max(0,min(1080-width,centre-width//2))
        focus = ImageOps.fit(source.crop((left,top,left+width,bottom)),(1080,1288),Image.Resampling.LANCZOS,centering=(.5,.20))
        frame.paste(focus,(0,0))
        # Preserve every part of the creator's frame including the top-right club mark.
        frame.paste(source,NATIVE[:2])
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Source decode failed {camera}@{start}')


@lru_cache(maxsize=1)
def signpost():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (354, 256), Image.Resampling.LANCZOS)


def animate_choice(frame,n,start,end):
    phase=(n-start)/max(1,end-start-1)
    image=signpost().rotate(-8+13*phase, Image.Resampling.BICUBIC, expand=True)
    alpha=min(1.,(n-start+1)/3,(end-n)/4)
    image.putalpha(image.getchannel('A').point(lambda c: round(c*alpha)))
    frame.paste(image,(768-image.width//2,665-round(37*sin(phase*pi))),image)


def captions(total):
    words = load('voice-words.json')['words']
    cues, cursor = [], 0
    for line, count in DISPLAY:
        actual = words[cursor:cursor+count]
        if len(actual) != count or len({token['line'] for token in actual}) != 1:
            raise ValueError(f'Caption {line} does not match tokens {actual}')
        cues.append((round(actual[0]['s']*FPS),round(actual[-1]['e']*FPS)+3,line))
        cursor += count
    assert cursor == len(words),(cursor,len(words))
    return [(begin,min(end,cues[i+1][0]) if i+1<len(cues) else min(round(load('voice-beat-timing.json')['beats'][-1]['end']*FPS)+1,total),line)
            for i,(begin,end,line) in enumerate(cues)]


def render():
    timing = load('voice-beat-timing.json')
    total = ceil(timing['seconds'] * FPS)
    assert 28*FPS <= total <= 36*FPS,total
    cues = captions(total)
    art_in = next(begin for begin,_,label in cues if label=='FOR ONE CLUB')
    art = art_in, art_in+20
    poster = cover(1)
    poster.save(OUT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    cover(2).save(OUT/'poster-2160x3840.jpg',quality=96,subsampling=0)
    encoder = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','17','-threads','5','-pix_fmt','yuv420p','-color_primaries','bt709',
        '-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(HERE/'picture.mp4')],stdin=subprocess.PIPE)
    edits, active = [], 0
    windows=[shot for shot in SHOTS if shot[0]<total]
    for (first,start,crop,context),(end,*_) in zip(windows,[*windows[1:],(total,)]):
        count=end-first
        assert 0 < count <= 84,(first,end)
        frames=motion(CAMERA,start,count,crop) if start is not None else None
        for n in range(first,end):
            frame = next(frames) if frames else poster.copy()
            while active+1<len(cues) and n>=cues[active+1][0]:
                active += 1
            begin,stop,words = cues[active]
            if art[0] <= n < art[1]:
                animate_choice(frame,n,*art)
            d = ImageDraw.Draw(frame)
            for a,b,fact in FACTS:
                if a <= n < b:
                    TITLE(d,fact,505,1219,54,'#efeaf8',max_width=930)
            if begin<=n<stop and frames:
                highlight = words in EMPHASIS
                size = (225 if words in {'100','101','STILL 1–1','MADE IT 3–1'} else 141 if highlight else 119) + max(0,4-n+begin)*2
                TITLE(d,words,521,963,size,GOLD if highlight else CREAM,max_width=928)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        edits.append(dict(first=first,end=end,camera=CAMERA if start is not None else None,source_in=start,source_out=None if start is None else round(start+count/FPS,7),context=context,
                          original_upload_in=start,native_band=list(NATIVE) if start is not None else None,main_crop=crop))
        print(first,end,context,flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encoding failed')
    (HERE/'123-ronaldo-100-for-madrid-edl.json').write_text(json.dumps(dict(fps=FPS,frames=total,shots=edits,caption_pulses=cues,
        generated_overlay=dict(first=art[0],end=art[1],asset=ART,region='illustrated jersey over advancing camera, separated from captions and source mark'),
        original_audio=[],confirmed_context_cues=FACTS,documentary_stills_overlay=[]),indent=2,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    render()
