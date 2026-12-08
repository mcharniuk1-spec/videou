"""Second repair of 021 s6k3. Clean badge removal, close-up reframing so the bust is cut by
the frame bottom, rail plate one slot up. Writes only to fixwork/r2/021/s6k3.
Usage: python3 -B fix_021_r2.py"""
import re, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '021'
OUT = HERE / 'r2' / '021'

# reuse quad_layer and rail_plate from the first repair without running its main part
first = (HERE / 'fix_021.py').read_text()
ns = {'__file__': str(HERE / 'fix_021.py')}
exec(first[:first.index("code = (SRC / 'render.py')")].replace('args = sys.argv[1:]', 'args = []'), ns)
quad_layer = ns['quad_layer']
S = ns['S']

BADGES = [  # badge incl. outline and drop shadow, lapel line to redraw through it
    ([(340, 411), (415, 424), (413, 474), (327, 464), (329, 430), (336, 414)], [(373.3, 406), (342.5, 471)]),
    ([(900, 493), (1015, 501), (1015, 568), (898, 561)], [(956.5, 492), (932, 569)]),
    ([(1441, 498), (1562, 505), (1561, 573), (1440, 569)], [(1501.8, 497), (1476.5, 575)]),
    ([(1957, 515), (2091, 522), (2090, 594), (1957, 589)], [(2032, 514), (1992.3, 595)]),
]

TIPS = [
    [(383.5, 473), (391.5, 473), (389, 462)],
    [(1006.5, 569.5), (1013.5, 569.5), (1013, 557)],
    [(1553, 574), (1559.5, 574), (1559, 562)],
    [(2081, 594), (2088, 594), (2088, 582)],
]


def retouch_badges(sheet):
    a = np.array(sheet).astype(float)
    rgb, al = a[:, :, :3], a[:, :, 3]
    r, b = rgb[:, :, 0], rgb[:, :, 2]
    masks = []
    for poly, _ in BADGES:
        m = Image.new('L', sheet.size)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        masks.append(np.asarray(m) > 0)
    every = np.logical_or.reduce(masks)
    cloth = (al > 240) & (b > r) & (b > 46) & (b < 150) & (r < 115) & ~ndimage.binary_dilation(every, iterations=3)
    for n, mask in enumerate(masks):
        ys, xs = np.nonzero(mask)
        y0, y1, x0, x1 = ys.min() - 20, ys.max() + 21, xs.min() - 20, xs.max() + 21
        box = np.s_[y0:y1, x0:x1]
        core, good = mask[box], cloth[box]
        # fade the repair out over 10 px of surrounding cloth; dark strokes and edges stay untouched
        ramp = np.clip(1 - ndimage.distance_transform_edt(~core) / 10, 0, 1)
        plain = ((al[box] > 240) & (b[box] > r[box]) & (b[box] > 40) & (r[box] < 125))
        alpha = np.where(core, 1, ramp * ndimage.gaussian_filter(plain.astype(float), .8) * plain)
        hole = alpha > 0
        # smooth tone: harmonic membrane between the cloth tones around the hole (no steps)
        w = ndimage.gaussian_filter(good.astype(float), 7)
        base = np.dstack([ndimage.gaussian_filter(rgb[box][:, :, c] * good, 7) / np.maximum(w, 1e-6)
                          for c in range(3)])
        base[w < .02] = np.median(rgb[box][good], axis=0)
        for _ in range(2500):
            avg = (np.roll(base, 1, 0) + np.roll(base, -1, 0) + np.roll(base, 1, 1) + np.roll(base, -1, 1)) / 4
            base[hole] = avg[hole]
        # brush grain: quilt small blocks of real, clean cloth from just around the badge
        wide = np.s_[y0 - 80:y1 + 90, x0 - 60:x1 + 50]
        g = cloth[wide]
        lum = rgb[wide].mean(axis=2)
        high = lum - ndimage.gaussian_filter(lum * g, 3) / np.maximum(ndimage.gaussian_filter(g.astype(float), 3), 1e-6)
        k = 14
        solid = ndimage.uniform_filter(g.astype(float), k, mode='constant') > .985
        cy, cx = np.nonzero(solid)
        assert len(cy) > 20, (n, len(cy))
        rng = np.random.default_rng(21 + n)
        h, wd = hole.shape
        acc, norm = np.zeros((h + k, wd + k)), np.zeros((h + k, wd + k))
        win = np.outer(np.hanning(k + 2)[1:-1], np.hanning(k + 2)[1:-1])
        for yy in range(0, h, k // 2):
            for xx in range(0, wd, k // 2):
                i = rng.integers(len(cy))
                tile = high[cy[i] - k // 2:cy[i] + k // 2, cx[i] - k // 2:cx[i] + k // 2]
                acc[yy:yy + k, xx:xx + k] += tile * win
                norm[yy:yy + k, xx:xx + k] += win ** 2
        grain = (acc / np.maximum(np.sqrt(norm), 1e-6))[k // 2:k // 2 + h, k // 2:k // 2 + wd]
        fill = np.clip(base + grain[:, :, None], 0, 255)
        soft = alpha[:, :, None]
        rgb[box] = rgb[box] * (1 - soft) + fill * soft
        if n == 0:  # first badge stuck out past the jacket: restore the jacket outline
            outside = Image.new('L', sheet.size)
            ImageDraw.Draw(outside).polygon([(399, 400), (406, 430), (404.5, 450), (399, 476), (432, 476), (432, 400)], fill=255)
            al[(np.asarray(outside) > 0) & mask] = 0
    out = Image.fromarray(a.astype('uint8'))
    line = Image.new('RGBA', (out.width * S, out.height * S))
    d = ImageDraw.Draw(line)
    def centre(x, y):
        """Centre of the original dark stroke on row y, near x, so the redrawn line meets it."""
        row = np.array(sheet)[int(y), int(x) - 6:int(x) + 7, :3].astype(float).mean(axis=1)
        dark = np.nonzero(row < 38)[0]
        return x if not len(dark) else int(x) - 6 + dark.mean() + .5

    for n, (_, (p, q)) in enumerate(BADGES):
        p, q = (centre(p[0], p[1]), p[1]), (centre(q[0], q[1]), q[1])
        d.polygon([((p[0] - 1.5) * S, p[1] * S), ((p[0] + 1.5) * S, p[1] * S),
                   ((q[0] + 1.5) * S, q[1] * S), ((q[0] - 1.5) * S, q[1] * S)], fill=(17, 15, 22, 250))
    # pointed tips where cloth creases had been cut off by the badge
    for tip in TIPS:
        d.polygon([(x * S, y * S) for x, y in tip], fill=(17, 15, 22, 240))
    d.line([(x * S, y * S) for x, y in [(399, 408), (405.5, 430), (404, 450), (399.5, 476)]],
           fill=(17, 15, 22, 255), width=4 * S, joint='curve')
    out.alpha_composite(line.resize(out.size, Image.Resampling.LANCZOS))
    return out


def rail_plate(plate):
    """Same plate as the first repair, one slot higher so it clears the close-up hair."""
    layer = ns['rail_plate'](Image.new('RGBA', plate.size))
    shifted = Image.new('RGBA', plate.size)
    shifted.paste(layer, (14, -245))
    plate.alpha_composite(shifted)
    return plate


def place(im, c, x, y):
    """Composite a cel that may hang over the frame edges."""
    c = c.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=3))
    # round off the stair steps the 2.4x enlargement leaves on the cut-out outline
    soft = np.asarray(c.getchannel('A').filter(ImageFilter.GaussianBlur(1.6))).astype(float)
    c.putalpha(Image.fromarray(np.clip((soft - 128) * 2.2 + 128, 0, 255).astype('uint8')))
    layer = Image.new('RGBA', im.size)
    layer.paste(c, (x, y))
    im.alpha_composite(layer)


code = (SRC / 'render.py').read_text()
edits = [
    ("'s6k3': ('ranking', 795)", "'s6k3': ('ranking', 1345)"),
    ("dest=folder/'review-frames'\n    dest.mkdir(exist_ok=True)",
     "dest=OUT/sid\n    dest.mkdir(parents=True,exist_ok=True)"),
    ("    sheet = open_image(src / 'poses.png')\n",
     "    sheet = retouch_badges(open_image(src / 'poses.png'))\n"),
    ("    frames=list(sprites(sid,folder))\n",
     "    plate=rail_plate(plate)\n    frames=list(sprites(sid,folder))\n"),
    ("height=round(h*(.97+.052*t))\n",
     "height=round(h*(.97+.052*t)*(1.075 if key==0 else 1))\n"),
    ("height,t,direction,970)", "height,t,direction,1500)"),
    ("        im.alpha_composite(c,(cx-c.width//2,cy))\n",
     "        cy=round(668 - 17*math.sin(math.pi*t) + 10*t)\n"
     "        assert cy+c.height >= 1920, (f, cy+c.height)\n"
     "        place(im,c,cx-c.width//2,cy)\n"),
]
for old, new in edits:
    assert code.count(old) == 1, old
    code = code.replace(old, new)
m = types.ModuleType('render021')
m.__file__ = str(SRC / 'render.py')
m.OUT = OUT
exec(compile(code, m.__file__, 'exec'), m.__dict__)
m.retouch_badges, m.rail_plate, m.place = retouch_badges, rail_plate, place

if __name__ == '__main__':
    brief = (m.PROJECT / 'v9/codex/021.md').read_text()
    for part in re.split(r'(?m)^### ', brief)[1:]:
        data = re.match(r'(s\dk\d): (\d+) frames', part)
        if data and data.group(1) == 's6k3':
            caption = re.search(r'(?m)^- On-screen text: (.*)$', part).group(1)
            line = re.search(r'(?m)^- Beats inside the shot at frames: ([0-9, ]+)', part).group(1)
            m.render('s6k3', int(data.group(2)), caption, [int(x) for x in re.findall(r'\d+', line)])
