"""Second repair of 072 s4k1: the door is a real perspective swing of the plate's own leaf.
Writes only under fixwork/r2/072/s4k1. usage: python3 -B fix_072_r2.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
import numpy as np
from scipy import ndimage
import fix_072 as F

C, SRC = F.C, F.SRC
OUT = Path(__file__).resolve().parent / 'r2/072/s4k1'
d = SRC / 's4k1'
raw = Image.open(d / 'plate.png').convert('RGBA')          # 941x1672, door open
SX, SY = 1080 / raw.width, 1920 / raw.height

def fit(im):
    return ImageOps.fit(im, (1080, 1920), Image.Resampling.LANCZOS)

# --- the same hallway without the open leaf (only the parts outside the doorway need restoring)
def restored():
    a = np.asarray(raw).copy()
    src = np.asarray(raw)
    mask = Image.new('L', raw.size, 0)
    ImageDraw.Draw(mask).polygon([(489, 468), (574, 414), (595, 413), (595, 1052), (573, 1053), (486, 995)], fill=255)
    m = np.asarray(mask) > 0
    for y, x in zip(*np.nonzero(m)):
        if y < 471:                      # transom and lintel
            if x >= 580 or (x >= 566 and y < 437):
                a[y, x] = src[412, x]    # frame uprights run straight down
            elif y >= 437:
                a[y, x] = src[y, 470]    # plain lintel bar
            else:
                a[y, x] = src[y, x - 69]  # next pane to the left
        elif y >= 1022:                  # threshold and floor below the leaf
            a[y, x] = src[y, 864 - x] if x >= 580 else src[y, 470 if y < 1037 else 530]
    return Image.fromarray(a)

empty = restored()

# --- door face and edge, rectified from the plate
S = 4
big = raw.resize((raw.width * S, raw.height * S), Image.Resampling.LANCZOS)

def coeffs(dst, src):
    """perspective coefficients mapping destination points to source points"""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))

FACE = [(492.5, 469), (576, 418.5), (576, 1044), (492.5, 991)]
EDGE = [(576, 418.5), (590, 417), (590, 1043), (576, 1044)]
FW, FH = 296 * S, 555 * S
rect = lambda w, h: [(0, 0), (w, 0), (w, h), (0, h)]
face = big.transform((FW, FH), Image.Transform.PERSPECTIVE,
                     coeffs(rect(FW, FH), [(x * S, y * S) for x, y in FACE]), Image.Resampling.BICUBIC)
edge = big.transform((14 * S, FH), Image.Transform.PERSPECTIVE,
                     coeffs(rect(14 * S, FH), [(x * S, y * S) for x, y in EDGE]), Image.Resampling.BICUBIC)

def door(scene, t):
    """t = 0 closed in the frame, 1 = exactly where the plate draws it"""
    lerp = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    tl = lerp((294, 470), FACE[0]); bl = lerp((294, 1029), FACE[3])
    tr = lerp((590, 470), FACE[1]); br = lerp((590, 1029), FACE[2])
    htr = lerp((590, 470), EDGE[1]); hbr = lerp((590, 1029), EDGE[2])
    K = 2
    up = lambda q: [(x * SX * K, y * SY * K) for x, y in q]
    layer = Image.new('RGBA', (1080 * K, 1920 * K))
    for tex, quad in ((face, [tl, tr, br, bl]), (edge, [tr, htr, hbr, br])):
        q = up(quad)
        if q[1][0] - q[0][0] < 1.5:
            continue
        warped = tex.transform(layer.size, Image.Transform.PERSPECTIVE,
                               coeffs(q, rect(*tex.size)), Image.Resampling.BICUBIC)
        mask = Image.new('L', layer.size, 0)
        ImageDraw.Draw(mask).polygon(q, fill=255)
        layer.paste(warped, (0, 0), mask)
    ImageDraw.Draw(layer).line(up([tl, tr, htr, hbr, br, bl, tl]), fill=(14, 18, 30, 255), width=6, joint='curve')
    scene.alpha_composite(layer.resize((1080, 1920), Image.Resampling.LANCZOS))

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ease, tween, sway, blob = C['ease'], C['tween'], C['sway_cel'], F.main_blob
    openp, emptyp = fit(raw), fit(empty)
    spec = F.spec_of('s4k1'); _, phone_t, _ = spec['tracks']
    bev = [blob(c) for c in C['load_strip'](d / 'bev.png', 3, 475, matte='thin')]
    boots = C['load_strip'](d / 'boots.png', 1, 250)[0]
    # on the bench the boots are not hanging: keep only the two boot silhouettes
    keep = Image.new('L', (816, 1000), 0)
    ImageDraw.Draw(keep).polygon([(0, 1000), (0, 700), (150, 585), (268, 445), (300, 427), (362, 427),
        (385, 445), (420, 388), (505, 385), (522, 450), (570, 440), (595, 440), (585, 400), (615, 362),
        (690, 360), (765, 470), (816, 590), (816, 1000)], fill=255)
    keep = keep.resize(boots.size, Image.Resampling.LANCZOS)
    boots.putalpha(Image.fromarray(np.minimum(np.asarray(boots.getchannel('A')), np.asarray(keep))))
    boots = blob(boots)
    phones = [blob(c) for c in C['load_strip'](d / 'phone.png', 3, 125, boxes=phone_t['boxes'], matte='paper')]
    sharps = [blob(c) for c in C['load_strip'](SRC / 's1k1/sharp.png', 5, 880,
              boxes=[(i/5 + .006, 0, (i+1)/5 - .006, 1) for i in range(5)])]
    jamb = round(294 * SX)  # left door frame: Bev steps out from behind it
    def solid(c):  # the paper matte also punched the white glow out of the screen: close that hole
        px = np.asarray(c).copy()
        inside = ndimage.binary_fill_holes(px[:, :, 3] > 128)
        lab, n = ndimage.label(inside & (px[:, :, 3] <= 128))
        if n:
            glow = int(np.argmax(np.bincount(lab.ravel())[1:])) + 1
            px[(lab > 0) & (lab != glow)] = (34, 32, 38, 255)   # specks in the dark bezel
            px[ndimage.binary_dilation(lab == glow, iterations=2)] = (222, 248, 255, 255)
        return Image.fromarray(px)
    phones = [solid(c) for c in phones]
    for f in range(1, 42):
        t = ease(min(1, max(0, (f - 11) / 11)))
        if t >= 1:
            scene = openp.copy()
        else:
            scene = emptyp.copy()
            door(scene, t)
        if f >= 23:
            k = 0 if f < 32 else 1 if f < 36 else 2
            c = sway(bev[k], 5 * math.sin(f * .29 + k))
            step = min(1, (f - 21) / 5)  # quick step in, fully clear of the frame by f26
            bx = jamb + 75 + (520 - jamb - 75) * (1 - (1 - step) ** 2)
            by = 1180 - 9 * abs(math.sin((f - 21) * math.pi / 2.5)) * (1 - step) + 2 * math.sin(f * .5)
            layer = Image.new('RGBA', scene.size)
            layer.alpha_composite(c, (round(bx - c.width / 2), round(by - c.height)))
            layer.paste((0, 0, 0, 0), (0, 0, jamb, 1920))
            scene.alpha_composite(layer)
        def put(c, x, y):
            scene.alpha_composite(c, (round(x - c.width / 2), round(y - c.height / 2)))
        put(boots.rotate(1.7 * math.sin(f * math.tau / 12), C['RESAMPLE'], expand=True), 792, 1262 + f / 41)
        if f <= 16:  # phone buzzing on top of the boots
            k = 2   # the only cel without a grey paper rim; buzz comes from rock and shake
            put(phones[k].rotate(5 * math.sin(f * 2.1), C['RESAMPLE'], expand=True),
                tween(phone_t['x'], f) + 18 + 4 * math.sin(f * 2.4), tween(phone_t['y'], f) - 46)
        # foreground Sharp: waits, reaches toward the door, steps aside as Bev appears
        k = 2 if 11 <= f < 22 else 4
        c = sway(sharps[k], 6 * math.sin(f * .23 + 1))
        sx = tween([[1, 205], [10, 212], [15, 258], [21, 250], [30, 195], [41, 188]], f)
        sy = tween([[1, 1045], [11, 1038], [20, 1028], [30, 1050], [41, 1042]], f) + 5 * math.sin(f * .37)
        scene.alpha_composite(c, (round(sx - c.width / 2), round(sy)))
        if f <= 6:
            C['wipe_boots'](scene, SRC / 'boots.png', f + 5)
        scene.convert('RGB').save(OUT / f'f{f:04d}.png', compress_level=3)

if __name__ == '__main__':
    main()
