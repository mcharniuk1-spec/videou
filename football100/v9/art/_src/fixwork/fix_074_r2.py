"""Second repair for 074 s6k3: full-body Gwil (s5k3 poses), no counter, no cut bust.
Reads originals; writes only under fixwork/r2/074/s6k3."""
import math, runpy, sys
import numpy as np
from scipy import ndimage
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.dont_write_bytecode = True
FIX = Path(__file__).resolve().parent
M = runpy.run_path(str(FIX.parent / '074/render_074.py'), run_name='r074')
load, atlas, add, trim, scoreboard, tag = (M[k] for k in ('load', 'atlas', 'add', 'trim', 'scoreboard', 'tag'))
SIZE, R = M['SIZE'], M['R']

def shadow(im, x, y, w, strength=110):
    layer = Image.new('RGBA', SIZE, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((x - w/2, y - w*.09, x + w/2, y + w*.09), fill=(8, 24, 6, strength))
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(9)))

def solid(im):
    """Drop detached motion ticks and the drop arrow; keep the figure and anything touching it."""
    a = np.array(im)
    lab, n = ndimage.label(a[..., 3] > 20, structure=np.ones((3, 3)))
    size = ndimage.sum_labels(np.ones_like(lab), lab, range(1, n + 1))
    keep = ndimage.binary_dilation(np.isin(lab, 1 + np.flatnonzero(size > .05 * size.max())), iterations=2)
    print('removed', n - int((size > .05 * size.max()).sum()), 'detached marks')
    a[..., 3] = np.where(keep, a[..., 3], 0)
    return trim(Image.fromarray(a))

def main():
    sid, n = 's6k3', M['COUNTS']['s6k3']
    out = FIX / 'r2/074' / sid
    out.mkdir(parents=True, exist_ok=True)
    plate = ImageOps.fit(load('shared/score.png'), SIZE, R).convert('RGBA')
    gwil = [solid(p) for p in atlas(load('s5k3/poses.png'), 3)]
    kil = atlas(load('s6k2/poses.png'), 6)
    board = trim(load('shared/board.png'))
    cards = atlas(load('shared/readout.png'), 3)
    scale = 400 / gwil[0].height
    FOOT = 1635
    for f in range(1, n + 1):
        u, q = (f - 1) / (n - 1), math.sin(f * .42)
        im = plate.copy()
        k = 0 if f < 10 else 1 if f < 21 else 2      # fumble, drop, astonished
        turn = max(0, 1 - abs(f - 21) / 4)
        # both figures stand on the grass in plate space, so they share the camera move
        fumble = math.sin(f * 1.5) if k == 0 else 0
        shadow(im, 335, FOOT, 270)
        add(im, gwil[k], 335 + 8*fumble, FOOT + 5, h=round(gwil[k].height*scale + 4*q), angle=2.2*fumble + .6*q)
        # Kilman wheels away beneath the board with his arms spread, short of the corner flag
        pose = (1, 2, 3, 4)[min(3, (f - 1) * 4 // n)]
        hop = abs(math.sin((f - 1) * math.pi / 9))
        x = 615 + 125*u
        shadow(im, x, FOOT + 22, 180 - 50*hop, round(120 - 45*hop))
        add(im, kil[pose], x, FOOT + 24 - 45*hop, h=round(kil[pose].height * 410 / kil[0].height), angle=-4 - 3*q)
        # camera: pull back, anchored on the bottom edge so the ground never leaves the frame
        z = 1.45 - .30 * (u*u*(3 - 2*u))
        w, h = SIZE[0]/z, SIZE[1]/z
        im = im.resize(SIZE, R, box=((SIZE[0]-w)/2, SIZE[1]-h, (SIZE[0]+w)/2, SIZE[1]))
        scoreboard(im, board, (3, 2) if f < 21 else (3, 3), 540, 600, width=744,
                   flip=turn, card=cards[min(2, round(turn*2))])
        tag(im, '3-3', (540, 345), size=70)
        if f >= n - 5:  # same card transition into s7k1
            fact = (f - n + 6) / 6
            add(im, cards[0], 801, 1075, h=round(120 + fact*130), angle=q)
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)

if __name__ == '__main__':
    main()
