#!/usr/bin/env python3
"""Build the real-first Ronaldo reel with the complete LUSA picture and a brief original scale gag."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image,ImageDraw,ImageEnhance,ImageOps

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
PRODUCTION=HERE.parents[1]
REFERENCE=runpy.run_path(str(PRODUCTION/'178'/'render.py'))
DRAW=REFERENCE['line']
SOURCE=PARENT/'media'/'lusa-20230322-original.webm'
BRAND=REFERENCE['BRAND']
MASTER=HERE/'155-ronaldo-cap197-motion-first.mp4'
FPS=24
W,H=1080,1920
CAMERA=(0,602,1080,608)
PRESS='PRESS CONFERENCE · 22 MAR 2023'
TRAINING='TRAINING · 22 MAR 2023'


def shots(timing):
    assert 688 < timing['frames'] <= 864 and timing['quote']['end']==117
    return [
        (84,'quote',timing['quote']['source_in'],PRESS),
        (117,'quote_overlay',timing['quote']['source_in']+84/FPS,None),
        (177,'press',120.55,None),
        (238,'training',35.91,TRAINING),
        (288,'training',9.50,None),
        (343,'training',65.90,None),
        (404,'training',13.5,None),
        (465,'training',110.20,TRAINING),
        (525,'training',19.0,None),
        (576,'training',50.4,None),
        (630,'press',124.1,PRESS),
        (688,'training',101.55,TRAINING),
        (timing['frames'],'training',73.95,TRAINING),
    ]


def camera(source_in,n):
    x,y,width,height=CAMERA
    reader=sp.Popen(['ffmpeg','-v','error','-ss',str(source_in),'-i',str(SOURCE),'-an',
                     '-vf',f'fps=24,scale={width}:{height}:flags=lanczos','-frames:v',str(n),
                     '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    blur=None
    take=width*height*3
    for _ in range(n):
        pixels=reader.stdout.read(take)
        assert len(pixels)==take
        panel=Image.frombytes('RGB',(width,height),pixels)
        if blur is None:
            blur=REFERENCE['backdrop'](panel)
        frame=blur.copy()
        frame.paste(panel,(x,y))
        yield frame
    reader.stdout.close()
    assert reader.wait()==0


@lru_cache(maxsize=2)
def sprite(name,height):
    with Image.open(PARENT/'art'/'cels'/f'{name}.png') as src:
        return src.convert('RGBA').resize((round(height*src.width/src.height),height),Image.Resampling.LANCZOS)


def scales(canvas,progress):
    d=ImageDraw.Draw(canvas)
    h=round(-22+67*progress)
    a,b=1407-h,1407+h
    ink='#ffdf86'
    d.polygon(((540,1407),(506,1515),(574,1515)),fill='#19302d',outline=ink,width=5)
    d.line(((373,a),(706,b)),fill=ink,width=7)
    for x,y,name in ((373,a,'mic'),(706,b,'ball')):
        d.line((x,y,x,y+34),fill=ink,width=4)
        d.arc((x-92,y+24,x+92,y+57),start=4,end=178,fill=ink,width=5)
        prop=sprite(name,72)
        canvas.paste(prop,(x-prop.width//2,y-46),prop)


def poster():
    scale=2
    sz=(W*scale,H*scale)
    background=ImageOps.fit(Image.open(PARENT/'art'/'portugal-stadium.png').convert('RGB'),sz)
    background=ImageEnhance.Brightness(background).enhance(.58)
    photo=PARENT/'media'
    main=Image.open(photo/'lusa-20230322-still.png').convert('RGB').crop((573,25,1420,918))
    main=ImageOps.fit(main,(662*scale,805*scale),centering=(.5,.15))
    companion=Image.open(photo/'martinez-20260331.jpg').convert('RGB').crop((350,100,3100,3800))
    companion=ImageOps.fit(companion,(352*scale,475*scale),centering=(.5,.20))
    background.paste(main,(71*scale,358*scale))
    background.paste(companion,(664*scale,609*scale))
    d=ImageDraw.Draw(background)
    d.rectangle((664*scale,609*scale,1015*scale,1083*scale),outline='#a5d0c0',width=4*scale)
    DRAW(d,540*scale,232*scale,'PORTUGAL · MARCH 2023',55*scale,stroke=4*scale,max_width=960*scale,italic=False)
    DRAW(d,274*scale,1116*scale,'RONALDO · 22 MAR 2023',27*scale,stroke=3*scale,max_width=620*scale,italic=False)
    DRAW(d,840*scale,1127*scale,'MARTÍNEZ · 2026',27*scale,stroke=3*scale,max_width=325*scale,italic=False)
    DRAW(d,540*scale,1305*scale,'QUITTING?',155*scale,stroke=10*scale,max_width=950*scale)
    DRAW(d,540*scale,1450*scale,'THEN CAP 197.',128*scale,colour='#ffdf86',stroke=10*scale,max_width=950*scale)
    icon=ImageOps.contain(Image.open(BRAND).convert('RGBA'),(322*scale,86*scale))
    background.paste(icon,((W*scale-icon.width)//2,1587*scale),icon)
    background.resize((W,H),Image.Resampling.LANCZOS).save(HERE/'poster.png',compress_level=4)
    background.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)


def punch(timing):
    out=[]
    important={'portugal','morocco','ronaldo','quitting','family','coach','martínez','wanted',
               'day','started','liechtenstein','record','penalty','kick','win'}
    for beat in timing['beats']:
        terms=beat['words']
        for i,term in enumerate(terms):
            word=term['word'].strip(' ,.!?').lower()
            t,z=term['start'],term['end']
            name=term['word'].strip(' ,').upper()
            emph=False
            if beat['id']==0:
                pass
            elif word=='hundred':
                name,z,emph='197TH CAP',terms[i+3]['end'],True
            elif word=='four-nil':
                name,z,emph='4–0',terms[i+1]['end'],True
            elif word=='free':
                name,z='FREE KICK',terms[i+1]['end']
            elif word=='kick':
                continue
            elif word not in important:
                continue
            out.append((t,max(z,t+.18),name,emph))
    return out


def captions(timing):
    groups=[]
    for beat in timing['beats']:
        terms=beat['words']
        n=1 if beat['id']==0 else 3
        for i in range(0,len(terms),n):
            group=terms[i:i+n]
            groups.append((group[0]['start'],group[-1]['end'],' '.join(x['word'] for x in group).upper()))
    stamp=REFERENCE['stamp']
    (HERE/'155-en-GB.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{txt}\n\n'
                      for i,(a,b,txt) in enumerate(groups,1)))


def main():
    timing=json.loads((HERE/'timing.json').read_text())
    cues=punch(timing)
    starts=[cue[0] for cue in cues]
    silent=HERE/'video-silent.mp4'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s','1080x1920','-r','24','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
         '-threads','5',str(silent)]
    overlay=HERE/'frames'/'scales'
    overlay.mkdir(parents=True,exist_ok=True)
    writer=sp.Popen(cmd,stdin=sp.PIPE)
    timeline=[]
    first=0
    try:
        for end,kind,source_in,context in shots(timing):
            n=end-first
            for i,im in enumerate(camera(source_in,n),first):
                if kind=='quote_overlay':
                    node=Image.new('RGBA',(W,H))
                    scales(node,(i-first)/n)
                    node.save(overlay/f'{i-first:04d}.png',compress_level=1)
                    im.paste(node,(0,0),node)
                d=ImageDraw.Draw(im)
                if context and i-first<42:
                    DRAW(d,540,1254,context,36,max_width=950,stroke=4,italic=False)
                t=i/FPS
                j=bisect_right(starts,t)-1
                if j>=0:
                    a,b,text,colour=cues[j]
                    if a<=t<b:
                        DRAW(d,540,934,text,149 if colour else 126,colour=REFERENCE['GOLD'] if colour else REFERENCE['WHITE'],
                             max_width=936,stroke=12)
                writer.stdin.write(im.tobytes())
            timeline.append({'first':first,'end':end,'type':kind,'source_in':source_in,'source_out':source_in+n/FPS,
                             'source_rectangle':CAMERA,'context':context})
            first=end
        writer.stdin.close()
        assert writer.wait()==0 and first==timing['frames']
    finally:
        if writer.poll() is None:
            writer.terminate()
            writer.wait()
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'mix-dry.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=6,aresample=44100',
            '-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',
            '-t',str(timing['duration']),str(MASTER)],check=True)
    captions(timing)
    (HERE/'edl.json').write_text(json.dumps({'frames':timing['frames'],'fps':FPS,'quote':timing['quote'],
                                           'shots':timeline},ensure_ascii=False,indent=2)+'\n')
    poster()


if __name__=='__main__':
    main()
