"""Repair 010 s6k4 and s7k3. Loads the original sources, redirects output to fixwork/010.
Usage: python3 -B fix_010.py [--repro DIR] s6k4 s7k3"""
import sys, types
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '010'
args = sys.argv[1:]
REPRO = None
if args[:1] == ['--repro']:
    REPRO, args = Path(args[1]), args[2:]
OUT = REPRO or HERE / '010'


def module(name, edits=()):
    path = SRC / f'{name}.py'
    code = path.read_text()
    for old, new in edits:
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    m = types.ModuleType(name)
    m.__file__ = str(path)
    m.OUT = OUT
    sys.modules[name] = m
    exec(compile(code, str(path), 'exec'), m.__dict__)
    return m


module('opening', [("dest = SRC/p/'review-frames'", "dest = OUT/p")])
edits = [("out=SRC/shot/'review-frames'\n    out.mkdir(exist_ok=True)",
          "out=OUT/shot\n    out.mkdir(parents=True,exist_ok=True)")]
if not REPRO:
    edits += [
        # s6k4: stamp without the neighbouring hand sliver; poses cut in the real gaps
        ("        contract, coins, stamp, hand=splits(load('s6k2/props.png'),4)\n",
         "        contract, coins, stamp, hand=splits(load('s6k2/props.png'),4)\n"
         "        if shot=='s6k4': stamp=main_part(stamp)\n"),
        ("    if shot=='s6k1':\n        mo=[poses.pop()]",
         "    if shot=='s6k4':\n        poses=cut_gaps(load('s6k4/poses.png'))\n"
         "    if shot=='s6k1':\n        mo=[poses.pop()]"),
        ("add(im,poses[p],722-315*t,1430,", "add(im,poses[p],722-315*t-70,1430,"),
        # s7k3: head below the label, torso end hidden behind the seat front
        ("add(im,poses[p],634+6*q,1513,w=730+4*f,angle=q*2.0)",
         "add(im,poses[p],634+6*q,1540,h=800+2*f,angle=q*2.0)\n            seat_front(im,chair,634,1780,1100,1517 if p==2 else 1478)"),
        ("center=(530,769 if shot=='s6k2' else 660)",
         "center=(530,769 if shot=='s6k2' else (560 if shot=='s7k3' else 660))"),
    ]
full = module('full', edits)


def main_part(cel):
    a = np.array(cel)
    lab, n = ndimage.label(a[:, :, 3] > 40)
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    a[:, :, 3][lab != 1 + int(np.argmax(sizes))] = 0
    return full.trim(Image.fromarray(a))


def cut_gaps(sheet):
    """Four figures; assign each connected figure to its own cel."""
    a = np.array(sheet)
    lab, n = ndimage.label(a[:, :, 3] >= 118)
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    big = sorted(np.argsort(sizes)[::-1][:4] + 1,
                 key=lambda i: ndimage.center_of_mass(lab == i)[1])
    cels = []
    for i in big:
        b = a.copy()
        b[:, :, 3][lab != i] = 0
        c = full.trim(Image.fromarray(b))
        print('cel', c.size)
        cels.append(c)
    return cels


def seat_front(im, chair, cx, bottom, h, lip):
    """Re-lay the chair's seat front over the sitter's flat lower edge."""
    layer = Image.new('RGBA', im.size)
    full.add(layer, chair, cx, bottom, h=h)
    x0, x1 = cx - 330, cx + 330
    edge = [(x, lip - 34 * (((x - cx) / 330) ** 2)) for x in range(x0, x1 + 1, 10)]
    mask = Image.new('L', im.size)
    ImageDraw.Draw(mask).polygon(edge + [(1080, edge[-1][1]), (1080, 1920), (0, 1920), (0, edge[0][1])], fill=255)
    solid = layer.getchannel('A')
    layer.putalpha(ImageChops.multiply(solid, mask))
    im.alpha_composite(layer)
    line = Image.new('RGBA', im.size)
    ImageDraw.Draw(line).line(edge, fill=(40, 8, 14, 255), width=9, joint='curve')
    line.putalpha(ImageChops.multiply(line.getchannel('A'), solid))
    im.alpha_composite(line)


full.main_part, full.cut_gaps, full.seat_front = main_part, cut_gaps, seat_front
for s in args:
    full.render(s)
