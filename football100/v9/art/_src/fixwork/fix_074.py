"""Repair for 074 s6k3: clear the 3-3 board, add Kilman. Reads originals; writes only under fixwork/074.
usage: fix_074.py [--repro]"""
import math, runpy, sys
from pathlib import Path
from PIL import Image, ImageOps
sys.dont_write_bytecode = True
FIX = Path(__file__).resolve().parent
M = runpy.run_path(str(FIX.parent / '074/render_074.py'), run_name='r074')
load, atlas, add, trim, scoreboard, tag = (M[k] for k in ('load', 'atlas', 'add', 'trim', 'scoreboard', 'tag'))
SIZE, R = M['SIZE'], M['R']

def main(repro):
    sid, n = 's6k3', M['COUNTS']['s6k3']
    out = FIX / '074' / ('_repro/' + sid if repro else sid)
    out.mkdir(parents=True, exist_ok=True)
    plate = ImageOps.fit(load('shared/score.png'), SIZE, R)
    gwil = atlas(load(sid + '/poses.png'), 3)
    kil = atlas(load('s6k2/poses.png'), 6)
    board = trim(load('shared/board.png'))
    cards = atlas(load('shared/readout.png'), 3)
    for f in range(1, n + 1):
        u, q = (f - 1) / (n - 1), math.sin(f * .42)
        k = min(2, int((f - 1) * 3 / n)) if repro else (0 if f < 9 else 1 if f < 17 else 2)
        im = plate.copy()
        trigger, span = (24, 7) if repro else (21, 4)
        turn = max(0, 1 - abs(f - trigger) / span)
        score = (3, 2) if f < trigger else (3, 3)
        if repro:
            scoreboard(im, board, score, 503, 1004, width=744, flip=turn, card=cards[min(2, round(turn*2))])
            add(im, gwil[k], 585 + 6*q, 1450 + 4*q, h=round(774 + 11*q + 8*u), angle=1.6*q)
        else:
            # board sits wholly above both figures; the flipping card stays inside its slot
            scoreboard(im, board, score, 540, 925, width=744, flip=turn, card=cards[min(2, round(turn*2))])
            add(im, gwil[k], 300 + 6*q, 1590 + 2*q, h=round(440 + 4*q + 4*u), angle=1.2*q)
            # plank counter (cut from the board art) grounds Gwil's waist-up cel on the touchline
            wood = board.crop((round(board.width*.12), round(board.height*.80), round(board.width*.88), round(board.height*.92)))
            add(im, wood.resize((540, 170), R), 305, 1735, w=540, h=170)
            # Kilman wheels away beneath the board with his arms spread
            pose = (1, 2, 3, 4)[min(3, (f - 1) * 4 // n)]
            hop = abs(math.sin((f - 1) * math.pi / 9))
            add(im, kil[pose], 690 + 215*u, 1715 - 45*hop, h=round(kil[pose].height * 590 / kil[0].height),
                angle=-4 - 3*q)
        tag(im, '3-3', (321, 675), size=70)
        if f >= n - 5:  # same card transition into s7k1
            fact = (f - n + 6) / 6
            add(im, cards[0], 801, 1075, h=round(120 + fact*130), angle=q)
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)

if __name__ == '__main__':
    main('--repro' in sys.argv)
