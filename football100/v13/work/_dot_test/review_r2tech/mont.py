import sys
from PIL import Image, ImageDraw
# usage: mont.py out.png scale frame_png...
out=sys.argv[1]; sc=float(sys.argv[2]); fs=sys.argv[3:]
ims=[Image.open(f).convert('RGB') for f in fs]
w=int(1080*sc);h=int(1920*sc)
M=Image.new('RGB',(len(ims)*(w+6),h+18),(60,60,60))
d=ImageDraw.Draw(M)
for i,(im,f) in enumerate(zip(ims,fs)):
    M.paste(im.resize((w,h),Image.LANCZOS),(i*(w+6),18)); d.text((i*(w+6)+4,3),f.split('/')[-1],fill=(255,255,0))
M.save(out)
