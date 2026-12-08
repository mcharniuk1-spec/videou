"""072 s6k1: remove the pose-sheet panel borders around hands, boots and legs.
Same spec, motion, registration and whip as the original; writes only under r2/072/s6k1.
usage: python3 -B fix_072_s6k1.py"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import fix_072 as F

C = F.C
OUT = Path(__file__).resolve().parent / 'r2/072/s6k1'
# outer left/right of each drawn panel in laces.png (border about 7 px; top 129, bottom 597)
PANELS = [(15, 544), (554, 1083), (1092, 1619), (1629, 2158)]
TOP, BOTTOM, INSET, SS = 129, 597, 9, 4

def unframe(size, i):
    """alpha multiplier: 0 on and outside the border, soft fade where art was cut by the panel"""
    x0, x1 = PANELS[i]
    big = Image.new('L', (size[0] * SS, size[1] * SS))
    ImageDraw.Draw(big).rounded_rectangle(
        [(x0 + INSET) * SS, (TOP + INSET) * SS, (x1 - INSET) * SS - 1, (BOTTOM - INSET) * SS - 1],
        radius=16 * SS, fill=255)
    m = np.asarray(big.resize(size, Image.Resampling.LANCZOS), float) / 255
    y, x = np.mgrid[0:size[1], 0:size[0]].astype(float)
    smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    top = y - (TOP + INSET)
    if i < 3:  # sleeve ends in the two upper corners (laces lower down stay untouched)
        d = np.minimum(top, np.minimum(x - (x0 + INSET), (x1 - INSET) - x))
        fade = np.where(y < 300, smooth(d / 26), 1)
    else:      # thighs leaving the top of the walking pose
        fade = smooth(top / 55)
    return m * fade

def loader(folder, t):
    sheet = Image.open(folder / t['image']).convert('RGBA')
    out = []
    for i, (a, b, c, d) in enumerate(t['boxes']):
        box = (round(a * sheet.width), round(b * sheet.height), round(c * sheet.width), round(d * sheet.height))
        crop = sheet.crop(box)
        # registration comes from the untouched cel, exactly as compose.shade_cel computes it
        alpha = crop.getchannel('A').point(lambda v: 0 if v < 105 else round(255 * (v - 105) / 150))
        bbox = alpha.point(lambda v: 255 if v > 150 else 0).getbbox()
        mask = unframe(sheet.size, i)[box[1]:box[3], box[0]:box[2]]
        crop.putalpha(Image.fromarray(np.round(np.asarray(alpha) * mask).astype('uint8')))
        cel = crop.crop(bbox)
        out.append(cel.resize((round(cel.width * t['height'] / cel.height), t['height']), Image.Resampling.LANCZOS))
    return out

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    C.update(SPEC=F.spec_of('s6k1'), OUT=OUT, LOADER=loader)
    sys.argv = ['x', 's6k1']
    C['main']()
