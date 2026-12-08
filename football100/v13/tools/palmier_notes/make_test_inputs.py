# builds the synthetic test inputs for the Palmier lane (voice, overlay). Run with system python3 (numpy, PIL).
import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
T="<VIDEO_OPS>/research/football100/v13/work/_palmier_test"
W,H,FPS,DUR=1080,1920,30,12
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
impact=ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf",96)
small=ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf",54)
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-c:v","prores_ks","-profile:v","4444","-pix_fmt","yuva444p10le","-vendor","apl0",f"{T}/overlay.mov"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in range(FPS*DUR):
    t=f/FPS
    img=Image.new("RGBA",(W,H),(0,0,0,0))
    # moving scoreboard panel: slides in from left 0.5-1.0s, holds, out 4.5-5.0s
    a=ease((t-0.5)/0.5)*(1-ease((t-4.5)/0.5))
    if a>0.001:
        x=int(-700+ (48+700)*ease((t-0.5)/0.5)) if t<4.5 else int(48-(48+700)*ease((t-4.5)/0.5))
        pan=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(pan)
        d.rounded_rectangle((x,200,x+620,360),radius=24,fill=(21,23,28,210),outline=(201,162,75,255),width=2)
        d.text((x+30,220),"CONFIRMED",font=impact,fill=(244,239,230,255))
        d.text((x+30,300),"OFFICIAL · 05 DEC 2026",font=small,fill=(201,162,75,255))
        sh=pan.filter(ImageFilter.GaussianBlur(14)); sh=Image.merge("RGBA",(Image.new("L",(W,H),0),)*3+(sh.split()[3].point(lambda v:int(v*0.5)),))
        img=Image.alpha_composite(img,sh); img=Image.alpha_composite(img,pan)
    # tracking nameplate that moves in an arc (tests moving alpha edges)
    cx=int(540+300*math.sin(t*0.9)); cy=int(900+120*math.cos(t*0.9))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((cx-170,cy-34,cx+170,cy+34),radius=18,fill=(11,12,15,200),outline=(244,239,230,230),width=2)
    d.text((cx,cy),"HAALAND  9",font=small,fill=(244,239,230,255),anchor="mm")
    # Impact subtitle with black outline + soft shadow (semi-transparent edges)
    txt="THIS IS A TEST CAPTION" if int(t)%2==0 else "PLAIN IMPACT STYLE"
    sub=Image.new("RGBA",(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sub)
    ds.text((540,1300),txt,font=impact,fill=(255,255,255,255),anchor="mm",stroke_width=8,stroke_fill=(0,0,0,255))
    sh=sub.filter(ImageFilter.GaussianBlur(8)); sh=Image.merge("RGBA",(Image.new("L",(W,H),0),)*3+(sh.split()[3].point(lambda v:int(v*0.6)),))
    img=Image.alpha_composite(img,sh); img=Image.alpha_composite(img,sub)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait(); print("overlay done")
