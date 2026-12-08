import subprocess, numpy as np
W,H=1080,1920
# decode frames 575..690 at full res, region y 1150..1320
cmd=['ffmpeg','-v','error','-ss',str(575/30),'-i','../DOT_DEMO.mp4','-frames:v','120','-vf','crop=1080:200:0:1150','-f','rawvideo','-pix_fmt','rgb24','-']
p=subprocess.run(cmd,capture_output=True)
a=np.frombuffer(p.stdout,dtype=np.uint8).reshape(-1,200,1080,3).astype(int)
print(a.shape)
for i,fr in enumerate(a):
    f=575+i
    r,g,b=fr[...,0],fr[...,1],fr[...,2]
    m=(abs(r-255)<30)&(abs(g-86)<35)&(abs(b-32)<35)
    cols=m.sum(0)
    xs=np.where(cols>=8)[0]
    if len(xs): 
        print(f, round(f/30,2), 'red cols>=8 rows: x range',xs.min(),xs.max(),'centroid',round(float(xs.mean()),1),'n',len(xs))
    else:
        print(f, round(f/30,2),'none')
