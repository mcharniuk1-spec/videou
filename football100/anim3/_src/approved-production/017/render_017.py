"""Render the thirteen approved key illustrations into 24 fps frame sequences."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H = 1080, 1920
INK = (24, 20, 29)
CREAM = (255, 235, 174)
GOLD = (255, 179, 24)
WHITE = (255, 251, 226)
FONT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"

SEQ = [
    ("s01",36,"Top four or\nrelegation?", "slant"),
    ("s02",48,"Relegation zone", "curtain"),
    ("s51",18,"Michael Owen", "flash"),
    ("s03",42,"Top four, said Owen", "ribbon"),
    ("s52",18,"Pochettino to 2029", "ticker"),
    ("s04",48,"Can't see it", "page"),
    ("s53",24,"OOF", "smear"),
    ("s05",36,"Top four or relegation?", "bars"),
    ("s54",18,"Leicester-level shock", "sticker"),
    ("s06",42,"A fairytale in reverse", "side"),
    ("s55",24,"Rashford comeback?", "bubble"),
    ("s56",24,"Rashford comeback?", "wave"),
    ("s07",36,"No league goal", "counter"),
]

def fit_crop(img):
    iw, ih = img.size
    scale = max(W/iw, H/ih)
    img = img.resize((round(iw*scale), round(ih*scale)), Image.Resampling.LANCZOS)
    x=(img.width-W)//2; y=(img.height-H)//2
    return img.crop((x,y,x+W,y+H)).convert("RGB")

def title_card(im, text, frame, total, sid):
    d=ImageDraw.Draw(im)
    if sid in {"s52", "s54", "s55", "s56"}:
        # Letter directly on the illustrated prop, with no separate floating plaque.
        size = 64 if sid in {"s52", "s54"} else 60
        font = ImageFont.truetype(FONT, size)
        bb = d.multiline_textbbox((0, 0), text, font=font, align="center", spacing=4,
                                  stroke_width=4)
        tw, th = bb[2], bb[3]
        if sid == "s52":
            # The ticker is the news screen itself; the lettering rides the red strip.
            x = int((W + tw) * (1 - frame/max(1,total-1)) - tw)
            y = 530
            d.rounded_rectangle((0, 512, W, 512+th+28), radius=10,
                                fill=(201, 46, 38), outline=INK, width=7)
            d.text((x, y), text, font=font, fill=WHITE, stroke_width=4, stroke_fill=INK)
            return
        if sid == "s54":
            cx, cy = W//2, 830   # center of the illustrated sticker burst
        elif sid == "s55":
            cx, cy = W//2, 855   # inside the blank thought cloud
        else:
            # The generated art places its hand-held card below the standard
            # Shorts safe zone; align the words to that drawn prop.
            cx, cy = 540, 1715
        d.multiline_text((cx-tw/2+4, cy-th/2+6), text, font=font, align="center", spacing=4,
                         fill=(143, 48, 18), stroke_width=6, stroke_fill=INK)
        d.multiline_text((cx-tw/2, cy-th/2), text, font=font, align="center", spacing=4,
                         fill=GOLD if sid == "s54" else WHITE,
                         stroke_width=4, stroke_fill=INK)
        return
    lines=text.split("\n")
    size=100 if max(map(len,lines)) < 18 else (78 if max(map(len,lines)) < 24 else 64)
    font=ImageFont.truetype(FONT,size)
    heights=[d.textbbox((0,0),line,font=font,stroke_width=0)[3] for line in lines]
    pad=26; linegap=8; boxh=sum(heights)+linegap*(len(lines)-1)+pad*2
    width=min(950,max(460,max(d.textbbox((0,0),line,font=font,stroke_width=4)[2] for line in lines)+pad*2))
    # Hand-lettered burst plaque; it stays clear of the top and Shorts bottom overlays.
    cy=360+int(9*math.sin(frame*.21+int(sid[1:])*0.73))
    x=(W-width)//2; y=cy-boxh//2
    d.rounded_rectangle((x+9,y+14,x+width+9,y+boxh+14),radius=32,fill=INK)
    d.rounded_rectangle((x,y,x+width,y+boxh),radius=30,fill=CREAM,outline=INK,width=10)
    d.rounded_rectangle((x+12,y+12,x+width-12,y+boxh-12),radius=22,outline=(207,81,31),width=3)
    yy=y+pad
    for line,h in zip(lines,heights):
        bb=d.textbbox((0,0),line,font=font,stroke_width=4); tw=bb[2]
        tx=(W-tw)//2
        # Artist-style ink outline, warm highlight, and deep offset extrusion.
        d.text((tx+5,yy+7),line,font=font,fill=(146,54,17),stroke_width=8,stroke_fill=INK)
        d.text((tx,yy),line,font=font,fill=GOLD,stroke_width=5,stroke_fill=INK)
        yy += h+linegap

def motion_art(base, i, n, sid):
    t=i/max(1,n-1)
    # Distinct camera move per sequence: each frame is a fresh crop with subpixel drift.
    k=int(sid[1:])
    zoom=1.018 + .047*(.5-.5*math.cos(math.pi*t))
    zoom += .009*math.sin(t*math.pi*2 + k*.7)
    sw,sh=round(W*zoom),round(H*zoom)
    img=base.resize((sw,sh),Image.Resampling.LANCZOS)
    amp=22 if k in (2,51,53) else 13
    x=(sw-W)//2 + round(amp*math.sin(t*math.pi*2+k*.61))
    y=(sh-H)//2 + round(amp*math.cos(t*math.pi*2.4+k*.43))
    x=max(0,min(sw-W,x)); y=max(0,min(sh-H,y))
    return img.crop((x,y,x+W,y+H))

def transition(im, phase, total, mode, sid):
    # Graphic transition masks are sequence-specific and animated on every frame.
    d=ImageDraw.Draw(im)
    if phase < 6:
        q=(phase+1)/6
        if mode in ("slant","page"):
            x=int(W*(1-q))
            d.polygon([(0,0),(x+260,0),(x-170,H),(0,H)],fill=(20,25,59))
            d.line((x+260,0,x-170,H),fill=GOLD,width=20)
        elif mode in ("ticker","ribbon"):
            yy=int(H*(1-q))
            d.rectangle((0,0,W,yy),fill=(22,27,66))
            d.line((0,yy,W,yy),fill=GOLD,width=18)
        elif mode in ("flash","sticker"):
            radius=int(1200*q)
            d.ellipse((W//2-radius,H//2-radius,W//2+radius,H//2+radius),outline=WHITE,width=18)
        else:
            hh=int(H*(1-q)); d.rectangle((0,0,W,hh),fill=(20,25,59))
    if phase >= total-6:
        q=(phase-(total-6)+1)/6
        if mode in ("slant","page"):
            x=int(W*q)
            d.polygon([(0,0),(x,0),(x-370,H),(0,H)],fill=(20,25,59))
            d.line((x,0,x-370,H),fill=GOLD,width=18)
        elif mode in ("ticker","ribbon"):
            yy=int(H*q)
            d.rectangle((0,yy,W,H),fill=(22,27,66)); d.line((0,yy,W,yy),fill=GOLD,width=18)
        elif mode in ("flash","sticker"):
            radius=int(1200*(1-q))
            d.ellipse((W//2-radius,H//2-radius,W//2+radius,H//2+radius),outline=WHITE,width=16)
        else:
            hh=int(H*q); d.rectangle((0,H-hh,W,H),fill=(20,25,59))
    # Persistent sequence motif keeps the typography kinetic and breaks repeated stills.
    t=phase/24
    if mode in ("ticker","ribbon"):
        xx=int((phase*42)%(W+260))-260
        d.polygon([(xx,610),(xx+230,610),(xx+178,650),(xx-52,650)],fill=(224,58,43),outline=INK)
    elif mode in ("bars","counter"):
        progress=(phase%max(total-12,1))/max(total-12,1)
        d.rounded_rectangle((120,1450,950,1490),radius=18,fill=INK)
        d.rounded_rectangle((126,1456,126+int(812*progress),1484),radius=12,fill=GOLD)
    elif mode in ("bubble","wave","smear"):
        x=int(75+20*math.sin(phase*.44)); d.ellipse((x,615,x+22,637),fill=WHITE,outline=INK,width=3)

def render(sid,n,label,mode):
    base=fit_crop(Image.open(ROOT/"art"/f"{sid}.png"))
    out=ROOT/sid; out.mkdir(parents=True,exist_ok=True)
    for i in range(n):
        im=motion_art(base,i,n,sid)
        title_card(im,label,i,n,sid)
        transition(im,i,n,mode,sid)
        im.save(out/f"f{i+1:04d}.png",format="PNG",compress_level=2)
    print(f"{sid}: {n} frames",flush=True)

if __name__ == "__main__":
    for args in SEQ: render(*args)
