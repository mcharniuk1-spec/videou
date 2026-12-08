import subprocess, numpy as np, json, sys
W,H=1080,1920
cmd=['ffmpeg','-v','error','-i','../demo_gfx.mov','-vf','alphaextract,format=gray','-f','rawvideo','-pix_fmt','gray','-']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=W*H*4)
out=[]
n=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    a=np.frombuffer(b,dtype=np.uint8).reshape(H,W)
    m=a>8
    ys,xs=np.where(m)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None
    # forbidden zones
    left=m[:, :48].sum(); right=m[:,1032:].sum(); top=m[:140,:].sum(); bot=m[1500:,:].sum()
    rz=m[1000:,960:].sum()
    out.append(dict(f=n,mean=float(a.mean()/255),min=int(a.min()),bb=bb,left=int(left),right=int(right),top=int(top),bot=int(bot),rz=int(rz)))
    n+=1
json.dump(out,open('alpha_scan.json','w'))
print(n)
