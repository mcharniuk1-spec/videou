import subprocess, numpy as np, sys
W,H=1080,1920
# overlay frame n alpha analysis
def getf(n):
    cmd=['ffmpeg','-v','error','-i','../demo_gfx.mov','-vf','select=eq(n\\,%d)'%n,'-frames:v','1','-f','rawvideo','-pix_fmt','rgba','-']
    b=subprocess.run(cmd,capture_output=True).stdout
    return np.frombuffer(b,dtype=np.uint8).reshape(H,W,4)
for n in map(int,sys.argv[1:]):
    f=getf(n);a=f[:,:,3]
    R=a[1000:,961:]
    print(n,round(n/30,2),'amean',round(a.mean(),1),'right zone max',R.max(),'count>150',int((R>150).sum()),'>240',int((R>240).sum()),'rows',(np.where((R>150).any(axis=1))[0].min()+1000,np.where((R>150).any(axis=1))[0].max()+1000) if (R>150).any() else None)
    # opaque content bbox >240
    ys,xs=np.where(a>240)
    print('   bbox>240',(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None, 'count',len(xs))
