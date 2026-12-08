import io
import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
from PIL import Image, ImageDraw

folder = Path(__file__).resolve().parent
x = runpy.run_path(str(folder/'render.py'))
master = folder/'165-turin-ovation-reel.mp4'
report = json.loads((folder/'motion-coverage.json').read_text())
shots = json.loads((folder/'edl.json').read_text())['shots']
assert all(a['end'] == b['first'] for a,b in zip(shots, shots[1:]))
assert shots[0]['first'] == 0 and shots[-1]['end'] == report['frames']
assert all(a[2] == a[2].upper() for a in x['captions']())
assert all(earlier[1] <= later[0]+1e-6 for earlier,later in zip(x['captions'](), x['captions']()[1:]))
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(master)]))['streams']
assert [(s['codec_name'],s['codec_type']) for s in probe] == [('h264','video'),('aac','audio')]
assert (probe[0]['width'],probe[0]['height'],probe[0]['pix_fmt']) == (1080,1920,'yuv420p')
assert (probe[1]['sample_rate'],probe[1]['channels']) == ('44100',2)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(master),'-map','0:v','-map','0:a','-f','null','-'],check=True)


def encoded_frame(second):
    rgb = subprocess.check_output(['ffmpeg','-v','error','-ss',str(second),'-i',str(master),'-an',
                                    '-vf','scale=216:384:flags=bicubic','-frames:v','1','-pix_fmt','rgb24',
                                    '-threads','1','-f','rawvideo','-'])
    return Image.frombytes('RGB',(216,384),rgb)


sheet = Image.new('RGB',(1120,1260),'#111217')
d = ImageDraw.Draw(sheet)
errors=[]
for j,cut in enumerate(shots):
    frame=(cut['first']+cut['end'])//2
    second=frame/24
    encoded=encoded_frame(second)
    source,=x['decoder'](cut['source_in']+(frame-cut['first'])/24,1,cut['layout'])
    source=source.resize((216,384),Image.Resampling.BICUBIC)
    difference=np.abs(np.asarray(source,dtype=np.int16)[:208]-np.asarray(encoded,dtype=np.int16)[:208])
    error=round(float(np.mean(difference)),3)
    assert error < 14, (j, error)
    errors.append(error)
    at=((j%5)*224,(j//5)*414)
    sheet.paste(encoded,at)
    d.text((at[0]+10,at[1]+393),f'{second:.2f} {cut["layout"]}',fill='white')
last = encoded_frame(28.55)
sheet.paste(last,(896,828)); d.text((905,1225),'28.55 original quote',fill='white')
sheet.save(folder/'qa/encoded-contact.jpg',quality=91)


def sound(path,start,seconds):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-t',str(seconds),'-i',str(path),
                                                   '-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype=np.float32)


ours=sound(master,26.05,2.50)
original=sound(folder/'realmadrid-original-audio.m4a',139.20,2.50)
correlation=max(np.corrcoef(ours[128:-128],original[128+i:len(ours)-128+i])[0,1] for i in range(-96,97))
assert correlation > .93, correlation
print('Source comparison',max(errors),'original audio correlation',round(float(correlation),4))
for name,dimensions in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
    assert Image.open(folder/name).size == dimensions
stats={**report,'camera_source_matches':errors,'original_quote_correlation':round(float(correlation),4),
       'cuts':len(shots),'uppercase_caption_cues':len(x['captions']())}
(folder/'qa/verification.json').write_text(json.dumps(stats,indent=2)+'\n')
