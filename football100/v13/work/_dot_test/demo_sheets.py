import glob, os
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
fs = sorted(glob.glob('demo_fr/h_*.png'))
try: font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
except Exception: font = ImageFont.load_default()
for old in glob.glob('demo_sheet_*.png'): os.remove(old)
per, cols = 14, 7
for si in range(0, len(fs), per):
    chunk = fs[si:si+per]
    W, H, pad = 240, 427, 4
    sh = Image.new('RGB', (cols*(W+pad)+pad, 2*(H+pad)+pad), 'black')
    for k, f in enumerate(chunk):
        im = Image.open(f).convert('RGB'); d = ImageDraw.Draw(im)
        t = (si+k)*0.5
        d.rectangle([0,0,78,26], fill=(0,0,0)); d.text((5,3), f'{t:05.1f}s', fill='white', font=font)
        sh.paste(im, (pad+(k%cols)*(W+pad), pad+(k//cols)*(H+pad)))
    sh.save(f'demo_sheet_{si//per+1:02d}.png')
print(len(fs), 'tiles', (len(fs)+per-1)//per, 'sheets')
