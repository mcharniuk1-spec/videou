"""Review complete native frame geometry at five points of every used camera window."""

import io
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parent
qa = root / 'qa'
edit = json.loads((root / '145-edl.json').read_text())
cameras = {'training': 'umVCWCt2_oc', 'farewell': 'IiHpvwkvNxM', 'welcome': 'dLdW5SOkao4'}
shots = edit['shots']
for offset in range(0, len(shots), 5):
    batch = shots[offset:offset+5]
    canvas = Image.new('RGB', (1750, 217*len(batch)), '#181a22')
    draw = ImageDraw.Draw(canvas)
    for i, shot in enumerate(batch):
        n = shot['end'] - shot['first']
        for j, index in enumerate((0, n//4, n//2, 3*n//4, n-1)):
            time = shot['source_in'] + index / edit['fps']
            target = root/'media'/(cameras[shot['camera']]+'.mp4')
            raw = subprocess.check_output(['ffmpeg','-v','error','-ss',f'{time:.7f}', '-i', str(target),
                                           '-frames:v','1','-c:v','mjpeg','-f','image2pipe','-'])
            with Image.open(io.BytesIO(raw)) as raster:
                sample = ImageOps.contain(raster, (348, 195))
            x, y = j*350, i*217
            draw.text((x+4, y+1),f'{shot["first"]+index:03d} - {shot["camera"]} - {time:.3f}s', fill='white')
            canvas.paste(sample, (x+(350-sample.width)//2, y+21))
    canvas.save(qa/f'clean-native-audit-{offset//5+1}.jpg',quality=96)
