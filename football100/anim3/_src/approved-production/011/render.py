from pathlib import Path
import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
W, H = 1080, 1920
FONT = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"
INK = (24, 24, 27)
CREAM = (255, 245, 210)
GOLD = (255, 207, 42)

def load_cover(name):
    im = Image.open(ASSETS / name).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    x, y = (im.width-W)//2, (im.height-H)//2
    return im.crop((x, y, x+W, y+H))

def font(size):
    return ImageFont.truetype(FONT, size)

def text_center(draw, text, y, size, fill=CREAM, stroke=INK, sw=8):
    f = font(size)
    box = draw.textbbox((0, 0), text, font=f, stroke_width=sw)
    x = (W - (box[2]-box[0]))//2
    draw.text((x, y), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)

def label(draw, text, y=1390, size=64):
    f = font(size)
    b = draw.textbbox((0, 0), text, font=f)
    tw = b[2]-b[0]
    x = (W-tw)//2
    draw.rounded_rectangle((x-28,y-14,x+tw+28,y+size+18), radius=18, fill=CREAM, outline=INK, width=7)
    draw.text((x,y), text, font=f, fill=INK)

def frame_camera(base, i, n, zoom=1.0, shake=0.0, pan=(0.0,0.0)):
    t = i / max(1, n-1)
    z = zoom + .025*math.sin(i*.47) + .045*t
    dw, dh = round(W*z), round(H*z)
    im = base.resize((dw,dh), Image.Resampling.LANCZOS)
    # Deterministic subpixel motion prevents held-frame duplicates.
    dx = round((dw-W)/2 + pan[0]*math.sin(i*.21) + shake*math.sin(i*2.3))
    dy = round((dh-H)/2 + pan[1]*math.cos(i*.19) + shake*math.cos(i*2.7))
    canvas = Image.new("RGB", (W,H), (11,24,61))
    canvas.paste(im, (-dx,-dy))
    return canvas

def impact(draw, strength):
    if strength <= 0: return
    cx, cy = 540, 440
    for k in range(12):
        a = k*math.pi/6
        r1, r2 = 125, 205 + 40*strength
        pts = [(cx+math.cos(a)*r1,cy+math.sin(a)*r1),
               (cx+math.cos(a+.07)*r2,cy+math.sin(a+.07)*r2),
               (cx+math.cos(a+.15)*r1,cy+math.sin(a+.15)*r1)]
        draw.polygon(pts, fill=(255,225,98))

def write_frame(im, folder, i):
    out = ROOT / folder / f"f{i+1:04d}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + f".{os.getpid()}.tmp.png")
    im.save(tmp, format="PNG", optimize=False, compress_level=1)
    os.replace(tmp, out)

def render_s01():
    base=load_cover("s01-hook.png"); n=36
    for i in range(n):
        im=frame_camera(base,i,n,zoom=.97,shake=7 if i>29 else 0,pan=(7,4))
        d=ImageDraw.Draw(im)
        if 4 <= i < 34:
            # Question card rises from below, then settles.
            p=min(1,(i-4)/5)
            y=590-round(230*p) + round(10*math.sin((i-9)*.72))
            d.rounded_rectangle((70,y,1010,y+188),radius=38,fill=GOLD,outline=INK,width=12)
            text_center(d,"Staff job for Messi?",y+42,70,fill=CREAM,stroke=INK,sw=7)
            if i>=7: label(d,"Lionel Messi",1375,58)
        if 30 <= i < 35: impact(d,(i-29)/5)
        if i == 35: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s01",i)

def render_s51():
    base=load_cover("s01-hook.png"); n=18
    for i in range(n):
        im=frame_camera(base,i,n,zoom=1.14,shake=18 if 5<=i<14 else 2,pan=(13,8))
        d=ImageDraw.Draw(im)
        if i>=3: label(d,"Lionel Messi",1350,64)
        if i==17: d.rectangle((0,0,W,H),fill=(255,246,222))
        write_frame(im,"s51",i)

def render_s02():
    base=load_cover("s02-comic1.png"); n=48
    for i in range(n):
        im=frame_camera(base,i,n,zoom=.99,shake=7 if i>40 else 1,pan=(11,8))
        d=ImageDraw.Draw(im)
        # successive graphic emphasis follows the clipboard, ball, then whistle twist.
        if 6<=i<20:
            x=795+round(16*math.sin(i*.8)); y=595+round(11*math.cos(i*.7))
            d.ellipse((x-30,y-30,x+30,y+30),outline=GOLD,width=8)
        if 20<=i<32:
            x=230+round(13*math.sin(i*.9)); y=900+round(8*math.cos(i*.8))
            d.ellipse((x-22,y-22,x+22,y+22),outline=(255,255,235),width=7)
        if i>=35: label(d,"Lionel Messi",1380,56)
        if 42<=i<47: impact(d,(i-41)/6)
        if i==47: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s02",i)

def render_s52():
    base=load_cover("s03-news.png"); n=18
    for i in range(n):
        im=frame_camera(base,i,n,zoom=1.01,pan=(7,4))
        d=ImageDraw.Draw(im)
        if 2<=i<16:
            x=-690+round((i-2)*132)
            d.rounded_rectangle((x,800,x+1350,1040),radius=20,fill=(193,39,48),outline=INK,width=9)
            d.rounded_rectangle((x+20,820,x+1310,1020),radius=15,fill=CREAM,outline=INK,width=4)
            f=font(76); d.text((x+74,875),"Retired at 39",font=f,fill=INK)
            bx=x+1180+round(16*math.sin(i*.8))
            d.ellipse((bx,884,bx+86,970),fill=(255,255,255),outline=INK,width=7)
            d.line((bx+43,885,bx+43,970),fill=INK,width=4); d.line((bx,927,bx+86,927),fill=INK,width=4)
        write_frame(im,"s52",i)

def render_s03():
    base=load_cover("s03-news.png"); n=42
    for i in range(n):
        im=frame_camera(base,i,n,zoom=.98,pan=(8,5))
        d=ImageDraw.Draw(im)
        if i>=5:
            d.rounded_rectangle((70,1060,1010,1305),radius=30,fill=(18,48,108),outline=INK,width=9)
            text_center(d,"Retired at 39",1090,66)
            label(d,"Lionel Messi",1370,56)
        # small icon bubbles animate in sequence; no other copy appears.
        for j,(cx,cy) in enumerate(((805,675),(900,720),(835,770))):
            if i>=8+j*5:
                rr=48+round(4*math.sin(i*.8+j))
                d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=(255,222,75),outline=INK,width=6)
                if j==0:
                    d.ellipse((cx-20,cy-20,cx+20,cy+20),outline=INK,width=5)
                elif j==1:
                    d.polygon([(cx,cy-27),(cx+27,cy),(cx,cy+27),(cx-27,cy)],fill=(255,255,235),outline=INK)
                else:
                    d.rectangle((cx-18,cy-22,cx+18,cy+24),fill=(255,255,235),outline=INK,width=4)
        if i==41: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s03",i)

def render_s53():
    base=load_cover("s02-comic1.png"); n=24
    # Crop to the coach expression from the integrated art; only geometric camera framing changes.
    crop=base.crop((470,470,1020,1100)).resize((W,H),Image.Resampling.LANCZOS)
    for i in range(n):
        im=frame_camera(crop,i,n,zoom=1.00,shake=11 if 7<=i<17 else 1,pan=(6,5))
        d=ImageDraw.Draw(im)
        if i>=5:
            d.ellipse((730,450,1000,615),fill=CREAM,outline=INK,width=8)
            d.text((790,490),"OOF",font=font(70),fill=INK)
        if i==23: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s53",i)

def render_s54():
    base=load_cover("s03-news.png"); n=18
    for i in range(n):
        im=frame_camera(base,i,n,zoom=1.00,pan=(8,4),shake=5 if 8<=i<14 else 0)
        d=ImageDraw.Draw(im)
        p=max(0,min(1,(i-3)/3))
        y=670-round(120*p)+round(10*math.sin(i*.9))
        d.rounded_rectangle((95,y,985,y+195),radius=38,fill=GOLD,outline=INK,width=11)
        text_center(d,"Staff job offer",y+48,78,fill=CREAM,stroke=INK,sw=8)
        # A flat whistle badge acts as the sticker's companion icon.
        x=830+round(12*math.sin(i*.8)); cy=965+round(9*math.cos(i*.7))
        d.ellipse((x-48,cy-48,x+48,cy+48),fill=CREAM,outline=INK,width=7)
        d.rounded_rectangle((x-17,cy-11,x+33,cy+12),radius=9,fill=(216,54,44),outline=INK,width=4)
        if i==17: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s54",i)

def render_s55():
    base=load_cover("s02-comic1.png"); n=24
    for i in range(n):
        im=frame_camera(base,i,n,zoom=1.00,shake=2,pan=(9,6))
        d=ImageDraw.Draw(im)
        if i>=4:
            wob=round(9*math.sin(i*.65))
            x0,y0=470+wob,260
            d.ellipse((x0,y0,x0+540,y0+310),fill=CREAM,outline=INK,width=9)
            for j,r in enumerate((17,12,8)):
                cx,cy=480-j*42,620+j*12
                d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=CREAM,outline=INK,width=4)
            f=font(58); bb=d.textbbox((0,0),"Already said no",font=f)
            d.text((x0+(540-(bb[2]-bb[0]))//2,y0+112),"Already said no",font=f,fill=INK)
            # A silent mic icon appears inside the thought bubble.
            d.rounded_rectangle((x0+240,y0+195,x0+285,y0+250),radius=18,fill=(210,57,49),outline=INK,width=4)
            d.line((x0+262,y0+247,x0+262,y0+273),fill=INK,width=5)
            d.line((x0+235,y0+275,x0+290,y0+275),fill=INK,width=5)
        if i==23: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s55",i)

def render_s56():
    base=load_cover("s56-crowd.png"); n=24
    for i in range(n):
        im=frame_camera(base,i,n,zoom=.99,shake=8 if 6<=i<17 else 1,pan=(11,7))
        d=ImageDraw.Draw(im)
        if i>=4:
            d.rounded_rectangle((585,860,1010,1105),radius=24,fill=CREAM,outline=INK,width=8)
            f=font(45)
            for j,line in enumerate(("43 goal","contributions")):
                bb=d.textbbox((0,0),line,font=f)
                d.text((800-(bb[2]-bb[0])//2,905+j*68),line,font=f,fill=INK)
        if i==23: im=Image.new("RGB",(W,H),(255,246,222))
        write_frame(im,"s56",i)

if __name__ == "__main__":
    for fn in (render_s01,render_s51,render_s02,render_s52,render_s03,render_s53,render_s54,render_s55,render_s56): fn()
