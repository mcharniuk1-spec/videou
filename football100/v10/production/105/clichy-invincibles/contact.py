from pathlib import Path
import subprocess
import sys
from PIL import Image,ImageDraw

start,end,step=map(float,sys.argv[1:]); raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i','media/zack-2024-invincibles.mp4','-t',str(end-start),'-an','-vf',f'fps={1/step}:start_time=0,scale=256:144,format=rgb24','-f','rawvideo','-'])
frame_size=256*144*3;n=len(raw)//frame_size
canvas=Image.new('RGB',(1280,168*((n+4)//5)),'#191826')
for i in range(n):
    frame=Image.frombytes('RGB',(256,144),raw[i*frame_size:(i+1)*frame_size]);x,y=256*(i%5),168*(i//5)
    t=start+i*step; label=f'{t:.1f}–{t+step:.1f} · {(1973+t)//60:.0f}:{(1973+t)%60:04.1f}'
    canvas.paste(frame,(x,y+20));ImageDraw.Draw(canvas).text((x+7,y+3),label,fill='white')
canvas.save(f'qa/interview-{int(start)}-{int(end)}-contact.jpg',quality=92)
