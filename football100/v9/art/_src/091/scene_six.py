"""Scene 6: match play and the stamp payoff."""
import math
import sys
from PIL import Image, ImageDraw
from composite import SRC, isolated_file, load_cels, motion, place, render, whip


def f1():
    shot = 's6k1'
    actor = load_cels(shot, 'poses', (0,.197,.382,.584,.777,1))
    ball = isolated_file(SRC / 'ball-wipe.png')
    defenders = isolated_file(SRC / 'defenders.png')

    def draw(im, f):
        key = sum(f >= i for i in (7, 12, 18, 23))
        p = motion([(1, 213, 1120, 335, -9), (7, 312, 1075, 358, -4),
                    (12, 434, 1102, 369, 3), (18, 514, 1091, 412, -6),
                    (22, 551, 1107, 441, -1), (33, 606, 1080, 466, 8)], f)
        d = motion([(1, 770, 1114, 288, -1), (12, 692, 1128, 295, -4),
                    (23, 573, 1117, 286, 6), (33, 438, 1123, 277, 11)], f)
        place(im, defenders, (d[0], d[1]+13*math.sin(f*.72), d[2], d[3]))
        place(im, actor[key], (p[0], p[1]+8*math.sin(f*.7), p[2], p[3]))
        ball_pos = motion([(1, 270, 1309, 101, 0), (12, 482, 1298, 92, -92),
                           (22, 612, 1260, 79, -195), (26, 792, 1102, 64, -270),
                           (33, 935, 936, 50, -381)], f)
        place(im, ball, ball_pos)
        if f <= 6:
            whip(im, f+5, -1)

    render(shot, 33, draw)


def f2():
    shot = 's6k2'
    actor = load_cels(shot, 'poses', (0,.172,.397,.615,.795,1))
    ball = isolated_file(SRC / 'ball-wipe.png')

    def draw(im, f):
        key = sum(f >= i for i in (8, 13, 23, 28))
        p = motion([(1, 365, 1024, 452, -4), (12, 505, 1100, 515, 4),
                    (19, 526, 1094, 483, -1), (23, 545, 919, 412, 2),
                    (33, 569, 927, 394, -1)], f)
        place(im, actor[key], (p[0], p[1]+8*math.sin(f*.8), p[2], p[3]))
        if f < 21:
            if f < 12:
                x, y = 530 + (f-7)*65, 1207 - 27*max(0,f-8)
            else:
                x, y = 572+(f-13)*62, 1241-13*abs(f-15)
            place(im, ball, (x, y, 90, f*-28))

    render(shot, 33, draw)


def f3():
    shot = 's6k3'
    actor = load_cels(shot, 'poses', (0, .25, .5, .75, 1))

    def draw(im, f):
        key = sum(f >= i for i in (10, 17, 26))
        p = motion([(1, 515, 1160, 705, 0), (9, 519, 1130, 724, -2),
                    (13, 530, 920, 752, 5), (19, 555, 866, 797, -4),
                    (24, 578, 1010, 805, 2), (28, 561, 1220, 807, -2),
                    (34, 560, 1167, 803, 1)], f)
        place(im, actor[key], (p[0], p[1]+8*math.sin(f*.8), p[2], p[3]))

    render(shot, 34, draw)


def matching_book(im, f):
    book = load_cels('s1k2', 'pages', (0, 1/3, 2/3, 1))[0]
    widths = (245, 270, 291, 326, 350, 367, 367, 325, 280, 228, 185, 140)
    place(im, book, (614-4*f, 1160-3*f, widths[f], -5 + .55*f))


def f4():
    shot = 's6k4'
    hand = load_cels(shot, 'poses', (0,.282,.574,1))
    stamp = isolated_file(SRC / 'hibiscus.png')
    ball = isolated_file(SRC / 'ball-wipe.png')
    boot = isolated_file(SRC / 'blue-boot.png')
    empty_source = Image.open(SRC / 's3k2/plate-revised.png').convert('RGBA')
    sw, sh = empty_source.size
    empty = empty_source.crop((round(sw*.517), round(sh*.588), round(sw*.825), round(sh*.777)))
    mask = Image.new('L', empty.size)
    ImageDraw.Draw(mask).ellipse((3, 3, empty.width-3, empty.height-3),fill=255)
    empty.putalpha(mask)

    def draw(im, f):
        if f <= 11:
            y = 640 + f*42 - max(0, f-8)*9
            if f < 11:
                place(im, empty, (413, 1172, 205, 0))
            place(im, stamp, (413, y, 169, 6 - f))
        if f >= 10:
            for i in range(min(4, (f-10)//2+1)):
                place(im, ball, (622 + (i % 2)*100, 1030 + (i//2)*65, 51, 10*i))
        if f >= 18:
            for i in range(min(4, (f-18)//2+1)):
                place(im, boot, (622 + (i % 2)*100, 1172 + (i//2)*60, 73, -13+i))
        if 9 <= f < 28:
            key = 0 if f < 17 else (1 if f < 23 else 2)
            place(im, hand[key], (876-8*(f-9), 1240 - 37*math.sin(f*.54), 223, -7+4*math.sin(f)))
        if f >= 28:
            matching_book(im, f-28)

    render(shot, 33, draw)


if __name__ == '__main__':
    {'s6k1': f1, 's6k2': f2, 's6k3': f3, 's6k4': f4}[sys.argv[1]]()
