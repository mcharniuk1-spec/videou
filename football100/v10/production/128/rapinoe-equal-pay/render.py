"""Build the two-camera football explainer, keeping the complete source canvas visible."""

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
STAGE = 'whitehouse-2021-03-24-stage.webm'
OVAL = 'whitehouse-2021-03-24-oval-office.webm'
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/split-trophy.png'
GOLD, CREAM, BLUE = '#ffcb65', '#fffdf8', '#061c35'
A = (215, 83, 570, 541)
B = (234, 98, 554, 509)
C = (170, 103, 596, 566)
D = (188, 94, 585, 550)
F = (339, 74, 726, 556)
G = (79, 45, 505, 599)

# Timings for the real utterances are exact source time + output frame offset.
WINDOWS = [
 (0, None, None, None, 'Opening photo cover, Rapinoe and Purce'),
 (10, STAGE, 555.3, A, 'Rapinoe looks up during her March 2021 address'),
 (37, STAGE, 41.3, D, 'Purce gestures from the same lectern'),
 (65, OVAL, 39.38, F, 'Rapinoe enters with Purce just behind, a second same-day official camera'),
 (101, OVAL, 40.94, G, 'The same pair on arrival in the Oval Office earlier that day'),
 (132, STAGE, 499.8, None, 'Wide stage as Rapinoe is invited forward'),
 (162, STAGE, 515.5, C, 'Rapinoe opens her remarks'),
 (196, STAGE, 624.79, A, 'Rapinoe original audio begins on her own picture'),
 (241, STAGE, 624.79 + 45 / 24, B, 'Same quote and continuous original camera, tighter at the main line'),
 (276, STAGE, 624.79 + 80 / 24, C, 'Hand and look-away of the actual speaking athlete'),
 (310, STAGE, 624.79 + 114 / 24, B, 'Rapinoe finishes her original line'),
 (343, OVAL, 42.30, None, 'Both women and the same-day arrivals, reverse composition'),
 (365, STAGE, 91.14, A, 'Purce looks down and back up at the lectern'),
 (394, STAGE, 94.2, D, 'Purce raises her eyes before making her challenge'),
 (415, STAGE, 96.33, A, 'Purce original audio begins on her own picture'),
 (454, STAGE, 96.33 + 39 / 24, B, 'Same source and continuous original quote, tighter'),
 (481, STAGE, 96.33 + 66 / 24, C, 'Return to a wider crop as Purce concludes the line'),
 (511, STAGE, 739.15, None, 'The official first-hand stage camera shows the athlete descending from the lectern'),
 (535, STAGE, 31.3, D, 'Purce gestures from the lectern before the date-labelled 2022 photo'),
 (562, STAGE, 726.9, C, 'White House camera pans past the two athletes. The signing photo follows'),
 (600, STAGE, 51.22, D, 'Purce on the original camera before the two-Cups explanation'),
 (637, STAGE, 640.22, A, 'Rapinoe changes posture as the prize-pool figure lands'),
 (669, STAGE, 735.05, C, 'Rapinoe smiling on the original camera as the prize-pool mechanism lands'),
 (702, STAGE, 77.3, C, 'Purce gestures in the original speech'),
 (736, STAGE, 617.47, A, 'Rapinoe looks towards the audience to close the story'),
 (759, STAGE, 106.36, B, 'Purce looks towards the audience to close the story'),
]

DISPLAY = [
 ('TWO WORLD CUPS',3), ('ONE PRIZE POT',3), ('HOW DID THE',3), ('U.S. GET THERE?',3),
 ('IN MARCH 2021',4), ('MEGAN RAPINOE',2), ('PUT IT BLUNTLY',3),
 ('DESPITE ALL',2), ('THE WINS',2), ('I’M STILL',2), ('PAID LESS',2), ('THAN MEN',2),
 ('WHO DO',2), ('THE SAME JOB',3), ('THAT I DO',3),
 ('HER TEAMMATE',2), ('MIDGE PURCE',2), ('HAD A CHALLENGE',3),
 ('INVEST IN WOMEN',3), ('THEN LET’S TALK',3), ('AGAIN WHEN YOU',3), ('SEE THE RETURN',3),
 ('IN SEPTEMBER 2022',4), ('THEY SIGNED',2), ('THE DEAL',2), ('AFTER THE WOMEN',3),
 ('BEAT NIGERIA',2), ('2–1',1), ('THE U.S. POOLED',3), ('90%',2), ('OF ITS',2),
 ('PRIZE MONEY',2), ('FROM THOSE TWO',3), ('WORLD CUPS',2), ('THE PLAYERS',2),
 ('SPLIT IT EQUALLY',3),
]
EMPHASIS = {'TWO WORLD CUPS','ONE PRIZE POT','MEGAN RAPINOE','PAID LESS','MIDGE PURCE','INVEST IN WOMEN',
            'SEPTEMBER 2022','2–1','90%','SPLIT IT EQUALLY'}
FACTS = [(88, 161, 'WASHINGTON · 24 MAR 2021'), (511, 540, 'WASHINGTON · MARCH 2021'), (650, 735, '2022 MEN’S / 2023 WOMEN’S')]
PHOTOGRAPHS = [(541, 582, 'dol-signing-alt.jpg', 'AUDI FIELD · 6 SEP 2022')]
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
    hero = photo('rapinoe-2019-optional.jpg')
    purce = photo('purce-stage.jpg').crop((260, 100, 670, 604))
    scene = backdrop(photo('dol-signing-alt.jpg'), (W*scale, H*scale))
    d = ImageDraw.Draw(scene)
    def shape(points, colour):
        d.polygon([(x*scale, y*scale) for x, y in points], fill=colour)
    def words(value, x, y, font_size, max_width, colour=CREAM):
        TITLE(d, value, x*scale, y*scale, font_size*scale, colour, max_width=max_width*scale)
    shape([(0,244),(1080,90),(1080,1325),(0,1235)], '#153b6d')
    shape([(0,1397),(1080,1124),(1080,1529),(0,1794)], '#c42a46')
    for box, pic, centering in [((54,210,599,877),hero,(.52,.05)),((670,380,358,707),purce,(.60,.07))]:
        x,y,w,h = box
        d.rectangle(((x-5)*scale,(y-5)*scale,(x+w+5)*scale,(y+h+5)*scale),fill=GOLD)
        panel = ImageOps.fit(pic, (w*scale,h*scale), Image.Resampling.LANCZOS, centering=centering)
        scene.paste(panel,(x*scale,y*scale))
    words('MEGAN RAPINOE', 349, 1019, 75, 560)
    words('MIDGE PURCE', 848, 1019, 61, 327)
    words('TWO WORLD CUPS.', 540, 1253, 117, 978)
    words('ONE PRIZE POT.', 540, 1441, 150, 993, GOLD)
    words('HOW U.S. SOCCER CHANGED PAY', 540, 1622, 65, 974)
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
def trophy():
    with Image.open(HERE / ART) as source:
        item = source.convert('RGBA')
    mask = item.getchannel('A')
    assert mask.getextrema()[0] == 0 and mask.getextrema()[1] > 248
    sprite = ImageOps.contain(item.crop(mask.getbbox()), (370, 255), Image.Resampling.LANCZOS)
    mid = sprite.width // 2
    return sprite.crop((0,0,mid,sprite.height)), sprite.crop((mid,0,sprite.width,sprite.height))


def animate_split(frame, n, start, end):
    phase = (n - start) / max(1,end - start - 1)
    gap = round(26 * sin(phase * pi / 2))
    alpha = min(1.0, (n-start+1)/3, (end-n)/4)
    for direction, half in zip((-1,1),trophy()):
        image = half.copy()
        image.putalpha(image.getchannel('A').point(lambda c: round(c*alpha)))
        x = 771 + direction*gap - (image.width if direction < 0 else 0)
        frame.paste(image,(x,1465-round(23*sin(phase*pi))),image)


def frames_total():
    return ceil(load('voice-beat-timing.json')['seconds'] * FPS)


def captions():
    words = load('voice-words.json')['words']
    cues, cursor = [], 0
    for line, count in DISPLAY:
        actual = words[cursor:cursor+count]
        if len(actual) != count or len({token['line'] for token in actual}) != 1:
            raise ValueError(f'Caption {line} does not match tokens {actual}')
        cues.append((round(actual[0]['s']*FPS),round(actual[-1]['e']*FPS)+3,line))
        cursor += count
    assert cursor == len(words),(cursor,len(words))
    return [(begin,min(end,cues[i+1][0]) if i+1<len(cues) else min(end,frames_total()),line)
            for i,(begin,end,line) in enumerate(cues)]


def render():
    total = frames_total()
    assert 28*FPS <= total <= 36*FPS,total
    cues = captions()
    art_in = next(begin for begin,_,label in cues if label=='SPLIT IT EQUALLY')
    art = art_in, art_in+21
    poster = cover(1)
    poster.save(OUT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    cover(2).save(OUT/'poster-2160x3840.jpg',quality=96,subsampling=0)
    signed = ImageOps.contain(photo('dol-signing-alt.jpg'),(855,564),Image.Resampling.LANCZOS)
    encoder = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','17','-threads','5','-pix_fmt','yuv420p','-color_primaries','bt709',
        '-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(HERE/'picture.mp4')],stdin=subprocess.PIPE)
    edits, active = [], 0
    for (first,camera,start,crop,context),(end,*_) in zip(WINDOWS,[*WINDOWS[1:],(total,)]):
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
                    sx,sy = (W-signed.width)//2,545
                    d.rectangle((sx-4,sy-4,sx+signed.width+4,sy+signed.height+4),outline=GOLD,width=4)
                    frame.paste(signed,(sx,sy))
                    TITLE(d,label,540,1160,52,'#d9edfb',max_width=835)
            if begin<=n<stop and camera:
                highlight = words in EMPHASIS
                size = (198 if words in {'90%','2–1'} else 137 if highlight else 111) + max(0,4-n+begin)*2
                TITLE(d,words,515,1294 if crop else 1249,size,GOLD if highlight else CREAM,max_width=935)
            if art[0] <= n < art[1]:
                animate_split(frame,n,*art)
            encoder.stdin.write(frame.tobytes())
        if frames is not None and list(frames):
            raise RuntimeError('Unexpected frame beyond the planned source window')
        edits.append(dict(first=first,end=end,camera=camera,source_in=start,source_out=None if start is None else round(start+count/FPS,7),context=context,
                          native_band=list(COMPANION if crop else WIDE) if camera else None, main_crop=crop))
        print(first,end,context,flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encoding failed')
    original_audio = [dict(first=196, end=338, camera=STAGE, source_in=624.79,source_out=630.71,speaker='Megan Rapinoe'),
                      dict(first=415,end=507,camera=STAGE, source_in=96.33,source_out=100.13,speaker='Midge Purce')]
    (HERE/'128-rapinoe-equal-pay-edl.json').write_text(json.dumps(dict(fps=FPS,frames=total,shots=edits,caption_pulses=cues,
        generated_overlay=dict(first=art[0],end=art[1],asset=ART,region='lower right over continuing original motion, outside the source band and subtitles'),
        original_audio=original_audio,confirmed_context_cues=FACTS,documentary_stills_overlay=PHOTOGRAPHS),indent=2)+'\n')


if __name__ == '__main__':
    render()
