"""Deterministic frame export for video 018. All source art is in ./assets."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
W, H = 1080, 1920
INK = (26, 24, 25)
CREAM = (255, 246, 218)
GOLD = (255, 202, 30)
RED = (194, 43, 43)
BLUE = (23, 48, 100)
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
if not Path(FONT_PATH).exists():
    FONT_PATH = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"

COUNTS = {"s01":42,"s51":24,"s02":54,"s52":18,"s53":24,"s54":24,
          "s03":36,"s55":18,"s56":18,"s04":48,"s05":36,"s06":48,
          "s07":48,"s08":48}
ASSET = {"s01":"s01-hook.png","s51":"s01-hook.png","s02":"s02-award.png",
         "s52":"s02-award.png","s53":"s01-hook.png","s54":"s54-crowd.png",
         "s03":"s03-poll.png","s55":"s04-yard.png","s56":"s06-results.png",
         "s04":"s04-yard.png","s05":"s05-stable.png","s06":"s06-results.png",
         "s07":"s07-racing.png","s08":"s08-interview.png"}

def font(size):
    return ImageFont.truetype(FONT_PATH, size)

def cover(path):
    im = Image.open(path).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width*scale), round(im.height*scale)), Image.Resampling.LANCZOS)
    x, y = (im.width-W)//2, (im.height-H)//2
    return im.crop((x,y,x+W,y+H))

def say(draw, text, y, size, fill=CREAM, stroke=INK, sw=8, max_width=930):
    f = font(size)
    box = draw.textbbox((0,0), text, font=f, stroke_width=sw)
    if box[2]-box[0] > max_width:
        f = font(round(size * max_width / (box[2]-box[0])))
        box = draw.textbbox((0,0), text, font=f, stroke_width=sw)
    x = (W-(box[2]-box[0]))//2
    draw.text((x,y), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)

def card(draw, text, y=262, size=66, bg=GOLD, fg=INK, width=950):
    f=font(size)
    bb=draw.textbbox((0,0),text,font=f,stroke_width=0)
    tw=bb[2]-bb[0]
    while tw > width-58 and size > 34:
        size-=2; f=font(size); bb=draw.textbbox((0,0),text,font=f); tw=bb[2]-bb[0]
    x=(W-tw)//2
    draw.rounded_rectangle((x-28,y-15,x+tw+28,y+size+24),radius=28,fill=bg,outline=INK,width=8)
    draw.text((x,y),text,font=f,fill=fg,stroke_width=1,stroke_fill=fg)

def motion(base, seq, i, n):
    # Unique move profile per sequence: no adjacent duplicate frames.
    t=i/max(1,n-1)
    profiles={"s01":(0.065,19,0.31),"s51":(0.12,9,0.79),"s02":(0.075,14,0.55),
      "s52":(0.038,8,1.07),"s53":(0.064,12,1.31),"s54":(0.054,16,1.73),
      "s03":(0.057,13,2.01),"s55":(0.14,21,2.33),"s56":(0.047,12,2.67),
      "s04":(0.082,18,2.91),"s05":(0.064,11,3.25),"s06":(0.052,13,3.57),
      "s07":(0.076,17,3.91),"s08":(0.058,10,4.23)}
    amount, shake, phase=profiles[seq]
    z=1.0+amount*t+0.008*math.sin(i*0.73+phase)
    rw,rh=round(W*z),round(H*z)
    im=base.resize((rw,rh),Image.Resampling.LANCZOS)
    dx=round((rw-W)/2 + shake*math.sin(i*0.56+phase))
    dy=round((rh-H)/2 + 7*math.cos(i*0.41+phase))
    out=Image.new("RGB",(W,H),BLUE)
    out.paste(im,(-dx,-dy))
    return out

def micro_crop(im, seq):
    boxes={"s51":(60,500,590,1160),"s53":(100,460,720,1250),"s55":(0,820,500,1420)}
    if seq in boxes:
        return im.crop(boxes[seq]).resize((W,H),Image.Resampling.LANCZOS)
    return im

def ribbon(draw, text, x, y, w, h, fill=CREAM, size=55):
    draw.rounded_rectangle((x,y,x+w,y+h),radius=24,fill=fill,outline=INK,width=7)
    f=font(size); bb=draw.textbbox((0,0),text,font=f); tw=bb[2]-bb[0]
    while tw>w-38 and size>30:
        size-=2; f=font(size); bb=draw.textbbox((0,0),text,font=f); tw=bb[2]-bb[0]
    draw.text((x+(w-tw)//2,y+(h-size)//2-5),text,font=f,fill=INK)

def overlays(im, seq, i, n):
    d=ImageDraw.Draw(im)
    # Reserve UI-safe top and bottom strips; restore only deliberate allowed copy.
    # Generated plates may contain their own display lettering. Clear it so the
    # final copy remains exact and in the screen-safe area.
    d.rectangle((0,0,W,650),fill=BLUE)
    d.rectangle((0,1520,W,H),fill=BLUE)
    p=i/max(1,n-1)
    if seq=="s01":
        card(d,"Who got the golden ball?",270,64)
        if i>8: say(d,"176 to 140",1370,70,fill=CREAM)
    elif seq=="s51":
        if i>=4: card(d,"OOF",265,84,bg=CREAM)
    elif seq=="s02":
        if i>=6: card(d,"176 to 140",262,70)
        # Ball bounce accents escalate then settle into the arms callback.
        if 10<=i<43:
            x=540+round(90*math.sin((i-10)*0.45)); y=920-round(170*math.sin(min(1,(i-10)/32)*math.pi))
            d.ellipse((x-40,y-40,x+40,y+40),fill=GOLD,outline=INK,width=7)
            d.arc((x-85,y-82,x+86,y+90),200,335,fill=CREAM,width=9)
    elif seq=="s52":
        if i>=3:
            t=min(1,(i-3)/6); y=610-round(110*t)+round(9*math.sin(i*.93))
            d.rounded_rectangle((85,y,995,y+245),radius=46,fill=GOLD,outline=INK,width=11)
            say(d,"Telling everyone",y+67,70)
            # Golden-ball icon spins around the sticker in an arc.
            a=i*.49; x=540+round(430*math.cos(a)); cy=y+120+round(105*math.sin(a))
            d.ellipse((x-43,cy-43,x+43,cy+43),fill=CREAM,outline=INK,width=6)
            d.arc((x-22,cy-22,x+22,cy+22),20,290,fill=INK,width=4)
    elif seq=="s53":
        if i>=5:
            y=330+round(10*math.sin(i*.58))
            d.ellipse((250,y,830,y+355),fill=CREAM,outline=INK,width=9)
            d.ellipse((345,680,394,731),fill=CREAM,outline=INK,width=5)
            d.ellipse((297,735,330,768),fill=CREAM,outline=INK,width=4)
            say(d,"Telling everyone",y+125,54,fill=INK,stroke=CREAM,sw=0)
            if 16<=i<20: d.ellipse((250,y,830,y+355),fill=BLUE)
    elif seq=="s54":
        if i>=5:
            # An increasing wave of fans raises the same card left-to-right.
            x=560+round(26*math.sin(i*.7))
            d.rounded_rectangle((x,1030,x+440,1285),radius=24,fill=CREAM,outline=INK,width=8)
            say(d,"A yard off",1095,54,fill=INK,stroke=CREAM,sw=0)
    elif seq=="s03":
        if i>=6:
            card(d,"Football or forecasts?",262,57,bg=CREAM)
            for j,(label,col) in enumerate((("Football",RED),("Forecasts",GOLD))):
                x=90+j*460
                d.rounded_rectangle((x,1250,x+430,1415),radius=26,fill=col,outline=INK,width=8)
                f=font(48); bb=d.textbbox((0,0),label,font=f); tw=bb[2]-bb[0]
                d.text((x+(430-tw)//2,1303),label,font=f,fill=INK)
                d.rounded_rectangle((x+28,1455,x+402,1500),radius=16,fill=CREAM,outline=INK,width=5)
                fill=round(345*min(1,max(0,(i-5)/28)))
                if j==1: fill=345-fill
                d.rounded_rectangle((x+34,1461,x+34+fill,1494),radius=12,fill=col)
    elif seq=="s55":
        card(d,"Michael Owen",270,61,bg=GOLD)
        if 5<=i<14:
            d.ellipse((12+i,490,W-12-i,1390),outline=(255,250,225),width=14)
            say(d,"Michael Owen",875,77)
    elif seq=="s56":
        x=-900+(i*145)
        d.rounded_rectangle((x,810,x+1740,1110),radius=26,fill=RED,outline=INK,width=9)
        d.rounded_rectangle((x+18,828,x+1722,1092),radius=22,fill=CREAM,outline=INK,width=4)
        say(d,"A yard off",901,75,fill=INK,stroke=CREAM,sw=0)
        bx=(x+1540)%1300-100
        d.ellipse((bx,910,bx+74,984),fill=GOLD,outline=INK,width=5)
    elif seq=="s04":
        if i>=6: card(d,"A yard off",267,74)
        if 14<=i<35:
            # A moving measuring line turns the miss into the gag.
            x=160+round(480*min(1,(i-14)/21))
            d.line((170,1332,x+280,1332),fill=RED,width=16)
            for tick in range(8):
                tx=170+tick*64
                d.line((tx,1308,tx,1355),fill=INK,width=5)
    elif seq=="s05":
        if i<15: card(d,"140 horses",262,72)
        else: card(d,"Eighth and tenth",262,64)
        # Three animated factual icon-count pairs; no invented outcome values.
        labels=("140","8th","10th")
        for j,label in enumerate(labels):
            if i>=7+j*9:
                x=205+j*335; y=1170+round(16*math.sin(i*.7+j))
                d.ellipse((x-92,y-92,x+92,y+92),fill=(GOLD,CREAM,RED)[j],outline=INK,width=8)
                say(d,label,y-38,49,fill=INK,stroke=(GOLD,CREAM,RED)[j],sw=0)
    elif seq=="s06":
        if i>=6:
            ribbon(d,"Michael Owen",1160,1245,850,112,GOLD,56)
            ribbon(d,"Eighth and tenth",1160,1372,850,112,CREAM,49)
            # News icons act independently: horse rosette, stopwatch, flag.
            for j in range(3):
                if i>=10+j*6:
                    x=780+j*120; y=770+round(9*math.sin(i*.8+j))
                    d.ellipse((x-38,y-38,x+38,y+38),fill=(GOLD,RED,CREAM)[j],outline=INK,width=6)
                    if j==1: d.line((x,y,x+15,y-18),fill=INK,width=5)
                    if j==2: d.line((x,y+30,x,y-40),fill=INK,width=5)
    elif seq=="s07":
        if i>=6: card(d,"Selling the dream",262,65)
        if 17<=i<42:
            # Recurring golden-ball badge returns beside the horse's cap.
            x=810+round(18*math.sin(i*.7)); y=980+round(12*math.cos(i*.5))
            d.ellipse((x-54,y-54,x+54,y+54),fill=GOLD,outline=INK,width=7)
            d.arc((x-27,y-27,x+27,y+27),25,290,fill=INK,width=5)
    elif seq=="s08":
        if i>=6:
            ribbon(d,"REPORTER ASKS",90,295,900,100,GOLD,48)
            d.ellipse((300,675,930,1010),fill=CREAM,outline=INK,width=9)
            say(d,"More now?",785,62,fill=INK,stroke=CREAM,sw=0)
            # Subject answers with the icon gesture, without an invented quote.
            d.ellipse((690,1080,850,1240),fill=GOLD,outline=INK,width=8)
            d.arc((730,1120,810,1200),20,310,fill=INK,width=6)

def transition(im, seq, i, n, direction):
    edge=6 if n>=36 else 4
    if direction=="in":
        k=i
    else:
        k=n-1-i
    if k>=edge: return im
    styles=("wipe-left","wipe-top","iris","flash","diagonal","slide")
    # Each sequence has its own in/out style pair.
    idx=list(COUNTS).index(seq)
    style=styles[(idx*2+(direction=="out"))%len(styles)]
    d=ImageDraw.Draw(im)
    q=(k+1)/edge
    if style=="wipe-left": d.rectangle((0,0,round(W*(1-q)),H),fill=BLUE)
    elif style=="wipe-top": d.rectangle((0,0,W,round(H*(1-q))),fill=CREAM)
    elif style=="iris":
        r=round(math.sqrt(q)*1250)
        mask=Image.new("L",(W,H),255); md=ImageDraw.Draw(mask); md.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),fill=0)
        im.paste(Image.new("RGB",(W,H),BLUE),(0,0),mask)
    elif style=="flash":
        alpha=round(255*(1-q))
        im=Image.blend(im,Image.new("RGB",(W,H),CREAM),alpha/255)
    elif style=="diagonal":
        d.polygon(((0,0),(round(W*(1-q)),0),(0,H)),fill=RED)
    else:
        d.rectangle((round(W*(1-q)),0,W,H),fill=BLUE)
    return im

def export(seq,n):
    base=cover(ASSETS/ASSET[seq])
    if seq in ("s51","s53","s55"):
        base=micro_crop(base,seq)
    outdir=ROOT/seq
    outdir.mkdir(parents=True,exist_ok=True)
    for i in range(n):
        im=motion(base,seq,i,n)
        overlays(im,seq,i,n)
        im=transition(im,seq,i,n,"in")
        im=transition(im,seq,i,n,"out")
        im.convert("RGB").save(outdir/f"f{i+1:04d}.png",format="PNG",optimize=False,compress_level=1)

def main():
    for seq,n in COUNTS.items(): export(seq,n)
    print(f"Rendered {sum(COUNTS.values())} frames across {len(COUNTS)} sequences")

if __name__=="__main__": main()
