"""Render 069 from finished original art, separate props and isolated cels."""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from composite import SRC, ball_wipe, isolated_file, motion, place, render, whip
from sprites import cels, flex, zoom

# Each pose interval lands an authored silhouette on the planned 120 BPM lattice.
SHOTS = {
    's1k1': (48, (1, 13, 25, 37), ((1,747,1390,498,-9),(13,665,1320,568,-2),(25,597,1261,595,3),(37,697,1390,529,-5),(48,775,1400,486,1))),
    's1k2': (36, (1, 13, 25), ((1,549,1440,634,-2),(13,548,1442,653,1),(25,546,1443,675,-3),(36,548,1450,682,.8))),
    's1k3': (48, (1, 13, 25), ((1,540,1434,711,-2),(13,544,1439,758,2),(25,548,1434,780,-1),(37,548,1434,782,1),(48,547,1438,785,0))),
    's2k1': (48, (1, 13, 25, 37), ((1,541,1434,617,-3),(13,533,1434,632,3),(25,547,1434,649,-2),(37,547,1434,670,1),(48,542,1438,674,-1))),
    's2k2': (48, (1, 16, 33), ((1,407,1430,705,-2),(13,463,1432,688,2),(25,500,1432,675,-1),(37,525,1433,668,2),(48,578,1436,654,-2))),
    's2k3': (48, (1, 16, 34), ((1,557,1410,651,-8),(13,545,1390,703,3),(25,550,1374,738,-4),(37,555,1380,748,2),(48,556,1384,732,0))),
    's3k1': (36, (1, 13, 25), ((1,521,1414,612,-4),(13,536,1420,666,3),(25,550,1427,675,-2),(36,550,1430,679,0))),
    's3k2': (48, (1, 15, 32), ((1,473,1230,190,0),(13,493,1225,196,-3),(25,603,1202,207,2),(37,637,1225,216,-2),(48,615,1228,222,.2))),
    's3k3': (36, (1, 13, 25), ((1,415,1420,555,-2),(13,428,1434,568,3),(25,421,1422,591,-3),(36,436,1438,596,0))),
    's4k1': (36, (1, 13, 25), ((1,532,1436,620,-3),(13,539,1440,640,2),(25,559,1443,682,-4),(36,552,1445,680,0))),
    's4k2': (24, (1, 9, 17), ((1,500,1440,568,0),(9,555,1417,593,6),(17,581,1390,620,-6),(24,618,1380,615,0))),
    's4k3': (36, (1, 13, 25), ((1,549,1400,640,-3),(13,546,1392,664,2),(25,559,1420,689,-1),(36,552,1430,690,.8))),
    's4k4': (24, (1, 9, 17), ((1,563,1417,675,-3),(9,570,1435,697,4),(17,583,1441,728,-2),(24,581,1443,735,0))),
    's5k1': (60, (1, 21, 41), ((1,528,1432,781,-1),(13,553,1438,796,2),(25,559,1430,807,-2),(37,554,1430,818,1),(49,558,1434,823,-2),(60,554,1434,834,1))),
    's5k2': (48, (1, 17, 33), ((1,537,1430,644,-2),(13,545,1437,674,1),(25,559,1438,691,-2),(37,563,1435,704,1),(48,557,1438,714,-.8))),
    's5k3': (60, (1, 19, 40), ((1,533,1410,678,-3),(13,547,1409,697,2),(25,558,1420,699,-3),(37,557,1417,706,1),(49,562,1419,714,-1),(60,557,1420,721,.8))),
    's6k1': (48, (1, 15, 31), ((1,461,1280,302,-3),(13,536,1274,327,1),(25,702,1241,322,-11),(37,824,1254,269,-18),(48,1011,1308,170,-23))),
    's6k2': (60, (1, 21, 41), ((1,361,1319,505,-12),(13,425,1313,571,4),(25,507,1196,628,-1),(37,546,1198,648,2),(49,545,1189,664,-1),(60,546,1183,670,0))),
    's6k3': (48, (1, 17, 33), ((1,568,1405,645,-2),(13,583,1406,671,4),(25,584,1411,682,-3),(37,562,1430,696,1),(48,557,1430,703,-1))),
    's7k1': (36, (1, 13, 25), ((1,541,1436,708,-2),(13,551,1442,734,2),(25,554,1447,750,-1),(36,552,1444,763,1))),
    's7k2': (36, (1, 13, 25), ((1,539,1435,813,-2),(13,551,1444,834,2),(25,550,1441,842,-1),(36,542,1441,853,1))),
    's7k3': (36, (1, 13, 25), ((1,545,1432,625,-2),(13,543,1436,646,2),(25,550,1437,665,-1),(36,547,1441,674,1))),
}
CARDS = {'s1k1','s1k2','s1k3','s7k1','s7k2','s7k3'}
TEXT = {'s1k1','s2k1','s2k3','s3k1','s3k2','s3k3','s4k2','s5k2','s5k3','s7k3'}


def armband_wipe(im, asset, i):
    widths = (180,335,515,770,1130,1760,1760,1130,770,515,335,180)
    place(im, asset, (170 + i*73, 1019 + i*4, widths[i], -15+i*8))


def label(words):
    panel = Image.new('RGBA',(746,170))
    draw = ImageDraw.Draw(panel)
    draw.rounded_rectangle((4,4,742,166),radius=15,fill='#422d28',outline='#e3b15b',width=9)
    draw.rounded_rectangle((17,17,729,153),radius=10,fill='#ffdc91',outline='#321f24',width=4)
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf',106)
    while draw.textlength(words,font=font) > 684:
        font = font.font_variant(size=font.size-1)
    draw.text((373,88),words,font=font,fill='#221a24',anchor='mm')
    return panel


def main(shot):
    n, beats, keys = SHOTS[shot]
    poses = cels(shot, len(beats))
    props = {key: isolated_file(SRC / f'assets/{key}.png') for key in
             ('armband','portrait','lock','thought','laundry','silhouettes')
             if (SRC/f'assets/{key}.png').is_file()}

    if shot == 's2k1':
        source = Image.open(SRC / shot / 'plate.png').convert('RGBA')
        sw, sh = source.size
        bounds = tuple(round(v*s) for v,s in zip((.799,.337,.920,.392),(sw,sh,sw,sh)))
        millions = source.crop(bounds)

    editorial = {'s5k3':'SELF-PICKS BANNED','s7k3':'NOT THE MIRROR'}
    title = label(editorial[shot]) if shot in editorial else None

    def draw(im, f):
        key = sum(f >= i for i in beats[1:])
        x, floor, w, a = motion(keys, f)
        fase = f - beats[key]
        a += 1.23*math.sin(f*.72)
        floor += 5.4*math.sin(f*.7)
        if shot == 's1k2':
            floor += 175
            x -= 46
        art = flex(poses[key], (4 + .62*fase)*math.sin(f*.83))
        height = art.height * w / art.width
        top = 642 if shot in CARDS else 520
        if shot in TEXT:
            top = max(top, 859)
        if height > floor - top:
            w *= max(.50, (floor-top)/height)
            height = art.height*w/art.width

        if title is not None:
            im.alpha_composite(title,(167,640))
        if shot == 's2k1':
            place(im,millions,(475,720,430,0))
        if shot == 's1k1' and 'portrait' in props:
            p = motion([(1,812,1190,232,-6),(13,723,1129,232,-1),
                        (25,553,1186,242,5),(37,516,1142,217,-3),(48,518,1153,232,0)],f)
            place(im, props['portrait'], (p[0],p[1]+4*math.sin(f),p[2],p[3]))
        if shot == 's1k3' and 'portrait' in props and f >= 9:
            place(im, props['portrait'], (574,1280,190+3*math.sin(f),-2))
            if 'armband' in props:
                place(im, props['armband'], (643,1227,67+2*math.sin(f),8))
        if shot == 's3k3' and 'thought' in props and 11 <= f < 32:
            place(im, props['thought'], (809,1100-3*(f-11),223+4*(f-11),4*math.sin(f*.5)))
        if shot == 's6k2' and 'silhouettes' in props and f >= 28:
            place(im,props['silhouettes'],(821-(f-28)*4,1380,340+f,1.8*math.sin(f*.6)))

        place(im, art, (x, floor-height/2, w, a))

        if shot == 's4k1' and 'armband' in props and f >= 24:
            place(im,props['armband'], (623+2*(f-24),1060+18*(f-24),171,-15*(f-24)))
        if shot == 's6k1' and f >= 13:
            for i in range(1+min((f-13)//8,3)):
                place(im,poses[0],(230+(f-13)*25+137*i,886+100*i,131,-2+5*math.sin(f+i)))
        if shot == 's6k3' and 'lock' in props and f >= 31:
            place(im,props['lock'],(711+2*math.sin(f*.8),1077,234+4*(f-31),-5+2*math.sin(f)))

        if shot == 's1k3' and f >= n-5:
            ball_wipe(im, f-(n-5))
        if shot == 's2k1' and f <=6:
            ball_wipe(im, f+5)
        if shot == 's2k3' and f >= n-5:
            whip(im, f-(n-5), 1)
        if shot == 's3k1' and f<=6:
            whip(im, f+5, 1)
        if shot == 's3k3' and f>=n-5 and 'armband' in props:
            armband_wipe(im, props['armband'], f-(n-5))
        if shot == 's4k1' and f<=6 and 'armband' in props:
            armband_wipe(im, props['armband'], f+5)
        if shot == 's4k4' and f>=n-5:
            zoom(im,615,1018,(993,842,701,554,354,216)[f-(n-5)])
        if shot == 's5k1' and f<=6:
            zoom(im,598,1018,(216,354,554,701,842,993)[f-1])
        if shot == 's5k3' and f>=n-5:
            whip(im, f-(n-5), -1)
        if shot == 's6k1' and f<=6:
            whip(im, f+5, -1)
        if shot in {'s6k3','s7k1'} and 'lock' in props:
            transition = f-(n-5) if shot=='s6k3' and f>=n-5 else f+5 if shot=='s7k1' and f<=6 else None
            if transition is not None:
                widths=(118,145,176,208,239,276,276,239,208,176,145,118)
                place(im,props['lock'],(545+transition*2,1118,widths[transition],-3+transition*.5))

    render(shot, n, draw)


if __name__ == '__main__':
    for s in sys.argv[1:]:
        main(s)
