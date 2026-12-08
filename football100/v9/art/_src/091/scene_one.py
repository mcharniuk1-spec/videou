"""Scene 1 of 091: animate the airport passport gag."""
import math
import sys
from PIL import Image
from composite import SRC, isolated, load_cels, motion, place, render, ball_wipe


def f1():
    shot = 's1k1'
    hands = load_cels(shot, 'poses', (0, .271, .620, 1))
    sign_source = Image.open(SRC / shot / 'plate-with-sign.png').convert('RGBA')
    sw, sh = sign_source.size
    sign = sign_source.crop((round(sw*.082), round(sh*.290), round(sw*.35), round(sh*.371)))
    elastic = isolated(Image.open(SRC / shot / 'band.png').convert('RGBA'))

    def draw(im, f):
        place(im, sign, (520, 757, 510, 0))
        key = sum(f >= i for i in (12, 23))
        pos = motion([(1, 527, 1130, 850, -2), (8, 540, 1167, 870, 1),
                      (12, 536, 1150, 890, 2), (22, 542, 1110, 930, -1.5),
                      (27, 540, 1010, 948, 3), (33, 542, 1128, 940, -3.2)], f)
        place(im, hands[key], (pos[0], pos[1] + 117, pos[2], pos[3]))
        if f >= 23:
            p = motion([(23, 540, 1100, 226, 0), (27, 650, 860, 191, -46),
                        (30, 765, 710, 166, -115), (33, 847, 672, 146, -162)], f)
            place(im, elastic, p)

    render(shot, 33, draw)


def f2():
    shot = 's1k2'
    actors = load_cels(shot, 'actors', (0, 1/3, 2/3, 1))
    pages = load_cels(shot, 'pages', (0, 1/3, 2/3, 1))

    def draw(im, f):
        k = sum(f >= i for i in (12, 23))
        x, y, w, theta = motion([(1, 545, 1280, 675, 0), (8, 538, 1280, 690, 1.8),
                                 (12, 530, 1280, 705, -2), (23, 508, 1280, 715, 1),
                                 (33, 510, 1280, 720, -1.6)], f)
        y -= actors[k].height * w / actors[k].width / 2
        place(im, actors[k], (x, y, w, theta))
        px, floor, pw, angle = motion([(1, 600, 1290, 319, -3), (10, 610, 1300, 334, 5),
                                       (17, 625, 1300, 390, -5), (24, 660, 1305, 481, 3),
                                       (33, 660, 1300, 484, -3)], f)
        py = floor - pages[k].height * pw / pages[k].width / 2
        place(im, pages[k], (px, py, pw, angle + 1.3 * math.sin(f*1.1)))

    render(shot, 33, draw)


def f3():
    shot = 's1k3'
    actor = load_cels(shot, 'poses', (0, .224, .52, 1))

    def draw(im, f):
        key = sum(f >= i for i in (13, 24))
        pos = motion([(1, 850, 1060, 300, 0), (12, 817, 1040, 308, -6),
                      (13, 817, 1000, 365, 0), (23, 740, 975, 397, 12),
                      (24, 733, 942, 510, -12), (31, 610, 955, 393, 14),
                      (34, 557, 990, 272, 25)], f)
        place(im, actor[key], pos)
        if f >= 29:
            ball_wipe(im, f - 29)

    render(shot, 34, draw)


if __name__ == '__main__':
    {'s1k1': f1, 's1k2': f2, 's1k3': f3}[sys.argv[1]]()
