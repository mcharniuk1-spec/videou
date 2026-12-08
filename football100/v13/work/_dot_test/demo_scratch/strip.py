import sys
from PIL import Image
os_dir="<VIDEO_OPS>/research/football100/v13/work/_dot_test/"
names=sys.argv[2:]; out=sys.argv[1]; w=430
ims=[Image.open(os_dir+f'demo_full_{n}.png').convert('RGB').resize((w,int(w*16/9))) for n in names]
s=Image.new('RGB',(len(ims)*(w+4),ims[0].height),'black')
for i,im in enumerate(ims): s.paste(im,(i*(w+4),0))
s.save(os_dir+'scratch/'+out)
