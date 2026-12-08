"""Build the portrait cut from the original March 2026 interview and Old Trafford footage."""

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
ZACK = 'zack-transfer.mkv'
TERRACE = 'mylo-kaye-old-trafford-2023.mp4'
SOURCE_OFFSET = 4530.021
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/crossroads.png'
GOLD, CREAM, RED = '#ffd36e', '#fffdf8', '#35131d'
GUEST = (325, 0, 771, 530)
CLOSE = (349, 18, 713, 452)
TORSO = (342, 83, 785, 608)
DUO = (566, 4, 1019, 542)
DUO_CLOSE = (614, 21, 1002, 482)
HOST = (85, 8, 519, 524)
HIGH_WIDE = (685, 53, 1073, 514)
TURF = (300, 6, 780, 577)
EXTERIOR = (254, 1, 736, 575)
NATIVE = (0, 1312, 1080, 608)

# First frames are shot boundaries. Quote boundaries are anchored to the audio itself.
BEFORE_QUOTE = [
 (10, ZACK, 163.8, DUO, 'Mbeumo smiles and lifts his hand'),
 (38, ZACK, 30.0, DUO_CLOSE, 'Mbeumo leans toward his interviewer'),
 (65, ZACK, 38.4, GUEST, 'Original guest camera introduces his finished season'),
 (90, ZACK, 120.8, CLOSE, 'Mbeumo punctuates the league finish'),
 (119, TERRACE, .75, EXTERIOR, 'Independent 2023 Old Trafford forecourt and façade'),
 (145, ZACK, 45.4, TORSO, 'Mbeumo squares his shoulders and gestures'),
 (168, ZACK, 28.1, DUO, 'Native two-camera edit on Brentford'),
 (194, ZACK, 190.0, CLOSE, 'Mbeumo opens one palm while discussing United'),
 (221, ZACK, 126.45, HIGH_WIDE, 'Native room-wide camera, both interview participants'),
 (251, ZACK, 141.3, HOST, 'ZACK asks about the European absence on original camera'),
 (281, ZACK, 169.1, DUO_CLOSE, 'Mbeumo starts to explain the meeting'),
 (310, ZACK, 150.4, DUO, 'Native split composition, Mbeumo listens before his answer'),
]
AFTER_QUOTE = [
 (0, ZACK, 181.4, TORSO, 'Mbeumo picks up the decision in the interview'),
 (25, ZACK, 201.75, DUO, 'Native host-and-guest reaction'),
 (54, ZACK, 210.5, DUO_CLOSE, 'Mbeumo smiles during the transfer discussion'),
 (82, TERRACE, 14.45, TURF, 'Independent archive view over Old Trafford’s roof'),
 (108, ZACK, 274.25, HIGH_WIDE, 'Native reverse wide interview moment'),
 (137, ZACK, 226.65, CLOSE, 'Mbeumo settles back, marking the May result'),
 (163, TERRACE, 6.7, TURF, 'Independent overhead of the empty Old Trafford pitch'),
 (190, ZACK, 187.4, GUEST, 'Genuine athlete camera returns for his Champions League payoff'),
 (216, ZACK, 231.0, TORSO, 'Mbeumo gestures during the Champions League payoff'),
 (242, ZACK, 260.5, CLOSE, 'Genuine Mbeumo close for the closing thought'),
]

DISPLAY = [
 ('CHAMPIONS LEAGUE',2), ('CLUBS WANTED',2), ('BRYAN MBEUMO',2), ('HE PICKED',2), ('15TH PLACE',1), ('UNITED',1),
 ('20',1), ('LEAGUE GOALS',2), ('FOR BRENTFORD',2), ('UNITED HAD',2), ('JUST LOST',2), ('THE EUROPA',2), ('LEAGUE FINAL',2),
 ('BUT A MEETING',3), ('WITH UNITED’S',2), ('DIRECTORS',1), ('MADE UP',2), ('HIS MIND',2),
 ('I TOLD MYSELF',3), ('TAKE ME THERE',3), ('RIGHT NOW',2),
 ('IT WAS THE',3), ('SHIRT HE WORE',3), ('GROWING UP',2), ('BRENTFORD’S',1), ('RECORD SALE',2),
 ('BY THE NEXT',3), ('MAY',1), ('UNITED BEAT',2), ('LIVERPOOL',1), ('3–2',1), ('MBEUMO',1),
 ('WAS GOING TO',3), ('THE CHAMPIONS LEAGUE',3), ('AFTER ALL',2),
]
EMPHASIS = {'CHAMPIONS LEAGUE','BRYAN MBEUMO','15TH PLACE','UNITED','20','FOR BRENTFORD','JUST LOST','LEAGUE FINAL',
            'DIRECTORS','HIS MIND','TAKE ME THERE','RIGHT NOW','RECORD SALE','LIVERPOOL','3–2','THE CHAMPIONS LEAGUE'}


def load(name):
    return json.loads((HERE / name).read_text())


def backdrop(source, size=(W, H)):
    return Image.blend(SOFT_BACKGROUND(source, size), Image.new('RGB', size, RED), .25)


@lru_cache(maxsize=6)
def photo(name):
    with Image.open(HERE / 'media' / name) as original:
        return ImageOps.exif_transpose(original).convert('RGB')


def cover(scale):
    archive = photo('mbeumo-france-u20-2019.jpg')
    hero = photo('mbeumo-zack-2026.jpg').crop((1055, 65, 1820, 1000))
    stadium = photo('old-trafford-cover.jpg')
    scene = backdrop(stadium, (W*scale, H*scale))
    d = ImageDraw.Draw(scene)
    def shape(points, colour):
        d.polygon([(x*scale, y*scale) for x, y in points], fill=colour)
    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(d, value, x*scale, y*scale, font_size*scale, colour, max_width=max_width*scale)
    shape([(0,193),(1080,130),(1080,1183),(0,1283)], '#992236')
    panel = ImageOps.fit(hero, (629*scale,896*scale), Image.Resampling.LANCZOS, centering=(.5,.12))
    scene.paste(panel,(54*scale,142*scale))
    panel = ImageOps.fit(archive, (346*scale,483*scale), Image.Resampling.LANCZOS, centering=(.57,.14))
    scene.paste(panel,(697*scale,334*scale))
    d.rectangle((51*scale,139*scale,687*scale,1042*scale),outline=GOLD,width=5*scale)
    d.rectangle((693*scale,330*scale,1046*scale,820*scale),outline=GOLD,width=5*scale)
    words('2019 ARCHIVE',872,855,39,308)
    words('BRYAN MBEUMO',368,984,75,580)
    stadium = ImageOps.fit(stadium, (1080*scale,603*scale), Image.Resampling.LANCZOS)
    scene.paste(stadium,(0,1091*scale))
    shape([(0,1241),(1080,1017),(1080,1153),(0,1378)],'#8b1524')
    shape([(0,1519),(1080,1263),(1080,1486),(0,1718)],'#591420')
    words('WHY HE PICKED',540,1241,111,990)
    words('15TH PLACE',540,1432,187,1000,GOLD)
    words('MANCHESTER UNITED',540,1647,77,930)
    with Image.open(BADGE) as brand:
        mark = brand.convert('RGBA').resize((336*scale,90*scale),Image.Resampling.LANCZOS)
    scene.paste(mark,(372*scale,1768*scale),mark)
    return scene


def motion(camera, start, count, crop):
    ff = subprocess.Popen(['ffmpeg','-v','error','-threads','3','-ss',str(start),'-i',str(HERE/'media'/camera),
        '-an','-vf','fps=24,scale=1080:608:flags=lanczos,format=rgb24','-frames:v',str(count),'-f','rawvideo','-'], stdout=subprocess.PIPE)
    size = 1080*608*3
    for _ in range(count):
        data = ff.stdout.read(size)
        if len(data) != size:
            raise RuntimeError(f'Incomplete source trim {camera}@{start}')
        source = Image.frombytes('RGB',(1080,608),data)
        frame = backdrop(source)
        focus = ImageOps.fit(source.crop(crop),(1080,1282),Image.Resampling.LANCZOS)
        frame.paste(focus,(0,0))
        # Preserve every part of the creator's frame including the lower-left studio mark.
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
    frame.paste(image,(796-image.width//2,570-round(37*sin(phase*pi))),image)


def captions(total, quote_start):
    words = load('voice-words.json')['words']
    # The translated pulses follow the manually checked French phrase boundaries.
    translation={'I TOLD MYSELF':(0,20),'TAKE ME THERE':(25,63),'RIGHT NOW':(63,76)}
    cues, cursor = [], 0
    for line, count in DISPLAY:
        actual = words[cursor:cursor+count]
        if len(actual) != count or len({token['line'] for token in actual}) != 1:
            raise ValueError(f'Caption {line} does not match tokens {actual}')
        if line in translation:
            start,end=translation[line]
            cues.append((quote_start+start,quote_start+end,line))
        else:
            cues.append((round(actual[0]['s']*FPS),round(actual[-1]['e']*FPS)+3,line))
        cursor += count
    assert cursor == len(words),(cursor,len(words))
    return [(begin,min(end,cues[i+1][0]) if i+1<len(cues) else min(end,total),line)
            for i,(begin,end,line) in enumerate(cues)]


def render():
    timing = load('voice-beat-timing.json')
    quote = load('render-plan.json')['beats'][3]
    total = ceil(timing['seconds'] * FPS)
    assert 28*FPS <= total <= 36*FPS,total
    quote_start, quote_end = (round(timing['beats'][3][key]*FPS) for key in ('start','end'))
    q1 = quote['source_in']
    windows = [(0,None,None,None,'Genuine Mbeumo cover'), *BEFORE_QUOTE,
               (quote_start,ZACK,q1,DUO,'Original French speech on native split guest angle'),
               (quote_start+10,ZACK,q1+10/FPS,CLOSE,'Original French speech continues on the same actor'),
               *((quote_end+a,b,c,d,e) for a,b,c,d,e in AFTER_QUOTE if quote_end+a<total)]
    cues = captions(total, quote_start)
    art_in = next(begin for begin,_,label in cues if label=='HE PICKED')
    art = art_in, art_in+20
    poster = cover(1)
    poster.save(OUT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    cover(2).save(OUT/'poster-2160x3840.jpg',quality=96,subsampling=0)
    encoder = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','17','-threads','5','-pix_fmt','yuv420p','-color_primaries','bt709',
        '-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(HERE/'picture.mp4')],stdin=subprocess.PIPE)
    edits, active = [], 0
    contexts = []
    for (first,camera,start,crop,context),(end,*_) in zip(windows,[*windows[1:],(total,)]):
        count = end-first
        assert 0 < count <= 84,(first,end)
        frames = motion(camera,start,count,crop) if camera else None
        factual_label = ('OLD TRAFFORD · 2023' if camera==TERRACE else 'MBEUMO · MAR 2026'
                         if first in (10,38) or first==quote_start else '')
        if factual_label:
            contexts.append((first,end,factual_label))
        for n in range(first,end):
            frame = next(frames) if frames else poster.copy()
            while active+1<len(cues) and n>=cues[active+1][0]:
                active += 1
            begin,stop,words = cues[active]
            if art[0] <= n < art[1]:
                animate_choice(frame,n,*art)
            d = ImageDraw.Draw(frame)
            if factual_label:
                TITLE(d,factual_label,500,1245,54,'#edf2f7',max_width=930)
            if begin<=n<stop and camera:
                highlight = words in EMPHASIS
                size = (204 if words in {'3–2','15TH PLACE','20'} else 141 if highlight else 119) + max(0,4-n+begin)*2
                TITLE(d,words,521,968,size,GOLD if highlight else CREAM,max_width=928)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        edits.append(dict(first=first,end=end,camera=camera,source_in=start,source_out=None if start is None else round(start+count/FPS,7),context=context,
                          original_upload_in=None if start is None else round((SOURCE_OFFSET if camera==ZACK else 0)+start,6),
                          native_band=list(NATIVE) if camera else None, main_crop=crop))
        print(first,end,context,flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encoding failed')
    original_audio = [dict(first=quote_start,end=quote_end,camera=ZACK,source_in=q1,source_out=quote['source_out'],speaker='Bryan Mbeumo',language='fr',
                           original_upload_in=SOURCE_OFFSET+q1,original_upload_out=SOURCE_OFFSET+quote['source_out'])]
    (HERE/'107-mbeumo-united-edl.json').write_text(json.dumps(dict(fps=FPS,frames=total,shots=edits,caption_pulses=cues,
        generated_overlay=dict(first=art[0],end=art[1],asset=ART,region='illustrated road sign briefly over genuine camera, separated from captions and source mark'),
        original_audio=original_audio,confirmed_context_cues=contexts,documentary_stills_overlay=[]),indent=2,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    render()
