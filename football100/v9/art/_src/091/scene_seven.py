"""Scene 7: travel bill and the passport callback."""
import math
import sys
from composite import SRC, isolated_file, load_cels, motion, place, render
from scene_six import matching_book


def anchored(im, sprite, values):
    x, floor, width, angle = values
    y = floor - sprite.height * width / sprite.width / 2
    place(im, sprite, (x, y, width, angle))


def f1():
    shot = 's7k1'
    actor = load_cels(shot, 'poses', (0,.324,.669,1))

    def draw(im, f):
        key = sum(f >= i for i in (12, 27))
        x, floor, w, tilt = motion([(1, 540, 1337, 785, -1), (12, 559, 1330, 812, 1),
                                    (23, 560, 1331, 824, -2), (34, 562, 1328, 831, 1),
                                    (44, 561, 1323, 845, -.8)], f)
        anchored(im, actor[key], (x, floor+4*math.sin(f*.7), w, tilt))
        if f <= 6:
            matching_book(im, f + 5)

    render(shot, 44, draw)


def f2():
    shot = 's7k2'
    tickets = load_cels(shot, 'poses', (0,.163,.467,1))
    stamp = load_cels('s3k2', 'poses', (0, 1/3, 2/3, 1))

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        pos = motion([(1, 528, 1169, 527, -4), (12, 540, 1150, 687, 0),
                      (23, 541, 1128, 788, 0), (33, 542, 1138, 801, -.4)], f)
        place(im, tickets[key], pos)
        if f < 22:
            p = motion([(1, 893, 836, 242, 0), (7, 763, 947, 301, -7),
                        (11, 698, 1114, 319, -3), (15, 711, 871, 305, 10),
                        (18, 733, 1117, 310, -2), (21, 889, 861, 256, 2)], f)
            place(im, stamp[key], p)

    render(shot, 33, draw)


def f3():
    shot = 's7k3'
    actor = load_cels(shot, 'poses', (0,.306,.647,1))

    def draw(im, f):
        key = sum(f >= i for i in (13, 30))
        p = motion([(1, 552, 1195, 634, -4), (12, 548, 1230, 654, 3),
                    (24, 553, 1186, 711, -1), (35, 550, 1172, 737, 2),
                    (45, 547, 1143, 759, -.8)], f)
        place(im, actor[key], (p[0], p[1]+35+4*math.sin(f*.7), p[2]*.86, p[3]))

    render(shot, 45, draw)


def f4():
    shot = 's7k4'
    actor = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))
    band = isolated_file(SRC / 's1k1/band.png')

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        p = motion([(1, 540, 1341, 831, -2), (12, 539, 1324, 811, 1),
                    (23, 540, 1321, 803, -1), (33, 541, 1330, 785, 0)], f)
        anchored(im, actor[key], (p[0], p[1] + 4*math.sin(f*.79), p[2], p[3]))
        if 22 <= f <= 28:
            place(im, band, (500+(f-22)*51, 1080-(f-22)*49, 165, -16*(f-22)))

    render(shot, 33, draw)


if __name__ == '__main__':
    {'s7k1': f1, 's7k2': f2, 's7k3': f3, 's7k4': f4}[sys.argv[1]]()
