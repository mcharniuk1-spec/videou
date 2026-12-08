#!/usr/bin/env python3
"""csheet.py SRC OUT [--t0 S] [--t1 S] [--step S] [--cols N] [--w PX]  contact sheet with timestamps"""
import argparse, subprocess, os, tempfile, glob
from PIL import Image, ImageDraw, ImageFont
ap=argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--t0',type=float,default=0); ap.add_argument('--t1',type=float,default=None)
ap.add_argument('--step',type=float,default=2); ap.add_argument('--cols',type=int,default=6); ap.add_argument('--w',type=int,default=320)
a=ap.parse_args()
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',a.src]).decode().strip())
t1=a.t1 or dur
d=tempfile.mkdtemp()
subprocess.run(['ffmpeg','-v','error','-ss',str(a.t0),'-to',str(t1),'-i',a.src,'-vf',f'fps=1/{a.step},scale={a.w}:-2','-q:v','4',f'{d}/f_%04d.jpg'],check=True)
fs=sorted(glob.glob(d+'/f_*.jpg'))
ims=[Image.open(f) for f in fs]; w,h=ims[0].size
rows=(len(ims)+a.cols-1)//a.cols
sheet=Image.new('RGB',(w*a.cols,h*rows),(0,0,0))
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
for i,im in enumerate(ims):
    x,y=(i%a.cols)*w,(i//a.cols)*h; sheet.paste(im,(x,y))
    dr=ImageDraw.Draw(sheet); t=a.t0+i*a.step; dr.rectangle([x,y,x+78,y+22],fill=(0,0,0)); dr.text((x+4,y+2),f'{t:.1f}s',fill=(255,225,0),font=f)
sheet.save(a.out,quality=85); print(a.out,len(ims),'frames',sheet.size)
