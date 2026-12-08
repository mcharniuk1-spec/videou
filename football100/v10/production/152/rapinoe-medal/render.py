#!/usr/bin/env python3
"""Render exact White House footage, the complete original screen and a live detail."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps


from timeline import (APPLAUSE_LOCAL, APPLAUSE_START, AWARD, FPS, PODIUM, QUOTE_END,
                      QUOTE_LOCAL, QUOTE_START, TOTAL, VOW_SHIFT, source_path)

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
REFERENCE = runpy.run_path(str(PRODUCTION / '178' / 'render.py'))
DRAW, OPEN = REFERENCE['line'], REFERENCE['opened']
WHITE, GOLD = REFERENCE['WHITE'], REFERENCE['GOLD']
W, H = 1080, 1920
CAM = (0, 966, 1080, 608)
LANCZOS = Image.Resampling.LANCZOS
MASTER = HERE / '152-rapinoe-medal-of-freedom.mp4'
ART_FIRST, ART_END = 355, 378
ART_BOX = (75, 1580, 690, 1880)
CLOSE = (130, 148, 1060, 928)
WIDE = (170, 170, 1170, 900)
SPEAKER = (325, 142, 1130, 894)
WINDOWS = (
    (57, AWARD, 14.90, CLOSE, 'Rapinoe stands at the front; Biden starts applauding'),
    (111, AWARD, 8.90, WIDE, 'Rapinoe walks through the East Room'),
    (180, AWARD, 27.00, CLOSE, 'Rapinoe listens while the presenter reads the citation'),
    (247, AWARD, 12.05, WIDE, 'Wide entrance and change to the stage camera'),
    (335, AWARD, 17.45, CLOSE, 'Rapinoe straightens her sleeve while the citation begins'),
    (QUOTE_START, AWARD, 51.60, CLOSE, 'Rapinoe listens to the closing citation'),
    (QUOTE_END, PODIUM, QUOTE_LOCAL, SPEAKER, 'Biden states that Rapinoe is the first soccer player to receive the award'),
    (537, AWARD, 56.30, CLOSE, 'Biden takes the medal from the military aide'),
    (624, AWARD, 59.50, CLOSE, 'The Presidential Medal of Freedom is placed on Rapinoe'),
    (APPLAUSE_START, AWARD, 67.80, CLOSE, 'Rapinoe smiles as the presentation finishes'),
    (TOTAL, AWARD, APPLAUSE_LOCAL, CLOSE, 'Rapinoe with the medal and the East Room applause'),
)
CUES = (
    (.23, 1.28, 'MEGAN RAPINOE'), (1.30, 1.58, 'MISSED'), (1.65, 2.26, 'WORLD CUP'),
    (2.27, 3.22, 'QUALIFIER'), (3.23, 4.38, 'WHERE WAS SHE?'),
    (5.02, 5.60, 'TEAMMATES'), (5.94, 6.55, 'JAMAICA'), (6.70, 7.61, 'MEXICO'),
    (7.72, 8.45, 'RAPINOE'), (8.82, 9.94, 'WASHINGTON'), (10.56, 11.72, 'WORLD CUP WINNER'),
    (11.88, 12.99, 'OLYMPIC CHAMPION'), (14.09, 14.50, 'FIGHT'), (14.57, 15.83, 'EQUAL PAY', True),
    (16.18, 17.05, 'FIRST SOCCER PLAYER', True), (17.07, 17.65, 'TO RECEIVE'),
    (17.67, 18.08, 'THE MEDAL'), (18.09, 19.46, 'OF FREEDOM'),
    (20.17, 20.79, 'USA'), (21.05, 21.51, 'JAMAICA'), (21.52, 22.30, '5–0', True),
    (22.42, 23.45, 'QUALIFIED'), (24.13, 24.65, 'RAPINOE'), (25.38, 26.00, 'AMERICA’S'),
    (26.01, 27.65, 'HIGHEST CIVILIAN HONOUR', True),
)


def camera(source_id, source_in, count):
    cmd = ['ffmpeg', '-v', 'error', '-threads', '4', '-ss', str(source_in), '-i', str(source_path(source_id)),
           '-an', '-vf', f'fps={FPS}', '-frames:v', str(count), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    with sp.Popen(cmd, stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw = archive.stdout.read(1920 * 1080 * 3)
            if len(raw) != 1920 * 1080 * 3:
                raise RuntimeError(f'Source ended, {source_id} at {source_in}s')
            yield Image.frombytes('RGB', (1920,1080), raw)
        assert archive.wait() == 0


def split_atlas():
    atlas = OPEN(HERE / 'art' / 'rapinoe-atlas.png')
    atlas.crop((0,0,1024,765)).save(HERE / 'art' / 'east-room-plate.png')
    rectangles = ((0,820,354,1433), (350,820,709,1433), (720,813,1024,1433))
    sprites = []
    for key, rect in zip(('midfielder-control','midfielder-surprise','medal-and-ball'), rectangles):
        rgba = np.asarray(atlas.crop(rect)).copy()
        red, green, blue = rgba[:,:,:3].astype(np.int16).transpose(2,0,1)
        screen = (blue-green > 27) & (green-red > 51) & (blue > 155) & (green > 107)
        rgba[screen,3] = 0
        sprite = Image.fromarray(rgba)
        sprite = sprite.crop(sprite.getbbox())
        sprite.save(HERE / 'art' / f'{key}.png')
        sprites.append(sprite)
    return sprites


def animation(index, sprites):
    q = (index-ART_FIRST)/(ART_END-ART_FIRST-1)
    cel = Image.new('RGBA',(W,H))
    if q <= .75:
        sprite = ImageOps.contain(sprites[int(q >= .40)], (250,250), LANCZOS)
        cel.alpha_composite(sprite, (100+round(145*q), 1612-round(12*q)))
    if q >= .20:
        prop = ImageOps.contain(sprites[2], (180,214), LANCZOS)
        prop = prop.rotate(-28+round(40*q), resample=Image.Resampling.BICUBIC, expand=True)
        cel.alpha_composite(prop, (round(335+93*q), 1614-round(24*q)))
    assert (bounds := cel.getbbox()) and all((bounds[0]>=ART_BOX[0],bounds[1]>=ART_BOX[1],
                                               bounds[2]<=ART_BOX[2],bounds[3]<=ART_BOX[3]))
    cel.save(HERE / 'frames' / f'{index-ART_FIRST:03d}.png', compress_level=1)
    return cel


def poster():
    scale = 2
    canvas = ImageOps.fit(OPEN(HERE / 'art' / 'east-room-plate.png'), (W*scale,H*scale), LANCZOS)
    canvas = ImageEnhance.Brightness(canvas).enhance(.58)
    photo = OPEN(HERE / 'media' / 'rapinoe-biden-schultz.jpg').crop((80,17,956,678))
    framed = ImageOps.fit(photo,(975*scale,765*scale),LANCZOS,centering=(.5,.5))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((46*scale,491*scale,1034*scale,1271*scale),fill=GOLD)
    canvas.paste(framed,(52*scale,498*scale))
    badge = OPEN(REFERENCE['BRAND']).resize((284*scale,76*scale),LANCZOS)
    canvas.alpha_composite(badge,(57*scale,97*scale))
    DRAW(draw,54*scale,262*scale,'RAPINOE MISSED',116*scale,WHITE,970*scale,9*scale,anchor='lm')
    DRAW(draw,52*scale,403*scale,'A WORLD CUP QUALIFIER',124*scale,GOLD,970*scale,9*scale,anchor='lm')
    DRAW(draw,540*scale,1395*scale,'WHERE WAS SHE?',109*scale,WHITE,970*scale,9*scale)
    DRAW(draw,540*scale,1574*scale,'USA 5–0 JAMAICA',100*scale,GOLD,959*scale,8*scale)
    DRAW(draw,540*scale,1706*scale,'7 JULY 2022',43*scale,WHITE,956*scale,4*scale,italic=False)
    out = canvas.convert('RGB')
    out.save(HERE / 'poster-4k.jpg',quality=94,subsampling=0)
    out.resize((W,H),LANCZOS).save(HERE / 'poster.jpg',quality=94,subsampling=0)


def captions():
    def seconds(stamp):
        h,m,remainder = stamp.split(':'); s,ms = remainder.split(',')
        return int(h)*3600+int(m)*60+int(s)+int(ms)/1000
    def stamp(t):
        millis = round(t*1000); s, ms = divmod(millis,1000); m, s = divmod(s,60)
        return f'00:{m:02d}:{s:02d},{ms:03d}'
    normal = []
    for part in (HERE/'152.srt').read_text().strip().split('\n\n'):
        _,duration,words = part.splitlines()
        a,b = map(seconds,duration.split(' --> '))
        delta = VOW_SHIFT if a >= 16 else 0
        normal.append((a+delta,b+delta,words.upper()))
    quote = [(16.03,16.18,'AND THE'),(16.18,17.09,'FIRST SOCCER PLAYER'),(17.09,17.65,'TO RECEIVE'),
             (17.65,18.05,'THE MEDAL'),(18.05,19.40,'OF FREEDOM.')]
    result = sorted(normal+quote)
    (HERE/'152-en-GB.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{words}\n\n'
                                            for i,(a,b,words) in enumerate(result,1)))


def main():
    sprites = split_atlas()
    silent = HERE / 'media' / 'edit-silent.mp4'
    starts = [c[0] for c in CUES]
    writer_cmd = ['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
                  '-video_size','1080x1920','-framerate',str(FPS),'-i','-','-an','-c:v','libx264',
                  '-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-threads','5',str(silent)]
    edits, first = [],0
    with sp.Popen(writer_cmd,stdin=sp.PIPE) as writer:
        for end, source_id, source_in, crop, content in WINDOWS:
            background = None
            for i, native in enumerate(camera(source_id,source_in,end-first),first):
                if background is None:
                    background = REFERENCE['backdrop'](native.crop((80,150,1440,940)))
                frame = background.copy()
                live_detail = ImageOps.fit(native.crop(crop),(1080,929),LANCZOS,centering=(.51,.45))
                frame.paste(live_detail,(0,0))
                frame.paste(native.resize((CAM[2],CAM[3]),LANCZOS),(CAM[0],CAM[1]))
                if ART_FIRST <= i < ART_END:
                    cel = animation(i,sprites)
                    frame.paste(cel,(0,0),cel)
                t = i/FPS
                j = bisect_right(starts,t)-1
                if j>=0:
                    a,b,word,*accent = CUES[j]
                    if a<=t<b:
                        DRAW(ImageDraw.Draw(frame),540,833,word,149 if accent else 123,
                             GOLD if accent else WHITE,951,12)
                writer.stdin.write(frame.tobytes())
            edits.append({'start_frame':first,'end_frame':end,'source_id':source_id,'source_start_seconds':source_in,
                          'source_end_seconds':source_in+(end-first)/FPS,'detail_crop':crop,'content':content})
            first = end
        writer.stdin.close()
        assert writer.wait()==0 and first==TOTAL
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100',
            '-ac','2','-movflags','+faststart','-t',str(TOTAL/FPS),str(MASTER)],check=True)
    (HERE/'edl.json').write_text(json.dumps({
        'fps':FPS,'total_frames':TOTAL,'source_rectangle':CAM,'clean_thumbnail_time':.542,
        'camera_windows':edits,'photo_overlays':[],'illustration_overlay':[ART_FIRST,ART_END],
        'illustration_box':ART_BOX,'caption_overlays':CUES,
        'verbatim_quote':{'source_id':PODIUM,'source_begin':QUOTE_LOCAL,'first_frame':QUOTE_START,'end_frame':QUOTE_END},
        'authentic_close_audio':{'source_id':AWARD,'source_begin':APPLAUSE_LOCAL,'first_frame':APPLAUSE_START,'end_frame':TOTAL},
    },ensure_ascii=False,indent=2)+'\n')
    captions()
    poster()


if __name__ == '__main__':
    main()
