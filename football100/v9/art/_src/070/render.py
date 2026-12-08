"""V9 070. Composite reference-based illustrated cels against production backgrounds."""
import json
import math
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC = Path(__file__).parent
ART = SRC.parents[1] / '070'
PROJECT = SRC.parents[3]
PIL = Image.Resampling.BICUBIC
SIZE = 1080, 1920
SAFE = {'s1k1','s1k2','s1k3','s2k1','s7k2','s7k3'}
STAGES = {
    's1k1': ('pitch', 674), 's1k2': ('pitch', 751), 's1k3': ('pitch', 744),
    's2k1': ('interview-clean', 740), 's2k2': ('interview-clean', 715), 's2k3': ('interview-clean', 781),
    's3k1': ('interview-clean', 845), 's3k2': ('board', 652), 's3k3': ('pitch', 749),
    's4k1': ('mud', 652), 's4k2': ('europe', 815), 's4k3': ('terrace', 862),
    's4k4': ('terrace', 846), 's5k1': ('interview-clean', 820), 's5k2': ('pitch', 813),
    's5k3': ('goal', 825), 's6k1': ('pitch', 759), 's6k2': ('goal', 812),
    's6k3': ('interview-clean', 837), 's7k1': ('office', 815), 's7k2': ('office', 661),
    's7k3': ('pitch', 750)
}
FIVE = {'s1k1','s2k2','s3k1','s3k2','s3k3','s4k1','s4k2','s5k2','s5k3','s7k3'}
WIDE = {'s1k1','s2k2','s3k3','s4k2','s4k4','s5k2','s5k3','s6k1','s7k3'}
BALL_MOTION = {'s1k1','s4k2','s5k2','s5k3','s6k1'}


def open_image(path):
    return Image.open(path).convert('RGBA')


def trimmed(im):
    return im.crop(im.getchannel('A').getbbox())


def sprites(sid, src):
    count = 5 if sid in FIVE else 4
    override = src / 'cuts.json'
    boxes = json.loads(override.read_text()) if override.exists() else None
    sheet = open_image(src / 'poses.png')
    if boxes:
        crops = [sheet.crop(tuple(box)) for box in boxes]
    else:
        alpha = np.asarray(sheet.getchannel('A'))
        coverage = np.count_nonzero(alpha > 225, axis=0)
        edges = [0]
        for i in range(1, count):
            x = round(sheet.width * i / count)
            d = round(sheet.width/count*.18)
            edges.append(min(range(x-d,x+d),key=lambda xx:(coverage[xx], abs(x-xx))))
        edges.append(sheet.width)
        crops = [sheet.crop((left+3, 0, right-3, sheet.height)) for left,right in zip(edges, edges[1:])]
    for c in crops:
        mask = c.getchannel('A').point(lambda a: round(max(0,a-211)*255/44))
        c.putalpha(mask)
        yield trimmed(c)


def text_layer(text):
    font = '/System/Library/Fonts/Supplemental/Impact.ttf'
    size = 100
    ff = ImageFont.truetype(font,size)
    while ff.getlength(text)>850:
        size -= 2
        ff = ff.font_variant(size=size)
    out = Image.new('RGBA',(900,126))
    ImageDraw.Draw(out).text((450,63),text,anchor='mm',font=ff,fill='#fff0c1',
                             stroke_width=5,stroke_fill='#1a1824')
    return out


def moving_cel(c, h, t, direction, width_limit):
    scale = min(h/c.height, width_limit/c.width)
    w, hh = round(c.width*scale), round(c.height*scale)
    result = c.resize((w, hh), Image.Resampling.LANCZOS)
    shift = direction * (t-.5)*8
    # Bend the upper silhouette in 12 horizontal meshes around a planted lower edge.
    bg = Image.new('RGBA',(w+24,hh))
    bg.alpha_composite(result,(12,0))
    ww = bg.width
    parts=[]
    for i in range(12):
        y0,y1=round(hh*i/12),round(hh*(i+1)/12)
        x0=shift*(1-y0/hh)**2
        x1=shift*(1-y1/hh)**2
        parts.append(((0,y0,ww,y1), (-x0,y0,-x1,y1,ww-x1,y1,ww-x0,y0)))
    return bg.transform(bg.size, Image.Transform.MESH, parts, PIL)


def swipe(im, shift):
    w,h=im.size
    sign=shift>0
    dx=abs(shift)
    window=Image.new('RGBA',(w+dx,h))
    side = im.crop((0 if sign else w-dx,0,dx if sign else w,h)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    window.alpha_composite(side, (0 if sign else w,0))
    window.alpha_composite(im,(dx if sign else 0,0))
    return window.crop((0 if sign else dx,0,w if sign else w+dx,h))


def goal_pulse(plate, f, onset):
    # Deform only the near goal-mouth margin after the ball hits.
    if f<onset or f-onset>14:
        return plate.copy()
    w,h=plate.size
    amp=17*math.sin((f-onset)*.75)*math.exp(-(f-onset)/6)
    y0,y1=530,1460
    side=plate.crop((0,y0,330,y1))
    sh=side.height
    mesh=[]
    for i in range(16):
        lo,hi=round(i*sh/16),round((i+1)*sh/16)
        a,b=amp*math.sin(math.pi*lo/sh),amp*math.sin(math.pi*hi/sh)
        mesh.append(((0,lo,330,hi),(0,lo+a,0,hi+b,330,hi,330,lo)))
    out=plate.copy()
    out.paste(side.transform(side.size,Image.Transform.MESH,mesh,PIL),(0,y0))
    return out


def beats_to_starts(beats, count, n):
    starts = [int(x)-1 for x in beats][:count]
    while len(starts) < count:
        bounds=starts+[n]
        a,b=max(zip(bounds,bounds[1:]),key=lambda row:row[1]-row[0])
        starts.append((a+b)//2)
        starts.sort()
    return starts


def render(sid, n, txt, beats):
    stage, h = STAGES[sid]
    folder=SRC/sid
    plate=ImageOps.fit(open_image(SRC/f'{stage}.png'), SIZE, Image.Resampling.LANCZOS)
    frames=list(sprites(sid,folder))
    if any(im.width < 10 or im.height < 10 for im in frames):
        raise ValueError(f'{sid}: missing artwork inside a cel')
    label=text_layer(txt) if txt and txt!='(none)' else None
    dest=folder/'review-frames'
    dest.mkdir(exist_ok=True)
    ball=None
    wipe_clock=None
    match_clock=None
    balloon=None
    if sid=='s3k3':
        balloon=trimmed(open_image(SRC/'balloon.png'))
        balloon.thumbnail((160,235))
    if sid in {'s6k3','s7k1'}:
        match_clock=list(sprites('s3k2', SRC/'s3k2'))[0]
        height=round(match_clock.height*570/match_clock.width)
        match_clock=match_clock.resize((570,height),PIL)
    if sid in BALL_MOTION | {'s1k3','s2k1'}:
        ball=trimmed(open_image(SRC.parent/'079/s1k2/ball.png'))
    if sid in {'s3k3','s4k1'}:
        wipe_clock=trimmed(open_image(SRC/'alarm.png'))
    starts=beats_to_starts(beats,len(frames),n)
    for f in range(n):
        key=sum(f>=a for a in starts)-1
        end=starts[key+1] if key+1<len(starts) else n
        t=(f-starts[key])/(end-starts[key])
        travel=36 if sid in WIDE else 12
        run=(f/(n-1)-.5)
        direction=-1 if sid in {'s2k2','s4k3','s5k2','s6k2'} else 1
        height=round(h*(.97+.052*t))
        c=moving_cel(frames[key],height,t,direction,970)
        im=goal_pulse(plate,f,round(n*.61)) if sid in {'s5k3','s6k2'} else plate.copy()
        cx=round(540 + direction*(travel*run + 16*(t-.5)))
        cy=round(1410 - c.height - 17*math.sin(math.pi*t) + 10*t)
        if sid in {'s2k3','s3k2','s4k1','s7k2'}:
            cy -= 30
        if sid in {'s2k2','s5k3'}:
            cy += round(215*run)
        im.alpha_composite(c,(cx-c.width//2,cy))
        if balloon is not None and 10 <= f < n-6:
            px=round(-45+21*(f-10))
            py=round(640-2.8*(f-10)+9*math.sin(f*.4))
            im.alpha_composite(balloon.rotate(5*math.sin(f*.17),PIL),(px,py))
        if match_clock is not None and (f>=n-6 if sid=='s6k3' else f<6):
            i=f-n+6 if sid=='s6k3' else f+6
            im=plate.copy()
            im.alpha_composite(match_clock,(255+i*2,1004+(i-5)**2//6))
        if f >= 3 and label:
            label_y=620 if sid in SAFE else 500
            im.alpha_composite(label,(90,label_y))
        if ball is not None and sid in BALL_MOTION:
            z=f/(n-1)
            if sid == 's4k2':
                px=round(865-750*z if z < .5 else 490-690*(z-.5))
                py=round(1250-380*math.sin(math.pi*z)+100*z)
            elif sid == 's5k2':
                px=round(245+690*z)
                py=round(1340-490*math.sin(math.pi*z))
            elif sid == 's5k3':
                px=round(410+450*max(0,(z-.36)/.64))
                py=round(780+520*min(1,z/.36)-650*max(0,(z-.36)/.64))
            else:
                px,py=round(96+825*z),round(1410-30*z)
            im.alpha_composite(ball.resize((82,82)).rotate(-f*13,PIL),(px,py))
        if ball is not None and sid in {'s1k3','s2k1'} and (f>=n-6 if sid=='s1k3' else f<6):
            i=f-n+6 if sid=='s1k3' else f+6
            growth=(130,228,410,710,1140,1540,1540,1140,710,410,228,130)
            k=growth[i]
            im.alpha_composite(ball.resize((k,k)).rotate(i*18,PIL),(915-i*62-k//2,1050-k//2))
        if sid in {'s2k3','s3k1','s5k3','s6k1'} and (f>=n-6 if sid in {'s2k3','s5k3'} else f<6):
            i=f-n+7 if sid in {'s2k3','s5k3'} else 6-f
            im=swipe(im,(1 if sid in {'s2k3','s3k1'} else -1)*6*i*i)
        if wipe_clock is not None and (f>=n-6 if sid=='s3k3' else f<6):
            i=f-n+6 if sid=='s3k3' else f+6
            k=round(1000*wipe_clock.height/wipe_clock.width)
            im.alpha_composite(wipe_clock.resize((1000,k),PIL),(-970+i*182,875-k//2))
        if sid in {'s4k4','s5k1'} and (f>=n-6 if sid=='s4k4' else f<6):
            i=f-n+7 if sid=='s4k4' else 6-f
            w,hh=round(1080/(1+i*.11)),round(1920/(1+i*.11))
            im=im.crop((540-w//2,1040-hh//2,540+w//2,1040+hh//2)).resize(SIZE,PIL)
        im.convert('RGB').save(dest/f'f{f+1:04d}.png',compress_level=2)


if __name__=='__main__':
    brief=(PROJECT/'v9/codex/070.md').read_text()
    for part in re.split(r'(?m)^### ',brief)[1:]:
        data=re.match(r'(s\dk\d): (\d+) frames',part)
        if not data:
            continue
        sid,count=data.group(1),int(data.group(2))
        if sid not in sys.argv[1:]:
            continue
        caption=re.search(r'(?m)^- On-screen text: (.*)$',part).group(1)
        beat_line=re.search(r'(?m)^- Beats inside the shot at frames: ([0-9, ]+)',part).group(1)
        beats=[int(x) for x in re.findall(r'\d+',beat_line)]
        render(sid,count,caption,beats)
