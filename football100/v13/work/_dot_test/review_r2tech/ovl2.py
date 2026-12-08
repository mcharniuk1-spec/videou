import subprocess, numpy as np, json
W,H=1080,1920
cmd=['ffmpeg','-v','error','-i','../demo_gfx.mov','-f','rawvideo','-pix_fmt','rgba','-']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=W*H*4*4)
out=[];n=0
while True:
    b=p.stdout.read(W*H*4)
    if len(b)<W*H*4: break
    f=np.frombuffer(b,dtype=np.uint8).reshape(H,W,4)
    a=f[:,:,3]
    r=dict(n=n,amean=float(a.mean()),amin=int(a.min()))
    for thr in (150,):
        m=a>thr
        ys,xs=np.where(m)
        r['bbox%d'%thr]=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None
        r['right%d'%thr]=int(m[1000:,961:].sum())
        r['left%d'%thr]=int(m[:,:48].sum()); r['rmar%d'%thr]=int(m[:,1033:].sum())
        r['top%d'%thr]=int(m[:140,:].sum()); r['bot%d'%thr]=int(m[1501:,:].sum())
    out.append(r);n+=1
json.dump(out,open('ovl_stats150.json','w'))
print('done',n)
