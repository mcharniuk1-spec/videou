"""Build the Pelé story with the exact full White House source visible in every frame."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
REFERENCE = runpy.run_path(str(PRODUCTION / '178' / 'render.py'))
DRAW,OPEN = REFERENCE['line'],REFERENCE['opened']
W,H,FPS = 1080,1920,24
NATIVE_W,NATIVE_H = 654,480
CAM = (0,395,1080,793)
WHITE,GOLD = REFERENCE['WHITE'], (255,207,114)
LILAC = (217,175,255)
LANCZOS = Image.Resampling.LANCZOS
SOURCE = HERE / 'media' / 'whtv-391-pele.mp4'
MASTER = HERE / '029-pele-white-house.mp4'
TITLE_Y = 1325


def split_atlas():
    atlas = OPEN(HERE/'art'/'rose-garden-atlas.png')
    atlas.crop((0,0,1024,949)).convert('RGB').save(HERE/'art'/'rose-garden-plate.jpg',quality=97)
    regions = ((0,968,251,1483),(254,968,579,1483),(576,1142,719,1300),(720,1130,1024,1343))
    sprites = []
    for key,box in zip(('pele-dribble','pele-follow-through','football','gold-trail'),regions):
        rgba = np.asarray(atlas.crop(box)).copy()
        red,green,blue = rgba[:,:,:3].astype(np.float32).transpose(2,0,1)
        turquoise = np.clip((np.minimum(green,blue)-red-31)/91,0,1)*np.clip((green-92)/62,0,1)
        rgba[...,3] = np.round(255*(1-turquoise)).astype('uint8')
        sprite = Image.fromarray(rgba)
        sprite = sprite.crop(sprite.getbbox())
        sprite.save(HERE/'art'/f'{key}.png')
        sprites.append(sprite)
    return sprites


def poster(scale):
    art = HERE/'art'
    media = HERE/'media'
    brand = PRODUCTION.parents[1]/'brand'/'portrait'/'aboutfootball_corner_badge.png'
    out = ImageOps.fit(OPEN(art/'rose-garden-plate.jpg'),(W*scale,H*scale),LANCZOS,centering=(.57,.52))
    shade = Image.new('RGBA',(1,1920))
    shade.putdata([(11,9,37,round(a)) for a in np.interp(np.arange(1920),[0,460,980,1490,1919],[185,135,28,58,214])])
    out.alpha_composite(shade.resize(out.size))
    badge = OPEN(brand).resize((280*scale,75*scale),LANCZOS)
    out.alpha_composite(badge,(57*scale,102*scale))
    draw = ImageDraw.Draw(out)
    DRAW(draw,54*scale,276*scale,'PELÉ',185*scale,WHITE,970*scale,7*scale,anchor='lm')
    DRAW(draw,55*scale,444*scale,'PLAYED IN A SUIT',105*scale,GOLD,970*scale,5*scale,anchor='lm')
    DRAW(draw,63*scale,525*scale,'THE WHITE HOUSE  /  14 OCT 1982',34*scale,LILAC,950*scale,4*scale,anchor='lm',italic=False)
    photo = ImageOps.fit(OPEN(media/'pele-exact-frame.jpg'),(958*scale,593*scale),LANCZOS,centering=(.50,.36))
    background_photo = OPEN(media/'rose-garden-c10691-25a.jpg').resize((958*scale,639*scale),LANCZOS)
    for record,y in ((photo,585),(background_photo,1220)):
        margin = 4*scale
        x = 60*scale
        y *= scale
        draw.rectangle((x-margin,y-margin,x+record.width+margin,y+record.height+margin),fill=(168,119,229))
        out.alpha_composite(record,(x,y))
    draw = ImageDraw.Draw(out)
    DRAW(draw,80*scale,1175*scale,'3 WORLD CUPS',57*scale,GOLD,915*scale,5*scale,anchor='lm')
    for label,x in (('PELÉ',128),('REAGAN',414),('MOYERS',937)):
        DRAW(draw,x*scale,1798*scale,label,29*scale,WHITE,225*scale,4*scale,italic=False)
    return out.convert('RGB')


def native_picture(source_in,count):
    cmd = ['ffmpeg','-v','error','-threads','3','-ss',str(source_in),'-i',str(SOURCE),'-an',
           '-vf',f'fps={FPS},eq=brightness=0.07:saturation=1.04','-frames:v',str(count),
           '-pix_fmt','rgb24','-f','rawvideo','-']
    stride = NATIVE_W*NATIVE_H*3
    with sp.Popen(cmd,stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw = archive.stdout.read(stride)
            if len(raw) != stride:
                raise RuntimeError(f'Source ended at {source_in:g}')
            yield Image.frombytes('RGB',(NATIVE_W,NATIVE_H),raw)
        assert archive.wait() == 0


def decorate(native):
    base = ImageOps.fit(native,(216,384),Image.Resampling.BICUBIC,centering=(.47,.40))
    base = base.filter(ImageFilter.GaussianBlur(radius=10)).resize((W,H),Image.Resampling.BICUBIC)
    base = Image.blend(base,Image.new('RGB',(W,H),(15,12,30)),.49)
    base.paste(native.resize((CAM[2],CAM[3]),LANCZOS),(CAM[0],CAM[1]))
    return base


def art_frame(index,length,sprites):
    q = index/(length-1)
    overlay = Image.new('RGBA',(W,H))
    figure = ImageOps.contain(sprites[int(q>=.34)],(245,286),LANCZOS)
    overlay.alpha_composite(figure,(132+round(105*q),1590-round(16*q)))
    ball = ImageOps.contain(sprites[2],(100,100),LANCZOS)
    ball = ball.rotate(-round(136*q),resample=Image.Resampling.BICUBIC,expand=True)
    overlay.alpha_composite(ball,(327+round(330*q),1740-round(132*np.sin(np.pi*q))))
    if q >= .31:
        trail = ImageOps.contain(sprites[3],(220,108),LANCZOS)
        overlay.alpha_composite(trail,(232+round(308*q),1730-round(117*np.sin(np.pi*q))))
    overlay.save(HERE/'frames'/f'kick-{index:03d}.png',compress_level=1)
    return overlay


def stamp(sec):
    minute,ms = divmod(round(sec*1000),60000)
    second,ms = divmod(ms,1000)
    return f'00:{minute:02}:{second:02},{ms:03}'


def captions(timing):
    rows = timing['cues']
    fixed = []
    for index,row in enumerate(rows):
        ceiling = rows[index+1]['start'] if index+1<len(rows) else (timing['total_frames']/FPS)
        if row['end'] <= row['start']:
            raise ValueError(f'Caption has no visible interval: {row}')
        fixed.append({**row,'end':min(ceiling,max(row['end'],row['start']+.21))})
    srt = '\n\n'.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}" for i,r in enumerate(fixed,1))+'\n'
    (HERE/'029-en-GB.srt').write_text(srt)
    return fixed


def create_cuts(timing):
    beats = timing['beats']
    quote_first = round(beats[3]['start']*FPS)
    quote_end = round(beats[3]['end']*FPS)
    end = timing['total_frames']
    # The final two shots deliberately leave the respective play and portrait continuously moving.
    raw = (
        (1.58,123.35,'Pelé smiles and turns beside Reagan'),
        (2.91,190.05,'Pelé follows the ball in the suit during the passing demonstration'),
        (4.29,12.25,'Pelé and the other adults walk into the Rose Garden'),
        (6.28,253.03,'All three adults face the teams beside the flower beds'),
        (7.55,66.84,'Reagan introducing the visitors to the audience'),
        (9.875,34.91,'Rose Garden wide view with the teams seated on the lawn'),
        (11.54,147.45,'The adults look towards the ball as it is brought over'),
        (quote_first/FPS,158.92,'Pelé gives instructions before the demonstration'),
        (quote_end/FPS,162.8,'Pelé asks Reagan to kick the ball'),
        (18.875,180.7,'Reagan puts the ball down and plays the first kick'),
        (21.00,208.66,'Pelé and Moyers demonstrate touches in the air'),
        (23.583,220.12,'Moyers passes across the lawn while Pelé moves on the other side'),
        (25.17,384.22,'Reagan tosses the ball and the children begin playing'),
        (26.875,389.02,'Wide game with the ball and the two youth teams moving'),
        (29.333,550.62,'Pelé joins play in his suit while players move on the lawn'),
        (31.46,343.75,'Pelé engages the teams in the Rose Garden'),
        (end/FPS,125.0,'Pelé looks across at Reagan on the same day'),
    )
    rows=[]
    first=0
    for until,origin,content in raw:
        finish=round(until*FPS)
        if finish <= first:
            raise RuntimeError(f'Overlapping or empty cut {content}')
        rows.append(dict(start_frame=first,end_frame=finish,source_start_seconds=origin,
                         source_end_seconds=round(origin+(finish-first)/FPS,7),content=content))
        first=finish
    return rows,(quote_first,quote_end)


def main():
    sprites = split_atlas()
    poster(1).save(HERE/'poster.jpg',quality=94,subsampling=0)
    poster(2).save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    timing = json.loads((HERE/'voice-timing.json').read_text())
    total = timing['total_frames']
    cuts,(quote_first,quote_end) = create_cuts(timing)
    art_start,art_end = 467,492
    assert 28*FPS <= total <= 36*FPS and (art_end-art_start)/total <= .10
    cues = captions(timing)
    starts = [c['start'] for c in cues]
    silent = HERE/'media'/'picture-silent.mp4'
    cmd = ['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
           '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
           '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',str(silent)]
    with sp.Popen(cmd,stdin=sp.PIPE) as output:
        for cut in cuts:
            first,end=cut['start_frame'],cut['end_frame']
            for i,native in enumerate(native_picture(cut['source_start_seconds'],end-first),first):
                frame = decorate(native)
                if art_start <= i < art_end:
                    cel = art_frame(i-art_start,art_end-art_start,sprites)
                    frame.paste(cel,(0,0),cel)
                if i < 32:
                    DRAW(ImageDraw.Draw(frame),64,139,'WHITE HOUSE · 1982',41,WHITE,903,4,anchor='lm',italic=False)
                t=i/FPS
                cue_index=bisect_right(starts,t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    word=cues[cue_index]['text']
                    accent=word in {'PELÉ','IN A SUIT.','WHITE HOUSE.','THE THREE-TIME','WORLD CUP','JUST KICK,','OPPOSITE SIDES.'}
                    DRAW(ImageDraw.Draw(frame),508,TITLE_Y,word,149 if accent else 121,
                         GOLD if accent else WHITE,934,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait()==0
    finish(timing,cuts,quote_first,quote_end)


def finish(timing,cuts,quote_first,quote_end):
    total=timing['total_frames']
    art_start,art_end=467,492
    cover=total-13
    silent=HERE/'media'/'picture-silent.mp4'
    mix = runpy.run_path(str(HERE/'mix.py'))['main']
    mix(total/FPS,quote_first/FPS,quote_end/FPS)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-ac','2',
            '-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger = dict(fps=FPS,total_frames=total,source_rectangle=CAM,native_dimensions=[NATIVE_W,NATIVE_H],
                  clean_thumbnail_time=cover/FPS,source=str(SOURCE.relative_to(HERE)),camera_windows=cuts,
                  documentary_date_cue={'start_frame':0,'end_frame':32,'text':'WHITE HOUSE · 1982'},
                  art_overlay={'start_frame':art_start,'end_frame':art_end,'description':'Original dress-shoe football sprite and ball below full original picture.'},
                  verbatim_quote={'source_begin':162.8,'first_frame':quote_first,'end_frame':quote_end})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {cover/FPS:.3f}s',flush=True)


if __name__ == '__main__':
    main()
