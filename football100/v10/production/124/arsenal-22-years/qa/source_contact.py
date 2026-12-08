"""Sample the public source files to check lens ownership, street context and clip bounds."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp
from PIL import Image,ImageDraw,ImageOps

def contact(src, points, tag):
    w,h,cols=240,136,6
    def at(sec):
        b=sp.check_output(['ffmpeg','-hide_banner','-v','error','-ss',str(sec),'-threads','2','-i',str(src),'-vf',
                           f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2',
                           '-frames:v','1','-an','-f','rawvideo','-pix_fmt','rgb24','-'])
        return Image.frombytes('RGB',(w,h),b)
    with ThreadPoolExecutor(max_workers=5) as pool:
        pictures=list(pool.map(at,points))
    im=Image.new('RGB',(w*cols,((len(points)+cols-1)//cols)*(h+21)),(16,19,27));d=ImageDraw.Draw(im)
    for i,(pic,sec) in enumerate(zip(pictures,points)):
        x,y=i%cols*w,i//cols*(h+21)
        im.paste(pic,(x,y));d.text((x+4,y+h+3),f'{sec:07.2f}s',fill='white')
    im.save(Path('qa')/f'{tag}-contact.jpg',quality=90)

if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        name,step,total=sys.argv[1:]
        contact(Path('media')/f'{name}.mp4',range(1,int(total),int(step)),name)
    else:
        photos=sorted(Path('media').glob('*.jpg'))
        w,h=375,250
        im=Image.new('RGB',(w*3,(h+20)*((len(photos)+2)//3)),(16,19,27)); d=ImageDraw.Draw(im)
        for i,p in enumerate(photos):
            x,y=i%3*w,i//3*(h+20)
            with Image.open(p) as pic: im.paste(ImageOps.contain(pic,(w,h)),(x,y))
            d.text((x+4,y+h+3),p.name,fill='white')
        im.save('qa/photos-contact.jpg',quality=92)
