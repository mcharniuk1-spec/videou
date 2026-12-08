import subprocess, numpy as np, json
W,H=1080,1920
p=subprocess.Popen(['ffmpeg','-v','error','-i','../demo_gfx.mov','-f','rawvideo','-pix_fmt','rgba','-'],stdout=subprocess.PIPE,bufsize=W*H*16)
n=0;out=[]
while True:
    b=p.stdout.read(W*H*4)
    if len(b)<W*H*4: break
    a=np.frombuffer(b,dtype=np.uint8).reshape(H,W,4)[:,:,3]
    full=(a>=250).mean()
    R=a[1000:,961:]>150
    ys,xs=np.where(R)
    # content outside safe rect (ignore full-bleed frames)
    m=a>150
    r=dict(n=n,full=float(full),rz=[int(xs.min()+961),int(ys.min()+1000),int(xs.max()+961),int(ys.max()+1000)] if len(xs) else None,rzn=int(R.sum()))
    # outside safe rect counts
    o=m.copy(); o[140:1501,48:1033]=False
    ys,xs=np.where(o); r['out']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None; r['outn']=int(o.sum())
    out.append(r);n+=1
json.dump(out,open('ovl_zone.json','w'))
