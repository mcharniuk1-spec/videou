import subprocess, numpy as np, sys, json
W,H=1080,1920
def frames(path, vf=None):
    cmd=['ffmpeg','-v','error','-i',path]
    if vf: cmd+=['-vf',vf]
    cmd+=['-f','rawvideo','-pix_fmt','rgb24','-']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=W*H*3*4)
    n=0
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield n, np.frombuffer(b,dtype=np.uint8).reshape(H,W,3)
        n+=1
def near(a,rgb,tol=12):
    return (np.abs(a.astype(np.int16)-np.array(rgb,dtype=np.int16)).max(axis=2)<=tol)
if __name__=='__main__':
    path=sys.argv[1]
    out=[]
    prev=None
    for n,f in frames(path):
        d=None
        if prev is not None:
            d=float(np.abs(f[::4,::4].astype(np.int16)-prev[::4,::4].astype(np.int16)).mean())
        prev=f
        out.append(dict(n=n,mean=float(f.mean()),dot=float(near(f,(255,86,32),14).mean()),ink=float(near(f,(7,7,7),14).mean()),paper=float(near(f,(237,237,237),14).mean()),diff=d))
    json.dump(out,open(sys.argv[2],'w'))
