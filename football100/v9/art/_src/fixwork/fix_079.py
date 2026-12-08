"""Repair 079 s7k1-s7k3. Reads _src/079, writes only under fixwork/079."""
import runpy, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage

FIX = Path(__file__).resolve().parent
SRC = FIX.parent / '079'
sys.dont_write_bytecode = True
g = runpy.run_path(str(SRC / 'finish_079.py'))   # helpers only; __main__ not run
add, trim, phase, sway, lettered = (g[k] for k in ('add', 'trim', 'phase', 'sway', 'lettered'))
SIZE, R, FONT = g['SIZE'], g['R'], g['FONT']


def plate(sid):
    return ImageOps.fit(Image.open(SRC / sid / 'plate.png').convert('RGBA'), SIZE, R)


def layer(im, points):
    mask = Image.new('L', (SIZE[0] * 4, SIZE[1] * 4))
    ImageDraw.Draw(mask).polygon([(x * 4, y * 4) for x, y in points], fill=255)
    cut = im.copy()
    cut.putalpha(mask.resize(SIZE, R))
    return cut


def pat_cels():
    strip = Image.open(SRC / 's7k3/pat.png').convert('RGBA')
    out = []
    # insets drop the panel frames; the middle box stops before the loose paint streak
    for box in ((22, 18, 622, 706), (662, 18, 1330, 706), (1560, 18, 2148, 706)):
        part = strip.crop(box)
        alpha = np.array(part.getchannel('A'))
        lab, n = ndimage.label(alpha >= 120, structure=np.ones((3, 3)))
        size = ndimage.sum(alpha >= 120, lab, range(1, n + 1))
        keep = ndimage.binary_dilation(lab == 1 + int(size.argmax()), iterations=2)
        part.putalpha(Image.fromarray(np.where(keep, alpha, 0).astype('uint8')))
        out.append(ImageOps.mirror(trim(part)))   # brush reaches left, toward the boards
    return out


def left(im, cel, h, x, foot, turn=0):
    add(im, cel, h, x + round(h * cel.width / cel.height) / 2, foot, turn)


def s7k1():
    base = plate('s7k1')
    sign = layer(base, [(0, 1162), (253, 1164), (321, 1517), (331, 1565), (285, 1568),
                        (277, 1532), (90, 1570), (90, 1618), (65, 1618), (55, 1574), (0, 1300)])
    actor = g['cels'](SRC / 's7k1/poses.png', 3)
    for f in range(1, 46):
        im, q = base.copy(), sway(f)
        add(im, actor[phase(f, (13, 29))], 600, 405 + 3 * q + f, 1450, q * 2)
        im.alpha_composite(sign)          # the A-board stands nearer than the players
        if f >= 17:                       # card slides onto the screen, clipped to it
            card = Image.new('RGBA', SIZE)
            lettered(card, 'Bradford\nCity', (755 + max(0, 24 * (23 - f)), 1368), 40)
            screen = Image.new('L', SIZE)
            ImageDraw.Draw(screen).rounded_rectangle((660, 1292, 854, 1448), 24, fill=255)
            im.paste(card, (0, 0), Image.composite(card.getchannel('A'), Image.new('L', SIZE), screen))
        yield im


def s7k2():
    base = plate('s7k2')
    strip = Image.open(SRC / 's7k2/props.png').convert('RGBA')
    actor = [trim(strip.crop((a, 0, b, strip.height)))
             for a, b in ((20, 480), (484, 980), (1040, 1520), (1545, 2165))]
    for f in range(1, 34):
        im, q = base.copy(), sway(f)
        p = phase(f, (12, 23))
        add(im, actor[p], 595, (525, 430, 430)[p] + 5 * q, 1450 - 2.0 * f, q * 2)
        t = min(1, (f - 1) / 27)          # hung on the ladder just under Wimborne
        add(im, actor[3], 108, 466 + (798 - 466) * t + 2 * q * (t == 1),
            1390 + (1050 - 1390) * t, q * (3 if t < 1 else 1.2))
        yield im


def plank(f):
    w, h = 300, 76
    board = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(board)
    d.rounded_rectangle((2, 2, w - 3, h - 3), 10, fill='#f1ddac', outline='#3a2418', width=6)
    for x in (20, w - 20):
        d.ellipse((x - 6, h // 2 - 6, x + 6, h // 2 + 6), fill='#6b6058', outline='#2a1c14', width=2)
    words = Image.new('RGBA', (w, h))
    ImageDraw.Draw(words).text((w / 2, h / 2), 'part-timers', font=ImageFont.truetype(FONT, 40),
                               fill='#17356e', anchor='mm')
    shown = round(w * min(1, (f - 30) / 8)) if f >= 31 else 0
    if shown:                              # painted on from the brush side
        board.alpha_composite(words.crop((w - shown, 0, w, h)), (w - shown, 0))
    return board


def s7k3():
    base = plate('s7k3')
    # picnic table, mug and pot are the nearest layer: the players stand behind them
    parts = [
        [(0, 1390), (30, 1395), (65, 1400), (50, 1425), (95, 1415), (85, 1445), (135, 1418),
         (130, 1450), (172, 1440), (145, 1480), (188, 1488), (150, 1505), (168, 1535), (130, 1530),
         (145, 1555), (93, 1550), (82, 1580), (72, 1612), (165, 1600), (290, 1608), (365, 1620),
         (445, 1623), (447, 1650), (412, 1665), (415, 1690), (385, 1700), (460, 1920), (0, 1920)],
        [(166, 1564), (190, 1560), (238, 1562), (243, 1577), (258, 1580), (261, 1594), (250, 1612),
         (238, 1622), (234, 1642), (172, 1642), (168, 1600)],
    ]
    near = [layer(base, p) for p in parts]
    players = [trim(c) for c in runpy.run_path(str(SRC / 's1k1/render.py'))['player_cels']()]
    pat = pat_cels()
    for f in range(1, 45):
        im, q = base.copy(), sway(f)
        p = phase(f, (12, 23, 33))
        add(im, players[(0, 1, 3, 4)[p]], 420, 252 + 4 * q, 1642 - 40 * (p == 2), q * 2)
        for cut in near:
            im.alpha_composite(cut)
        im.alpha_composite(plank(f), (428, 1345))
        k = phase(f, (18, 35))
        left(im, pat[k], (490, 415, 490)[k], (742, 700, 745)[k] + 4 * q, 1650, q * (2, 1, 2)[k])
        yield im


if __name__ == '__main__':
    for sid, fn in (('s7k1', s7k1), ('s7k2', s7k2), ('s7k3', s7k3)):
        out = FIX / '079' / sid
        out.mkdir(parents=True, exist_ok=True)
        for f, im in enumerate(fn(), 1):
            im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)
