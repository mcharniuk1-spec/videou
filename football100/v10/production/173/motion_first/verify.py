import json
from pathlib import Path
import runpy
import subprocess
import numpy as np
from PIL import Image, ImageDraw

folder = Path(__file__).resolve().parent
data = json.loads((folder/'edl.json').read_text())
movie = folder/'173-beijing-motion.mp4'
source=folder.parent/'media/cns-original-pVemUx1g6lg.mp4'
assert data['frames']==804
assert data['shots'][0]['first']==0 and data['shots'][-1]['end']==804
assert all(a['end']==b['first'] for a,b in zip(data['shots'],data['shots'][1:]))


def frame(path, second, size):
    rgb = subprocess.check_output(['ffmpeg','-v','error','-ss',str(second),'-i',str(path),'-an',
                                    '-vf',f'scale={size[0]}:{size[1]}','-frames:v','1','-pix_fmt','rgb24',
                                    '-threads','1','-f','rawvideo','-'])
    return Image.frombytes('RGB',size,rgb)


sheet=Image.new('RGB',(1100,1230),'#111217'); draw=ImageDraw.Draw(sheet); geometry=[]
for i,cut in enumerate(data['shots']):
    n=(cut['first']+cut['end'])//2
    second=n/24
    show=frame(movie,second,(216,384))
    src_second=cut['source_in']+(n-cut['first'])/24
    # Match the camera rectangle, excluding 2 px at its scaled boundary and any caption edges.
    a=np.asarray(show.crop((0,124,216,242)),dtype=np.int16)
    candidates=[frame(source,src_second+offset,(216,122)) for offset in (-.08,-.04,0,.04,.08)]
    comparisons=[np.abs(a-np.asarray(orig.crop((0,2,216,120)),dtype=np.int16)).mean() for orig in candidates]
    error=round(float(min(comparisons)),3);assert error<14,(i,error);geometry.append(error)
    at=((i%5)*220,(i//5)*410);sheet.paste(show,at);draw.text((at[0]+5,at[1]+388),f'{second:.2f} / source {cut["source_in"]:.2f}',fill='white')
for i,ts in ((13,.41667),(14,30.50)):
    at=((i%5)*220,(i//5)*410);sheet.paste(frame(movie,ts,(216,384)),at);draw.text((at[0]+5,at[1]+388),f'{ts:.3f}s',fill='white')
sheet.save(folder/'qa/encoded-contact.jpg',quality=92)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v','-map','0:a','-f','null','-'],check=True)
inspect=runpy.run_path(str(folder.parents[1] / 'check_motion_coverage.py'))['inspect']
report=inspect(movie,[(s['first'],s['end']) for s in data['shots']],[(s['first'],s['end']) for s in data['generated_overlay_ranges']]);(folder/'motion-coverage.json').write_text(json.dumps(report,indent=2)+'\n')
(folder/'qa/verification.json').write_text(json.dumps({**report,'camera_window_pixel_mean_max':max(geometry),'camera_window_pixel_means':geometry},indent=2)+'\n')
print(report['sha256'], max(geometry))
