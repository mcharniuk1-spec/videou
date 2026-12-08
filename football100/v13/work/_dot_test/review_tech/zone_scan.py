import subprocess, numpy as np, json
W,H=1080,1920
cmd=['ffmpeg','-v','error','-i','../demo_gfx.mov','-vf','alphaextract,format=gray','-f','rawvideo','-pix_fmt','gray','-']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=W*H*4)
res=[];n=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    a=np.frombuffer(b,dtype=np.uint8).reshape(H,W)
    g=a>=140
    def bb(m):
        ys,xs=np.where(m)
        return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None
    z={}
    z['L']=int(g[:,:48].sum()); z['R']=int(g[:,1032:].sum()); z['T']=int(g[:140].sum()); z['B']=int(g[1500:].sum())
    z['RZ']=int(g[1000:,960:].sum())
    z['frac']=float(g.mean())
    z['bbL']=bb(g[:,:48]); z['bbR']=bb(g[:,1032:]); z['bbT']=bb(g[:140]); z['bbB']=bb(g[1500:]); z['bbRZ']=bb(g[1000:,960:])
    z['f']=n
    res.append(z); n+=1
json.dump(res,open('zone_scan.json','w'))
