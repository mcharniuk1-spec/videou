"""069 s4k1: cut the 4-drawing sheet into its four real cels (the renderer assumed three, which doubled
Tzolis and left a floating hand). One Tzolis per frame; one armband: on the arm, then falling into Reg's basket.
usage: python3 -B fix_069_s4k1.py"""
import math
from common import SRC, patch_dir
import sys
sys.path.insert(0, str(SRC / '069'))
import numpy as np
from PIL import Image
from composite import motion, place, isolated, isolated_file, plate
from sprites import flex

OUT = patch_dir('069', 's4k1')
S = 1.0                                   # screen px per sheet px, shared by all cels

def components(sheet):
    """label the opaque drawings on a quarter-size mask"""
    a = np.asarray(sheet.getchannel('A').resize((sheet.width // 2, sheet.height // 2), Image.Resampling.BOX)) > 110
    lab = np.zeros(a.shape, int)
    found = []
    for y, x in zip(*np.nonzero(a)):
        if lab[y, x]:
            continue
        n = len(found) + 1
        lab[y, x] = n
        q, xs, ys = [(y, x)], [], []
        while q:
            cy, cx = q.pop()
            xs.append(cx * 2); ys.append(cy * 2)
            for ny, nx in ((cy-1, cx), (cy+1, cx), (cy, cx-1), (cy, cx+1)):
                if 0 <= ny < a.shape[0] and 0 <= nx < a.shape[1] and a[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n
                    q.append((ny, nx))
        found.append(dict(n=n, area=len(xs), box=(min(xs), min(ys), max(xs), max(ys))))
    return lab, found

def pick(sheet, lab, ids):
    from PIL import ImageFilter
    m = Image.fromarray((np.isin(lab, ids) * 255).astype('uint8')).resize(sheet.size, Image.Resampling.NEAREST)
    m = np.asarray(m.filter(ImageFilter.MaxFilter(9)))
    out = sheet.copy()
    out.putalpha(Image.fromarray(np.minimum(np.asarray(sheet.getchannel('A')), m)))
    return out

sheet = Image.open(SRC / '069/s4k1/poses.png').convert('RGBA')
lab, found = components(sheet)
phone, peel, toss, reg, band = (isolated(pick(sheet, lab, [i])) for i in (1, 2, 3, 4, 16))
at = {c['n']: c['box'] for c in found}          # sheet position of each drawing (shared baseline y=712)
FLOOR, BASE = 1645, 712                          # ground in front of the cone stacks
S = 0.97
GROUP_LEFT, GROUP_X0 = 20, at[3][0]

def paste(im, cel, left, top, bend=0.0, angle=0):
    c = cel.resize((round(cel.width * S), round(cel.height * S)), Image.Resampling.LANCZOS)
    if bend:
        c = flex(c, bend)
        left -= 24
    if angle:
        r = c.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        left -= (r.width - c.width) / 2; top -= (r.height - c.height) / 2
        c = r
    im.alpha_composite(c, (round(left), round(top)))

def smooth(a, b, f):
    t = min(1, max(0, (f - a) / (b - a)))
    return .5 - .5 * math.cos(math.pi * t)

def draw(im, f):
    key = sum(f >= i for i in (13, 25))
    fase = f - (1, 13, 25)[key]
    bend = (3 + .35 * fase) * math.sin(f * .83)
    if key < 2:
        cel = (phone, peel)[key]
        w = cel.width * S
        x = motion([(1, 428), (13, 436), (24, 446)], f)[0]
        paste(im, cel, x - w / 2, FLOOR - cel.height * S, bend)
    else:
        # camera pans from Tzolis to the hand-off while Reg walks in with the basket
        pan = 235 * (1 - smooth(24, 31, f))
        screen = lambda sx, sy: (GROUP_LEFT + (sx - GROUP_X0) * S + pan, FLOOR - (BASE - sy) * S)
        paste(im, toss, *screen(at[3][0], at[3][1]), bend * .35)
        enter = 330 * (1 - smooth(24, 28, f))
        drop = smooth(27, 34, f)          # pinched under the fingers, then falls onto the laundry
        bx, by = screen(at[16][0], at[16][1])
        rx, ry = screen(at[4][0], at[4][1])
        paste(im, reg, rx + enter, ry - 7 * abs(math.sin(f * .9)) * (1 - smooth(28, 32, f)))
        # drawn over Reg so it lands on top of the laundry with its C still readable
        paste(im, band, bx + 6 * drop, by + (-80 + 186 * drop) * S, 0, -14 * drop)
    if f <= 6:
        armband = isolated_file(SRC / '069/assets/armband.png')
        widths = (180,335,515,770,1130,1760,1760,1130,770,515,335,180)
        i = f + 5
        place(im, armband, (170 + i*73, 1019 + i*4, widths[i], -15+i*8))

background = plate('s4k1')
for f in range(1, 37):
    scene = background.copy()
    draw(scene, f)
    scene.convert('RGB').save(OUT / f'f{f:04d}.png', compress_level=2)
