"""072 s2k3: continue the hallway ceiling into the blank top band; keep Sharp off the 299 counter.
072 s7k3: reframe the plate so the sign sits above the group's heads.
Runs a patched copy of ../../072/compose.py; writes only under _src/patch/072.
usage: python3 -B fix_072_s2k3_s7k3.py [--repro] shot..."""
import json, sys
sys.dont_write_bytecode = True
from pathlib import Path
from PIL import Image
import numpy as np

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1]
SRC = ART / '072'
LZ = Image.Resampling.LANCZOS

def ceiling_plate():
    """one-point perspective: a x2 copy (about the vanishing point) of the ceiling and its lamps
    fills everything above the old front moulding; the two side cornices are slid along their
    own slopes to the picture edges"""
    raw = Image.open(SRC / 's2k3/plate.png').convert('RGBA')
    vx, vy, k = 413, 880, 2.0
    base = np.asarray(raw)
    h, W = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:W].astype(float)
    smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    # bottom edge of each side cornice, and its vertical thickness
    left, right = 530 + .81 * xx, 624 - .62 * (xx - 741)
    TL, TR = 62, 56

    def ceiling_only(im):
        """mirror ceiling texture over the walls and cornices so the copy carries neither"""
        a = np.asarray(im)
        out = a.copy()
        for y in range(519, 880):
            lo = int(np.ceil((y - 530 + TL + 6) / .81))
            hi = int((624 - (y + TR + 6)) / .62 + 741)
            if hi - lo < 40:
                continue
            idx = np.arange(W)
            span = hi - lo
            t = np.mod(idx - lo, 2 * span)
            idx = lo + np.where(t > span, 2 * span - t, t)
            out[y] = a[y, np.clip(idx, 0, W - 1)]
        return Image.fromarray(out)

    w = smooth((yy - 519) / 30)[:, :, None]
    cur = raw
    for _ in range(2):
        big = ceiling_only(cur).transform(raw.size, Image.Transform.AFFINE,
                                          (1 / k, 0, vx - vx / k, 0, 1 / k, vy - vy / k), Image.Resampling.BICUBIC)
        out = base * w + np.asarray(big, float) * (1 - w)
        cur = Image.fromarray(np.round(out).clip(0, 255).astype('uint8'))
    out = np.asarray(cur, float).copy()
    for edge, thick, step, rows, side in ((left, TL, 60, 48.6, xx < 260), (right, TR, -60, 37.2, xx > 640)):
        d = edge - yy                                   # height above the cornice's lower edge
        alpha = smooth((d + 3) / 3) * smooth((thick + 3 - d) / 3) * smooth((600 - yy) / 24) * side
        ys, xs = np.nonzero(alpha > 0)
        n = np.ceil((600 - ys) / rows).astype(int).clip(0)
        sx = np.clip(xs + n * step, 0, W - 1)
        sy = np.clip(np.round(ys + n * rows).astype(int), 0, h - 1)
        a = alpha[ys, xs][:, None]
        out[ys, xs] = base[sy, sx] * a + out[ys, xs] * (1 - a)
    out[:12, 370:500] = out[24:12:-1, 370:500]       # tip of a further lamp poking in at the top
    path = HERE / 's2k3_plate.png'
    Image.fromarray(np.round(out).astype('uint8')).save(path)
    return path

def pitch_plate():
    """zoom about the lower left corner: the whole sign moves up, clear of the heads"""
    from PIL import ImageOps
    k = 1.18
    full = ImageOps.fit(Image.open(SRC / 's7k3/plate.png').convert('RGB'), (1080, 1920), LZ)
    box = (0, 1920 - 1920 / k, 1080 / k, 1920)
    path = HERE / 's7k3_plate.png'
    full.resize((1080, 1920), LZ, box=box).save(path)
    return path

def spec_of(shot, repro):
    s = json.loads((SRC / shot / 'motion.json').read_text())
    if repro:
        return s
    if shot == 's2k3':
        s['plate'] = str(ceiling_plate())
        counter, sharp = s['tracks']
        counter['x'] = [[f, x + 40] for f, x in counter['x']]
        sharp['x'] = [[f, x - 85] for f, x in sharp['x']]
    else:
        s['plate'] = str(pitch_plate())
        group = s['tracks'][0]
        group['height'] = 590
        group['x'] = [[f, x - 20] for f, x in group['x']]
        group['y'] = [[f, y + 93] for f, y in group['y']]
    return s

def run(shot, repro):
    code = (SRC / 'compose.py').read_text()
    for old, new in (("spec = json.loads((folder / 'motion.json').read_text())", "spec = SPEC"),
                     ("out = folder / 'frames'", "out = OUT")):
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    out = HERE / '_repro' / shot if repro else ART / 'patch/072' / shot
    out.mkdir(parents=True, exist_ok=True)
    g = {'__name__': 'compose_r3', '__file__': str(SRC / 'compose.py'), 'SPEC': spec_of(shot, repro), 'OUT': out}
    exec(compile(code, 'compose_r3', 'exec'), g)
    sys.argv = ['x', shot]
    g['main']()

if __name__ == '__main__':
    repro = '--repro' in sys.argv
    for shot in [a for a in sys.argv[1:] if a != '--repro']:
        run(shot, repro)
