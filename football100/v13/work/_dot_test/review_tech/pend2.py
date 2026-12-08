import subprocess, numpy as np
from scipy import ndimage as ndi
W,H=1080,1920
cmd=['ffmpeg','-v','error','-ss',str(585/30),'-i','../DOT_DEMO.mp4','-frames:v','90','-vf','crop=1080:180:0:1150','-f','rawvideo','-pix_fmt','rgb24','-']
p=subprocess.run(cmd,capture_output=True)
a=np.frombuffer(p.stdout,dtype=np.uint8).reshape(-1,180,1080,3).astype(int)
for i,fr in enumerate(a):
    f=585+i
    r,g,b=fr[...,0],fr[...,1],fr[...,2]
    m=(r>140)&(g>35)&(g<100)&(b>10)&(b<60)&(r-b>110)
    m=ndi.binary_opening(m,structure=np.ones((9,9)))
    lab,n=ndi.label(m)
    out=[]
    for k in range(1,n+1):
        ys,xs=np.where(lab==k)
        out.append((round(float(xs.mean()),1),round(float(ys.mean())+1150,1),len(xs)))
    print(f,round(f/30,2),out)
