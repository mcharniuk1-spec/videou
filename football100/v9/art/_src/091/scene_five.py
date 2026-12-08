"""Scene 5: show the followers, vote and boot choice."""
import math
import sys
from composite import SRC, isolated_file, load_cels, motion, place, render, whip


def f1():
    shot = 's5k1'
    hands = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))
    bubbles = isolated_file(SRC / 'bubbles.png')

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        pos = motion([(1, 257, 1120, 383, -14), (11, 455, 1220, 470, -4),
                      (12, 468, 1241, 483, -1), (23, 390, 1185, 433, 6),
                      (33, 320, 1170, 386, 11)], f)
        place(im, hands[key], pos)
        if f >= 9:
            for i in range(1 + min((f-9)//5, 3)):
                x = 660 + 150 * math.cos(i*1.6)
                y = 1040 + 101*i - 3.6*(f-9)
                place(im, bubbles, (x, y, 165 + f*.65, 3*math.sin(f*.4+i)))
        if f <= 6:
            # Emerge from the outgoing LCD punch at the exact same screen position.
            panel = min(660, f*104)
            if panel < 650:
                blur_frame = im.crop((540-panel//2, 1030-panel, 540+panel//2, 1030+panel))
                im.paste(blur_frame.resize(im.size, ImageInterpolation.BICUBIC))

    render(shot, 33, draw)


def f2():
    shot = 's5k2'
    actor = load_cels(shot, 'poses', (0, 0.33, 0.625, 1))
    bubbles = isolated_file(SRC / 'bubbles.png')

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        p = motion([(1, 268, 1160, 615, -4), (12, 331, 1107, 632, 4),
                    (23, 315, 1146, 639, -3), (33, 309, 1160, 648, 1)], f)
        place(im, actor[key], (p[0], p[1]+4*math.sin(f*.8), p[2], p[3]))
        if f > 6:
            for i in range(1 + min((f-7)//6, 3)):
                x = 840 - min((f-7)*4, 100) - 25*i
                y = 895 + 55*i
                place(im, bubbles, (x, y, 114 + 6*i, -3+i))

    render(shot, 33, draw)


def f3():
    shot = 's5k3'
    actor = load_cels(shot, 'poses', (0, 0.222, 0.537, 0.755, 1))

    def draw(im, f):
        key = sum(f >= i for i in (12, 20, 26))
        p = motion([(1, 520, 1085, 320, 0), (12, 537, 1076, 340, -7),
                    (20, 552, 1055, 328, 3), (25, 582, 1105, 330, -3),
                    (31, 619, 1035, 339, 5), (34, 651, 1099, 335, -1)], f)
        place(im, actor[key], p)

    render(shot, 34, draw)


def f4():
    shot = 's5k4'
    actor = load_cels(shot, 'poses', (0, 0.288, 0.608, 1))

    def draw(im, f):
        key = sum(f >= i for i in (12, 23))
        p = motion([(1, 538, 1196, 679, 0), (10, 549, 1218, 705, -2),
                    (12, 554, 1184, 725, 1), (22, 561, 1175, 744, -3),
                    (23, 552, 1183, 754, 1), (33, 545, 1180, 766, 0)], f)
        place(im, actor[key], (p[0], p[1]+5*math.sin(f*.8), p[2], p[3]))
        if f >= 28:
            whip(im, f-28, -1)

    render(shot, 33, draw)


if __name__ == '__main__':
    from PIL import Image
    ImageInterpolation = Image.Resampling
    {'s5k1': f1, 's5k2': f2, 's5k3': f3, 's5k4': f4}[sys.argv[1]]()
