import os
import sys,subprocess
from PIL import Image,ImageDraw
def frames(f,ts,w=270):
    out=[]
    for t in ts:
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",f,"-frames:v","1","-vf",f"scale={w}:-2","/tmp/sh_t_%d.png"%os.getpid()]); out.append(Image.open("/tmp/sh_t_%d.png"%os.getpid()).copy())
    return out
def sheet(f,ts,outp,w=270):
    fr=frames(f,ts,w); h=fr[0].height; im=Image.new("RGB",(w*len(fr),h))
    for i,x in enumerate(fr): im.paste(x,(i*w,0))
    im.save(outp,quality=85)
if __name__=="__main__":
    f=sys.argv[1]; outp=sys.argv[2]; n=int(sys.argv[3]); d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
    ts=[round(d*(k+.5)/n,2) for k in range(n)]
    rows=[ts[i:i+8] for i in range(0,n,8)]
    ims=[]
    for r in rows: sheet(f,r,"/tmp/sh_row_%d.png"%os.getpid()); ims.append(Image.open("/tmp/sh_row_%d.png"%os.getpid()).copy())
    W=max(i.width for i in ims); H=sum(i.height for i in ims); o=Image.new("RGB",(W,H)); y=0
    for i in ims: o.paste(i,(0,y)); y+=i.height
    o.save(outp,quality=85)
