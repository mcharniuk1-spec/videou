"""Assemble the Ronaldo key story from the original federal cameras."""

import json
import math
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT = HERE / 'export'
MEDIA = HERE / 'media'
FPS, W, H, RATE = 24, 1080, 1920, 44100
LAYOUT = runpy.run_path(str(PRODUCTION / '163/render.py'))
COMMON = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
TITLE = LAYOUT['title']
CREAM, GOLD = '#fff6e2', '#ffd477'
WALK, VISIT, DINNER = 'white-house-colonnade.mp4', 'white-house-visit.mp4', 'white-house-dinner.mp4'
QUOTE_SOURCE, QUOTE_FIRST, QUOTE_END = 229.66, 441, 543
VOICE_INSERT_END = QUOTE_END + 7
COVER_END, TOTAL = 10, 738
ART_FIRST, ART_END = 80, 107
PHOTO_FIRST, PHOTO_END = 592, 617

# Destination frame, original camera, source second, and exact visible view.
CUTS = [
    (10, WALK, .08, 'portrait', 'Ronaldo and Trump on the West Colonnade'),
    (47, WALK, 1.65, 'portrait-close', 'Ronaldo looks across and smiles'),
    (78, VISIT, .22, 'landscape', 'White House facade and flags on the same visit'),
    (110, WALK, 3.08, 'portrait', 'The two continue down the Colonnade'),
    (142, VISIT, 43.94, 'landscape', 'View along the Colonnade during the Saudi visit'),
    (171, WALK, 4.66, 'portrait-close', 'Georgina Rodríguez appears beside Ronaldo'),
    (208, WALK, 6.24, 'portrait', 'The three walk together'),
    (244, VISIT, 15.18, 'landscape', 'Same-day exterior outside the White House'),
    (277, VISIT, 81.68, 'landscape', 'Candles and preparations at the Saudi state dinner'),
    (305, VISIT, 83.06, 'landscape', 'East Room tables before the dinner begins'),
    (333, VISIT, 88.77, 'landscape', 'United States and Saudi flags at the entrance'),
    (366, VISIT, 96.30, 'landscape', 'Wide view as the presidential party enters the East Room'),
    (405, DINNER, 216.95, 'dinner', 'The president begins introducing guests'),
    (441, DINNER, QUOTE_SOURCE, 'dinner', 'Original quote in sync, wide crop'),
    (487, DINNER, QUOTE_SOURCE + (487-441)/FPS, 'dinner-close', 'Original quote in sync, a tighter editorial crop'),
    (543, WALK, 7.83, 'portrait-close', 'Ronaldo smiles beside the other guests that day'),
    (575, VISIT, 46.55, 'landscape', 'The Colonnade during the same visit'),
    (611, WALK, 9.18, 'portrait', 'Ronaldo, Trump and Rodríguez on the Colonnade'),
    (641, VISIT, 76.50, 'landscape', 'The White House the same evening'),
    (673, VISIT, 105.60, 'landscape', 'White House colonnade entrance at the end of the dinner'),
    (703, VISIT, 103.15, 'landscape', 'The guests in the East Room'),
]

VIEWS = {
    'portrait': (270, 940, 'crop=576:502:0:93'),
    'portrait-close': (270, 940, 'crop=498:434:35:116'),
    'landscape': (365, 608, 'null'),
    'dinner': (300, 728, 'crop=1280:862:325:10'),
    'dinner-close': (300, 728, 'crop=1190:802:405:5'),
}
GROUPS = [
    [('RONALDO WENT', 2), ('TO THE WHITE HOUSE.', 4), ('HE LEFT WITH', 3), ('A GOLD-COLOURED KEY.', 3)],
    [('ON 18 NOVEMBER,', 3), ('THE AL-NASSR FORWARD', 3), ('AND GEORGINA RODRÍGUEZ', 2), ('ATTENDED A DINNER', 3),
     ('FOR SAUDI ARABIA’S', 3), ('CROWN PRINCE.', 2)],
    [('THEN THE PRESIDENT', 3), ('STOPPED TO TALK', 3), ('ABOUT A FOOTBALL FAN.', 4)],
    [('THAT KEY WAS', 3), ('CEREMONIAL.', 1), ('THE PHOTO OF RONALDO', 4), ('HOLDING IT?', 2),
     ('STRAIGHT FROM', 2), ('THE OVAL OFFICE.', 3)],
]
QUOTE_LINES = [(229.68, 231.23, 'AND BARRON GOT TO MEET HIM.'), (231.31, 232.13, 'AND I THINK HE'),
               (232.13, 233.10, 'RESPECTS HIS FATHER'), (233.10, 233.90, 'A LITTLE BIT MORE NOW.')]


def tile(name, crop, size):
    with Image.open(MEDIA / name) as image:
        return ImageOps.fit(image.crop(crop).convert('RGB'), size, Image.Resampling.LANCZOS)


def cover(scale):
    canvas = Image.new('RGB', (W*scale, H*scale), '#0e2823')
    draw = ImageDraw.Draw(canvas)
    draw.polygon(((0,0),(W*scale,0),(W*scale,1480*scale),(0,1060*scale)), fill='#442d22')
    for x in range(-720, 1090, 38):
        draw.line((x*scale,0,(x+710)*scale,1920*scale), fill='#705839' if x%76 else '#3f5240', width=scale)
    for name, crop, x, y, width, height in (
        ('torok-1795.jpg', (630,170,1950,1490), 42,225,996,890),
        ('torok-1771.jpg', (1360,525,2450,1207), 489,1135,549,276),
        ('torok-1795.jpg', (920,842,1190,1071), 42,1135,420,276),
    ):
        draw.rounded_rectangle((x*scale,y*scale,(x+width)*scale,(y+height)*scale), radius=3*scale, fill=GOLD)
        canvas.paste(tile(name,crop,((width-10)*scale,(height-10)*scale)),((x+5)*scale,(y+5)*scale))
    TITLE(draw, 'WASHINGTON D.C. · 18 NOV 2025',540*scale,132*scale,58*scale,CREAM,985*scale)
    TITLE(draw, 'RONALDO’S',540*scale,1525*scale,104*scale,CREAM,985*scale)
    TITLE(draw, 'GOLD KEY',540*scale,1661*scale,172*scale,GOLD,985*scale)
    COMMON['paint_mark'](canvas,306*scale,387*scale,1775*scale)
    return canvas


def footage(camera, source, count, layout):
    _, height, crop = VIEWS[layout]
    filters = f'fps={FPS},{crop},scale={W}:{height}:flags=lanczos'
    decoder = subprocess.Popen(['ffmpeg','-v','error','-ss',str(source),'-i',str(MEDIA/camera),'-an','-vf',filters,
        '-frames:v',str(count),'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE)
    for _ in range(count):
        raw = decoder.stdout.read(W*height*3)
        if len(raw) != W*height*3:
            raise ValueError(f'Native source truncated at {source}: {camera}')
        yield Image.frombytes('RGB',(W,height),raw)
    decoder.stdout.close()
    assert decoder.wait() == 0


def captions(timing):
    COMMON['captions'].__globals__['PHRASES'] = GROUPS
    standard = COMMON['captions'](timing)
    before = standard[:13]
    quote = [(QUOTE_FIRST/FPS+start-QUOTE_SOURCE, QUOTE_FIRST/FPS+end-QUOTE_SOURCE, line) for start,end,line in QUOTE_LINES]
    shift = VOICE_INSERT_END/FPS - timing['beats'][3]['start']
    after = [(a+shift,b+shift,line) for a,b,line in standard[13:]]
    cues = before+quote+after
    assert all(a<b<=nxt[0]+1e-7 for (a,b,_), nxt in zip(cues,cues[1:])) and cues[-1][1] <= TOTAL/FPS
    (EXPORT/'130-ronaldo-gold-key.srt').write_text(''.join(f'{i}\n{COMMON["timecode"](a)} --> {COMMON["timecode"](b)}\n{line}\n\n'
        for i,(a,b,line) in enumerate(cues,1)))
    return cues


def illustration():
    folder = MEDIA/'illustration-frames'
    folder.mkdir(exist_ok=True)
    with Image.open(MEDIA/'ronaldo-comic-atlas.png') as source:
        width, height = source.size
        art = source.convert('RGBA')
        hero = art.crop((0,0,width//2,height))
        key = art.crop((width//2,0,width,height))
    for name, img in (('ronaldo-character.png',hero),('drawn-key.png',key)):
        img.crop(img.getchannel('A').getbbox()).save(MEDIA/name)
    placements = {}
    for n in range(ART_FIRST,ART_END):
        phase = (n-ART_FIRST)/(ART_END-ART_FIRST)
        alpha = min(1., (n-ART_FIRST+1)/4.,(ART_END-n)/5.)
        cel = Image.new('RGBA',(690,310))
        for img, xy, size in ((hero,(42,0),(288,305)),(key,(355,58),(249,225))):
            stamp = img.crop(img.getchannel('A').getbbox())
            stamp.thumbnail(size,Image.Resampling.LANCZOS)
            stamp.putalpha(stamp.getchannel('A').point(lambda value:round(value*alpha)))
            cel.alpha_composite(stamp,xy)
        y = 1390-round(28*math.sin(math.pi*phase))
        name = f'{n:04}.png'
        cel.save(folder/name)
        placements[n] = (name,185,y,cel)
    (folder/'placement.json').write_text(json.dumps({'fps':FPS,'placement':[{'frame':n,'file':a,'x':x,'y':y}
        for n,(a,x,y,_) in placements.items()]},indent=2)+'\n')
    return placements


def picture(cues):
    card = cover(1)
    card.save(EXPORT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    cover(2).save(EXPORT/'poster-2160x3840.jpg',quality=95,subsampling=0)
    drawn = illustration()
    key_photo = tile('torok-1795.jpg',(906,835,1187,1076),(647,365))
    dark = Image.new('RGB',(W,H),'#102620')
    enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
      '-c:v','libx264','-preset','veryfast','-crf','17','-threads','5','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709',
      '-color_trc','bt709',str(HERE/'picture.mp4')],stdin=subprocess.PIPE)
    raw = card.tobytes()
    for _ in range(COVER_END):
        enc.stdin.write(raw)
    frames = []
    boundaries = [edit[0] for edit in CUTS[1:]]+[TOTAL]
    for (first,camera,source,layout,description),end in zip(CUTS,boundaries,strict=True):
        y,height,crop = VIEWS[layout]
        for n,native in zip(range(first,end),footage(camera,source,end-first,layout),strict=True):
            frame = Image.blend(LAYOUT['soft_background'](native),dark,.53)
            frame.paste(native,(0,y))
            draw = ImageDraw.Draw(frame)
            if n < 78:
                TITLE(draw,'THE WHITE HOUSE',540,199,82,CREAM,973)
            if 171 <= n < 244:
                TITLE(draw,'18 NOV 2025',540,204,82,GOLD,966)
            if QUOTE_FIRST <= n < QUOTE_END:
                TITLE(draw,'THE STATE DINNER',540,193,68,CREAM,960)
            if PHOTO_FIRST <= n < PHOTO_END:
                draw.rectangle((210,1396,867,1771),fill=GOLD)
                frame.paste(key_photo,(215,1401))
            if n in drawn:
                _,x,art_y,cel = drawn[n]
                frame.paste(cel,(x,art_y),cel)
            caption = next((line for a,b,line in cues if a<=n/FPS<b),None)
            if caption:
                emphasis = any(word in caption for word in ('KEY','18 NOVEMBER','CEREMONIAL','BARRON'))
                TITLE(draw,caption,540,1328,116 if emphasis else 97,GOLD if emphasis else CREAM,948)
            if n >= 711:
                COMMON['paint_mark'](frame,292,394,1725)
            enc.stdin.write(frame.tobytes())
        frames.append(dict(first=first,end=end,camera=camera,source=source,source_out=round(source+(end-first)/FPS,6),
            layout=layout,filter=f'fps=24,{crop},scale={W}:{height}:flags=lanczos',area=[0,y,W,height],description=description))
    enc.stdin.close()
    assert enc.wait() == 0
    (HERE/'130-edl.json').write_text(json.dumps({'fps':FPS,'frames':TOTAL,'cuts':frames,'cover':[0,COVER_END],
        'generated':[ART_FIRST,ART_END],'photo_inset':[PHOTO_FIRST,PHOTO_END], 'quote':{'original':[QUOTE_SOURCE,QUOTE_SOURCE+(QUOTE_END-QUOTE_FIRST)/FPS],
            'output':[QUOTE_FIRST/FPS,QUOTE_END/FPS]}},indent=2)+'\n')


def sound(timing):
    seconds = TOTAL/FPS
    bed = np.zeros((round(RATE*seconds),2),np.float32)
    rng = np.random.default_rng(130)
    t = np.arange(round(.69*RATE))/RATE
    for i,at in enumerate(np.arange(.20,seconds,.51)):
        first = round(at*RATE)
        count = min(len(t),len(bed)-first)
        pitch = (59.9,46.25,69.3,55.)[(i//4)%4]
        note = .031*(np.sin(2*np.pi*pitch*t)+.21*np.sin(4*np.pi*pitch*t))*np.exp(-5.3*t)*(1-np.exp(-90*t))
        click = .010*rng.normal(size=len(t))*np.exp(-57*t)
        duck = .22 if QUOTE_FIRST/FPS-.50 < at < QUOTE_END/FPS+.10 else 1
        bed[first:first+count] += ((note+click)*duck)[:count,None]
    for at, pitch, strength in ((.42,88,.045),(3.10,148,.037),(23.73,920,.015),(24.65,684,.011)):
        first = round(at*RATE)
        sfx = strength*np.sin(2*np.pi*(pitch*t+.5*(1-np.exp(-20*t))))*np.exp(-13*t)
        bed[first:first+len(t)] += sfx[:,None]
    fade = round(.30*RATE)
    bed[-fade:] *= np.linspace(1.,0.,fade)[:,None]
    with wave.open(str(HERE/'130-score.wav'),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    split = timing['beats'][3]['start']
    end = QUOTE_END/FPS
    quote = QUOTE_FIRST/FPS
    fadeout = (QUOTE_END-QUOTE_FIRST)/FPS-.035
    mix = (f'[1:a]asplit=2[va][vb];[va]atrim=end={split},asetpts=PTS-STARTPTS,pan=stereo|c0=c0|c1=c0[v0];'
        f'[vb]atrim=start={split},asetpts=PTS-STARTPTS,pan=stereo|c0=c0|c1=c0,adelay={round(VOICE_INSERT_END*RATE/FPS)}S:all=1[v1];'
        f'[3:a]atrim=duration={end-quote},asetpts=PTS-STARTPTS,highpass=f=90,lowpass=f=7500,volume=1.35,'
        f'afade=t=in:st=0:d=0.018,afade=t=out:st={fadeout}:d=0.035,adelay={round(quote*RATE)}S:all=1[q];'
        '[v0][v1][2:a][q]amix=inputs=4:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[out]')
    story = json.loads((HERE/'story.json').read_text())
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(HERE/'130-voice.wav'),
        '-i',str(HERE/'130-score.wav'),'-ss',str(QUOTE_SOURCE),'-i',str(MEDIA/DINNER),'-filter_complex',mix,
        '-map','0:v:0','-map','[out]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),'-t',str(seconds),'-movflags','+faststart',
        '-metadata',f'title={story["title"]}',str(EXPORT/'130-ronaldo-gold-key.mp4')],check=True)


def main():
    timing = json.loads((HERE/'130-voice-timing.json').read_text())
    cues = captions(timing)
    picture(cues)
    sound(timing)


if __name__ == '__main__':
    main()
