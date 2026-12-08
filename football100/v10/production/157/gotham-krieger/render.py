#!/usr/bin/env python3
"""Edit Gotham's real ceremony, preserving the complete first-party camera wrapper."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from timeline import FPS, QUOTE_END, QUOTE_LOCAL, QUOTE_START, SOURCE, TOTAL


HERE = Path(__file__).resolve().parent
REFERENCE = runpy.run_path(str(HERE.parents[1] / '178' / 'render.py'))
DRAW, OPEN = REFERENCE['line'], REFERENCE['opened']
WHITE, GOLD = REFERENCE['WHITE'], REFERENCE['GOLD']
MINT = (145,235,216)
W,H = 1080,1920
CAM = (0, 1000, 1080, 608)
LANCZOS = Image.Resampling.LANCZOS
MASTER = HERE / '157-krieger-last-match.mp4'
ART_FIRST, ART_END = 304, 327
ART_BOX = (62, 1622, 780, 1910)
FACE = (700,150,1403,900)
SPEAKER = (650,155,1403,902)
GROUP = (360,160,1390,904)
WIDE = (170,168,1400,920)
WINDOWS = (
    (49, 581.15, FACE, 'Ali Krieger turns towards Biden beside the podium'),
    (96, 586.95, FACE, 'Krieger looks up from the podium with her former team'),
    (166, 417.15, SPEAKER, 'Krieger at the microphone'),
    (230, 625.60, WIDE, 'Champions gather as the jersey presentation begins'),
    (291, 706.78, GROUP, 'Players and their families gather for a photo'),
    (367, 667.85, GROUP, 'Gotham team group after the jersey presentation'),
    (448, 435.15, SPEAKER, 'Krieger speaks with Gotham standing behind her'),
    (528, 589.4, FACE, 'Krieger and the squad smile beside the podium'),
    (594, 661.45, GROUP, 'Gotham shows the jersey'),
    (QUOTE_START, 475.43, SPEAKER, 'Krieger looks up from her team remarks'),
    (QUOTE_END, QUOTE_LOCAL, SPEAKER, 'Krieger says from worst to first, followed by her team remark'),
    (TOTAL, 714.80, GROUP, 'Gotham players and families move at the end of the team photo'),
)
CUES = (
    (.30,1.10,'RED CARD',True),(1.19,1.96,'ALMOST RUINED'),(2.06,2.88,'ALI KRIEGER'),(2.91,4.14,'LAST MATCH'),
    (4.68,5.08,'GOTHAM'),(5.33,6.11,'2–1',True),(6.48,6.87,'KEEPER'),(6.88,7.36,'HANDLED'),
    (7.37,8.48,'OUTSIDE THE BOX'),(8.70,10.06,'STOPPAGE TIME',True),(10.69,11.93,'NO SUBS LEFT'),
    (11.99,12.74,'NEALY MARTIN'),(12.93,13.68,'IN GOAL',True),(14.21,14.61,'BLOCKED'),(14.98,16.09,'FREE KICK'),
    (16.62,17.13,'KRIEGER'),(17.82,18.48,'300',True),(18.48,19.65,'PLAY-OFF MINUTES'),
    (19.82,20.44,'RETIRED'),(20.57,21.56,'A CHAMPION',True),(22.91,23.93,'BOTTOM'),
    (24.97,26.50,'FIRST LEAGUE TITLE',True),(26.87,27.50,'FROM WORST'),(27.50,28.38,'TO FIRST',True),
    (28.50,29.52,'NOBODY BACKED'),(29.52,30.50,'THIS TEAM'),(30.50,31.12,'TO DO'),(31.12,32.53,'WHAT WE DID'),
)


def camera(source_in,count):
    cmd=['ffmpeg','-v','error','-threads','4','-ss',str(source_in),'-i',str(SOURCE),'-an',
         '-vf',f'fps={FPS}','-frames:v',str(count),'-pix_fmt','rgb24','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw=archive.stdout.read(1920*1080*3)
            if len(raw)!=1920*1080*3:
                raise RuntimeError(f'Source ended at {source_in}s')
            yield Image.frombytes('RGB',(1920,1080),raw)
        assert archive.wait()==0


def split_atlas():
    atlas=OPEN(HERE/'art'/'gotham-atlas.png')
    atlas.crop((0,0,1024,829)).save(HERE/'art'/'pitch-plate.png')
    rectangles=((0,902,358,1410),(359,899,722,1410),(738,925,998,1154),
                (753,1152,854,1281),(827,1209,1009,1392))
    sprites=[]
    for key,rect in zip(('captain','emergency-keeper','gloves','red-card','ball'),rectangles):
        rgba=np.asarray(atlas.crop(rect)).copy()
        red,green,blue=rgba[:,:,:3].astype(np.int16).transpose(2,0,1)
        backdrop=(blue-green>27)&(green-red>49)&(blue>154)&(green>107)
        rgba[backdrop,3]=0
        sprite=Image.fromarray(rgba)
        sprite=sprite.crop(sprite.getbbox())
        sprite.save(HERE/'art'/f'{key}.png')
        sprites.append(sprite)
    return sprites


def animation(index,sprites):
    q=(index-ART_FIRST)/(ART_END-ART_FIRST-1)
    cel=Image.new('RGBA',(W,H))
    person=ImageOps.contain(sprites[int(q>=.29)],(225,234),LANCZOS)
    cel.alpha_composite(person,(100+round(150*q),1660-round(14*q)))
    if q<.38:
        card=ImageOps.contain(sprites[3],(85,88),LANCZOS)
        cel.alpha_composite(card,(272+round(160*q),1660-round(45*q)))
    else:
        gloves=ImageOps.contain(sprites[2],(194,172),LANCZOS)
        gloves=gloves.rotate(-16+round(22*q),resample=Image.Resampling.BICUBIC,expand=True)
        cel.alpha_composite(gloves,(353+round(102*q),1635+round(45*q)))
    ball=ImageOps.contain(sprites[4],(80,82),LANCZOS)
    cel.alpha_composite(ball,(526+round(150*q),1790+round(18*q)))
    assert (bounds:=cel.getbbox()) and all((bounds[0]>=ART_BOX[0],bounds[1]>=ART_BOX[1],
                                           bounds[2]<=ART_BOX[2],bounds[3]<=ART_BOX[3]))
    cel.save(HERE/'frames'/f'{index-ART_FIRST:03d}.png',compress_level=1)
    return cel


def poster():
    scale=2
    canvas=ImageOps.fit(OPEN(HERE/'art'/'pitch-plate.png'),(W*scale,H*scale),LANCZOS,centering=(.41,.7))
    canvas=ImageEnhance.Brightness(canvas).enhance(.72)
    left=OPEN(HERE/'media'/'ali-krieger-playoff-141.jpg').crop((940,44,4000,4394))
    right=OPEN(HERE/'media'/'nealy-martin-playoff.jpg').crop((25,0,750,985))
    draw=ImageDraw.Draw(canvas)
    for photo,x,y,w,h in ((left,48,480,572,793),(right,644,605,386,582)):
        draw.rectangle(((x-5)*scale,(y-5)*scale,(x+w+5)*scale,(y+h+5)*scale),fill=MINT)
        fitted=ImageOps.fit(photo,(w*scale,h*scale),LANCZOS,centering=(.53,.1))
        canvas.paste(fitted,(x*scale,y*scale))
    badge=OPEN(REFERENCE['BRAND']).resize((284*scale,76*scale),LANCZOS)
    canvas.alpha_composite(badge,(57*scale,97*scale))
    DRAW(draw,54*scale,260*scale,'HER LAST MATCH.',115*scale,WHITE,970*scale,9*scale,anchor='lm')
    DRAW(draw,52*scale,395*scale,'A RED CARD.',132*scale,GOLD,970*scale,9*scale,anchor='lm')
    DRAW(draw,334*scale,1321*scale,'ALI KRIEGER',54*scale,WHITE,539*scale,5*scale)
    DRAW(draw,838*scale,1234*scale,'NEALY MARTIN',41*scale,WHITE,366*scale,5*scale)
    DRAW(draw,542*scale,1480*scale,'2–1',207*scale,GOLD,976*scale,12*scale)
    DRAW(draw,542*scale,1655*scale,'GOTHAM’S FIRST NWSL TITLE',64*scale,WHITE,960*scale,6*scale)
    DRAW(draw,542*scale,1745*scale,'11 NOVEMBER 2023',49*scale,WHITE,947*scale,4*scale,italic=False)
    DRAW(draw,542*scale,1830*scale,'PLAY-OFF PHOTOS · 22 OCT 2023 · HAMELTION / CC BY-SA 4.0',26*scale,WHITE,963*scale,3*scale,italic=False)
    result=canvas.convert('RGB')
    result.save(HERE/'poster-4k.jpg',quality=94,subsampling=0)
    result.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


def captions():
    def seconds(stamp):
        h,m,remainder=stamp.split(':');s,ms=remainder.split(',')
        return int(h)*3600+int(m)*60+int(s)+int(ms)/1000
    def stamp(t):
        millis=round(t*1000);s,ms=divmod(millis,1000);m,s=divmod(s,60)
        return f'00:{m:02d}:{s:02d},{ms:03d}'
    result=[]
    for part in (HERE/'157.srt').read_text().strip().split('\n\n'):
        _,duration,words=part.splitlines()
        a,b=map(seconds,duration.split(' --> '))
        result.append((a,b,words.upper()))
    result.extend([(26.85,27.47,'FROM WORST'),(27.47,28.37,'TO FIRST.'),(28.51,29.53,'NOBODY BACKED'),
                   (29.53,30.49,'THIS TEAM'),(30.49,31.11,'TO DO'),(31.11,32.45,'WHAT WE DID.')])
    (HERE/'157-en-GB.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{words}\n\n'
                                            for i,(a,b,words) in enumerate(result,1)))


def main():
    sprites=split_atlas()
    silent=HERE/'media'/'edit-silent.mp4'
    starts=[c[0] for c in CUES]
    writer_cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920',
                '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt',
                'yuv420p','-threads','5',str(silent)]
    edits,first=[],0
    with sp.Popen(writer_cmd,stdin=sp.PIPE) as writer:
        for end,source_in,crop,content in WINDOWS:
            background=None
            for i,native in enumerate(camera(source_in,end-first),first):
                if background is None:
                    background=REFERENCE['backdrop'](native.crop((80,150,1430,940)))
                frame=background.copy()
                frame.paste(ImageOps.fit(native.crop(crop),(1080,959),LANCZOS,centering=(.52,.40)),(0,0))
                frame.paste(native.resize((CAM[2],CAM[3]),LANCZOS),(CAM[0],CAM[1]))
                if ART_FIRST<=i<ART_END:
                    cel=animation(i,sprites)
                    frame.paste(cel,(0,0),cel)
                if i < 32:
                    DRAW(ImageDraw.Draw(frame),64,80,'2024 · WHITE HOUSE',42,WHITE,750,4,anchor='lm',italic=False)
                t=i/FPS; j=bisect_right(starts,t)-1
                if j>=0:
                    a,b,word,*accent=CUES[j]
                    if a<=t<b:
                        DRAW(ImageDraw.Draw(frame),540,860,word,153 if accent else 127,GOLD if accent else WHITE,951,12)
                writer.stdin.write(frame.tobytes())
            edits.append({'start_frame':first,'end_frame':end,'source_start_seconds':source_in,
                          'source_end_seconds':source_in+(end-first)/FPS,'detail_crop':crop,'content':content})
            first=end
        writer.stdin.close();assert writer.wait()==0 and first==TOTAL
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),'-map','0:v:0','-map','1:a:0',
            '-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-ac','2','-movflags','+faststart',
            '-t',str(TOTAL/FPS),str(MASTER)],check=True)
    (HERE/'edl.json').write_text(json.dumps({
        'fps':FPS,'total_frames':TOTAL,'source_rectangle':CAM,'clean_thumbnail_time':2.416667,
        'source':str(SOURCE.relative_to(HERE)),'camera_windows':edits,'photo_overlays':[],
        'documentary_date_cue':{'start_frame':0,'end_frame':32,'text':'2024 · WHITE HOUSE'},
        'illustration_overlay':[ART_FIRST,ART_END],'illustration_box':ART_BOX,'caption_overlays':CUES,
        'verbatim_quote':{'source_begin':QUOTE_LOCAL,'first_frame':QUOTE_START,'end_frame':QUOTE_END},
    },ensure_ascii=False,indent=2)+'\n')
    captions();poster()


if __name__=='__main__':
    main()
