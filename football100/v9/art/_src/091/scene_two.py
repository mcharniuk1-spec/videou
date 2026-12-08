"""Scene 2: the early career story inside a pop-up passport."""
import math
import sys
from PIL import Image
from composite import SRC, ball_wipe, isolated, load_cels, motion, place, render, whip_right


def f1():
    shot = 's2k1'
    actor = load_cels(shot, 'poses', (0, 1/4, 1/2, 3/4, 1))

    def draw(im, f):
        key = sum(f >= i for i in (12, 23, 34))
        x, floor, width, angle = motion([(1, 583, 1100, 320, -7), (6, 587, 1160, 327, -5),
                                         (11, 565, 1290, 354, 1), (12, 555, 1309, 487, -2),
                                         (22, 556, 1298, 460, 3), (23, 565, 1200, 440, -5),
                                         (28, 570, 1196, 417, 6), (33, 581, 1283, 425, -2),
                                         (34, 583, 1310, 354, -4), (44, 597, 1330, 358, 1)], f)
        height = actor[key].height * width / actor[key].width
        pos = (x, max(floor - height / 2, 624 + height / 2), width, angle)
        place(im, actor[key], pos)
        if f <= 6:
            ball_wipe(im, f + 5)

    render(shot, 44, draw)


def f2():
    shot = 's2k2'
    actor = load_cels(shot, 'poses', (0, 1/3, 2/3, 1))

    def draw(im, f):
        key = sum(f >= i for i in (14, 28))
        x, floor, w, angle = motion([(1, 371, 1305, 325, -3), (12, 405, 1307, 344, 2),
                                    (14, 445, 1341, 385, -3), (23, 455, 1328, 397, 1),
                                    (28, 510, 1320, 355, -3), (34, 585, 1327, 344, 1),
                                    (44, 754, 1320, 349, -1.5)], f)
        floor += 110 + 5.3 * math.sin(f*1.1)
        w *= .8
        place(im, actor[key], (x, floor - actor[key].height * w / actor[key].width / 2, w, angle))

    render(shot, 44, draw)


def f3():
    shot = 's2k3'
    strip = Image.open(SRC / shot / 'poses.png').convert('RGBA')
    boundaries = (0, 1/3, 2/3, 1)
    actor = [
        isolated(strip.crop((round(strip.width * left) + 22, 38,
                             round(strip.width * right) - 25, strip.height - 42)))
        for left, right in zip(boundaries, boundaries[1:])
    ]

    def draw(im, f):
        key = sum(f >= i for i in (12, 24))
        x, y, width, angle = motion([(1, 331, 987, 480, -11), (11, 465, 1040, 510, 3),
                                     (12, 482, 1050, 495, 1), (23, 609, 1141, 501, -7),
                                     (24, 651, 1170, 515, -1), (35, 686, 1194, 492, 3),
                                     (45, 751, 1190, 472, 7)], f)
        place(im, actor[key], (x, y + 3*math.sin(f*1.6), width, angle))
        if f >= 40:
            whip_right(im, f - 40)

    render(shot, 45, draw)


if __name__ == '__main__':
    {'s2k1': f1, 's2k2': f2, 's2k3': f3}[sys.argv[1]]()
