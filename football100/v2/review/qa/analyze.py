import numpy as np, glob, os, hashlib
from PIL import Image
out=[]
for s in sorted(os.listdir('frames')):
    fs=sorted(glob.glob(f'frames/{s}/f*.png'))
    arrs=[np.asarray(Image.open(f).convert('RGB'),dtype=np.int16) for f in fs]
    n=len(arrs)
    hashes=[hashlib.md5(a.tobytes()).hexdigest() for a in arrs]
    ident=[i+1 for i in range(1,n) if hashes[i]==hashes[i-1]]
    dups=len(hashes)-len(set(hashes))
    diffs=[float(np.abs(arrs[i]-arrs[i-1]).mean()) for i in range(1,n)]
    lum=[float(a.mean()) for a in arrs]; sd=[float(a.std()) for a in arrs]
    black=[i+1 for i in range(n) if lum[i]<12 or sd[i]<8]
    fm=lambda a,b: float(np.abs(arrs[a]-arrs[b]).mean())
    # static stretches: consecutive diffs < 0.15
    low=[i+2 for i,d in enumerate(diffs) if d<0.25]
    # safe zone activity: compare top band/bottom band edge energy
    def band(a,y0,y1):
        b=a[y0:y1].mean(axis=2)
        gx=np.abs(np.diff(b,axis=1)); return float((gx>60).mean())
    top=[band(a,0,230) for a in arrs]; bot=[band(a,1536,1920) for a in arrs]
    print(f"{s}: n={n} identical_neighbours={ident} dup_frames={dups} black={black}")
    print(f"   diff mean min/med/max {min(diffs):.2f}/{np.median(diffs):.2f}/{max(diffs):.2f}  low(<0.25)={low}")
    print(f"   first-mid {fm(0,n//2):.1f} mid-last {fm(n//2,n-1):.1f} first-last {fm(0,n-1):.1f}  lum min/max {min(lum):.0f}/{max(lum):.0f}")
    print(f"   edge density top max {max(top):.4f} bottom max {max(bot):.4f}")
