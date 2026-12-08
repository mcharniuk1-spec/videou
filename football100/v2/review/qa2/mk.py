import subprocess, sys, os, glob
from PIL import Image, ImageDraw
V2='<VIDEO_OPS>/research/football100/v2'
OUT=V2+'/review/qa2'
for n in sys.argv[1:]:
    for f in sorted(glob.glob(f'{V2}/seq/{n}/s*.mp4')):
        k=os.path.basename(f)[:-4]
        d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
        ims=[]
        for i,p in enumerate((0.35,0.60,0.85)):
            o=f'{OUT}/{n}_{k}_{i}.png'
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(d*p),'-i',f,'-frames:v','1',o],check=True)
            ims.append(Image.open(o).convert('RGB'))
        w,h=ims[0].size
        s=0.5
        W,H=int(w*s),int(h*s)
        sheet=Image.new('RGB',(W*3+8,H),(255,0,255))
        for i,im in enumerate(ims):
            im=im.resize((W,H))
            dr=ImageDraw.Draw(im)
            dr.line([(0,int(230*s)),(W,int(230*s))],fill=(255,0,0),width=1)
            dr.line([(0,int(1536*s)),(W,int(1536*s))],fill=(255,0,0),width=1)
            sheet.paste(im,(i*(W+4),0))
        sheet.save(f'{OUT}/{n}_{k}_m.png')
        print(n,k,w,h)
