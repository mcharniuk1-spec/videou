"""Scene 4: arrivals, the pending stamp, and a call for help."""
import math
import sys
from PIL import Image
from composite import SRC, isolated_file, load_cels, motion, place, render
from scene_three import prop_wipe


def f1():
    shot = 's4k1'
    hands = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))
    stamp = isolated_file(SRC / 'hibiscus.png')
    book = load_cels('s1k2', 'pages', (0, 1/3, 2/3, 1))[0]

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        pos = motion([(1, 551, 1170, 550, -7), (9, 553, 1320, 598, 6),
                      (12, 553, 1260, 587, -3), (23, 555, 1253, 575, -1),
                      (34, 558, 1259, 575, 1), (44, 558, 1255, 572, -.4)], f)
        place(im, hands[key], pos)
        if f >= 9:
            x, y, w, tilt = motion([(9, 958, 967, 111, 32), (20, 851, 1040, 139, 5),
                                    (33, 761, 1104, 154, 0), (44, 757, 1093, 151, -3)], f)
            place(im, stamp, (x, y + 4*math.sin(f*.9), w, tilt))
        if f <= 6:
            prop_wipe(im, f + 5, book)

    render(shot, 44, draw)


def f2():
    shot = 's4k2'
    actor = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))

    def draw(im, f):
        key = sum(f >= i for i in (13, 27))
        x, floor, w, tilt = motion([(1, 468, 1400, 423, -4), (12, 519, 1412, 407, 1),
                                    (23, 559, 1431, 395, -1), (34, 597, 1441, 480, 1),
                                    (44, 602, 1430, 472, -.5)], f)
        w *= .77 if key < 2 else .91
        y = floor - actor[key].height * w / actor[key].width / 2
        place(im, actor[key], (x, y + 8*math.sin(f*.6), w, tilt))

    render(shot, 44, draw)


def f3():
    shot = 's4k3'
    actor = load_cels(shot, 'poses', (0, .25, .50, .75, 1))
    bubbles = isolated_file(SRC / 'bubbles.png')

    def draw(im, f):
        key = sum(f >= i for i in (12, 23, 35))
        x, y, w, tilt = motion([(1, 520, 1160, 780, -5), (11, 548, 1150, 787, -3),
                                (12, 582, 1100, 820, 3), (19, 563, 1060, 826, -2),
                                (23, 552, 1105, 828, -3), (35, 562, 1103, 836, 5),
                                (56, 586, 1082, 858, -1.2)], f)
        place(im, actor[key], (x, y+5*math.sin(f*.9), w, tilt))
        if f >= 35:
            place(im, bubbles, (820 + (f-35)*1.5, 840-4*(f-35), 120+8*(f-35), -9))

    render(shot, 56, draw)


def f4():
    shot = 's4k4'
    actor = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))
    bubbles = isolated_file(SRC / 'bubbles.png')

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        x, y, w, tilt = motion([(1, 494, 1170, 565, -4), (12, 494, 1140, 590, 6),
                                (23, 539, 1128, 598, -3), (34, 564, 1087, 612, 1),
                                (44, 565, 1052, 610, -.8)], f)
        place(im, actor[key], (x, y+5*math.sin(f*.84), w, tilt))
        if f >= 12:
            by = 1010 - 8*(f-12)
            bw = min(360, 140+11*(f-12))
            place(im, bubbles, (790 + 8*math.sin(f*.64), by, bw, 4*math.sin(f*.8)))

        if f >= 39:
            w = (935, 789, 620, 451, 300, 203)[f-39]
            x = 540 + (f-38)*41
            y = 960 - (f-38)*31
            h = round(w * 1920 / 1080)
            side = min(1080 - w, max(0, x-w//2))
            top = min(1920 - h, max(0, y-h//2))
            crop = im.crop((side, top, side+w, top+h))
            im.paste(crop.resize(im.size, Image.Resampling.BICUBIC))

    render(shot, 44, draw)


if __name__ == '__main__':
    {'s4k1': f1, 's4k2': f2, 's4k3': f3, 's4k4': f4}[sys.argv[1]]()
