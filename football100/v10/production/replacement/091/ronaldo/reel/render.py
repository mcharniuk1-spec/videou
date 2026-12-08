#!/usr/bin/env python3
"""Render the real-first Belém reel from the reviewed local source and illustration layers."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
PRODUCTION = HERE.parents[3]
SOURCE = PARENT / 'media' / 'lusa-belem.webm'
MASTER = HERE / '091-ronaldo-belem-reel.mp4'
GRAPHICS = runpy.run_path(str(PRODUCTION/'173/render.py'))
DRAW = GRAPHICS['centred']
BRAND = GRAPHICS['BRAND']
LONG = runpy.run_path(str(PARENT/'render.py'))
READ_FRAMES = LONG['COMMON']['read_motion']
READ_FRAMES.__globals__['HERE'] = PARENT
POSE = LONG['pose']
FPS, W, H = 24, 1080, 1920
SIZE = W,H
BOX = (0, 610, 1080, 594)
CLIP = {'file': 'media/lusa-belem.webm', 'box': BOX}
ARCHIVE = 'BELÉM · 20 JAN 2014'
ILLUSTRATIONS = {'trophy', 'goal'}


def cuts(q, total):
    assert (q['first'], q['last_exclusive']) == (400, 472) and total > 649
    return [
        (56, 'source', 151.26, None),
        (106, 'source', 3.40, None),
        (125, 'source', 71.48, None),
        (156, 'trophy', None, None),
        (216, 'source', 87.20, ARCHIVE),
        (287, 'source', 6.40, None),
        (348, 'source', 12.60, None),
        (400, 'source', 78.90, None),
        (472, 'quote', q['source_in'], None),
        (519, 'source', 159.0, ARCHIVE),
        (551, 'goal', None, None),
        (622, 'source', 73.06, ARCHIVE),
        (total, 'source', 61.16, None),
    ]


def title_cover():
    s=2
    canvas=ImageOps.fit(Image.open(PARENT/'art'/'stadium.png').convert('RGB'),(W*s,H*s))
    canvas=ImageEnhance.Brightness(canvas).enhance(.47)
    for key, box, placement, size in (
        ('ronaldo', (292,33,547,371), (82,373), (626,769)),
        ('cavaco', (369,30,748,412), (667,599), (349,431)),
    ):
        photo=Image.open(PARENT/'media'/f'{key}.jpg').convert('RGB').crop(box)
        resized=ImageOps.fit(photo,(size[0]*s,size[1]*s),Image.Resampling.LANCZOS,centering=(.5,.15))
        canvas.paste(resized,(placement[0]*s,placement[1]*s))
    d=ImageDraw.Draw(canvas)
    d.rectangle((667*s,599*s,1016*s,1030*s),outline='#a9b5b9',width=3*s)
    DRAW(d,'BELÉM · JANUARY 2014',(540*s,234*s),52*s,outline=3*s,italic=False)
    DRAW(d,'CRISTIANO RONALDO',(271*s,1104*s),30*s,outline=3*s,italic=False)
    DRAW(d,'CAVACO SILVA',(840*s,1068*s),28*s,outline=3*s,italic=False)
    DRAW(d,'2 HONOURS.',(540*s,1302*s),143*s,outline=11*s,limit=945*s)
    DRAW(d,'7 DAYS.',(540*s,1455*s),169*s,fill='#ffdb74',outline=10*s,limit=938*s)
    logo=ImageOps.contain(Image.open(BRAND).convert('RGBA'),(325*s,92*s),Image.Resampling.LANCZOS)
    canvas.paste(logo,((W*s-logo.width)//2,1574*s),logo)
    canvas.resize(SIZE,Image.Resampling.LANCZOS).save(HERE/'poster.png',compress_level=4)
    canvas.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)


def authentic(start,n):
    pad=None
    for pic in READ_FRAMES(CLIP,start,n):
        if pad is None:
            low=ImageOps.fit(pic.convert('RGB'),(135,240),Image.Resampling.BICUBIC)
            pad=ImageEnhance.Brightness(low.filter(ImageFilter.GaussianBlur(12))).enhance(.65)
            pad=pad.resize(SIZE,Image.Resampling.BILINEAR)
        out=pad.copy()
        out.paste(pic,(0,610))
        yield out


@lru_cache(maxsize=2)
def art_ground(kind):
    if kind=='trophy':
        base=ImageOps.fit(Image.open(PARENT/'art'/'stadium.png').convert('RGBA'), SIZE)
        return ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(32))).enhance(.57)
    return ImageEnhance.Brightness(ImageOps.fit(Image.open(PARENT/'art'/'pitch.png').convert('RGBA'),SIZE)).enhance(.78)


def illustration(kind,p):
    im=art_ground(kind).copy()
    if kind=='trophy':
        POSE(im,'golden-ball',round(643+45*p),540,829-17*p)
        scene='TROPHY ILLUSTRATION · 13 JAN 2014'
    else:
        pose='ready' if p<.30 else 'strike' if p<.65 else 'follow'
        POSE(im,pose,628,339+91*p,918)
        k=max(0,min(1,(p-.27)/.65))
        POSE(im,'ball',round(53-10*k),380+529*k,1160-230*k+120*k*k)
        scene='GHANA MATCH · ILLUSTRATION'
    DRAW(ImageDraw.Draw(im),scene,(540,1295),29,outline=3,italic=False)
    return im.convert('RGB')


def text_cues(timing):
    emphases={
        'two': '2 HONOURS', 'seven':'7 DAYS', 'fiftieth':'50TH GOAL', 'world':'WORLD CUP',
        'goal|difference':'GOAL DIFFERENCE', 'out':'OUT.',
    }
    key_words={'cristiano','ronaldo','second','ballon d’or','week','president','medal',
               'neck','reporter','winning','ghana','went','five','portugal'}
    e=[]
    for b in timing['beats']:
        ws=b['words']
        for i,w in enumerate(ws):
            v=w['word'].strip(' ,.!?').lower()
            if b['id']==4:
                e.append((w['start'],w['end'],w['word'].upper(),False))
            elif v=='goal' and i+1<len(ws) and ws[i+1]['word'].lower().rstrip('.')=='difference':
                e.append((w['start'],ws[i+1]['end'],emphases['goal|difference'],False))
            elif v in key_words or v in emphases:
                lasting=ws[i+1]['end'] if v in ('two','seven','fiftieth','world') else w['end']
                tag=emphases.get(v,w['word'].strip(',').upper())
                e.append((w['start'],max(w['start']+.21,lasting),tag,v in ('two','seven','fiftieth')))
    return e


def timecode(t):
    ms=round(t*1000)
    mins,ms=divmod(ms,60000)
    sec,ms=divmod(ms,1000)
    return f'00:{mins:02}:{sec:02},{ms:03}'


def save_captions(timing):
    groups=[]
    for b in timing['beats']:
        size=1 if b['id']==4 else 3
        ws=b['words']
        for i in range(0,len(ws),size):
            current=ws[i:i+size]
            a,z=current[0]['start'],current[-1]['end']
            text=' '.join(x['word'] for x in current).upper()
            groups.append((a,z,text))
    (HERE/'091-en-GB.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(z)}\n{text}\n\n'
                for i,(a,z,text) in enumerate(groups,1)))


def render():
    title_cover()
    timing=json.loads((HERE/'timing.json').read_text())
    q=timing['quote']
    tally=timing['frames']
    pulses=text_cues(timing)
    cue_start=[p[0] for p in pulses]
    silent=HERE/'video-silent.mp4'
    writer=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                             '-s','1080x1920','-r','24','-i','pipe:0','-c:v','libx264','-threads','6',
                             '-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(silent)],
                             stdin=subprocess.PIPE)
    start=0
    edl=[]
    try:
        for end,kind,source_start,label in cuts(q,tally):
            count=end-start
            have_source=source_start is not None
            frames=authentic(source_start,count) if have_source else (illustration(kind,i/count) for i in range(count))
            folder=HERE/'frames'/kind
            if kind in ILLUSTRATIONS:
                folder.mkdir(parents=True,exist_ok=True)
                for stale in folder.glob('*.png'):
                    if stale.stem.isdigit() and int(stale.stem)>=count:
                        stale.unlink()
            for i,im in enumerate(frames,start):
                if kind in ILLUSTRATIONS:
                    im.save(folder/f'{i-start:04d}.png',compress_level=1)
                d=ImageDraw.Draw(im)
                if label is not None:
                    DRAW(d,label,(540,1251),34,outline=3,italic=False)
                t=i/FPS
                cue_index=bisect_right(cue_start,t)-1
                if cue_index>=0:
                    a,z,text,number=pulses[cue_index]
                    if a<=t<z:
                        size=round((.95+.05*min(1,(t-a)*10))* (142 if number else 117))
                        DRAW(d,text,(540,951),size,fill='#ffda75' if number else 'white',outline=8)
                writer.stdin.write(im.tobytes())
            edl.append({'first':start,'end':end,'visual':kind,'source_in':source_start,
                        'source_box':BOX if have_source else None,'label':label})
            start=end
        writer.stdin.close()
        assert writer.wait()==0 and start==tally
    finally:
        if writer.poll() is None:
            writer.terminate()
            writer.wait()
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'mix-dry.wav'),
                    '-map','0:v:0','-map','1:a:0','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=6,aresample=44100',
                    '-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',
                    '-t',str(timing['duration']),str(MASTER)],check=True)
    save_captions(timing)
    (HERE/'edl.json').write_text(json.dumps({'frames':tally,'fps':FPS,'quote':q,'shots':edl},
                                          ensure_ascii=False,indent=2)+'\n')
    print(f'{tally} picture frames ({tally/FPS:.3f}s), {len(edl)} cuts, {len(pulses)} caption pulses')


if __name__=='__main__':
    render()
