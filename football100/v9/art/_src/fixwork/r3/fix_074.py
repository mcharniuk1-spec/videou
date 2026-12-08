"""Repair 074 s3k3, s5k3, s7k2. Reads originals; writes full frames to v9/art/_src/patch/074/.
usage: fix_074.py [s3k3 s5k3 s7k2]"""
import math, runpy, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
sys.dont_write_bytecode = True
SRC = Path(__file__).resolve().parents[2]
M = runpy.run_path(str(SRC / '074/render_074.py'), run_name='r074')
load, atlas, add, trim, scoreboard, tag = (M[k] for k in ('load', 'atlas', 'add', 'trim', 'scoreboard', 'tag'))
SIZE, R, B, COUNTS = M['SIZE'], M['R'], M['B'], M['COUNTS']
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'

ease = lambda u: u*u*(3 - 2*u)
clip = lambda u: max(0.0, min(1.0, u))
lerp = lambda a, b, u: a + (b - a)*u

def plate(name):
    return ImageOps.fit(load('shared/%s.png' % name), SIZE, R).convert('RGBA')

def parts(im, count=1):
    """Largest `count` connected figures, left to right; drops detached ticks and arrows."""
    a = np.array(im)
    lab, n = ndimage.label(a[..., 3] > 20, structure=np.ones((3, 3)))
    size = ndimage.sum_labels(np.ones_like(lab), lab, range(1, n + 1))
    out = []
    for i in np.argsort(size)[::-1][:count]:
        keep = ndimage.binary_dilation(lab == i + 1, iterations=2)
        b = a.copy()
        b[..., 3] = np.where(keep, a[..., 3], 0)
        out.append((np.nonzero(keep.any(0))[0][0], Image.fromarray(b)))
    return [trim(p) for _, p in sorted(out, key=lambda t: t[0])]

def shadow(im, x, y, w, strength=105):
    layer = Image.new('RGBA', SIZE, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((x - w/2, y - w*.09, x + w/2, y + w*.09), fill=(6, 14, 20, strength))
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(9)))

def stand(im, sprite, x, foot, scale, angle=0):
    add(im, sprite, x, foot, h=round(sprite.height*scale), angle=angle)

def tactics_parker(cel, t):
    """Parker's board with the upward arrow; the claret magnet sits t of the way up."""
    c = cel.copy()
    d = ImageDraw.Draw(c)
    x, low, high = 222, 560, 318
    d.line((x, low, x, high), fill='#1d2230', width=7)
    d.polygon(((x - 17, high + 6), (x + 17, high + 6), (x, high - 22)), fill='#1d2230')
    y = lerp(low, high + 34, t)
    d.ellipse((x - 25, y - 25, x + 25, y + 25), fill='#8f1f43', outline='#2d1520', width=6)
    d.ellipse((x - 13, y - 15, x - 1, y - 5), fill='#e2909f')
    return c

def s3k3(f, n, A):
    im = A['field'].copy()
    ball, run, kick, bend, lift, hold = (A[k] for k in ('ball', 'run', 'kick', 'bend', 'lift', 'hold'))
    # third goal: board is complete and nothing stands in front of it
    turn = max(0, 1 - abs(f - 17)/4)
    scoreboard(im, A['board'], (2, 0) if f < 17 else (3, 0), 800, 395, width=400,
               flip=0)
    if turn > .2:                                # home slot (left) card flips over
        bh = round(A['board'].height*400/A['board'].width)
        add(im, A['blank'], 800 - round(.5*400*.36), 395 + round(bh*.345), w=round(88*(1.15 - turn)), h=round(bh*.62))
    ballpos = None
    if f <= 8:                                   # run onto the loose ball
        u = (f - 1)/7
        x, foot = lerp(900, 700, u), 1060 - 14*abs(math.sin(f*.8))
        shadow(im, x, 1063, 190)
        stand(im, run, x, foot, .55, angle=2*math.sin(f*.7))
        ballpos = (565, 1035, 50, f*8)
    elif f <= 17:                                # tap in; ball rolls into the net
        u = clip((f - 9)/6)
        shadow(im, 695 - 25*u, 1063, 190)
        stand(im, kick, 695 - 25*u, 1060, .55, angle=-3*u)
        ballpos = (lerp(565, 330, u), lerp(1035, 868, u) - 40*math.sin(math.pi*u), round(lerp(50, 34, u)), f*30)
    elif f <= 25:                                # scoops it out of the net
        u = ease((f - 18)/7)
        x, foot, sc = lerp(420, 440, u), lerp(925, 950, u), .42
        shadow(im, x, foot, 130)
        stand(im, bend, x, foot + 3*math.sin(f), sc)
        ballpos = (x - bend.width*sc*.30, foot - lerp(18, 62, u), 34, f*6)
    elif f <= 33:                                # carries it out towards the dugout
        u = ease((f - 26)/7)
        x, foot, sc = lerp(440, 355, u), lerp(970, 1520, u), lerp(.48, .98, u)
        shadow(im, x, foot, 270*sc)
        stand(im, lift, x, foot - 12*abs(math.sin(f*1.3))*(1 - u), sc)
    else:                                        # tucked under his arm, beaming
        q = math.sin(f*.5)
        shadow(im, 355, 1530, 280)
        stand(im, hold, 355 + 4*q, 1530 + 3*q, .98 + .006*q, angle=1.1*q)
    if ballpos:
        bx, by, d, ang = ballpos
        add(im, ball, bx, by + d/2, w=d, h=d, angle=ang)
    # Parker behind the goalscorer: frozen, magnet slides to the bottom of the arrow
    slide = ease(clip((f - 25)/13))
    cel = tactics_parker(A['parker'], .92*(1 - slide))
    add(im, cel, 805, 1932 + 3*math.sin(f*.2)*(f < 25), h=708)
    if f >= n - 5:                               # board wipe, continues in s4k1
        i = f - n + 5
        add(im, A['scheme'], -1190 + i*255, 1705, w=1300, h=1265, angle=-26)
    tag(im, 'Hat-trick', (420, 270), size=70)
    return im

def s5k3(f, n, A):
    u = ease((f - 1)/(n - 1))
    z = 1.10
    w, h = SIZE[0]/z, SIZE[1]/z
    y0 = lerp(0, SIZE[1] - h, u)                 # tilt down, board to dugout
    im = A['score'].resize(SIZE, R, box=((SIZE[0] - w)/2, y0, (SIZE[0] + w)/2, y0 + h))
    dy = lerp(70, -70, u)
    k = 0 if f < 15 else 1 if f < 31 else 2
    gwil = A['gwil'][k]
    q = math.sin(f*.42)
    if k == 2 and f < 40:
        gwil = ImageOps.mirror(gwil)             # glance across to Parker, then back up
    foot = 1722 + dy
    shadow(im, 285, foot - 4, 300)
    stand(im, gwil, 285 + 5*math.sin(f*1.4)*(k == 0), foot + 2*q, .80, angle=(.5 if k else 1.4)*q)
    turn = max(0, 1 - abs(f - 25)/6)
    board_y = 575 + dy
    scoreboard(im, A['board'], (3, 1) if f < 25 else (3, 2), 540, board_y, width=744,
               flip=turn, card=A['blank'])
    magnet = .5*ease(clip((f - 26)/12))
    cel = tactics_parker(A['parker'], magnet)
    add(im, cel, 800, 1995 + dy + 3*math.sin(f*.23), h=800, angle=-1.5*ease(clip((f - 33)/5)))
    if f >= 31:                                  # caption lands with the new card
        tag(im, '3-2', (540, round(board_y) - 255), size=70)
    if f >= n - 5:                               # whip pan into s6k1, no edge stretching
        a = (f - n + 6)/6
        z = 1 + .34*a*a
        w, h = SIZE[0]/z, SIZE[1]/z
        x0 = (SIZE[0] - w)*(.5 + .5*a)
        im = im.resize(SIZE, R, box=(x0, (SIZE[1] - h)*.2, x0 + w, (SIZE[1] - h)*.2 + h))   # keeps the caption whole
        arr = np.asarray(im.convert('RGB'), dtype=np.float32)
        arr = ndimage.uniform_filter1d(arr, size=max(1, int(46*a*a)), axis=1, mode='nearest')
        im = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    return im

# Visible part of each small blank card, traced along the glove edge (6x coords of a crop at x0).
CARD_TWO_LEFT = (50, [(80,0),(550,0),(550,610),(265,610),(272,590),(262,560),(255,540),(235,525),
                      (200,505),(150,490),(95,488),(80,480)])
CARD_TWO_RIGHT = (160, [(80,0),(545,0),(560,488),(540,481),(495,480),(440,497),(398,518),(382,545),
                        (383,570),(368,590),(366,645),(100,645)])
CARD_ONE = (190, [(60,0),(520,0),(530,478),(500,468),(450,470),(395,486),(342,505),(330,530),(338,555),
                  (322,578),(312,600),(310,640),(80,640)])

def clear_cards(sprite, cards):
    """Remove the small blank cards only (gloves untouched) so the lettered cards sit in his hands."""
    mask = Image.new('L', (sprite.width*6, sprite.height*6), 0)
    for x0, pts in cards:
        ImageDraw.Draw(mask).polygon([(x0*6 + x, y) for x, y in pts], fill=255)
    a = np.array(sprite)
    cut = np.asarray(mask.resize(sprite.size, B), dtype=np.float32)/255
    a[..., 3] = (a[..., 3]*(1 - cut)).astype(np.uint8)
    return Image.fromarray(a)

def sign(label, w=270, h=184):
    s = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=18, fill='#f7e7bd', outline='#1c1a1e', width=8)
    d.rounded_rectangle((17, 17, w - 18, h - 18), radius=10, outline='#c9a86a', width=4)
    size = 64                                    # both cards share the size that fits UNBEATEN
    font = ImageFont.truetype(FONT, size)
    while font.getlength('UNBEATEN') > w - 38:
        size -= 1
        font = ImageFont.truetype(FONT, size)
    d.text((w/2, h*.40), label, font=font, fill='#1c1a22', anchor='mm')
    return s

def s7k2(f, n, A):
    im = A['touch'].copy()
    k = 0 if f < 12 else 1 if f < 29 else 2
    parker, gwil = A['duo'][k]
    SC = 1.20
    q = math.sin(f*.42)
    sag = ease(clip((f - 35)/8))                 # proud, then deflated
    shadow(im, 235, 1766, 270)
    shadow(im, 700, 1770, 330)
    add(im, parker, 235, 1770 + 3*q*(1 - sag), h=round(parker.height*SC*(1 - .022*sag)), angle=1.6*sag + .4*q*(1 - sag))
    bob = 5*q if k else 2*q
    gh = round(gwil.height*SC)
    left, top = 700 - gwil.width*SC/2, 1775 + bob - gh
    cards = []
    if k == 1:
        rise = 1 - ease(clip((f - 12)/4))
        cards = [('UNBEATEN', left + 240*SC, top + 100*SC + 45*rise)]
    elif k == 2:
        slide = 1 - ease(clip((f - 29)/6))
        cards = [('UNBEATEN', left + 103*SC - 72, top + 103*SC),
                 ('1 GAME', left + 214*SC + 72 + 30*slide, top + 103*SC)]
    for label, cx, bottom in cards:
        add(im, sign(label), cx, bottom + 30, w=270, h=184)    # card sits down inside the fist
    add(im, gwil, 700, 1775 + bob, h=gh)
    tag(im, 'Unbeaten: one game', (540, 430), size=64)
    return im

def assets(sid):
    if sid == 's3k3':
        p = atlas(load('s3k3/poses.png'), 5)
        k2 = atlas(load('s3k2/poses.png'), 5)
        return dict(field=plate('field'), ball=trim(load('../079/s1k2/ball.png')),
                    board=trim(load('shared/board.png')), blank=atlas(load('shared/readout.png'), 3)[2],
                    scheme=trim(load('shared/tactics.png')),
                    run=ImageOps.mirror(parts(p[0])[0]), kick=ImageOps.mirror(parts(k2[2])[0]),
                    bend=ImageOps.mirror(parts(p[2])[0]), lift=parts(p[3])[0], hold=parts(p[4])[0],
                    parker=parts(atlas(load('s1k3/poses.png'), 3)[0])[0])
    if sid == 's5k3':
        return dict(score=plate('score'), board=trim(load('shared/board.png')),
                    blank=atlas(load('shared/readout.png'), 3)[2],
                    gwil=[parts(p)[0] for p in atlas(load('s5k3/poses.png'), 3)],
                    parker=parts(atlas(load('s1k3/poses.png'), 3)[0])[0])
    duo = [parts(p, 2) for p in atlas(load('s7k2/poses.png'), 3)]
    duo[1][1] = clear_cards(duo[1][1], [CARD_ONE])
    duo[2][1] = clear_cards(duo[2][1], [CARD_TWO_LEFT, CARD_TWO_RIGHT])
    return dict(touch=plate('touch'), duo=duo)

def main(sids):
    for sid in sids:
        n, A = COUNTS[sid], assets(sid)
        out = SRC / 'patch/074' / sid
        out.mkdir(parents=True, exist_ok=True)
        for f in range(1, n + 1):
            {'s3k3': s3k3, 's5k3': s5k3, 's7k2': s7k2}[sid](f, n, A).convert('RGB').save(
                out / f'f{f:04d}.png', compress_level=2)
        print(sid, n)

if __name__ == '__main__':
    main(sys.argv[1:] or ['s3k3', 's5k3', 's7k2'])
