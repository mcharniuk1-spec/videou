"""Reframe the licensed 4K spherical camera and cut the Lionesses story."""

from bisect import bisect_right
from math import atan, degrees, radians, tan
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE=Path(__file__).resolve().parent
PRODUCTION=HERE.parents[1]
REFERENCE=runpy.run_path(str(PRODUCTION/'178'/'render.py'))
DRAW,OPEN=REFERENCE['line'],REFERENCE['opened']
W,H,FPS=1080,1920,24
CAM=(0,0,W,H)
SOURCE=HERE/'media'/'lionesses-mall-360-original.mp4'
SOURCE_ID='5NZU3qOYaEg'
MASTER=HERE/'032-hampton-kelly-lionesses.mp4'
LANCZOS=Image.Resampling.LANCZOS
WHITE,GOLD,SKY=REFERENCE['WHITE'],(255,201,97),(133,220,246)
ART_FIRST,ART_END=120,144
ART_BOX=(78,1470,982,1830)
PHOTO_FIRST,PHOTO_END=34,62
PHOTOS=(HERE/'media'/'hampton-dcms-20250729.jpg',HERE/'media'/'kelly-raph-20250729.jpg')


def projection(yaw,pitch,hfov,width,height):
    vfov=degrees(2*atan(tan(radians(hfov)/2)*height/width))
    return f'v360=input=equirect:output=flat:yaw={yaw}:pitch={pitch}:h_fov={hfov}:v_fov={vfov:.7f}:w={width}:h={height}'


def native_picture(source_in,count,yaw,pitch,hfov):
    # Remove the regular repeated frames added in the creator’s 29.97 fps export.
    filters=projection(yaw,pitch,hfov,W,H)+f',decimate=cycle=6,fps={FPS}'
    cmd=['ffmpeg','-v','error','-threads','4','-filter_threads','4','-ss',str(source_in),'-i',str(SOURCE),'-an',
         '-vf',filters,'-frames:v',str(count),'-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    stride=W*H*3
    with sp.Popen(cmd,stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw=archive.stdout.read(stride)
            if len(raw)!=stride:
                raise RuntimeError(f'Source ended at {source_in:g}')
            yield Image.frombytes('RGB',(W,H),raw)
        assert archive.wait()==0


def split_atlas():
    art=HERE/'art'
    props=OPEN(art/'keeper-prop-atlas.png')
    hero=OPEN(art/'keeper-pose-atlas.png')
    x,y=props.size
    hx,hy=hero.size
    inputs=[(props,((0,0,x//2,y//2),(x//2,0,x,y//2),(0,y//2,x//2,y),(x//2,y//2,x,y)),
             ('glove-ready','glove-turn','ball-in','ball-away')),
            (hero,((0,0,hx//2,hy),(hx//2,0,hx,hy)),('keeper-plant','keeper-lunge'))]
    out={}
    for sheet,regions,names in inputs:
        for name,box in zip(names,regions):
            piece=sheet.crop(box)
            assert piece.getchannel('A').getextrema()[0]==0
            out[name]=piece.crop(piece.getbbox())
            out[name].save(art/f'{name}.png')
    return out


def art_frame(index,props):
    q=(index-ART_FIRST)/(ART_END-ART_FIRST-1)
    out=Image.new('RGBA',(W,H))
    keeper=ImageOps.contain(props['keeper-plant' if q<.49 else 'keeper-lunge'],(250,285),LANCZOS)
    out.alpha_composite(keeper,(87+round(133*q),1509-round(32*np.sin(np.pi*q))))
    ball=ImageOps.contain(props['ball-in' if q<.55 else 'ball-away'],(128,96),LANCZOS)
    x=790-round(500*q) if q<.53 else 525+round(528*(q-.53))
    out.alpha_composite(ball,(x,1655-round(103*np.sin(np.pi*q))))
    out.save(HERE/'frames'/f'penalty-{index-ART_FIRST:03d}.png',compress_level=1)
    return out


def actual_portraits():
    h=OPEN(PHOTOS[0]).crop((1425,875,2736,2820))
    k=OPEN(PHOTOS[1])
    return h,k


def poster(props):
    size=2
    canvas=next(native_picture(37.15,1,-127,-13,46)).convert('RGBA').resize((W*size,H*size),LANCZOS)
    shade=Image.new('RGBA',(1,1920))
    shade.putdata([(18,12,53,round(a)) for a in np.interp(np.arange(1920),[0,460,1000,1450,1919],[241,232,210,164,45])])
    canvas.alpha_composite(shade.resize(canvas.size))
    badge=OPEN(REFERENCE['BRAND']).resize((284*size,76*size),LANCZOS)
    canvas.alpha_composite(badge,(57*size,80*size))
    draw=ImageDraw.Draw(canvas)
    DRAW(draw,54*size,222*size,'TWO SAVES.',129*size,GOLD,962*size,8*size,anchor='lm')
    DRAW(draw,54*size,386*size,'“DO WE WIN?”',153*size,WHITE,970*size,7*size,anchor='lm')
    h,k=actual_portraits()
    for picture,x,label in ((h,56,'HANNAH HAMPTON'),(k,551,'CHLOE KELLY')):
        image=ImageOps.fit(picture,(474*size,653*size),LANCZOS,centering=(.5,.20))
        y=491*size
        draw.rectangle(((x-5)*size,y-5*size,x*size+image.width+5*size,y+image.height+5*size),fill=(150,136,246))
        canvas.alpha_composite(image,(x*size,y))
        DRAW(draw,(x+237)*size,1218*size,label,50*size,WHITE,456*size,5*size,italic=False)
    glove=ImageOps.contain(props['glove-ready'],(162*size,155*size),LANCZOS)
    canvas.alpha_composite(glove,(864*size,1368*size))
    DRAW(draw,78*size,1374*size,'ENGLAND 3–1 ON PENALTIES',75*size,(196,188,255),800*size,6*size,anchor='lm')
    DRAW(draw,81*size,1490*size,'WOMEN’S EURO 2025',46*size,WHITE,856*size,5*size,anchor='lm',italic=False)
    DRAW(draw,541*size,1825*size,'LONDON HOMECOMING • 29 JUL 2025',43*size,WHITE,932*size,5*size,italic=False)
    canvas=canvas.convert('RGB')
    canvas.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    canvas.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


def stamp(sec):
    minute,ms=divmod(round(sec*1000),60000)
    second,ms=divmod(ms,1000)
    return f'00:{minute:02}:{second:02},{ms:03}'


def make_captions(timing):
    cues=timing['cues']
    fixed=[]
    for i,cue in enumerate(cues):
        ceiling=cues[i+1]['start'] if i+1<len(cues) else timing['total_frames']/FPS
        fixed.append({**cue,'end':min(ceiling,max(cue['end'],cue['start']+.21))})
    lines='\n\n'.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}" for i,r in enumerate(fixed,1))+'\n'
    (HERE/'032-en-GB.srt').write_text(lines)
    return fixed


def create_cuts(total):
    shots=(
        (35,23.12,-121,-14,44,'First red champions’ bus arrives'),
        (72,25.00,-109,-13,45,'First bus above the crowd as phones rise'),
        (105,27.12,-98,-16,48,'Moving first double-decker and crowd reaction'),
        (139,13.50,83,-25,54,'Nearby fans with England flags on the other side of the sphere'),
        (174,29.25,-90,-14,46,'Champions signage follows fans along the Mall'),
        (211,31.18,-85,-12,44,'Fans follow the first bus in original motion'),
        (253,33.62,-75,-15,47,'The front bus passes flags'),
        (281,18.00,-142,-21,48,'Supporters across the Mall look towards the approaching buses'),
        (316,35.70,-88,-11,52,'Fan perspective follows the bus procession'),
        (360,37.31,-125,-13,44,'The second champions’ bus draws into view'),
        (395,39.62,-118,-12,44,'The second bus draws cheers from the near crowd'),
        (438,41.39,-108,-16,48,'Close crowd-and-bus view from the exact event'),
        (482,44.11,-93,-14,47,'Fans wave as the second bus moves through'),
        (522,60.20,0,-12,53,'Across the live crowd near the source’s original front-facing credit'),
        (562,46.30,-82,-15,47,'The bus progresses along the flag-lined Mall'),
        (607,48.39,-66,-13,49,'The two buses and street spectators'),
        (637,51.00,-56,-14,49,'Live second bus beyond the crowd'),
        (total,53.00,-48,-15,48,'Clean moving bus and supporters at the close'),
    )
    rows=[]
    first=0
    for end,origin,yaw,pitch,hfov,description in shots:
        assert first < end
        rows.append(dict(start_frame=first,end_frame=end,source_id=SOURCE_ID,source_start_seconds=origin,
                         source_end_seconds=round(origin+(end-first)/FPS,7),yaw=yaw,pitch=pitch,hfov=hfov,content=description))
        first=end
    return rows


def main():
    props=split_atlas()
    poster(props)
    timing=json.loads((HERE/'voice-timing.json').read_text())
    total=timing['total_frames']
    cuts=create_cuts(total)
    assert 28*FPS<=total<=36*FPS and (ART_END-ART_FIRST)/total<=.1
    cues=make_captions(timing)
    starts=[cue['start'] for cue in cues]
    face=ImageOps.contain(actual_portraits()[0],(330,386),LANCZOS)
    silent=HERE/'media'/'picture-silent.mp4'
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
         '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',str(silent)]
    with sp.Popen(cmd,stdin=sp.PIPE) as output:
        for cut in cuts:
            first,end=cut['start_frame'],cut['end_frame']
            for i,frame in enumerate(native_picture(cut['source_start_seconds'],end-first,cut['yaw'],cut['pitch'],cut['hfov']),first):
                if ART_FIRST<=i<ART_END:
                    cel=art_frame(i,props)
                    frame.paste(cel,(0,0),cel)
                draw=ImageDraw.Draw(frame)
                if PHOTO_FIRST<=i<PHOTO_END:
                    left=65
                    top=114
                    draw.rectangle((left-4,top-4,left+face.width+4,top+face.height+4),fill=(163,135,255))
                    frame.paste(face,(left,top),face)
                    DRAW(draw,left+face.width//2,530,'HANNAH HAMPTON',38,WHITE,388,5,italic=False)
                if i<45:
                    DRAW(draw,540,1513,'LONDON HOMECOMING • 29 JUL 2025',43,WHITE,982,5,italic=False)
                t=i/FPS
                cue_index=bisect_right(starts,t)-1
                if cue_index>=0 and t<cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    emphasis=token in {'ENGLAND MISSED FIRST.','SAVED TWO.','DO WE WIN?”','3–1','65,000 FANS'}
                    DRAW(draw,524,1338,token,159 if emphasis else 123,GOLD if emphasis else WHITE,956,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait()==0
    mix=runpy.run_path(str(HERE/'mix.py'))['main']
    mix(total/FPS,19.1,16.9)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-ac','2',
            '-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger=dict(fps=FPS,total_frames=total,source_rectangle=CAM,camera_windows=cuts,
                clean_thumbnail_time=(total-12)/FPS,photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'OGL 3.0'},art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,
                'box':ART_BOX,'description':'Original keeper and ball poses below the central parade action.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__=='__main__':
    main()
