"""Render 028 with illustrated stage plates, pose cels and independent props."""
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from composite import plate, SRC, SIZE, HQ, ball_wipe, isolated, isolated_file, motion, place, render, whip

# Shot-specific staging by frame. Tuple values are x, actor baseline, width and angle.
SHOTS = {
    's1k1': (35, (1, 8, 13, 22, 27), ((1,547,1330,780,-3),(13,542,1300,830,1),(24,520,1315,884,-4),(35,550,1320,894,1))),
    's1k2': (46, (1, 12, 24), ((1,580,1395,676,0),(12,577,1385,706,-4),(24,580,1388,732,2),(35,554,1400,740,-2),(46,550,1400,735,0))),
    's1k3': (34, (1, 12, 24), ((1,542,1390,778,0),(12,547,1390,823,-1),(24,550,1398,842,1),(34,535,1404,864,-1))),
    's2k1': (46, (1, 8, 15, 24, 35), ((1,555,1430,590,-9),(8,541,1396,631,7),(15,521,1388,654,-6),(24,514,1420,692,5),(35,536,1414,719,-3),(46,547,1415,744,1))),
    's2k2': (58, (1, 18, 38), ((1,470,1402,620,-4),(18,516,1393,638,5),(38,557,1390,660,-2),(58,565,1408,680,3))),
    's2k3': (46, (1, 12, 24, 35), ((1,301,1450,418,-2),(12,338,1440,446,-5),(24,540,1271,448,5),(35,740,1322,430,-4),(46,958,1329,395,6))),
    's3k1': (34, (1, 8, 12, 19, 25), ((1,233,1412,344,-5),(8,341,1394,349,3),(12,449,1382,375,-4),(19,548,1396,405,1),(25,696,1357,393,-5),(34,871,1374,382,3))),
    's3k2': (47, (1, 8, 17, 26, 36), ((1,203,1440,366,-4),(12,351,1416,393,2),(23,466,1389,434,-5),(35,590,1370,441,4),(47,691,1372,448,2))),
    's3k3': (46, (1, 12, 24, 35), ((1,403,1430,425,-3),(12,450,1418,461,2),(24,495,1402,485,-5),(35,548,1408,498,8),(46,541,1410,520,2))),
    's3k4': (34, (1, 12, 24), ((1,498,1420,670,-4),(12,548,1412,702,2),(24,580,1420,729,-1),(34,582,1420,721,2))),
    's4k1': (35, (1, 13, 24), ((1,538,1397,635,-4),(13,546,1401,685,3),(24,545,1408,711,-2),(35,553,1405,764,1))),
    's4k2': (34, (1, 8, 13, 20, 25), ((1,255,1407,360,-8),(8,310,1400,394,2),(13,389,1375,416,-4),(20,505,1365,429,4),(25,599,1345,428,2),(34,757,1374,437,-3))),
    's4k3': (35, (1, 7, 13, 18, 24), ((1,282,1407,386,-3),(6,332,1392,398,1),(13,404,1380,440,-4),(18,486,1372,480,5),(24,570,1358,416,-1),(35,663,1360,402,2))),
    's4k4': (34, (1, 12, 24), ((1,497,1415,737,-3),(12,521,1404,769,3),(24,552,1405,789,-1),(34,558,1414,805,2))),
    's5k1': (46, (1, 12, 24), ((1,519,1324,469,-11),(12,535,1330,540,5),(24,549,1351,659,-2),(35,547,1354,684,1),(46,551,1360,688,0))),
    's5k2': (35, (1, 13, 24), ((1,476,1401,712,0),(13,510,1390,744,2),(24,540,1394,780,-2),(35,562,1407,792,1))),
    's5k3': (46, (1, 12, 24), ((1,515,1412,561,-6),(12,544,1406,610,4),(24,552,1401,630,-2),(35,558,1403,657,2),(46,565,1407,668,0))),
    's6k1': (35, (1, 10, 18, 27), ((1,537,1420,745,-3),(10,549,1442,760,4),(18,554,1250,780,-5),(27,560,1449,792,3),(35,567,1450,799,0))),
    's6k2': (46, (1, 13, 25), ((1,550,1245,188,0),(12,553,1260,186,-13),(24,550,1231,192,17),(35,557,1258,188,-15),(46,552,1241,192,4))),
    's6k3': (34, (1, 12, 24), ((1,376,1418,432,-3),(12,483,1408,445,3),(24,631,1425,551,-3),(34,712,1420,558,1))),
    's6k4': (46, (1, 12, 24), ((1,381,1437,489,-2),(12,495,1433,596,4),(24,576,1428,675,-4),(35,701,1424,682,1),(46,807,1414,687,-2))),
    's7k1': (58, (1, 19, 37), ((1,548,1430,640,0),(12,544,1424,660,-2),(24,537,1417,680,3),(35,534,1418,695,-3),(46,546,1418,714,1),(58,553,1423,730,0))),
    's7k2': (58, (1, 19, 37), ((1,538,1440,759,-3),(12,545,1430,772,1),(24,550,1429,786,-3),(35,545,1434,793,2),(46,547,1440,794,-1),(58,550,1439,799,1))),
    's7k3': (57, (1, 19, 37), ((1,547,1423,740,-2),(12,542,1424,768,1),(24,550,1425,772,-3),(35,557,1419,784,3),(46,559,1420,789,-1),(57,558,1423,795,0))),
}

# Explicit crop decisions are entered after inspecting each source strip.
CUTS = {}
STORY_CARD = {'s1k1','s1k2','s1k3','s2k1','s7k2','s7k3'}
TEXT_SHOTS = set(SHOTS) - {'s1k1','s3k2'}
BALL_PATHS = {
    's3k1': [(1,286,1360,83,0),(12,497,1340,79,-120),(23,670,1321,73,-235),(34,979,1313,69,-350)],
    's3k2': [(1,273,1361,84,0),(17,470,1345,79,-80),(26,610,1324,84,-170),(35,791,1241,73,-220),(47,953,1081,54,-340)],
    's4k2': [(1,740,1127,79,0),(12,570,1296,84,-110),(20,678,1284,82,-230),(34,946,1122,57,-372)],
    's4k3': [(1,251,1349,91,0),(12,455,1310,84,-95),(18,589,1306,82,-196),(35,963,1117,46,-383)],
}


SOLO = {'s1k2','s2k1','s2k2','s2k3','s3k1','s3k2','s3k3','s4k1','s4k2','s4k3','s5k3','s7k1'}


def separate_solo(strip, count):
    alpha = strip.getchannel('A')
    small = alpha.resize((strip.width//5, strip.height//5), Image.Resampling.BOX)
    fg = np.asarray(small) > 102
    labels = np.zeros(fg.shape, np.int32)
    found = []
    h,w = fg.shape
    for y,x in zip(*np.nonzero(fg)):
        if labels[y,x]:
            continue
        label = len(found)+1
        labels[y,x] = label
        q = [(y,x)]
        area = 0
        sumx = 0
        while q:
            cy,cx = q.pop()
            area += 1
            sumx += cx
            for ny,nx in ((cy-1,cx),(cy+1,cx),(cy,cx-1),(cy,cx+1)):
                if 0 <= ny < h and 0 <= nx < w and fg[ny,nx] and not labels[ny,nx]:
                    labels[ny,nx] = label
                    q.append((ny,nx))
        found.append((area, sumx/area, label))
    groups = sorted(found, reverse=True)[:count]
    if len(groups) != count or groups[-1][0] < .25*groups[0][0]:
        return None
    sprites = []
    for _,_,tag in sorted(groups, key=lambda a:a[1]):
        region = Image.fromarray(np.where(labels==tag,255,0).astype('uint8'))
        region = region.resize(strip.size,Image.Resampling.NEAREST).filter(ImageFilter.MaxFilter(13))
        cel = strip.copy()
        cel.putalpha(Image.fromarray(np.minimum(np.asarray(alpha),np.asarray(region))))
        sprites.append(isolated(cel))
    return sprites


def cels(shot, count):
    strip = Image.open(SRC / shot / 'poses.png').convert('RGBA')
    if shot in SOLO:
        sprites = separate_solo(strip, count)
        if sprites is not None:
            return sprites
    alpha = np.asarray(strip.getchannel('A'))
    occupied = (alpha > 145).sum(axis=0).astype(float)
    smooth = np.convolve(occupied, np.ones(7)/7, mode='same')
    cuts = CUTS.get(shot)
    if cuts is None:
        edges = [0]
        for i in range(1, count):
            center = strip.width * i / count
            window = int(strip.width * .072)
            x = np.arange(max(edges[-1] + 20, int(center) - window), min(strip.width - 20, int(center) + window))
            # Seek an empty gutter, mildly preferring even spacing among empty columns.
            edges.append(int(x[np.argmin(smooth[x] + .013 * abs(x-center))]))
        edges.append(strip.width)
    else:
        edges = [round(strip.width * v) for v in cuts]
    return [isolated(strip.crop((a, 0, b, strip.height))) for a, b in zip(edges, edges[1:])]


def flex(cel, bend):
    """Shift the top of an isolated drawing relative to its planted base."""
    w, h = cel.size
    padded = Image.new("RGBA", (w + 48, h))
    padded.alpha_composite(cel, (24,0))
    w = padded.width
    rows = []
    for i in range(12):
        y0, y1 = round(i*h/12), round((i+1)*h/12)
        x0 = bend * (1-y0/h)**2
        x1 = bend * (1-y1/h)**2
        rows.append(((0,y0,w,y1), (-x0,y0,-x1,y1,w-x1,y1,w-x0,y0)))
    return padded.transform(padded.size, Image.Transform.MESH, rows, Image.Resampling.BICUBIC)


def zoom(im, x, y, width):
    h = round(width*1920/1080)
    x0 = min(1080-width,max(0,int(x-width/2)))
    y0 = min(1920-h,max(0,int(y-h/2)))
    im.paste(im.crop((x0,y0,x0+width,y0+h)).resize(SIZE, Image.Resampling.BICUBIC))


def main(shot):
    n, beats, keys = SHOTS[shot]
    poses = cels(shot, len(beats))
    ball = isolated_file(SRC / 'ball-wipe.png')
    assets = SRC / 'assets'
    props = {name: isolated_file(assets / f'{name}.png') for name in ('mirror','cape','goldboot','keeper','pen','defenders','beto-running')
             if (assets / f'{name}.png').is_file()}

    if shot == 's6k2':
        original = plate(shot)
        background = original.copy()
        swatch = original.crop((0, 171, 4, 1757)).resize((1080, 1586), HQ)
        background.paste(swatch, (0, 171))
        gauge = original.crop((0, 201, 1080, 1705))
        mask = Image.new("L",gauge.size)
        drawing = ImageDraw.Draw(mask)
        drawing.ellipse((4, 2, 1076, 1055),fill=255)
        drawing.polygon(((215, 953),(865, 953),(845,1160),(717,1226),(620,1467),(543,1496),(465,1472),(355,1210),(227,1157)),fill=255)
        gauge.putalpha(mask)

    def draw(im, f):
        key = sum(f >= i for i in beats[1:])
        if shot == 's6k2':
            source = poses[key]
            h = 183
            w = round(source.width*h/source.height)
            source = source.resize((w,h),HQ)
            screw_x = round(w*(.10,.50,.90)[key])
            pin = Image.new('RGBA',(480,480))
            pin.alpha_composite(source,(240-screw_x,240-round(h*.91)))
            tilt = motion([(1,-22),(9,158),(15,12),(24,166),(35,18),(46,178)],f)[0]
            drawn_tilt=(44,0,-44)[key]
            pin = pin.rotate(tilt-drawn_tilt,Image.Resampling.BICUBIC)
            section = gauge.copy()
            section.alpha_composite(pin, (540-240, 1015-240-201))
            im.paste(background)
            x, y, angle = motion([(1,544,949,0),(9,536,1010,-8),(15,562,916,7),
                                  (24,512,1028,-9),(35,565,938,6),(46,538,1008,-5)], f)
            place(im, section, (x, y, 1010, angle))
            return
        x, floor, w, a = motion(keys, f)
        if shot == 's1k1':
            x -= 105
        if shot == 's2k2':
            x += 107
            w *= .86
        phase = f - beats[key]
        a += 1.64 * math.sin(f*.72)
        floor += 8*math.sin(f*.6)
        art = flex(poses[key], (6.2 + .75 * phase)*math.sin(f*.88))
        height = art.height * w / art.width
        top = 642 if shot in STORY_CARD else 550
        if shot in TEXT_SHOTS:
            top = max(top, 850)
        if shot in {'s5k3','s6k4'}:
            top = 1000
        # Reposition the isolated art within the reserved type and UI areas.
        if height > floor - top:
            w *= max(0.52, (floor-top)/height)
            height = art.height*w/art.width
        if shot in {'s3k2','s4k2','s4k3'} and 'keeper' in props:
            place(im, props['keeper'], (842-5*f,1050+3*math.sin(f*.6),255+f,4+1.6*f))
        if shot == 's3k1':
            if 'beto-running' in props:
                place(im, props['beto-running'], (118+12*f,1175+21*math.sin(f*.66),153,-3+5*math.sin(f*.94)))
            if 'defenders' in props:
                place(im, props['defenders'], (768-10*f,1150+13*math.sin(f*.73),280,-3+max(0,f-23)*3))
        place(im, art, (x, floor-height/2, w, a))
        if shot in BALL_PATHS:
            place(im, ball, motion(BALL_PATHS[shot], f))
        if shot == 's1k1' and 'cape' in props and 22 <= f <= 28:
            place(im, props['cape'], (619+52*(f-22),1061-29*(f-22),420-16*(f-22),16*(f-22)))
        if shot == 's2k3' and 'mirror' in props and 28 <= f <= 40:
            place(im, props['mirror'], (676-37*(f-28),997-49*math.sin((f-28)*.22),157,-12*(f-28)))
        if shot == 's5k1' and 'pen' in props and f >= 29:
            place(im, props['pen'], (680,1150+min(136, (f-29)*17),183,-44+min(42,(f-29)*5)))
        if shot == 's5k3' and f >= 36:
            # Keep the shot's motion after the actor settles toward the window.
            x0=542+10*math.sin(f)
            zoom(im,x0,980,1080-min(54,(f-35)*6))
        if shot == 's1k3' and f >= 29:
            ball_wipe(im, f-29)
        if shot == 's2k1' and f <=6:
            ball_wipe(im, f+5)
        if shot == 's2k3' and f >=41:
            whip(im, f-41, 1)
        if shot == 's3k1' and f <=6:
            whip(im, f+5, 1)
        if shot == 's3k4' and f >= 29 and 'mirror' in props:
            t=f-29
            place(im, props['mirror'], (122+74*t,992, (220,380,610,850,1220,1700)[t], -3+8*t))
        if shot == 's4k1' and f <=6 and 'mirror' in props:
            place(im, props['mirror'], (566+78*(f-1),992, (1700,1220,850,610,380,220)[f-1], 37+8*f))
        if shot == 's4k4' and f >=29:
            zoom(im,660,1042,(976,832,686,532,358,203)[f-29])
        if shot == 's5k1' and f <=6:
            zoom(im,597,1080,(203,358,532,686,832,976)[f-1])
        if shot == 's5k3' and f >=41:
            whip(im, f-41, -1)
        if shot == 's6k1' and f <=6:
            whip(im, f+5, -1)
        if shot == 's6k4' and f >=41 and 'mirror' in props:
            t=f-41
            place(im, props['mirror'], (564+2*t,1011,240+t*12, -6+t))
        if shot == 's7k1' and f <=6 and 'mirror' in props:
            place(im, props['mirror'], (574+2*f,1011,300-12*(f-1), -1+f))

    render(shot, n, draw)

if __name__ == '__main__':
    for s in sys.argv[1:]:
        main(s)
