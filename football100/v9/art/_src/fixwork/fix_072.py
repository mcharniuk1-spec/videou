"""Repairs for 072 s4k1, s5k2, s6k3. Reads the original assets; writes only under fixwork/072.
usage: fix_072.py [--repro] shot..."""
import json, math, sys, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
import numpy as np
sys.dont_write_bytecode = True
FIX = Path(__file__).resolve().parent
SRC = FIX.parent / '072'

code = (SRC / 'compose.py').read_text()
for old, new in (
    ("spec = json.loads((folder / 'motion.json').read_text())", "spec = SPEC"),
    ("items.append((track, load_strip(folder / track['image'], len(track['keys']),\n                                       track.get('height'), track.get('gutters'), track.get('boxes'),\n                                       track.get('matte'), track.get('heights'))))",
     "items.append((track, LOADER(folder, track)))"),
    ("out = folder / 'frames'", "out = OUT"),
    ("{'sharp.png', 'bev.png', 'norm.png'}", "{'sharp.png', 'bev.png', 'norm.png'} or bool(track.get('character'))"),
):
    assert code.count(old) == 1, old
    code = code.replace(old, new)
C = {'__name__': 'compose_fix', '__file__': str(SRC / 'compose.py')}
exec(compile(code, 'compose_fix', 'exec'), C)

def main_blob(c):
    # drop detached strokes and neighbour-cel slivers: keep only large connected shapes
    from scipy import ndimage
    a = np.asarray(c).copy()
    lab, n = ndimage.label(a[:, :, 3] > 40, structure=np.ones((3, 3)))
    size = np.bincount(lab.ravel()); size[0] = 0
    a[:, :, 3] = np.where(size[lab] >= size.max() * .2, a[:, :, 3], 0)
    return Image.fromarray(a)

def loader(folder, t):
    if t.get('clean'):
        im = Image.open(folder / t['image']).convert('RGBA')
        cols = (np.asarray(im.getchannel('A')) > 150).sum(axis=0)
        n = len(t['keys']); w = im.width // (n * 8); cuts = [0]
        for i in range(1, n):
            m = round(im.width * i / n)
            cuts.append(m - w + int(np.argmin(cols[m - w:m + w])))
        cuts.append(im.width)
        return [C['shade_cel'](main_blob(im.crop((a, 0, b, im.height))), t['height'], t.get('matte'))
                for a, b in zip(cuts, cuts[1:])]
    if 'half' not in t:
        return C['load_strip'](folder / t['image'], len(t['keys']), t.get('height'), t.get('gutters'),
                               t.get('boxes'), t.get('matte'), t.get('heights'))
    # split one two-person strip into a single person per cel at the emptiest column
    im = Image.open(folder / t['image']).convert('RGBA')
    out, n = [], len(t['keys'])
    for i in range(n):
        pair = im.crop((round(im.width*i/n), 0, round(im.width*(i+1)/n), im.height))
        a = np.asarray(pair.getchannel('A')) > 150
        cols = a.sum(axis=0)
        lo, hi = int(pair.width*.38), int(pair.width*.62)
        cut = lo + int(np.argmin(cols[lo:hi]))
        full = C['shade_cel'](pair.copy(), t['height'], t.get('matte'))  # pair scale reference
        ys = np.where(a.any(axis=1))[0]
        scale = t['height'] / (ys[-1] - ys[0] + 1)
        part = pair.crop((0, 0, cut, pair.height) if t['half'] == 0 else (cut, 0, pair.width, pair.height))
        ph = np.where((np.asarray(part.getchannel('A')) > 150).any(axis=1))[0]
        out.append(C['shade_cel'](part, round((ph[-1]-ph[0]+1)*scale), t.get('matte')))
    return out

def run(shot, spec, out):
    out.mkdir(parents=True, exist_ok=True)
    C.update(SPEC=spec, OUT=out, LOADER=loader)
    sys.argv = ['x', shot]
    C['main']()

def spec_of(shot):
    return json.loads((SRC / shot / 'motion.json').read_text())

def s5k2():
    # smaller pair, moved right of the "Three weeks" lettering; feet stay on the same floor line
    s = spec_of('s5k2'); t = s['tracks'][0]
    t['height'] = 610
    t['clean'] = True
    t['character'] = True
    t['x'] = [[1, 818], [14, 828], [29, 822], [46, 836], [61, 840]]
    t['y'] = [[f, y + 40] for f, y in t['y']]
    return s

def s6k3():
    # three separate positions: Norm below the 4-0 board, Sharp centre, Bev right
    s = spec_of('s6k3'); norm, pair = s['tracks']
    norm.update(height=450)
    norm['x'] = [[1, 210], [13, 220], [27, 245], [52, 240]]
    norm['y'] = [[1, 1262], [15, 1255], [26, 1248], [52, 1260]]
    base = dict(pair); base['character'] = True
    sharp = dict(base, half=0, height=600, x=[[1, 575], [13, 592], [26, 578], [40, 570], [52, 566]],
                 y=[[f, y + 70] for f, y in pair['y']])
    bev = dict(base, half=1, height=560, x=[[1, 878], [13, 892], [26, 876], [40, 870], [52, 866]],
               y=[[f, y + 80] for f, y in pair['y']], rock=1.1, period=15)
    s['tracks'] = [norm, sharp, bev]
    return s

def s4k1():
    n = 41
    out = FIX / '072/s4k1'; out.mkdir(parents=True, exist_ok=True)
    d = SRC / 's4k1'
    load, ease, tween, sway = C['load_strip'], C['ease'], C['tween'], C['sway_cel']
    plate = ImageOps.fit(Image.open(d / 'plate.png').convert('RGBA'), (1080, 1920), Image.Resampling.LANCZOS)
    spec = spec_of('s4k1'); boots_t, phone_t, bev_t = spec['tracks']
    bev = load(d / 'bev.png', 3, 560, matte='thin')
    boots = load(d / 'boots.png', 1, 250)[0]
    phones = load(d / 'phone.png', 3, 125, boxes=phone_t['boxes'], matte='paper')
    phones = [main_blob(c) for c in phones]
    # Sharp: hoodie cels from s1k1 (boxes stop short of the drawn gutter lines)
    sharps = load(SRC / 's1k1/sharp.png', 5, 880, boxes=[(i/5 + .006, 0, (i+1)/5 - .006, 1) for i in range(5)])
    sharps = [main_blob(c) for c in sharps]
    # open door leaf, cut from the plate, used to close the doorway before he opens it
    leaf = plate.crop((563, 480, 682, 1200))
    x0, y0, x1, y1 = 334, 532, 679, 1178
    closed = ImageOps.mirror(leaf.crop((4, 52, 112, 668))).resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
    closed = ImageOps.mirror(closed)
    for f in range(1, n + 1):
        scene = plate.copy()
        opening = ease(min(1, max(0, (f - 13) / 10)))
        if f >= 18:  # Bev on the step, in the doorway
            k = 0 if f < 26 else 1 if f < 33 else 2
            c = sway(bev[k], 6 * math.sin(f * .29 + k))
            bx = tween([[18, 505], [28, 495], [41, 500]], f)
            by = 1205 + 4 * math.sin(f * .5)
            scene.alpha_composite(c, (round(bx - c.width / 2), round(by - c.height)))
        w = round((x1 - x0) * (1 - opening))
        if w > 3:  # hinge on the right
            scene.alpha_composite(closed.resize((w, y1 - y0), Image.Resampling.LANCZOS), (x1 - w, y0))
        def put(c, x, y):
            scene.alpha_composite(c, (round(x - c.width / 2), round(y - c.height / 2)))
        put(boots.rotate(1.7 * math.sin(f * math.tau / 12), C['RESAMPLE'], expand=True), 792, 1262 + f / 41)
        if f <= 16:
            k = max(i for i, a in enumerate(phone_t['keys']) if a <= f)
            put(phones[k].rotate(5 * math.sin(f * 2.1), C['RESAMPLE'], expand=True),
                tween(phone_t['x'], f) + 18 + 4 * math.sin(f * 2.4), tween(phone_t['y'], f) - 105)
        # large foreground Sharp at screen left: looks, reaches for the door, reacts
        k = 4 if f < 11 else 0 if f < 22 else 2 if f < 25 else 4
        c = sway(sharps[k], 6 * math.sin(f * .23 + 1))
        sx = tween([[1, 205], [11, 215], [20, 275], [24, 265], [32, 170], [41, 160]], f)
        sy = tween([[1, 960], [11, 950], [20, 935], [32, 965], [41, 955]], f) + 5 * math.sin(f * .37)
        scene.alpha_composite(c, (round(sx - c.width / 2), round(sy)))
        if f <= 6:
            C['wipe_boots'](scene, SRC / 'boots.png', f + 5)
        scene.convert('RGB').save(out / f'f{f:04d}.png', compress_level=3)

if __name__ == '__main__':
    args = sys.argv[1:]
    repro = '--repro' in args
    for shot in [a for a in args if a != '--repro']:
        if repro:
            run(shot, spec_of(shot), FIX / '072/_repro' / shot)
        elif shot == 's4k1':
            s4k1()
        else:
            run(shot, {'s5k2': s5k2, 's6k3': s6k3}[shot](), FIX / '072' / shot)
