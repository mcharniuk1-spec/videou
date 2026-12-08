from pathlib import Path
import subprocess,concurrent.futures,io
from PIL import Image,ImageDraw
sets={'return':('airport-1-720.webm',(2,32,55,72,81,91,104,121,138,169,188,222,266,312,353,403,447,490,540,580,615,656,694,723,751,775,792)),
 'interviews':('airport-2.webm',(1,5,11,15,20,27,34,41,49,60,74,85,98,106,120,136,149,164,170,182,193,206,210,220,235,247,261,274,288,305,320,331))}
for name,(camera,pts) in sets.items():
 def read(t):
  out=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-ss',str(t),'-i',str(Path('media')/camera),'-an','-vf','scale=400:-1','-frames:v','1','-f','mjpeg','-']);return Image.open(io.BytesIO(out)).copy()
 with concurrent.futures.ThreadPoolExecutor(5) as pool:
  photos=list(pool.map(read,pts))
 sheet=Image.new('RGB',(6*400,245*((len(pts)+5)//6)),'#171c29');d=ImageDraw.Draw(sheet)
 for i,(t,image) in enumerate(zip(pts,photos)):
  x,y=i%6*400,i//6*245;d.text((x+4,y+3),f'{t}s',fill='white');sheet.paste(image,(x,y+20))
 sheet.save(f'qa/{name}-selected.jpg',quality=90)
