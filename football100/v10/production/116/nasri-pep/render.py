"""Build the portrait cut from the original April 2023 Nasri interview and Etihad footage."""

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
ZACK = 'zack-city.mkv'
TERRACE = 'mylo-kaye-etihad-2021.mp4'
SOURCE_OFFSET = 7270.021
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
REFERENCE = runpy.run_path(str(PRODUCTION / '163/render.py'))
TITLE, SOFT_BACKGROUND = REFERENCE['title'], REFERENCE['soft_background']
W, H, FPS = 1080, 1920, 24
ART = 'art/tactics-clipboard.png'
BLUE, CREAM, DARK = '#85dafa', '#fffdf8', '#142c40'
GUEST = (428, 7, 892, 566)
CLOSE = (463, 17, 823, 445)
TORSO = (415, 79, 855, 597)
DUO = (60, 7, 518, 551)
DUO_CLOSE = (58, 24, 474, 519)
HOST = (307, 7, 747, 529)
HIGH_WIDE = (27, 38, 489, 592)
TURF = (300, 6, 780, 577)
EXTERIOR = (254, 1, 736, 575)
NATIVE = (0, 0, 1080, 608)

# Millisecond sync is tied to the exact source waveform. All picture windows skip the archive-photo insert.
BEFORE_QUOTE = [
 (10, ZACK, 228.9, GUEST, 'Nasri turns to tell what happened when Pep arrived'),
 (36, ZACK, 232.4, CLOSE, 'Direct close of Nasri explaining his meeting with Guardiola'),
 (66, TERRACE, 3.8, EXTERIOR, 'Independent 2021 Etihad native aerial with venue context'),
 (93, ZACK, 235.45, TORSO, 'Nasri’s hands as he recounts the first interview'),
 (125, ZACK, 188.85, HIGH_WIDE, 'Original table-wide studio camera'),
 (152, ZACK, 29.7, HOST, 'ZACK actively listens on his native separate camera'),
 (176, ZACK, 305.1, CLOSE, 'Nasri relays the coach’s demands'),
 (199, ZACK, 296.38, GUEST, 'Original studio close while Nasri recalls the preseason standard'),
 (220, TERRACE, 32.8, TURF, 'Independent Etihad archive, second genuine approach'),
]
AFTER_QUOTE = [
 (0, ZACK, 261.4, CLOSE, 'Nasri straightens in the native guest shot'),
 (27, TERRACE, 21.7, TURF, 'Independent Etihad archive with real green pitch'),
 (51, ZACK, 279.7, TORSO, 'Nasri gestures in his own filmed account'),
 (75, ZACK, 84.9, DUO, 'Two original independent interview viewpoints'),
 (102, ZACK, 303.69, CLOSE, 'Nasri punctuates the on-pitch reversal with his authentic hands and gaze'),
 (133, ZACK, 309.1, GUEST, 'Native guest camera on the first weeks under Guardiola'),
 (160, ZACK, 193.75, HIGH_WIDE, 'The full studio table shows the original interview setup'),
 (190, ZACK, 142.1, TORSO, 'Clean close on Nasri gesturing to the interviewer'),
 (217, ZACK, 94.2, CLOSE, 'Nasri’s direct animated reply, no external footage'),
 (241, ZACK, 91.6, GUEST, 'Authentic interview gestures as the decision changes'),
 (265, ZACK, 111.3, TORSO, 'Nasri moves his hands on the season-long loan reveal'),
 (291, ZACK, 58.2, CLOSE, 'Real guest visibly engaged in his recollections'),
 (315, ZACK, 60.8, TORSO, 'Native camera meets his final thought'),
]

DISPLAY = [
 ('PEP LEFT',2), ('SAMIR NASRI OUT',3), ('A MONTH LATER',3), ('HE WANTED HIM',3), ('TO STAY',2),
 ('IN JULY',2), ('2016',2), ('GUARDIOLA SAID',2), ('NASRI HADN’T MET',3), ('CITY’S FITNESS STANDARDS',3),
 ('I HADN’T PLAYED',3), ('FOR SIX MONTHS',3), ('I WAS HUNGRY',3),
 ('THEN CAME',2), ('15 MINUTES',2), ('AGAINST WEST HAM',3), ('IN THAT TIME',3), ('HE NEARLY SCORED',3), ('TWICE',1),
 ('PEP LEFT',2), ('THE DOOR OPEN',3), ('THREE DAYS LATER',3), ('NASRI JOINED',2), ('JORGE SAMPAOLI’S',2), ('SEVILLA',1), ('ON LOAN',2),
 ('HIS CHOICE',2), ('HE WANTED TO',3), ('ENJOY PLAYING',2), ('FOOTBALL AGAIN',2),
]
EMPHASIS = {'SAMIR NASRI OUT','A MONTH LATER','TO STAY','2016','GUARDIOLA SAID','I WAS HUNGRY','15 MINUTES','AGAINST WEST HAM',
            'TWICE','THE DOOR OPEN','THREE DAYS LATER','SEVILLA','ON LOAN','HIS CHOICE'}


def load(name):
    return json.loads((HERE / name).read_text())


def backdrop(source, size=(W, H)):
    return Image.blend(SOFT_BACKGROUND(source, size), Image.new('RGB', size, DARK), .25)


@lru_cache(maxsize=6)
def photo(name):
    with Image.open(HERE / 'media' / name) as original:
        return ImageOps.exif_transpose(original).convert('RGB')


def cover(scale):
    nasri = photo('nasri-city-2013.jpg').crop((850,420,1790,1830))
    pep = photo('pep-bayern-2014.jpg').crop((819,195,3000,2900))
    stadium = photo('etihad-cover.jpg')
    canvas = backdrop(stadium, (W*scale, H*scale))
    d=ImageDraw.Draw(canvas)
    def shape(points, colour):
        d.polygon([(x*scale,y*scale) for x,y in points],fill=colour)
    def title(words,x,y,pixels,width,ink=CREAM):
        TITLE(d,words,x*scale,y*scale,pixels*scale,ink,max_width=width*scale)
    stadium = ImageOps.fit(stadium, (1080*scale,726*scale), Image.Resampling.LANCZOS, centering=(.5,.29))
    canvas.paste(stadium, (0,0))
    shape([(0,438),(1080,196),(1080,1350),(0,1565)],'#102d48')
    shape([(0,455),(1080,212),(1080,278),(0,522)],'#79c9e6')
    for picture, (x,y,w,h), centre in (
        (nasri,(30,454,489,653),(.51,.12)),(pep,(579,332,470,673),(.53,.04))):
        ready=ImageOps.fit(picture,(w*scale,h*scale),Image.Resampling.LANCZOS,centering=centre)
        d.rectangle(((x-6)*scale,(y-6)*scale,(x+w+6)*scale,(y+h+6)*scale),fill='#a2deef')
        canvas.paste(ready,(x*scale,y*scale))
    title('SAMIR NASRI',272,1070,69,443)
    title('PEP GUARDIOLA',814,969,59,432)
    title('2013 ARCHIVE',272,1138,41,427,BLUE)
    title('2014 ARCHIVE',814,1036,41,427,BLUE)
    shape([(0,1255),(1080,1051),(1080,1192),(0,1397)],'#236191')
    title('PEP LEFT HIM OUT.',540,1328,116,995)
    title('THEN ASKED',540,1499,153,986,BLUE)
    title('HIM TO STAY',540,1663,144,986)
    with Image.open(BADGE) as brand:
        mark=brand.convert('RGBA').resize((336*scale,90*scale),Image.Resampling.LANCZOS)
    canvas.paste(mark,(372*scale,1781*scale),mark)
    return canvas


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
        frame.paste(focus,(0,638))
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
    frame.paste(image,(778-image.width//2,1092-round(37*sin(phase*pi))),image)


def captions(total, quote_start):
    words = load('voice-words.json')['words']
    # The translated pulses follow the manually checked French phrase boundaries.
    translation={'I HADN’T PLAYED':(0,14),'FOR SIX MONTHS':(14,29),'I WAS HUNGRY':(29,45)}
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
    return [(begin,min(end,cues[i+1][0]) if i+1<len(cues) else min(round(load('voice-beat-timing.json')['beats'][-1]['end']*FPS)+2,total),line)
            for i,(begin,end,line) in enumerate(cues)]


def render():
    timing = load('voice-beat-timing.json')
    quote = load('render-plan.json')['beats'][2]
    total = ceil(timing['seconds'] * FPS)
    assert 28*FPS <= total <= 36*FPS,total
    quote_start, quote_end = (round(timing['beats'][2][key]*FPS) for key in ('start','end'))
    q1 = quote['source_in']
    windows = [(0,None,None,None,'Genuine Nasri and Guardiola cover'), *BEFORE_QUOTE,
               (quote_start,ZACK,q1,GUEST,'Own camera holds Nasri as he recalls his injury and return'),
               (quote_start+21,ZACK,q1+21/FPS,CLOSE,'Original French speech continues on the same actor'),
               *((quote_end+a,b,c,d,e) for a,b,c,d,e in AFTER_QUOTE if quote_end+a<total)]
    cues = captions(total, quote_start)
    art_in = next(begin for begin,_,label in cues if label=='15 MINUTES')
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
        factual_label = ('ETIHAD · 2021' if camera==TERRACE else 'NASRI · APRIL 2023'
                         if first in (10,36) or first==quote_start else '')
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
                TITLE(d,factual_label,513,655,54,'#edf2f7',max_width=930)
            if begin<=n<stop and camera:
                highlight = words in EMPHASIS
                size = (204 if words in {'15 MINUTES','2016','TWICE'} else 141 if highlight else 119) + max(0,4-n+begin)*2
                TITLE(d,words,521,1375,size,BLUE if highlight else CREAM,max_width=928)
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
    original_audio = [dict(first=quote_start,end=quote_end,camera=ZACK,source_in=q1,source_out=quote['source_out'],speaker='Samir Nasri',language='fr',
                           original_upload_in=SOURCE_OFFSET+q1,original_upload_out=SOURCE_OFFSET+quote['source_out'])]
    (HERE/'116-nasri-pep-edl.json').write_text(json.dumps(dict(fps=FPS,frames=total,shots=edits,caption_pulses=cues,
        generated_overlay=dict(first=art[0],end=art[1],asset=ART,region='illustrated tactics board briefly over genuine camera, separated from captions and source mark'),
        original_audio=original_audio,confirmed_context_cues=contexts,documentary_stills_overlay=[]),indent=2,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    render()
