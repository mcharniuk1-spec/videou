from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
W, H = 1080, 1920
INK = (20, 22, 37)
NAVY = (12, 29, 75)
GOLD = (255, 194, 28)
CREAM = (255, 241, 197)
RED = (197, 46, 40)
FONT = "/System/Library/Fonts/Supplemental/Impact.ttf"
LABEL_FONT = "/System/Library/Fonts/MarkerFelt.ttc"
COUNTS = {"s01":36,"s02":48,"s51":24,"s52":24,"s53":18,"s03":42,"s54":18,"s55":24,"s04":42,"s56":18,"s05":48,"s06":48,"s07":36,"s08":36}
PLATES = {
    "s01":"s01-hook.png", "s02":"s02-award-gag.png", "s51":"s02-award-gag.png",
    "s52":"s52-crowd.png", "s53":"s03-interview.png", "s03":"s03-interview.png",
    "s54":"s03-interview.png", "s55":"s03-interview.png", "s04":"s04-points.png",
    "s56":"s04-points.png", "s05":"s05-messi-ranking.png", "s06":"s06-league-table.png",
    "s07":"s07-arrivals.png", "s08":"s07-arrivals.png",
}
TRANSITIONS = {
    "s01":("diagonal-in","burst-out"), "s02":("panel-in","wipe-out"),
    "s51":("bubble-in","radial-out"), "s52":("wave-in","flash-out"),
    "s53":("snap-in","diagonal-out"), "s03":("curtain-in","panel-out"),
    "s54":("ticker-in","flash-out"), "s55":("burst-in","snap-out"),
    "s04":("wipe-in","curtain-out"), "s56":("sticker-in","radial-out"),
    "s05":("rise-in","wave-out"), "s06":("radial-in","wipe-out"),
    "s07":("scatter-in","diagonal-out"), "s08":("split-in","burst-out"),
}

def font(size, label=False):
    return ImageFont.truetype(LABEL_FONT if label else FONT, size)

def plate(path):
    im = Image.open(path).convert("RGB")
    return im.resize((W,H), Image.Resampling.LANCZOS)

def camera(base, i, n, mode):
    t = i/max(1,n-1)
    z0 = {"push":.055,"snap":.085,"pan":.025,"shake":.045,"float":.035,"wide":.015}.get(mode,.04)
    z = 1 + z0*t + .004*math.sin(i*.43 + len(mode))
    dw, dh = round(W*z), round(H*z)
    frame = base.resize((dw,dh),Image.Resampling.LANCZOS)
    maxx, maxy = dw-W, dh-H
    x = maxx/2 + math.sin(i*.19+len(mode))*min(maxx*.32,18)
    y = maxy/2 + math.cos(i*.16+len(mode))*min(maxy*.28,16)
    if mode in ("pan","float"):
        x = maxx*(.22+.55*t) + math.sin(i*.13)*4
    if mode == "shake" and 5 <= i < n-4:
        x += 12*math.sin(i*2.4); y += 10*math.cos(i*2.1)
    return frame.crop((round(x),round(y),round(x)+W,round(y)+H))

def draw_text(draw, text, y, size=112, fill=GOLD, label=False, maxw=930):
    f = font(size,label)
    lines = text.split("\n")
    while max(draw.textbbox((0,0),line,font=f,stroke_width=7)[2] for line in lines) > maxw and size>54:
        size -= 2; f=font(size,label)
    line_h = size+10
    total_h = line_h*len(lines)
    y0 = y-total_h//2
    for j,line in enumerate(lines):
        box = draw.textbbox((0,0),line,font=f,stroke_width=7)
        x = (W-(box[2]-box[0]))//2
        yy = y0+j*line_h
        # Offset ink shadow and double-line edge create hand-lettered poster depth.
        draw.text((x+7,yy+8),line,font=f,fill=INK,stroke_width=12,stroke_fill=INK)
        draw.text((x,yy),line,font=f,fill=fill,stroke_width=7,stroke_fill=INK)
        draw.line((x-2,yy+size+5,x+box[2]-box[0]+4,yy+size+2),fill=CREAM,width=3)

def card(draw, text, y, width=930, height=210, fill=CREAM, angle=0):
    # Small angle and a second offset rule give the cards a hand-cut comic-board feel.
    cx, cy = W//2, y
    draw.rounded_rectangle((cx-width//2+7,cy-height//2+9,cx+width//2+7,cy+height//2+9),radius=28,fill=INK,outline=INK,width=8)
    draw.rounded_rectangle((cx-width//2,cy-height//2,cx+width//2,cy+height//2),radius=28,fill=fill,outline=INK,width=8)
    draw.line((cx-width//2+24,cy-height//2+18,cx+width//2-24,cy-height//2+18),fill=GOLD,width=5)
    return cy

def burst(draw, x, y, r, color=GOLD, n=12, phase=0):
    pts=[]
    for k in range(n*2):
        a=math.pi*k/n+phase
        rr=r if k%2==0 else r*.62
        pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    draw.polygon(pts,fill=color,outline=INK)
    draw.line(pts+[pts[0]],fill=INK,width=5)

def badge(draw, text, y=1450, fill=CREAM):
    f=font(62,True); b=draw.textbbox((0,0),text,font=f)
    tw=b[2]-b[0]; x=(W-tw)//2
    draw.rounded_rectangle((x-27,y-12,x+tw+27,y+79),radius=22,fill=fill,outline=INK,width=7)
    draw.text((x+2,y+1),text,font=f,fill=INK,stroke_width=1,stroke_fill=INK)

def icon_ball(draw,x,y,r=48):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=CREAM,outline=INK,width=7)
    draw.polygon([(x,y-r*.42),(x+r*.37,y-r*.12),(x+r*.22,y+r*.32),(x-r*.22,y+r*.32),(x-r*.37,y-r*.12)],fill=INK)
    for a in (0,1,2,3,4):
        ang=2*math.pi*a/5
        xx=x+math.cos(ang)*r*.66; yy=y+math.sin(ang)*r*.66
        draw.line((x,y,xx,yy),fill=INK,width=4)

def overlay(im, seq, i, n):
    d=ImageDraw.Draw(im)
    p=i/max(1,n-1)
    reveal=max(0,min(1,(i-2)/5))
    if seq=="s01":
        if i>=4:
            card(d,"",480,920,230,GOLD)
            draw_text(d,"Winner to seventh?",480,108,CREAM,maxw=855)
            burst(d,877,770,78,RED,11,p)
            badge(d,"Seventh place",1422)
    elif seq=="s02":
        if i>=5:
            card(d,"",390,890,190,CREAM)
            draw_text(d,"Last year's award",390,104,GOLD,maxw=820)
            # Repeated hero-ball/medal gag, animated as a graphic echo.
            rr=66-round(34*min(1,max(0,(i-11)/22)))
            icon_ball(d,824,955,rr)
            d.ellipse((780,1090,866,1176),fill=GOLD,outline=INK,width=7)
            d.line((798,1150,778,1200,822,1180,865,1202,846,1150),fill=RED,width=12)
            badge(d,"Ousmane Dembele",1440)
    elif seq=="s51":
        # Thought-bubble gag: award icon shrinks into a medal.
        bx=740+round(8*math.sin(i*.7)); by=420+round(4*math.cos(i*.5))
        d.ellipse((bx-245,by-120,bx+245,by+120),fill=CREAM,outline=INK,width=9)
        for k,r in enumerate((18,12,8)):
            d.ellipse((bx-220-k*28,by+130+k*18,bx-220-k*28+2*r,by+130+k*18+2*r),fill=CREAM,outline=INK,width=4)
        icon_ball(d,bx-65,by,50-round(35*min(1,p)))
        d.ellipse((bx+75,by-35,bx+145,by+35),fill=GOLD,outline=INK,width=6)
        d.line((bx+91,by+25,bx+82,by+70,bx+111,by+48,bx+139,by+70,bx+128,by+25),fill=RED,width=8)
        badge(d,"Last year's award",1444)
    elif seq=="s52":
        if i>=4:
            card(d,"",1380,760,172,GOLD)
            draw_text(d,"Last year's award",1380,68,INK,maxw=695)
        # Crowd-wave comic rays move across the five foreground reactions.
        if i%5<3:
            x=160+((i*95)%760)
            burst(d,x,330,30,CREAM,8,p)
    elif seq=="s53":
        badge(d,"Ousmane Dembele",1430)
        if i in (4,5,6):
            flash = Image.new("RGB",(W,H),(255,250,220))
            im.paste(Image.blend(im,flash,(.62,.40,.20)[i-4]))
    elif seq=="s03":
        if i>=5:
            card(d,"",365,720,120,GOLD)
            draw_text(d,"REPORTER ASKS",365,62,INK,maxw=650)
            card(d,"",1385,880,200,CREAM)
            draw_text(d,"33 goals,\n15 assists",1385,94,INK,maxw=820)
            icon_ball(d,190,1060,47)
        badge(d,"Ousmane Dembele",1500)
    elif seq=="s54":
        if i>=2:
            x=-930+round((W+1860)*min(1,(i-2)/10))
            d.rounded_rectangle((x,835,x+1880,1065),radius=25,fill=RED,outline=INK,width=9)
            d.rounded_rectangle((x+14,849,x+1866,1051),radius=20,fill=CREAM,outline=INK,width=4)
            f=font(82); d.text((x+340,893),"33 goals, 15 assists",font=f,fill=INK,stroke_width=2,stroke_fill=INK)
            icon_ball(d,x+190,958,42)
    elif seq=="s55":
        if i>=4:
            burst(d,850,410,120,GOLD,10,p)
            draw_text(d,"WOW",408,102,CREAM,maxw=280)
    elif seq=="s04":
        if i>=5:
            card(d,"",380,900,190,CREAM)
            draw_text(d,"1,055 vs 418",380,112,GOLD,maxw=850)
            # Small bar comparison repeats the factual ratio as shape, not new text.
            y=945; d.rounded_rectangle((155,y,155+round(690*reveal),y+68),radius=18,fill=GOLD,outline=INK,width=6)
            d.rounded_rectangle((155,y+100,155+round(273*reveal),y+168),radius=18,fill=RED,outline=INK,width=6)
        badge(d,"Ousmane Dembele",1450)
    elif seq=="s56":
        if i>=3:
            scale=max(.1,min(1,(i-2)/5))
            w=900*scale; h=240*scale; cx=540; cy=790+round(8*math.sin(i*.7))
            d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),radius=32,fill=GOLD,outline=INK,width=10)
            draw_text(d,"1,055 vs 418",cy,105*scale,CREAM,maxw=max(200,w-70))
            icon_ball(d,850,1090,55+round(12*math.sin(i*.7)))
    elif seq=="s05":
        if i>=5:
            card(d,"",390,920,190,CREAM)
            draw_text(d,"Messi finished above",390,88,GOLD,maxw=855)
            # Ranking markers on the podium reinforce fifth above seventh.
            d.ellipse((785,890,895,1000),fill=GOLD,outline=INK,width=7)
            d.text((818,894),"5",font=font(76),fill=INK,stroke_width=2,stroke_fill=INK)
            d.ellipse((185,1210,295,1320),fill=CREAM,outline=INK,width=7)
            d.text((218,1214),"7",font=font(76),fill=INK,stroke_width=2,stroke_fill=INK)
        badge(d,"Messi finished above",1444)
    elif seq=="s06":
        if i>=4:
            card(d,"",390,890,190,CREAM)
            draw_text(d,"Top of Ligue 1",390,110,GOLD,maxw=830)
            # Gold row highlight slides down and settles on top.
            x=300+round(16*math.sin(i*.4))
            d.rounded_rectangle((x,600,x+620,682),radius=18,fill=GOLD,outline=INK,width=7)
            for k in range(7):
                yy=745+k*70
                d.line((350,yy,810,yy),fill=CREAM,width=8)
        badge(d,"Seventh place",1440)
    elif seq=="s07":
        if i>=4:
            card(d,"",385,820,180,CREAM)
            draw_text(d,"New arrivals",385,112,GOLD,maxw=760)
            # Bouncy trio of dots echoes the three named signings without inventing portraits.
            for k in range(3):
                x=330+k*210; yy=955-round(24*math.sin((i-k*3)*.32))
                d.ellipse((x-53,yy-53,x+53,yy+53),fill=(GOLD,CREAM,RED)[k],outline=INK,width=7)
                d.line((x-20,yy,x+20,yy),fill=INK,width=6)
                d.line((x,yy-20,x,yy+20),fill=INK,width=6)
        badge(d,"Ousmane Dembele",1440)
    elif seq=="s08":
        if i>=4:
            card(d,"",345,930,170,GOLD)
            draw_text(d,"Pick the headline?",345,100,CREAM,maxw=870)
            labels=["New arrivals","Top of Ligue 1"]
            progress=max(0,min(1,(i-5)/22))
            for k,label in enumerate(labels):
                x=95+k*455; col=(RED,GOLD)[k]; y=660+k*340
                d.rounded_rectangle((x,y,x+430,y+180),radius=28,fill=CREAM,outline=INK,width=8)
                f=font(58,True); box=d.textbbox((0,0),label,font=f); tw=box[2]-box[0]
                d.text((x+(430-tw)//2,y+55),label,font=f,fill=INK)
                fillw=round(340*(progress if k==0 else 1-progress))
                d.rounded_rectangle((x+35,y+210,x+395,y+264),radius=22,fill=CREAM,outline=INK,width=5)
                if fillw>0: d.rounded_rectangle((x+42,y+217,x+42+fillw,y+257),radius=17,fill=col)

def transition(im, seq, i, n, direction):
    mode=TRANSITIONS[seq][0 if direction=="in" else 1]
    length=6 if seq in ("s01","s02","s03","s04","s05","s06","s07","s08") else 4
    if direction=="out": pos=i-(n-length)
    else: pos=i
    if not 0<=pos<length: return im
    p=(pos+1)/length
    d=ImageDraw.Draw(im)
    color=(CREAM,GOLD,RED,NAVY)[(sum(ord(c) for c in mode))%4]
    if mode.startswith("diagonal") or mode in ("rise-in","ticker-in","split-in","curtain-in","curtain-out","panel-in","panel-out","wipe-in","wipe-out"):
        w=round(W*p)
        if "diagonal" in mode:
            d.polygon([(0,0),(w,0),(w-160,H),(0,H)],fill=color)
        elif "rise" in mode:
            h=round(H*p); d.rectangle((0,H-h,W,H),fill=color)
        elif "split" in mode:
            h=round(H*p/2); d.rectangle((0,0,W,h),fill=color); d.rectangle((0,H-h,W,H),fill=color)
        elif "curtain" in mode:
            d.rectangle((0,0,round(W*(1-p)/2),H),fill=color); d.rectangle((W-round(W*(1-p)/2),0,W,H),fill=color)
        else:
            d.rectangle((0,0,w,H),fill=color)
    elif mode.startswith("radial") or mode.startswith("burst") or mode.startswith("sticker") or mode.startswith("snap"):
        r=round((1-p)*1150)
        d.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),fill=color,outline=INK,width=9)
        if "burst" in mode or "sticker" in mode: burst(d,W//2,H//2,r,color,16,p)
    elif mode.startswith("wave") or mode.startswith("bubble") or mode.startswith("scatter"):
        y=round(H*p)
        for x in range(-120,W+120,180):
            yy=y+round(34*math.sin(x*.02+pos))
            d.ellipse((x-85,yy-85,x+85,yy+85),fill=color,outline=INK,width=4)
    elif mode.startswith("flash"):
        if pos in (0,length-1): d.rectangle((0,0,W,H),fill=color)
        else:
            for x in range(0,W,140): d.polygon([(x,0),(x+45,0),(x-120,H),(x-165,H)],fill=color)
    return im

def make_frame(seq, i, n):
    base=plate(ASSETS/PLATES[seq])
    if seq=="s53":
        # Tight face plate for the dedicated push-in insert.
        base=base.crop((500,520,900,1231)).resize((W,H),Image.Resampling.LANCZOS)
    mode={"s01":"snap","s02":"push","s51":"float","s52":"shake","s53":"snap","s03":"pan","s54":"pan","s55":"shake","s04":"push","s56":"snap","s05":"pan","s06":"push","s07":"float","s08":"wide"}[seq]
    im=camera(base,i,n,mode)
    overlay(im,seq,i,n)
    if i< (6 if seq in ("s01","s02","s03","s04","s05","s06","s07","s08") else 4):
        im=transition(im,seq,i,n,"in")
    if i>=n-(6 if seq in ("s01","s02","s03","s04","s05","s06","s07","s08") else 4):
        im=transition(im,seq,i,n,"out")
    return im.convert("RGB")

def make_poster():
    im=plate(ASSETS/"s02-award-gag.png")
    d=ImageDraw.Draw(im)
    # Strong editorial masthead, between the required clear top and footer zones.
    burst(d,540,590,485,GOLD,20,.04)
    card(d,"",500,930,310,CREAM)
    draw_text(d,"WINNER TO\nSEVENTH",500,132,GOLD,maxw=850)
    # The name identifies the fictional caricature by label, not by a likeness.
    badge(d,"Ousmane Dembele",1360,GOLD)
    for j,(text,x,y) in enumerate((("WAIT WHAT",180,1040),("OOF",860,1135),("HA",820,1330))):
        d.ellipse((x-100,y-54,x+100,y+54),fill=CREAM,outline=INK,width=6)
        f=font(36,True); b=d.textbbox((0,0),text,font=f)
        d.text((x-(b[2]-b[0])/2,y-22),text,font=f,fill=INK)
    return im.convert("RGB")

def main():
    for seq,n in COUNTS.items():
        folder=ROOT/seq; folder.mkdir(parents=True,exist_ok=True)
        for i in range(n):
            make_frame(seq,i,n).save(folder/f"f{i+1:04d}.png",format="PNG",optimize=False,compress_level=1)
    make_poster().save(ROOT/"poster.png",format="PNG",optimize=False,compress_level=1)

if __name__=="__main__": main()
