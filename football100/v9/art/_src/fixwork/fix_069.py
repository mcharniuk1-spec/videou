"""069 s2k3: crop each pose inside its drawn panel border, keep the TEAM NEWS sign
in front of the sleeves so the lettering stays clean. Usage: fix_069.py repro|fix"""
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops

FIX = Path(__file__).resolve().parent
SRC = FIX.parent / '069'
sys.path.insert(0, str(SRC))
import composite, render
from sprites import flex

repro = sys.argv[1] == 'repro'
OUT = FIX / '069' / ('repro_s2k3' if repro else 's2k3')
OUT.mkdir(parents=True, exist_ok=True)

def save_render(shot, n, draw):
    bg = composite.plate(shot)
    for f in range(1, n+1):
        scene = bg.copy()
        draw(scene, f)
        scene.convert('RGB').save(OUT / f'f{f:04d}.png', compress_level=2)

if repro:
    render.render = save_render
    render.main('s2k3')
    sys.exit()

PAD_TOP, PAD_SIDE = 150, 110
SLEEVE, INK = (43, 37, 36, 255), (14, 10, 10, 255)

def cel(k):
    """Panel interior only, with sleeves continued upward past the old crop edges."""
    strip = Image.open(SRC / 's2k3/poses.png').convert('RGBA')
    art = strip.crop((k*724+24, 24, k*724+700, 700))
    art.putalpha(art.getchannel('A').point(lambda a: 0 if a < 50 else a))
    w, h = art.size
    out = Image.new('RGBA', (w + 2*PAD_SIDE, h + PAD_TOP))
    d = ImageDraw.Draw(out)
    alpha = art.getchannel('A')
    for side, x in (('l', 0), ('r', w-1)):
        ys = [y for y in range(int(h*.75)) if alpha.getpixel((x, y)) > 200]
        if len(ys) < 25:
            continue
        low = max(ys) + PAD_TOP
        ex, s = (PAD_SIDE + 3, -1) if side == 'l' else (PAD_SIDE + w - 4, 1)
        elbow = [(ex, low), (ex + s*48, low - 60), (ex + s*78, low - 150),
                 (ex + s*82, 0)]
        d.polygon([(ex - s*8, low - 3)] + elbow + [(ex - s*60, 0), (ex - s*8, PAD_TOP)], fill=SLEEVE)
        d.line(elbow, fill=INK, width=11, joint='curve')
    # continue the sleeves that left through the top edge (hidden behind the sign)
    top = art.crop((0, 2, w, 3)).resize((w, PAD_TOP))
    out.alpha_composite(top, (PAD_SIDE, 0))
    out.alpha_composite(art, (PAD_SIDE, PAD_TOP))
    return out

cels = [cel(k) for k in range(3)]
plate = composite.plate('s2k3')
# the sign painted on the plate, re-laid as a foreground layer
mask = Image.new('L', plate.size, 0)
ImageDraw.Draw(mask).rounded_rectangle((123, 744, 942, 922), radius=34, fill=255)
sign = plate.copy()
sign.putalpha(mask)

n, beats, keys = render.SHOTS['s2k3']

def draw(im, f):
    key = sum(f >= i for i in beats[1:])
    x, floor, w, a = composite.motion(keys, f)
    fase = f - beats[key]
    s = .75 * w / 720
    art = flex(cels[key], (3 + .3*fase) * math.sin(f*.83))
    art = art.rotate(.22*a + .5*math.sin(f*.72), composite.ROTATE, expand=False)
    art = art.resize((round(art.width*s), round(art.height*s)), composite.HQ)
    # top of the drawn panel sits just under the sign; bob follows the old motion
    top = 912 + .12*(floor - 1390) + 5*math.sin(f*.7) - PAD_TOP*s
    cx = 540 + .7*(x - 550)
    im.alpha_composite(art, (round(cx - art.width/2), round(top)))
    im.alpha_composite(sign)
    if f >= n-5:
        composite.whip(im, f-(n-5), 1)

save_render('s2k3', n, draw)
