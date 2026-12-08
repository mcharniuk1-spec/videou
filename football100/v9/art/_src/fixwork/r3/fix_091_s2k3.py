"""091 s2k3: the s2k3 pose sheet holds only legs (no torso or head). Replace the three leg cels with
Barboza's complete drawings from 091's own sheets (s3k3 standing, s3k1 knee-up and stride), keeping the
12/24 beats, the left-to-right step across the page, the bob and the closing whip.
usage: python3 -B fix_091_s2k3.py"""
import math
from common import SRC, patch_dir
import sys
sys.path.insert(0, str(SRC / '091'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from composite import load_cels, motion, plate, whip_right

OUT = patch_dir('091', 's2k3')
run = load_cels('s3k1', 'poses', (0, .188, .381, .579, .785, 1))
stand = load_cels('s3k3', 'poses', (0, .163, .325, .50, .745, 1))[1]
S = 1.42      # screen px per sheet px (same sheet size for both sources, so one scale)

def unbadge(cel, box):
    """cast sheet says no crest: repaint the chest letter / badge in the surrounding jacket green"""
    a = np.asarray(cel).copy()
    x0, y0, x1, y1 = box
    region = a[y0 - 6:y1 + 6, x0 - 6:x1 + 6]
    rgb = region[..., :3].astype(int)
    green = (region[..., 3] > 250) & (rgb[..., 1] > rgb[..., 0] + 30) & (rgb[..., 1] > rgb[..., 2] + 10) & (rgb[..., 1] < 130) & (rgb[..., 1] > 55)
    colour = tuple(int(v) for v in np.median(rgb[green], axis=0))
    mask = Image.new('L', cel.size)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1))
    out = Image.composite(Image.new('RGBA', cel.size, colour + (255,)), cel, mask)
    out.putalpha(cel.getchannel('A'))
    return out

cels = [unbadge(stand, (196, 192, 224, 227)), unbadge(run[1], (211, 182, 235, 215)), run[4]]

def draw(im, f):
    key = sum(f >= i for i in (12, 24))
    # foot x / foot y: wait at the page edge, lift the boot, then step across to the facing page
    x, y, tilt = motion([(1, 300, 1600, -2), (11, 372, 1608, 1.5), (12, 405, 1575, 1), (23, 520, 1530, -3),
                         (24, 590, 1600, -1), (35, 700, 1612, 1.5), (45, 780, 1612, 3)], f)
    cel = cels[key]
    c = cel.resize((round(cel.width * S), round(cel.height * S)), Image.Resampling.LANCZOS)
    c = c.rotate(tilt, Image.Resampling.BICUBIC, expand=True)
    im.alpha_composite(c, (round(x - c.width / 2), round(y + 4 * math.sin(f * 1.6) - c.height)))
    if f >= 40:
        whip_right(im, f - 40)

background = plate('s2k3')
for f in range(1, 46):
    scene = background.copy()
    draw(scene, f)
    scene.convert('RGB').save(OUT / f'f{f:04d}.png', compress_level=2)
