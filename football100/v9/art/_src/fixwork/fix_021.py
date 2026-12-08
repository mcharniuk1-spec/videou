"""Repair 021 s6k1 and s6k3. Loads render.py, redirects output to fixwork/021, retouches
the pose sheets in memory only.
Usage: python3 -B fix_021.py [--repro DIR] s6k1 s6k3"""
import re, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '021'
args = sys.argv[1:]
REPRO = None
if args[:1] == ['--repro']:
    REPRO, args = Path(args[1]), args[2:]
OUT = REPRO or HERE / '021'
S = 4  # supersampling for painted patches


def quad_layer(size, art, quad):
    """Warp a flat artwork into quad (TL, TR, BR, BL) on a transparent layer."""
    w, h = art.size
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    rows, vals = [], []
    for (x, y), (u, v) in zip([(x * S, y * S) for x, y in quad], src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); vals.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y]); vals.append(v)
    coef = np.linalg.solve(np.array(rows, float), np.array(vals, float))
    big = art.transform((size[0] * S, size[1] * S), Image.Transform.PERSPECTIVE, coef,
                        Image.Resampling.BICUBIC)
    return big.resize(size, Image.Resampling.LANCZOS)


def czech_face():
    w, h = 600, 160
    face = Image.new('RGBA', (w, h), '#f1ece0')
    d = ImageDraw.Draw(face)
    d.rectangle((0, h // 2, w, h), fill='#cf2a22')
    d.polygon([(0, 0), (250, h // 2), (0, h)], fill='#1d4f91')
    d.rectangle((0, 0, w - 1, h - 1), outline='#3a2712', width=9)
    return face


def retouch_plates(sheet):
    """Replace the lettered name plate faces with the plain Czech colours; keep fingers."""
    plates = [  # face quad, finger polygons laid back on top (sheet pixels)
        ([(88, 303), (201, 298), (202, 327), (89, 332)],
         [[(60, 308), (85, 309), (91, 315), (87, 319), (90, 323), (88, 331), (98, 332), (99, 340), (60, 340)],
          [(205, 303), (230, 300), (232, 346), (204, 345), (201, 336), (204, 327), (200, 319), (203, 310)]]),
        ([(718, 291), (839, 288), (840, 318), (719, 321)],
         [[(695, 299), (719, 300), (723, 304), (720, 308), (718, 315), (695, 320)],
          [(844, 290), (837, 294), (832, 300), (831, 304), (828, 309), (827, 313), (825, 316), (823, 322), (822, 326), (862, 328), (862, 290)]]),
        ([(1273, 381.5), (1379.5, 442.5), (1365, 465.5), (1262, 404.5)], []),
        ([(1798, 626), (1900, 608), (1907, 634), (1807, 653)], []),
    ]
    original = sheet.copy()
    for quad, fingers in plates:
        layer = quad_layer(sheet.size, czech_face(), quad)
        keep = Image.new('L', sheet.size)
        for poly in fingers:
            ImageDraw.Draw(keep).polygon(poly, fill=255)
        alpha = np.asarray(layer.getchannel('A')) * (np.asarray(keep) == 0)
        layer.putalpha(Image.fromarray(alpha.astype('uint8')))
        sheet.paste(Image.alpha_composite(original, layer), (0, 0), layer.getchannel('A').point(lambda a: 255 if a else 0))
        original = sheet.copy()
    return sheet


def retouch_badges(sheet):
    """Paint the jacket back over the name badge on all four poses."""
    badges = [
        ([(330, 411), (413, 426), (410, 472), (330, 461)], [(371, 408), (357, 468)]),
        ([(902, 496), (1012, 504), (1012, 564), (901, 557)], [(957, 495), (929, 566)]),
        ([(1443, 501), (1559, 508), (1558, 569), (1443, 565)], [(1500, 500), (1477, 572)]),
        ([(1960, 518), (2087, 525), (2086, 590), (1960, 585)], [(2025, 515), (1996, 592)]),
    ]
    a = np.array(sheet).astype(float)
    rng = np.random.default_rng(21)
    grain = ndimage.gaussian_filter(rng.normal(0, 1, a.shape[:2]), (.6, 2.2))
    # diagonal brush grain like the rest of the cloth
    grain = ndimage.rotate(grain, 35, reshape=False, mode='reflect', order=1) * 17
    for n, (poly, seam) in enumerate(badges):
        m = Image.new('L', sheet.size)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        mask = np.asarray(m) > 0
        r, g, b, al = (a[:, :, i] for i in range(4))
        cloth = ~mask & (al > 230) & (b > r) & (b > 62) & (b < 150) & (r < 120)
        ys, xs = np.nonzero(mask)
        box = np.s_[ys.min() - 40:ys.max() + 41, xs.min() - 40:xs.max() + 41]
        weight = ndimage.gaussian_filter(cloth[box].astype(float), 16)
        for c in range(3):
            fill = ndimage.gaussian_filter(a[box][:, :, c] * cloth[box], 16) / np.maximum(weight, 1e-6)
            ch = a[box][:, :, c]
            ch[mask[box]] = np.clip(fill + grain[box], 0, 255)[mask[box]]
        if n == 0:  # badge stuck out past the jacket: restore the jacket's own outline
            edge = [(399, 400), (406, 430), (404.5, 450), (399, 475)]
            outside = Image.new('L', sheet.size)
            ImageDraw.Draw(outside).polygon(edge + [(430, 475), (430, 400)], fill=255)
            cut = (np.asarray(outside) > 0) & mask
            a[:, :, 3][cut] = 0
    out = Image.fromarray(a.astype('uint8'))
    line = Image.new('RGBA', (out.width * S, out.height * S))
    d = ImageDraw.Draw(line)
    for poly, seam in badges:
        d.line([(x * S, y * S) for x, y in seam], fill=(17, 15, 22, 235), width=4 * S)
    d.line([(399 * S, 412 * S), (405 * S, 430 * S), (404 * S, 450 * S), (400 * S, 470 * S)],
           fill=(17, 15, 22, 255), width=4 * S)
    out.alpha_composite(line.resize(out.size, Image.Resampling.LANCZOS))
    return out


def rail_plate(plate):
    """White ranking plate with a red diagonal stripe, one slot up on the brass rail."""
    face = Image.new('RGBA', (460, 230), '#f4efe2')
    d = ImageDraw.Draw(face)
    d.polygon([(70, 230), (170, 230), (390, 0), (290, 0)], fill='#c9252b')
    d.rectangle((0, 0, 459, 229), outline='#7a5316', width=22)
    d.rectangle((0, 0, 459, 229), outline='#22160a', width=7)
    for x, y in ((24, 24), (436, 24), (24, 206), (436, 206)):
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill='#f0cf72', outline='#3a2712', width=3)
    quad = [(826, 636), (1010, 606), (1012, 718), (828, 730)]
    shadow = quad_layer(plate.size, Image.new('RGBA', face.size, (30, 14, 4, 150)),
                        [(x + 10, y + 14) for x, y in quad])
    plate.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
    plate.alpha_composite(quad_layer(plate.size, face, quad))
    return plate


code = (SRC / 'render.py').read_text()
edits = [("dest=folder/'review-frames'\n    dest.mkdir(exist_ok=True)",
          "dest=OUT/sid\n    dest.mkdir(parents=True,exist_ok=True)")]
if not REPRO:
    edits += [
        ("    sheet = open_image(src / 'poses.png')\n",
         "    sheet = open_image(src / 'poses.png')\n"
         "    if src.name=='s6k1': sheet = retouch_plates(sheet)\n"
         "    if src.name=='s6k3': sheet = retouch_badges(sheet)\n"),
        ("    frames=list(sprites(sid,folder))\n",
         "    if sid=='s6k3': plate=rail_plate(plate)\n    frames=list(sprites(sid,folder))\n"),
    ]
for old, new in edits:
    assert code.count(old) == 1, old
    code = code.replace(old, new)
m = types.ModuleType('render021')
m.__file__ = str(SRC / 'render.py')
m.OUT = OUT
exec(compile(code, m.__file__, 'exec'), m.__dict__)
m.retouch_plates, m.retouch_badges, m.rail_plate = retouch_plates, retouch_badges, rail_plate

brief = (m.PROJECT / 'v9/codex/021.md').read_text()
for part in re.split(r'(?m)^### ', brief)[1:]:
    data = re.match(r'(s\dk\d): (\d+) frames', part)
    if data and data.group(1) in args:
        caption = re.search(r'(?m)^- On-screen text: (.*)$', part).group(1)
        line = re.search(r'(?m)^- Beats inside the shot at frames: ([0-9, ]+)', part).group(1)
        m.render(data.group(1), int(data.group(2)), caption, [int(x) for x in re.findall(r'\d+', line)])
