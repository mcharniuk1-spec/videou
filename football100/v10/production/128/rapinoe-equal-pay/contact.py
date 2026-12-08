from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw

variant, start, end, step = sys.argv[1:]
start, end, step = map(float, [start, end, step])
raw = subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',f'media/whitehouse-2021-03-24-{variant}.webm','-t',str(end-start),'-an','-vf',f'fps={1/step}:start_time=0,scale=256:144,format=rgb24','-f','rawvideo','-'])
frame_size = 256*144*3
count = len(raw)//frame_size
canvas = Image.new('RGB',(1280,168*((count+4)//5)), '#111826')
for i in range(count):
    frame=Image.frombytes('RGB',(256,144),raw[i*frame_size:(i+1)*frame_size]); x, y = 256*(i%5),168*(i//5)
    canvas.paste(frame,(x,y+20)); ImageDraw.Draw(canvas).text((x+7,y+3),f'{variant}: {start+i*step:.1f}–{start+(i+1)*step:.1f}',fill='white')
canvas.save(f'qa/{variant}-{int(start)}-{int(end)}-contact.jpg',quality=92)
