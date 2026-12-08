"""Compose Pat's scoreboard tap and push into the zero for the match shape."""
from pathlib import Path
import math
import runpy
from PIL import Image, ImageOps

SRC = Path(__file__).parent
PREV = runpy.run_path(str(SRC.parent / 's4k2/render.py'))
R, B, SIZE = (PREV[x] for x in ('R', 'B', 'SIZE'))


def zoom(im, x, y, magnify):
    w, h = SIZE
    sx, sy = w / magnify, h / magnify
    left = min(w-sx, max(0, x-sx/2))
    top = min(h-sy, max(0, y-sy/2))
    return im.transform(SIZE, Image.Transform.AFFINE, (1/magnify, 0, left, 0, 1/magnify, top), B)


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate-vertical.png').convert('RGBA'), SIZE, R)
    art = Image.open(SRC / 'props.png').convert('RGBA')
    parts = []
    cuts = [round(art.width * x) for x in (0, .211, .431, .718, 1)]
    for left, right in zip(cuts, cuts[1:]):
        cel = art.crop((left, 0, right, art.height))
        parts.append(cel.crop(cel.getchannel('A').point(lambda a: 255 if a > 130 else 0).getbbox()))
    coach = list(PREV['slices']('coach.png', (0,.232,.458,.718,1)))
    ladder_cels = runpy.run_path(str(SRC.parent / 's3k3/render.py'))['make_layers']
    ladder = PREV['resized'](list(ladder_cels())[-1], 630)
    out = SRC / 'review-frames'
    out.mkdir(exist_ok=True)
    for f in range(1, 46):
        im = plate.copy()
        im.alpha_composite(ladder, (708, 778))
        p = sum(f >= i for i in (12, 23))
        pat = PREV['resized'](parts[p], 535)
        im.alpha_composite(pat, (round(390 + 5 * math.sin(f*.41)), 1275-pat.height))
        tap = 0 if f < 23 else 11 * math.sin((f-22)*.88) * math.exp(-(f-22)/7)
        card = PREV['resized'](parts[3], 174).rotate(tap, B, expand=True)
        im.alpha_composite(card, (755, 786))
        actor = PREV['resized'](coach[1 if f >= 34 else 0], 588)
        actor = actor.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if f >= 34 else actor
        actor = actor.rotate(1.7 * math.sin(f*.34), B, expand=True)
        im.alpha_composite(actor, (121+round(5*math.sin(f*.46)), 1450-actor.height))
        if f >= 40:
            im = zoom(im, 920, 874, (1.13, 1.47, 2.25, 3.65, 5.2, 6.7)[f-40])
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
