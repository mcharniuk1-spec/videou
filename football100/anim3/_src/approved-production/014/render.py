from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).parent
ASSETS=ROOT/"assets"
W,H=1080,1920
INK=(24,24,27); CREAM=(255,245,210); GOLD=(255,207,42); BLUE=(15,35,92)
FONT="/System/Library/Fonts/Supplemental/Verdana Bold.ttf"

def font(size): return ImageFont.truetype(FONT,size)

def cover(name):
    im=Image.open(ASSETS/name).convert("RGB")
    scale=max(W/im.width,H/im.height)
    im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    x,y=(im.width-W)//2,(im.height-H)//2
    return im.crop((x,y,x+W,y+H))

def camera(base,i,n,zoom=0.05,shake=0):
    t=i/max(1,n-1); z=1+zoom*t+.005*math.sin(i*.47)
    dw,dh=round(W*z),round(H*z)
    im=base.resize((dw,dh),Image.Resampling.LANCZOS)
    dx=round((dw-W)/2 + 3*i + shake*math.sin(i*2.1))
    dy=round((dh-H)/2 + 4*math.sin(i*.19) + shake*math.cos(i*2.7))
    out=Image.new("RGB",(W,H),BLUE); out.paste(im,(-dx,-dy)); return out

def label(draw,text,y=1450,size=62):
    f=font(size); box=draw.textbbox((0,0),text,font=f,stroke_width=0)
    tw=box[2]-box[0]; x=(W-tw)//2
    draw.rounded_rectangle((x-26,y-14,x+tw+26,y+size+19),radius=18,fill=CREAM,outline=INK,width=7)
    draw.text((x,y),text,font=f,fill=INK)

def center(draw,text,y,size,fill=CREAM,stroke=INK,sw=8):
    f=font(size); box=draw.textbbox((0,0),text,font=f,stroke_width=sw)
    x=(W-(box[2]-box[0]))//2
    draw.text((x,y),text,font=f,fill=fill,stroke_width=sw,stroke_fill=stroke)

def save(seq,i,im,n):
    if i==n-1: im=Image.new("RGB",(W,H),(255,246,222))
    path=ROOT/seq/f"f{i+1:04d}.png"; path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path,format="PNG",optimize=False,compress_level=1)

def render(seq,asset,n,mode):
    base=cover(asset)
    for i in range(n):
        im=camera(base,i,n,0.035 if mode in ("ticker","sticker") else 0.055,
                  8 if mode in ("comic","reaction","crowd","poll") and 8<=i<n-5 else 0)
        d=ImageDraw.Draw(im)
        if mode=="hook":
            if i>=5:
                d.rounded_rectangle((70,470,1010,680),radius=34,fill=GOLD,outline=INK,width=10)
                center(d,"Called it 2-2?",525,75)
                d.rounded_rectangle((140,1270,940,1455),radius=30,fill=CREAM,outline=INK,width=9)
                center(d,"Two-one Madrid",1315,65,fill=INK,stroke=CREAM,sw=0)
                label(d,"Luis Figo",1515,48)
        elif mode=="zoom":
            label(d,"Luis Figo",1440,66)
        elif mode=="stats":
            if i>=4: label(d,"Four scorers picked",1410,64)
            for j in range(4):
                if i>=7+j*4:
                    x=175+j*245; y=1030+round(10*math.sin(i*.55+j))
                    d.ellipse((x-44,y-44,x+44,y+44),fill=GOLD,outline=INK,width=6)
                    d.ellipse((x-18,y-18,x+18,y+18),outline=INK,width=5)
        elif mode=="ticker":
            if 2<=i<n-2:
                x=-760+(i-2)*135
                d.rounded_rectangle((x,820,x+1510,1090),radius=25,fill=(192,40,46),outline=INK,width=8)
                d.rounded_rectangle((x+16,836,x+1494,1074),radius=20,fill=CREAM,outline=INK,width=4)
                d.text((x+80,908),"Four scorers picked",font=font(72),fill=INK)
        elif mode=="reaction":
            if i>=4:
                d.ellipse((715,365,1015,555),fill=CREAM,outline=INK,width=8)
                center(d,"OOF",416,74,fill=INK,stroke=CREAM,sw=0)
        elif mode=="comic1":
            if i>=5:
                label(d,"Luis Figo",1350,48)
                label(d,"Two out of four",1430,58)
            if 14<=i<37: d.ellipse((445,630,1020,1070),outline=GOLD,width=9)
        elif mode=="sticker":
            if i>=3:
                y=660-round(95*min(1,(i-3)/5))+round(7*math.sin(i*.75))
                d.rounded_rectangle((85,y,995,y+205),radius=38,fill=GOLD,outline=INK,width=10)
                center(d,"Two-one Madrid",y+48,69)
        elif mode=="news":
            if i>=4:
                label(d,"Luis Figo",1325,48)
                label(d,"Two-one Madrid",1405,62)
                for j in range(3):
                    if i>=8+j*5:
                        x=770+j*70; y=675+round(8*math.sin(i*.7+j))
                        d.ellipse((x-42,y-42,x+42,y+42),fill=GOLD,outline=INK,width=6)
        elif mode=="thought":
            if i>=4:
                wob=round(8*math.sin(i*.65)); x0=370+wob; y0=285
                d.ellipse((x0,y0,x0+610,y0+350),fill=CREAM,outline=INK,width=9)
                for j,r in enumerate((18,12,8)):
                    x=x0-20-j*40; y=650+j*12
                    d.ellipse((x-r,y-r,x+r,y+r),fill=CREAM,outline=INK,width=4)
                # Four scoring markers, with two bright and two dim; no extra words.
                for j in range(4):
                    x=x0+130+j*95; y=y0+185
                    col=GOLD if j<2 else (176,176,176)
                    d.ellipse((x-30,y-30,x+30,y+30),fill=col,outline=INK,width=5)
        elif mode=="comic2":
            if i>=6:
                label(d,"Luis Figo",1335,48)
                label(d,"Could have started",1415,60)
            if 15<=i<44: d.ellipse((350,530,1030,1270),outline=GOLD,width=8)
        elif mode=="crowd":
            if i>=5:
                d.rounded_rectangle((560,890,1025,1115),radius=24,fill=CREAM,outline=INK,width=8)
                center(d,"Could have started",940,42,fill=INK,stroke=CREAM,sw=0)
        elif mode=="comic3":
            if i>=5:
                label(d,"Luis Figo",1325,48)
                label(d,"Ballon d'Or 2000",1405,58)
            if 15<=i<45: d.ellipse((250,430,990,1260),outline=GOLD,width=8)
        elif mode=="poll":
            if i>=4:
                d.rounded_rectangle((90,365,990,590),radius=30,fill=CREAM,outline=INK,width=8)
                center(d,"Football or forecasts?",421,57,fill=INK,stroke=CREAM,sw=0)
                for j,(t,col) in enumerate((("Football",(236,70,57)),("Forecasts",GOLD))):
                    x=95+j*460
                    d.rounded_rectangle((x,735,x+430,925),radius=25,fill=col,outline=INK,width=8)
                    f=font(55); box=d.textbbox((0,0),t,font=f); tw=box[2]-box[0]
                    d.text((x+(430-tw)//2,800),t,font=f,fill=INK)
                    d.rounded_rectangle((x+25,1050,x+405,1110),radius=18,fill=CREAM,outline=INK,width=5)
                    d.rounded_rectangle((x+30,1055,x+55+round(320*min(1,max(0,(i-4)/25))),1105),radius=15,fill=col)
        elif mode=="interview":
            if i>=4:
                d.rounded_rectangle((60,365,500,520),radius=22,fill=GOLD,outline=INK,width=7)
                f=font(43); d.text((94,415),"REPORTER ASKS",font=f,fill=INK)
                d.ellipse((600,410,1010,680),fill=CREAM,outline=INK,width=8)
                center(d,"Bold, Luis",500,53,fill=INK,stroke=CREAM,sw=0)
                label(d,"Luis Figo",1450,48)
        save(seq,i,im,n)

def cropface(asset,box):
    base=cover(asset).crop(box).resize((W,H),Image.Resampling.LANCZOS)
    return base

def main():
    render("s01","s01-hook.png",42,"hook")
    # Name close-up derived from the approved illustrated hook plate.
    face=cropface("s01-hook.png",(130,360,960,1180))
    for i in range(18):
        im=camera(face,i,18,0.12,15 if 5<=i<14 else 0); d=ImageDraw.Draw(im); label(d,"Luis Figo",1435,64); save("s51",i,im,18)
    render("s02","s02-stats.png",36,"stats")
    render("s52","s02-stats.png",18,"ticker")
    # Reaction crop uses the same illustrated character world as the main plate.
    face=cropface("s01-hook.png",(90,370,785,1100))
    for i in range(24):
        im=camera(face,i,24,0.06,12 if 6<=i<18 else 0); d=ImageDraw.Draw(im)
        if i>=4: d.ellipse((720,400,1010,575),fill=CREAM,outline=INK,width=8); center(d,"OOF",438,66,fill=INK,stroke=CREAM,sw=0)
        save("s53",i,im,24)
    render("s03","s03-comic1.png",48,"comic1")
    render("s54","s03-comic1.png",18,"sticker")
    render("s04","s04-news.png",54,"news")
    render("s55","s04-news.png",24,"thought")
    render("s05","s05-comic2.png",54,"comic2")
    render("s56","s56-crowd.png",24,"crowd")
    render("s06","s06-comic3.png",54,"comic3")
    render("s07","s07-poll.png",36,"poll")
    render("s08","s08-interview.png",48,"interview")

if __name__=="__main__": main()
