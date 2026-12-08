"""Lay out the real native image at five points of every accepted source window."""

import io
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parent
qa = root / 'qa'
edit = json.loads((root / '174-ovalle-edl.json').read_text())
shots = [shot for shot in edit['shots'] if shot['camera']]
for offset in range(0, len(shots), 5):
    batch = shots[offset:offset+5]
    canvas = Image.new('RGB', (1600, 245*len(batch)), '#18221e')
    draw = ImageDraw.Draw(canvas)
    for i, shot in enumerate(batch):
        n = shot['end'] - shot['first']
        for j, index in enumerate((0, n//4, n//2, 3*n//4, n-1)):
            time = shot['source_in'] + index / edit['fps']
            raw = subprocess.check_output(['ffmpeg','-v','error','-ss',f'{time:.7f}', '-i', str(root/'media'/shot['camera']),
                                           '-frames:v','1','-c:v','mjpeg','-f','image2pipe','-'])
            with Image.open(io.BytesIO(raw)) as raster:
                sample = ImageOps.contain(raster, (318, 223))
            x, y = j*320, i*245
            draw.text((x+4, y+1),f'{shot["first"]+index:03d} • {shot["camera"][:15]} • {time:.3f}s', fill='white')
            canvas.paste(sample, (x+(320-sample.width)//2, y+21))
    canvas.save(qa/f'clean-native-audit-{offset//5+1}.jpg',quality=95)
