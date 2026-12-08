"""Build a football episode around the original Clichy interview and archive photos."""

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
SOURCE = 'zack-2024-invincibles.mp4'
BIAS = 1973.0
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/boot-bench.png'
GOLD, CREAM, BLUE = '#ffca64', '#fffdf8', '#391522'
PORTRAIT = (230, 29, 699, 572)
CLOSE = (280, 24, 648, 479)
HANDS = (286, 43, 765, 608)
TWO_CAM = (63, 26, 521, 542)
HOST = (216, 26, 666, 568)
OVERHEAD = (215, 15, 830, 600)

# Source video seconds are relative to 32:53 of the official YouTube upload.
WINDOWS = [
 (0, None, None, 'Opening genuine portraits of Gaël Clichy and Ashley Cole'),
 (10, 112.9, PORTRAIT, 'Clichy smiles as he looks back on joining Arsenal'),
 (40, 166.1, None, 'Original wide view, guest and host in the studio'),
 (66, 131.5, CLOSE, 'Clichy raises a hand as the youngest player is introduced'),
 (96, 7.5, HANDS, 'Clichy gestures as he describes settling into the squad'),
 (130, 24.7, PORTRAIT, 'Guest visually starts explaining how he learned from the dressing room'),
 (159, 44.01, TWO_CAM, 'Two original cameras show Clichy and ZACK separately'),
 (194, 34.07, HANDS, 'Reframe on Clichy opening his hands to show how he learned from experienced players'),
 (220, 29.8, CLOSE, 'Clichy faces the interviewer when describing his surroundings'),
 (243, 49.97, TWO_CAM, 'His own original words about watching Cole, with the original camera'),
 (264, 49.97 + 21 / 24, TWO_CAM, 'Source remains synchronised on Clichy, full native frame shown separately'),
 (290, 92.4, PORTRAIT, 'Clichy follows up on how he learned from the other players'),
 (319, 140.4, HANDS, 'Original guest camera catches hand detail as the Chelsea start is announced'),
 (349, 179.1, None, 'Original two-camera reaction, full composition'),
 (377, 199.2, CLOSE, 'Clichy turns to the host on the early goal'),
 (406, 207.8, PORTRAIT, 'Guest gestures as the comeback number approaches'),
 (437, 239.9, HANDS, 'Clichy describes the record season in the original interview'),
 (469, 255.2, CLOSE, 'Clichy’s genuine moving image with the loss-free title context'),
 (497, 265.9, PORTRAIT, 'Clichy tilts his head during the discussion about the season'),
 (529, 282.0, HANDS, 'His original storytelling continues beside the 12 appearances cue'),
 (556, 340.1, OVERHEAD, 'Alternate high studio angle of both speakers'),
 (583, 303.3, CLOSE, 'Archive subject looks across towards the host'),
 (610, 313.9, HANDS, 'Clichy gestures as the historic age is explained'),
 (638, 329.6, PORTRAIT, 'Original guest camera leads into the payoff'),
 (668, 347.2, CLOSE, 'Clichy punctuates the record with a genuine interview expression'),
 (689, 291.8, PORTRAIT, 'The same player holds the visual close through the final line'),
]

DISPLAY = [
 ('ARSENAL WENT',2), ('38 LEAGUE GAMES',3), ('UNBEATEN',1), ('THEIR YOUNGEST',2), ('CHAMPION WAS 18',3),
 ('GAËL CLICHY',2), ('CAME FROM',2), ('FRANCE’S THIRD TIER',3), ('HE WAS',2), ('ASHLEY COLE’S BACKUP',3),
 ('I WATCHED',2), ('ASHLEY COLE',2), ('EVERY PLAYER',2),
 ('THEN COLE',2), ('GOT INJURED',2), ('CLICHY STARTED',2), ('AWAY AT CHELSEA',3), ('BEHIND AFTER',2),
 ('27 SECONDS',2), ('ARSENAL WON',2), ('2–1',1),
 ('12',1), ('LEAGUE APPEARANCES',2), ('AT 18 YEARS',3), ('AND 294 DAYS',5), ('HE WAS',2), ('THE LEAGUE’S',2),
 ('YOUNGEST WINNER',2), ('THE RECORD STOOD',3), ('FOR 14 YEARS',3),
]
EMPHASIS = {'38 LEAGUE GAMES','UNBEATEN','CHAMPION WAS 18','GAËL CLICHY','ASHLEY COLE','GOT INJURED','27 SECONDS','2–1',
            '12','AT 18 YEARS','AND 294 DAYS','YOUNGEST WINNER','FOR 14 YEARS'}
FACTS = [(70, 167, 'CLICHY · 2024 INTERVIEW'), (353, 438, 'STAMFORD BRIDGE · 21 FEB 2004')]
PHOTOGRAPHS = [(603, 631, 'arsenal-parade-2004.jpg', 'ISLINGTON · 2004')]
WIDE = (0, 509, 1080, 608)
COMPANION = (145, 66, 790, 445)


def load(name):
    return json.loads((HERE / name).read_text())


def backdrop(source, size=(W, H)):
    return Image.blend(SOFT_BACKGROUND(source, size), Image.new('RGB', size, BLUE), .24)


@lru_cache(maxsize=6)
def photo(name):
    with Image.open(HERE / 'media' / name) as original:
        return ImageOps.exif_transpose(original).convert('RGB')


def cover(scale):
    hero = photo('clichy-2010.jpg').crop((3770, 494, 4715, 1880))
    cole = photo('cole-2007.jpg').crop((105, 0, 522, 676))
    scene = backdrop(photo('arsenal-parade-2004.jpg'), (W*scale, H*scale))
    d = ImageDraw.Draw(scene)
    def shape(points, colour):
        d.polygon([(x*scale, y*scale) for x, y in points], fill=colour)
    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(d, value, x*scale, y*scale, font_size*scale, colour, max_width=max_width*scale)
    shape([(0,302),(1080,135),(1080,1203),(0,1283)], '#992236')
    shape([(0,1407),(1080,1124),(1080,1519),(0,1794)], '#c42a46')
    for box, pic, centering in [((54,232,599,854),hero,(.47,.05)),((670,380,358,706),cole,(.47,.08))]:
        x,y,w,h = box
        d.rectangle(((x-5)*scale,(y-5)*scale,(x+w+5)*scale,(y+h+5)*scale),fill=GOLD)
        panel = ImageOps.fit(pic, (w*scale,h*scale), Image.Resampling.LANCZOS, centering=centering)
        scene.paste(panel,(x*scale,y*scale))
    words('GAËL CLICHY', 349, 1002, 77, 550)
    words('ASHLEY COLE', 848, 1002, 60, 310)
    words('2010 ARCHIVE', 349, 1054, 43, 480, '#ffeece')
    words('2007 ARCHIVE', 848, 1054, 38, 300, '#ffeece')
    words('THE INVINCIBLES’', 540, 1242, 111, 950)
    words('18-YEAR-OLD', 540, 1420, 159, 994, GOLD)
    words('CHAMPION', 540, 1594, 130, 955)
    with Image.open(BADGE) as brand:
        mark = brand.convert('RGBA').resize((336*scale,90*scale),Image.Resampling.LANCZOS)
    scene.paste(mark,(372*scale,1768*scale),mark)
    return scene


def motion(camera, start, count, crop):
    ff = subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(start),'-i',str(HERE/'media'/camera),
        '-an','-vf','fps=24,scale=1080:608:flags=lanczos,format=rgb24','-frames:v',str(count),'-f','rawvideo','-'], stdout=subprocess.PIPE)
    frame_size = 1080*608*3
    for _ in range(count):
        data = ff.stdout.read(frame_size)
        if len(data) != frame_size:
            raise RuntimeError(f'Incomplete source trim {camera}@{start}')
        camera_frame = Image.frombytes('RGB',(1080,608),data)
        frame = backdrop(camera_frame)
        if crop is None:
            frame.paste(camera_frame,WIDE[:2])
        else:
            close = ImageOps.fit(camera_frame.crop(crop),(1080,1120),Image.Resampling.LANCZOS,centering=(.5,.20))
            frame.paste(close,(0,526))
            frame.paste(camera_frame.resize(COMPANION[2:],Image.Resampling.LANCZOS),COMPANION[:2])
        yield frame
    ff.stdout.close()
    if ff.wait():
        raise RuntimeError(f'Source decode failed {camera}@{start}')


@lru_cache(maxsize=1)
def bench():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    return ImageOps.contain(item.crop(mask.getbbox()), (288, 245), Image.Resampling.LANCZOS)


def animate_bench(frame,n,start,end):
    phase=(n-start)/max(1,end-start-1)
    image=bench().rotate(-8+13*phase, Image.Resampling.BICUBIC, expand=True)
    alpha=min(1.,(n-start+1)/3,(end-n)/4)
    image.putalpha(image.getchannel('A').point(lambda c: round(c*alpha)))
    frame.paste(image,(812-image.width//2,1494-round(32*sin(phase*pi))),image)


def frames_total():
    return ceil(load('voice-beat-timing.json')['seconds'] * FPS)


def captions():
    words = load('voice-words.json')['words']
    quote_start=round(load('voice-beat-timing.json')['beats'][2]['start']*FPS)
    translation={'I WATCHED':(0,7),'ASHLEY COLE':(7,25),'EVERY PLAYER':(25,46)}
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
    return [(begin,min(end,cues[i+1][0]) if i+1<len(cues) else min(end,frames_total()),line)
            for i,(begin,end,line) in enumerate(cues)]


def render():
    total = frames_total()
    assert 28*FPS <= total <= 36*FPS,total
    cues = captions()
    art_in = next(begin for begin,_,label in cues if label=='GOT INJURED')
    art = art_in, art_in+21
    poster = cover(1)
    poster.save(OUT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    cover(2).save(OUT/'poster-2160x3840.jpg',quality=96,subsampling=0)
    signed = ImageOps.contain(photo('arsenal-parade-2004.jpg'),(800,520),Image.Resampling.LANCZOS)
    encoder = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','17','-threads','5','-pix_fmt','yuv420p','-color_primaries','bt709',
        '-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(HERE/'picture.mp4')],stdin=subprocess.PIPE)
    edits, active = [], 0
    windows=[item for item in WINDOWS if item[0]<total]
    for (first,start,crop,context),(end,*_) in zip(windows,[*windows[1:],(total,)]):
        camera = SOURCE if start is not None else None
        count = end-first
        assert 0 < count <= 84,(first,end)
        frames = motion(camera,start,count,crop) if camera else None
        for n in range(first,end):
            frame = next(frames) if frames else poster.copy()
            while active+1<len(cues) and n>=cues[active+1][0]:
                active += 1
            begin,stop,words = cues[active]
            d = ImageDraw.Draw(frame)
            for a,b,label in FACTS:
                if a <= n < b:
                    TITLE(d,label,540,470 if crop is None else 540,53,'#e7edf4',max_width=930)
            for a,b,_,label in PHOTOGRAPHS:
                if a <= n < b:
                    sx,sy = (W-signed.width)//2,542
                    d.rectangle((sx-4,sy-4,sx+signed.width+4,sy+signed.height+4),outline=GOLD,width=4)
                    frame.paste(signed,(sx,sy))
                    TITLE(d,label,540,1087,52,'#d9edfb',max_width=835)
            if begin<=n<stop and camera:
                highlight = words in EMPHASIS
                size = (198 if words in {'2–1','27 SECONDS','12'} else 137 if highlight else 111) + max(0,4-n+begin)*2
                TITLE(d,words,515,1294 if crop else 1249,size,GOLD if highlight else CREAM,max_width=935)
            if art[0] <= n < art[1]:
                animate_bench(frame,n,*art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        edits.append(dict(first=first,end=end,camera=camera,source_in=start,source_out=None if start is None else round(start+count/FPS,7),context=context,
                          original_upload_in=None if start is None else BIAS+start,
                          native_band=list(COMPANION if crop else WIDE) if camera else None, main_crop=crop))
        print(first,end,context,flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encoding failed')
    original_audio = [dict(first=243,end=289,camera=SOURCE,source_in=49.97,source_out=51.88,speaker='Gaël Clichy',language='fr',
                           original_upload_in=BIAS+49.97,original_upload_out=BIAS+51.88)]
    (HERE/'105-clichy-invincibles-edl.json').write_text(json.dumps(dict(fps=FPS,frames=total,shots=edits,caption_pulses=cues,
        generated_overlay=dict(first=art[0],end=art[1],asset=ART,region='lower right over continuing original motion, outside the source band and subtitles'),
        original_audio=original_audio,confirmed_context_cues=FACTS,documentary_stills_overlay=PHOTOGRAPHS),indent=2,ensure_ascii=False)+'\n')



if __name__ == '__main__':
    render()
