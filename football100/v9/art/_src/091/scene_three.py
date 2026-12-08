"""Scene 3: Sergio travels across the passport and jumps to Tahiti."""
import math
import sys
from composite import SRC, isolated_file, load_cels, motion, place, render, whip_right


def f1():
    shot = 's3k1'
    actor = load_cels(shot, 'poses', (0, .188, .381, .579, .785, 1))
    ball = isolated_file(SRC / 'ball-wipe.png')

    def draw(im, f):
        key = ((f - 1) // 3) % 5
        x, y, w, tilt = motion([(1, 142, 1314, 225, -3), (12, 340, 1285, 245, -3),
                                (23, 567, 1270, 237, 1), (34, 785, 1285, 239, -3),
                                (44, 915, 1266, 248, 2)], f)
        place(im, actor[key], (x, y + 24*math.sin(f*math.pi/6), w, tilt))
        bx = min(1030, x + 141 + 30*math.sin(f*.46))
        place(im, ball, (bx, 1411-49*abs(math.sin(f*.3)), 93, -20*f))
        if f <= 6:
            whip_right(im, f + 5)

    render(shot, 44, draw)


def f2():
    shot = 's3k2'
    stamp = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))

    def draw(im, f):
        key = sum(f >= i for i in (15, 30))
        p = motion([(1, 855, 793, 297, -23), (12, 771, 863, 315, -13),
                    (23, 688, 1000, 351, 12), (34, 695, 1143, 382, 0),
                    (45, 702, 1115, 361, -2), (55, 741, 1060, 332, -8)], f)
        place(im, stamp[key], (p[0], p[1] + 4*math.sin(f*.8), p[2], p[3]))

    render(shot, 55, draw)


def f3():
    shot = 's3k3'
    actor = load_cels(shot, 'poses', (0, .163, .325, .50, .745, 1))
    book = load_cels('s1k2', 'pages', (0, 1/3, 2/3, 1))[0]

    def draw(im, f):
        key = sum(f >= i for i in (12, 23, 32, 38))
        x, y, w, tilt = motion([(1, 335, 1060, 288, 0), (12, 358, 1040, 258, -5),
                                (23, 394, 1130, 376, 2), (31, 446, 1113, 371, -4),
                                (38, 654, 984, 468, 2), (45, 810, 816, 439, -13)], f)
        place(im, actor[key], (x, y + 12*math.sin(f*.58), w, tilt))
        if f >= 40:
            prop_wipe(im, f - 40, book)

    render(shot, 45, draw)


def prop_wipe(im, index, book):
    widths = (260, 441, 631, 858, 1128, 1510, 1510, 1128, 858, 631, 441, 260)
    place(im, book, (172+68*index, 975, widths[index], -5+6*index))


if __name__ == '__main__':
    {'s3k1': f1, 's3k2': f2, 's3k3': f3}[sys.argv[1]]()
