"""Render exact Aldershot Shots TV match pictures with source marks retained."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
PRODUCTION=HERE.parents[1]
REFERENCE=runpy.run_path(str(PRODUCTION/'178'/'render.py'))
DRAW,OPEN=REFERENCE['line'],REFERENCE['opened']
W,H,FPS=1080,1920,24
CAM=(0,602,1080,608)
SOURCE=HERE/'media'/'aldershot-shots-tv-original.mp4'
SOURCE_ID='qr271UQTwhM'
MASTER=HERE/'077-wrexham-last-corner.mp4'
LANCZOS=Image.Resampling.LANCZOS
WHITE,GOLD,SKY=REFERENCE['WHITE'],(255,201,97),(133,220,246)
ART_FIRST,ART_END=438,462
ART_BOX=(174,1498,924,1810)


def native_picture(source_in,count):
    cmd=['ffmpeg','-v','error','-threads','4','-ss',str(source_in),'-i',str(SOURCE),'-an',
         '-vf',f'fps={FPS},scale={CAM[2]}:{CAM[3]}:flags=lanczos','-frames:v',str(count),
         '-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    width,height=CAM[2:]
    stride=width*height*3
    with sp.Popen(cmd,stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw=archive.stdout.read(stride)
            if len(raw)!=stride:
                raise RuntimeError(f'Source ended at {source_in:g}')
            yield Image.frombytes('RGB',(width,height),raw)
        assert archive.wait()==0


def decorate(native):
    background=ImageOps.fit(native,(216,384),Image.Resampling.BICUBIC,centering=(.5,.51))
    background=background.filter(ImageFilter.GaussianBlur(radius=10)).resize((W,H),Image.Resampling.BICUBIC)
    background=Image.blend(background,Image.new('RGB',(W,H),(9,17,31)),.61)
    background.paste(native,CAM[:2])
    return background


def still(at,name):
    path=HERE/'media'/name
    sp.run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(SOURCE),'-frames:v','1','-q:v','2',str(path)],check=True)
    return OPEN(path)


def split_atlas():
    art=HERE/'art'
    props=OPEN(art/'corner-prop-atlas.png')
    hero=OPEN(art/'number-18-atlas.png')
    x,y=props.size
    hx,hy=hero.size
    inputs=[(props,((0,0,x//2,y//2),(x//2,0,x,y//2),(0,y//2,x//2,y),(x//2,y//2,x,y)),
             ('corner-flag','ball-travel','ball-turn','corner-arc')),
            (hero,((0,0,hx//2,hy),(hx//2,0,hx,hy)),('number18-rise','number18-follow'))]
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
    hero=ImageOps.contain(props['number18-rise' if q<.55 else 'number18-follow'],(165,250),LANCZOS)
    out.alpha_composite(hero,(717+round(22*q),1555-round(43*np.sin(np.pi*q))))
    flag=ImageOps.contain(props['corner-flag'],(75,150),LANCZOS)
    out.alpha_composite(flag,(180,1618))
    ball=ImageOps.contain(props['ball-travel' if q<.64 else 'ball-turn'],(130,100),LANCZOS)
    out.alpha_composite(ball,(274+round(410*q),1652-round(109*np.sin(np.pi*q))))
    out.save(HERE/'frames'/f'corner-{index-ART_FIRST:03d}.png',compress_level=1)
    return out


def poster(props):
    unit=2
    mullin=still(54.65,'paul-mullin-exact.jpg')
    dalby=still(590.53,'sam-dalby-exact.jpg')
    pitch=still(584.48,'winning-corner-exact.jpg')
    canvas=ImageOps.fit(pitch.crop((160,180,1850,1080)),(W*unit,H*unit),LANCZOS,centering=(.65,.45))
    canvas=Image.blend(canvas,Image.new('RGBA',canvas.size,(12,20,43,255)),.72)
    badge=OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    canvas.alpha_composite(badge,(57*unit,82*unit))
    draw=ImageDraw.Draw(canvas)
    DRAW(draw,54*unit,245*unit,'WREXHAM LOST A 3–1 LEAD.',90*unit,WHITE,970*unit,7*unit,anchor='lm')
    DRAW(draw,54*unit,409*unit,'96TH MINUTE.',179*unit,GOLD,970*unit,8*unit,anchor='lm')
    images=((mullin.crop((796,74,1300,780)),(56,499),(415,722),'PAUL MULLIN'),
            (dalby.crop((969,174,1596,848)),(498,499),(526,722),'SAM DALBY'))
    for im,(x,y),(w,h),label in images:
        crop=ImageOps.fit(im,(w*unit,h*unit),LANCZOS,centering=(.5,.24))
        draw.rectangle(((x-4)*unit,(y-4)*unit,(x+w+4)*unit,(y+h+4)*unit),fill=(83,153,186))
        canvas.alpha_composite(crop,(x*unit,y*unit))
        DRAW(draw,(x+w//2)*unit,(y+h+68)*unit,label,50*unit,WHITE,w*unit,5*unit)
    draw.rectangle((56*unit,1428*unit,1024*unit,1775*unit),fill=(8,23,43,190))
    flag=ImageOps.contain(props['corner-flag'],(152*unit,214*unit),LANCZOS)
    canvas.alpha_composite(flag,(832*unit,1484*unit))
    DRAW(draw,89*unit,1539*unit,'ALDERSHOT 3–4 WREXHAM',65*unit,SKY,780*unit,5*unit,anchor='lm')
    DRAW(draw,91*unit,1646*unit,'18 FEB 2023  •  NATIONAL LEAGUE',44*unit,WHITE,750*unit,4*unit,anchor='lm',italic=False)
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
    (HERE/'077-en-GB.srt').write_text(lines)
    return fixed


def create_cuts(total):
    shots=(
        (39, 300.64, 'Wrexham celebrate the 3–1 lead, full original scoreboard'),
        (112, 575.10, 'At 3–3 in stoppage time, Wrexham gathering for the corner'),
        (137, 52.22, 'Actual Paul Mullin and the ball before the first goal'),
        (155, 65.12, 'Paul Mullin’s penalty, actual contact and finish'),
        (176, 218.21, 'Mullin’s second goal and the original 0–2 score change'),
        (209, 323.82, 'Aldershot pulling back to 2–3'),
        (250, 327.85, 'Aldershot reaction to the second of their first-half goals'),
        (297, 530.38, 'Same fixture, late second-half play with Wrexham still 3–2 up'),
        (328, 534.37, 'Touchline angle at the end of regulation'),
        (377, 543.83, 'Aldershot equaliser at 89 minutes from actual club camera'),
        (409, 549.26, 'Aldershot celebrate in front of their fans at 3–3'),
        (548, 580.05, 'Uninterrupted live corner delivery, header and instant reaction'),
        (578, 587.02, 'Wrexham players run into the celebration after Dalby’s winner'),
        (636, 615.30, 'First-party game motion after the winning goal'),
        (total, 589.18, 'Exact clean thumbnail at the front of the Dalby celebration'),
    )
    rows=[]
    first=0
    for end,origin,description in shots:
        assert first < end
        rows.append(dict(start_frame=first,end_frame=end,source_id=SOURCE_ID,source_start_seconds=origin,
                         source_end_seconds=round(origin+(end-first)/FPS,7),content=description))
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
    silent=HERE/'media'/'picture-silent.mp4'
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
         '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',str(silent)]
    with sp.Popen(cmd,stdin=sp.PIPE) as output:
        for cut in cuts:
            first,end=cut['start_frame'],cut['end_frame']
            for i,native in enumerate(native_picture(cut['source_start_seconds'],end-first),first):
                frame=decorate(native)
                if ART_FIRST<=i<ART_END:
                    cel=art_frame(i,props)
                    frame.paste(cel,(0,0),cel)
                t=i/FPS
                cue_index=bisect_right(starts,t)-1
                if cue_index>=0 and t<cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    emphasis=token in {'3–1.','96TH MINUTE.','3–2','3–3.','18.','4–3','SEVEN GOALS.'}
                    DRAW(ImageDraw.Draw(frame),524,1338,token,159 if emphasis else 123,GOLD if emphasis else WHITE,956,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait()==0
    mix=runpy.run_path(str(HERE/'mix.py'))['main']
    mix(total/FPS,22.94,20.55)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-ac','2',
            '-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger=dict(fps=FPS,total_frames=total,source_rectangle=CAM,camera_windows=cuts,
                clean_thumbnail_time=(total-8)/FPS,art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,
                'box':ART_BOX,'description':'Original tactical figure and prop overlay below the intact source frame.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-8)/FPS:.3f}s',flush=True)


if __name__=='__main__':
    main()
