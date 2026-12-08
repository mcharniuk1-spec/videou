#!/usr/bin/env python3
"""Assemble the motion-led Carli Lloyd reel with two White House quotes."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image,ImageDraw,ImageOps

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
LIB=runpy.run_path(str(PARENT/'render.py'))
DRAW=LIB['line']
SOURCE=LIB['SOURCE']
MASTER=HERE/'178-carli-lloyd-motion-first.mp4'
FPS=24
W,H=1080,1920
CAMERA=(0,602,1080,608)
TITLE_DATE='WHITE HOUSE · 27 OCT 2015'


def shots(timing):
    a,b=timing['aside'],timing['payoff']
    assert (a['first'],a['end'],b['first'],b['end'])==(300,384,536,785)
    return [
        (61,'motion',434.62,TITLE_DATE),
        (124,'motion',669.55,None),
        (179,'motion',396.30,None),
        (228,'motion',214.50,None),
        (263,'motion',404.40,None),
        (300,'halfway',None,None),
        (364,'aside',a['source_in'],None),
        (384,'aside_ball',a['source_in']+(364-a['first'])/FPS,None),
        (441,'motion',686.48,TITLE_DATE),
        (459,'score_photo',None,None),
        (489,'motion',421.20,None),
        (536,'motion',449.62,None),
        (785,'payoff',b['source_in'],None),
    ]


def camera(source_at,n):
    x,y,width,height=CAMERA
    reader=LIB['archive_reader'](source_at,n)
    blur=None
    take=width*height*3
    for _ in range(n):
        pixels=reader.stdout.read(take)
        assert len(pixels)==take
        panel=Image.frombytes('RGB',(width,height),pixels)
        if blur is None:
            blur=LIB['backdrop'](panel)
        frame=blur.copy()
        frame.paste(panel,(x,y))
        yield frame
    reader.stdout.close()
    assert reader.wait()==0


def match_cutaway(p):
    frame=LIB['art_motion']('halfway',p)
    frame.paste(frame.crop((0,1560,W,1600)).resize((W,110)),(0,1700))
    DRAW(ImageDraw.Draw(frame),540,1319,'5 JUL 2015 · ILLUSTRATION',34,max_width=960,stroke=3,italic=False)
    return frame


def bounce(frame,progress):
    d=ImageDraw.Draw(frame)
    d.arc((680,1365,804,1418),start=6,end=350,fill='#ff9861',width=11)
    d.line([(698,1404),(720,1457),(775,1457),(791,1404)],fill='#fff0c1',width=4)
    d.line([(718,1409),(768,1457),(789,1410),(732,1457)],fill='#fff0c1',width=3)
    x=382+369*min(1,progress*1.14)
    y=1453-840*progress+855*progress**2
    LIB['place'](frame,'ball',x,y,64)


def spoken(timing):
    pulses=[]
    values={'three':'3 BY 16′','five-two':'5–2','house':'WHITE HOUSE','world':'WORLD CUP',
            'free':'FREE KICK','president':'PRESIDENT','two-pointer':'TWO-POINTER.',
            'wikipedia':'WIKIPEDIA','halfway':'HALFWAY.'}
    for section in timing['beats']:
        terms=section['words']
        skip_until=0
        for i,term in enumerate(terms):
            if i<skip_until:
                continue
            word=term['word'].strip(' ,.!?').lower()
            if word in ('by','do','i','at','did','was','so','to','the','a','from','of','had','her','that','that’s','and','on','about'):
                continue
            last=i
            name=term['word'].strip(' ,').upper()
            if word in values:
                name=values[word]
            if word=='three':
                last=i+3
            if word in ('world','free'):
                last=i+1
            if word=='carli' and i+1<len(terms) and terms[i+1]['word'].lower().rstrip('.')=='lloyd':
                name='CARLI LLOYD'
                last=i+1
            if word=='white' and i+1<len(terms) and terms[i+1]['word'].lower().rstrip('.')=='house':
                name='WHITE HOUSE'
                last=i+1
            skip_until=last+1
            t,z=term['start'],terms[last]['end']
            accent=word in {'three','five-two','two-pointer','president'}
            pulses.append((t,max(z,t+.18),name,accent))
    return pulses


def captions(timing):
    groups=[]
    for section in timing['beats']:
        terms=section['words']
        for i in range(0,len(terms),2):
            group=terms[i:i+2]
            groups.append((group[0]['start'],group[-1]['end'],' '.join(x['word'] for x in group).upper()))
    stamp=LIB['stamp']
    (HERE/'178-en-GB.srt').write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{txt}\n\n'
                      for i,(a,b,txt) in enumerate(groups,1)))


def main():
    timing=json.loads((HERE/'timing.json').read_text())
    titles=spoken(timing)
    starts=[title[0] for title in titles]
    silent=HERE/'video-silent.mp4'
    command=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s','1080x1920','-r','24','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
             '-threads','5',str(silent)]
    folder=HERE/'frames'/'halfway'
    folder.mkdir(parents=True,exist_ok=True)
    overlay=HERE/'frames'/'ball-overlay'
    overlay.mkdir(parents=True,exist_ok=True)
    editor=sp.Popen(command,stdin=sp.PIPE)
    timeline=[]
    first=0
    try:
        for end,kind,source_at,label in shots(timing):
            n=end-first
            if source_at is not None:
                stream=camera(source_at,n)
            elif kind=='score_photo':
                photo=LIB['photo_view']('uswnt-cup-2015.jpg','lloyd',0)
                stream=(photo.copy() for _ in range(n))
            else:
                stream=(match_cutaway(i/n) for i in range(n))
            for i,frame in enumerate(stream,first):
                if kind=='halfway':
                    frame.save(folder/f'{i-first:04d}.png',compress_level=1)
                if kind=='aside_ball':
                    overlay_frame=Image.new('RGBA',(W,H))
                    bounce(overlay_frame,(i-first)/n)
                    overlay_frame.save(overlay/f'{i-first:04d}.png',compress_level=1)
                    frame.paste(overlay_frame,(0,0),overlay_frame)
                d=ImageDraw.Draw(frame)
                if kind=='score_photo':
                    DRAW(d,540,1254,'WORLD CUP FINAL · 5 JUL 2015',34,max_width=960,stroke=4,italic=False)
                if label and i-first<48:
                    DRAW(d,540,1254,label,37,max_width=960,stroke=4,italic=False)
                t=i/FPS
                j=bisect_right(starts,t)-1
                if j>=0:
                    a,b,text,colour=titles[j]
                    if a<=t<b and (text!='5–2' or kind=='score_photo'):
                        DRAW(d,540,952,text,143 if colour else 126,colour=LIB['GOLD'] if colour else LIB['WHITE'],
                             max_width=936,stroke=12)
                editor.stdin.write(frame.tobytes())
            timeline.append({'first':first,'end':end,'type':kind,'source_in':source_at,
                             'source_out':None if source_at is None else source_at+n/FPS,
                             'source_rectangle':None if source_at is None else CAMERA,'context':label})
            first=end
        editor.stdin.close()
        assert editor.wait()==0 and first==timing['frames']
    finally:
        if editor.poll() is None:
            editor.terminate()
            editor.wait()
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'mix-dry.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=6,aresample=44100',
            '-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',
            '-t',str(timing['duration']),str(MASTER)],check=True)
    captions(timing)
    (HERE/'edl.json').write_text(json.dumps({'frames':timing['frames'],'fps':FPS,'aside':timing['aside'],
                                           'payoff':timing['payoff'],'shots':timeline},ensure_ascii=False,indent=2)+'\n')
    for scale,name in ((1,'poster.jpg'),(2,'poster-4k.jpg')):
        LIB['poster'](scale).save(HERE/name,quality=95,subsampling=0)


if __name__=='__main__':
    main()
