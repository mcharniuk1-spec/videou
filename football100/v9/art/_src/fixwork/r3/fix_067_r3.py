"""067 r3: s3k2/s3k3/s6k3 second name card drawn over the cast, clear of Mrs Quill;
s5k1 cels split by connected parts (no severed leg), rigid ball chain removed, Kane restored.
Usage: fix_067_r3.py s3k2 s3k3 s5k1 s6k3"""
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

SRC = Path(__file__).resolve().parents[2] / '067'
PATCH = SRC.parent / 'patch/067'
source = (SRC / 'render_067.py').read_text()


def replace(old, new):
    global source
    assert source.count(old) == 1, old
    source = source.replace(old, new)


replace("dest=SRC/sid/'review-frames'", "dest=PATCH/sid")
# second card: skip the early (covered) draw, draw it after the cast
replace("if sid in ('s3k2','s3k3','s6k3') and f>=13:", "if False:")
replace("        if sid=='s6k2' and f>=8:", """        if sid in PLATE and f>=13:
            label,cx,cy,size=PLATE[sid]
            slide=round(70*max(0,(24-f)/11))
            # the wide Bellingham card sits near the frame edge, so it rises instead of sliding in
            tag(im,label,(cx,cy+slide+round(4*q)) if sid=='s6k3' else (cx+slide,cy+round(4*q)),size=size)
        if sid=='s6k2' and f>=8:""")
replace("if sid in ('s4k3','s6k1','s5k1'):", "if sid in ('s4k3','s6k1'):")
replace("        if poses:\n            x,y=pose_position", """        if sid=='s5k1':
            cast(im,ball,f,q,u)
        elif poses:
            x,y=pose_position""")

PLATE = {'s3k2': ('Pedri 9', 805, 815, 57),
         's3k3': ('Mbappe 6', 825, 790, 55),
         's6k3': ('Bellingham 2', 862, 1300, 52)}

ns = {'__file__': str(SRC / 'render_067.py'), '__name__': 'patched',
      'PATCH': PATCH, 'PLATE': PLATE, 'cast': None}
exec(compile(source, 'render_067_r3', 'exec'), ns)
add, load, trim = ns['add'], ns['load'], ns['trim']


def parts(path, cuts):
    """Split a strip into len(cuts)+1 cels, assigning whole connected parts by centroid."""
    art = load(path)
    rgba = np.array(art)
    lab, n = ndimage.label(rgba[..., 3] > 40, structure=np.ones((3, 3)))
    idx = range(1, n + 1)
    cx = [c[1] for c in ndimage.center_of_mass(lab > 0, lab, idx)]
    group = np.zeros(n + 1, int) - 1
    for i, x in zip(idx, cx):
        group[i] = sum(x > c * art.width for c in cuts)
    out = []
    for g in range(len(cuts) + 1):
        mask = ndimage.binary_dilation(group[lab] == g, iterations=2) & ((group[lab] == g) | (lab == 0))
        a = rgba.copy()
        a[..., 3] = np.where(mask, a[..., 3], 0)
        out.append(trim(Image.fromarray(a)))
    return out


raph = parts('s5k1/poses.png', (460 / 1810, 1030 / 1810))

def kane_cel():
    art = load('s5k3/poses.png')
    rgba = np.array(art)
    lab, n = ndimage.label(rgba[..., 3] > 154)
    sizes = np.bincount(lab.ravel())[1:]
    big = [i + 1 for i in np.argsort(sizes)[::-1][:6]]       # three Kane + Raphinha pairs
    big.sort(key=lambda i: np.nonzero(lab == i)[1].mean())
    keep = lab == big[4]                                      # third pair, Kane
    mask = ndimage.binary_dilation(keep, iterations=2) & (keep | (lab == 0))
    rgba[..., 3] = np.where(mask, rgba[..., 3], 0)
    return trim(Image.fromarray(rgba))


kane = kane_cel()
K = 640 / raph[0].height   # one scale for all Raphinha cels


def ease(a, b, f):
    t = min(1, max(0, (f - a) / (b - a)))
    return .5 - .5 * math.cos(math.pi * t)


def cast(im, ball, f, q, u):
    # Kane waits on chair five, glances down and starts when the balls arrive
    hop = 20 * math.sin(math.pi * min(1, max(0, (f - 39) / 8)))
    add(im, kane, 815, 1308 + 2 * q - hop, h=round(470 + 3 * q), angle=-3 * ease(14, 22, f) + .6 * q)
    p = (f >= 15) + (f >= 35)
    cel = raph[p]
    walk = ease(1, 32, f)
    x = (225 + 120 * walk, 360, 400)[p]
    foot = 1456 - (14 * abs(math.sin(f * .55)) if p == 0 and f < 14 else 0)
    add(im, cel, x + 4 * q, foot + 4 * q, h=round(cel.height * K + 4 * q + 5 * u), angle=1.3 * q)
    # loose balls bounce on to the landing and settle round Kane's boots
    for j, (tx, ty) in enumerate(((712, 1318), (925, 1312), (988, 1330))):
        t = (f - 37 - 3 * j) / 11
        if t <= 0:
            continue
        t = min(1, t)
        sx, sy = 640, 1405
        bx = sx + (tx - sx) * t
        by = sy + (ty - sy) * t - 120 * math.sin(math.pi * t)
        add(im, ball, bx, by, w=62, h=62, angle=(1 - t) * 260 + j * 40)


ns['cast'] = cast
for sid in sys.argv[1:]:
    (PATCH / sid).mkdir(parents=True, exist_ok=True)
    ns['render'](sid)
    print(sid, len(list((PATCH / sid).glob('f*.png'))))
