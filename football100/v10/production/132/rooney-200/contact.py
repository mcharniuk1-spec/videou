import concurrent.futures
import json
from pathlib import Path
import subprocess

from PIL import Image,ImageDraw

root=Path(__file__).parent
picks={'TJ5ESbJ0-YQ':[*range(0,1320,13)],'4-ZHfBIaNDQ':[*range(0,1310,13)]}
w,h=155,87

def frame(row):
 clip,sec=row
 result=subprocess.run(['ffmpeg','-v','error','-ss',str(sec),'-i',str(root/'media'/f'{clip}.mp4'),'-threads','2','-frames:v','1','-vf',f'scale={w}:{h},format=rgb24','-f','rawvideo','-'],capture_output=True,check=True)
 return sec,result.stdout

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 for clip, times in picks.items():
  all_frames=list(pool.map(frame,[(clip,t) for t in times]))
  for j in range(2):
   W=8; canvas=Image.new('RGB',(W*(w+3),7*(h+17)), '#10131d');d=ImageDraw.Draw(canvas)
   for i,(t,b) in enumerate(all_frames[j*56:(j+1)*56]):
    if len(b)==w*h*3:
     x,y=i%W*(w+3),i//W*(h+17)
     canvas.paste(Image.frombytes('RGB',(w,h),b),(x,y+15));d.text((x+3,y+1),f'{t}s',fill='white')
   canvas.save(root/'qa'/f'{clip}-contact-{j+1}.jpg',quality=92)
  info=root/'media'/f'{clip}.info.json'; r=json.loads(info.read_text()); keys=['id','webpage_url','title','channel','channel_id','channel_is_verified','license','duration','upload_date','view_count','description']; (root/'qa'/f'{clip}-licence.json').write_text(json.dumps({k:r.get(k) for k in keys},ensure_ascii=False,indent=2)+'\n'); info.unlink()
