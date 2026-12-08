"""079 s6k2: cut the prop cels inside their drawn panel frames, keep the Wimborne card pinned and
readable beside Boreham Wood, and paint the second tally stroke without covering either card.
Writes only under _src/patch/079/s6k2.  usage: python3 -B fix_079_s6k2.py"""
import math, runpy, sys
sys.dont_write_bytecode = True
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1]
SRC = ART / '079'
OUT = ART / 'patch/079/s6k2'
g = runpy.run_path(str(SRC / 'finish_079.py'))            # helpers only
SIZE, R, B = g['SIZE'], g['R'], g['B']
sheet = Image.open(SRC / 's6k2/props.png').convert('RGBA')
INSET = 8
PANELS = [(5, 539), (548, 1081), (1091, 1625), (1634, 2167)]      # frame lines, y 94..629
PAD = 900

def cel(i, arm=None, bottom=False):
    """one prop on a padded canvas; `arm` = direction the limb continues past the panel frame.
    returns image and the offset that maps sheet coordinates to canvas coordinates"""
    x0, x1 = PANELS[i]
    box = (x0 + INSET, 94 + INSET, x1 - INSET, 629 - INSET)
    mask = Image.new('L', (sheet.width * 4, sheet.height * 4))
    ImageDraw.Draw(mask).rounded_rectangle([v * 4 for v in box], radius=64, fill=255)
    a = np.asarray(sheet).copy()
    a[:, :, 3] = np.minimum(a[:, :, 3], np.asarray(mask.resize(sheet.size, R)))
    a = a[box[1]:box[3], box[0]:box[2]]
    lab, n = ndimage.label(a[:, :, 3] >= 120, structure=np.ones((3, 3)))
    size = ndimage.sum(a[:, :, 3] >= 120, lab, range(1, n + 1))
    keep = ndimage.binary_dilation(lab == 1 + int(size.argmax()), iterations=2)
    a[:, :, 3] = np.where(keep, a[:, :, 3], 0)
    h, w = a.shape[:2]
    can = np.zeros((h + 2 * PAD, w + 2 * PAD, 4), np.uint8)
    can[PAD:PAD + h, PAD:PAD + w] = a
    if arm:   # slide every outside pixel back along the limb until it meets the drawing again
        ux, uy = np.array(arm, float) / math.hypot(*arm)
        todo = np.ones(can.shape[:2], bool)
        # only past the frame sides the limb actually crosses
        todo[:] = False
        todo[:, PAD + w - 6:] = True
        if bottom:
            todo[PAD + h - 6:, :] = True
        ys, xs = np.nonzero(todo)
        out = can.copy()
        pending = np.ones(len(ys), bool)
        for t in range(1, PAD):
            sx = np.round(xs - ux * t).astype(int)
            sy = np.round(ys - uy * t).astype(int)
            inside = pending & (sx >= PAD) & (sx < PAD + w - 6) & (sy >= PAD) & (sy < PAD + h - 6)
            out[ys[inside], xs[inside]] = can[sy[inside], sx[inside]]
            pending &= ~inside
            if not pending.any():
                break
        lab, n = ndimage.label(out[:, :, 3] >= 120, structure=np.ones((3, 3)))   # drop stray streaks
        size = ndimage.sum(out[:, :, 3] >= 120, lab, range(1, n + 1))
        keep = ndimage.binary_dilation(lab == 1 + int(size.argmax()), iterations=2)
        out[:, :, 3] = np.where(keep, out[:, :, 3], 0)
        can = out
    return Image.fromarray(can), (PAD - box[0], PAD - box[1])

def place(im, art, anchor, at, scale, angle=0, mirror=False):
    """paste `art` scaled and rotated (CCW) about sheet point `anchor`, which lands on `at`"""
    c, (ox, oy) = art
    ax, ay = anchor[0] + ox, anchor[1] + oy
    if mirror:
        c, ax = c.transpose(Image.Transpose.FLIP_LEFT_RIGHT), c.width - 1 - ax
    t = math.radians(angle)
    cs, sn = math.cos(t) / scale, math.sin(t) / scale
    # inverse map: output pixel -> canvas pixel
    coeff = (cs, -sn, ax - cs * at[0] + sn * at[1], sn, cs, ay - sn * at[0] - cs * at[1])
    k = 2
    big = c.transform((SIZE[0] * k, SIZE[1] * k), Image.Transform.AFFINE,
                      (coeff[0] / k, coeff[1] / k, coeff[2], coeff[3] / k, coeff[4] / k, coeff[5]), B)
    im.alpha_composite(big.resize(SIZE, R))

smooth = lambda a, b, f: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (f - a) / (b - a))))
CARD = (742, 850)                      # pinned position, beside Boreham Wood
CARD_SCALE = .86
PIN = (CARD[0] - 2, CARD[1] - 70)
STROKE = ((356, 1048), (347, 1124))    # second tally, next to the first

def pinned_card(art):
    """the very card Pat was holding, with the thumb replaced by the card's own paper and edge"""
    c, (ox, oy) = art
    a = np.asarray(c)
    s4 = lambda pts: [((x + ox) * 4, (y + oy) * 4) for x, y in pts]
    def poly(pts):
        m = Image.new('L', (c.width * 4, c.height * 4))
        ImageDraw.Draw(m).polygon(s4(pts), fill=255)
        return np.asarray(m.resize(c.size, R))
    edge = [(23, 262), (30, 253), (352, 214), (361, 221), (389, 420), (381, 431), (56, 473), (48, 466)]
    quad = poly(edge)
    thumb = poly([(286, 362), (297, 349), (312, 347), (336, 349), (360, 364), (400, 382), (400, 450), (320, 450), (292, 405)])
    ys, xs = np.mgrid[0:c.height, 0:c.width]
    sx = xs - 110                                # clean paper below the lettering, left of the thumb
    floor = np.round(473 - (sx - ox - 56) * .125 - 16).astype(int) + oy
    clone = a[np.clip(np.where(ys + 36 > floor, 2 * floor - ys - 36, ys + 36), 0, c.height - 1), np.clip(sx, 0, c.width - 1)]
    out = np.where((thumb > 127)[:, :, None], clone, a).copy()
    out[:, :, 3] = quad
    img = Image.fromarray(out)
    box = lambda x, y: (x + ox - 13, y + oy - 13, x + ox + 13, y + oy + 13)
    screw = c.crop(box(66, 451))                  # fourth screw, copied from the lower left
    dot = Image.new('L', screw.size)
    ImageDraw.Draw(dot).ellipse((2, 2, 24, 24), fill=255)
    img.paste(screw, box(364, 414)[:2], dot)
    k = 4
    line = Image.new('RGBA', (c.width * k, c.height * k))
    ImageDraw.Draw(line).line(s4(edge + edge[:2]), fill=(24, 14, 10, 255), width=5 * k, joint='curve')
    img.alpha_composite(line.resize(c.size, R))
    return img, (ox, oy)

def pin_head(im):
    k = 4
    p = Image.new('RGBA', (48 * k, 48 * k))
    d = ImageDraw.Draw(p)
    d.ellipse((7 * k, 10 * k, 43 * k, 46 * k), fill=(60, 30, 10, 90))
    d.ellipse((5 * k, 5 * k, 39 * k, 39 * k), fill='#c8201c', outline='#240806', width=4 * k)
    d.ellipse((13 * k, 11 * k, 22 * k, 18 * k), fill='#ffd9cf')
    im.alpha_composite(p.resize((48, 48), R), (PIN[0] - 22, PIN[1] - 22))

def render():
    plate = g['ImageOps'].fit(Image.open(SRC / 's6k2/plate.png').convert('RGBA'), SIZE, R)
    offer = cel(0, arm=(.62, 1), bottom=True)
    pinner = cel(1, arm=(1, .45))
    brush = cel(2, arm=(1, .3))
    card = pinned_card(offer)
    OUT.mkdir(parents=True, exist_ok=True)
    for f in range(1, 45):
        im, q = plate.copy(), g['sway'](f)
        if f <= 12:                    # Pat brings the card in
            t = 1 - smooth(1, 11, f)
            place(im, offer, (197, 342), (CARD[0] + 150 * t + 4 * q * t, CARD[1] + 60 * t + 3 * q * t),
                  CARD_SCALE, q * 2 * t)
        else:
            place(im, card, (197, 342), CARD, CARD_SCALE, 0)
        if 13 <= f <= 25:              # thumb the pin home, then draw back
            d = 70 * (1 - smooth(13, 17, f)) + 130 * smooth(22, 26, f)
            hand = (pinner[0], pinner[1])
            if f >= 16:                # needle is inside the card
                a = pinner[0].copy()
                ox, oy = pinner[1]
                ImageDraw.Draw(a).rectangle((590 + ox, 415 + oy, 648 + ox, 490 + oy), fill=(0, 0, 0, 0))
                hand = (a, pinner[1])
            place(im, hand, (615, 396), (PIN[0] + .9 * d + 2 * q, PIN[1] - .42 * d + 2 * q), .66, 34 + q * 1.2)
        if f >= 26:
            pin_head(im)
            paint = smooth(29, 41, f)
            (x0, y0), (x1, y1) = STROKE
            tip = (x0 + (x1 - x0) * paint, y0 + (y1 - y0) * paint)
            if paint > 0:
                d = ImageDraw.Draw(im)
                d.line((x0, y0, *tip), fill='#161310', width=15)
                for px, py in ((x0, y0), tip):
                    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill='#161310')
            enter = 1 - smooth(26, 29, f)
            leave = smooth(41, 44, f)
            place(im, brush, BRISTLE, (tip[0] - 300 * enter - 30 * leave, tip[1] + 120 * enter + 66 * leave),
                  BRUSH_SCALE, BRUSH_ANGLE + q * 1.5, mirror=True)
        im.convert('RGB').save(OUT / f'f{f:04d}.png', compress_level=2)

BRISTLE, BRUSH_SCALE, BRUSH_ANGLE = (1150, 535), .55, 42

if __name__ == '__main__':
    render()
