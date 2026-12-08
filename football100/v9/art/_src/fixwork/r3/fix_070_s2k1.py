"""070 s2k1: brief has only Muller and Chip. Remove Alf, Jo and Jo's second copy from the pose sheet,
skip the cel with two Mullers, and set the two trophies down as separate props.
Beats: open bag, lift trophy, ball trophy down, cup down while Chip peers. usage: python3 -B fix_070_s2k1.py"""
from common import SRC, patch_dir, load
from PIL import Image, ImageDraw, ImageChops

OUT = patch_dir('070', 's2k1')
SS = 4

def pts(x0, zoomed):
    """polygon traced on a 2x inspection crop whose origin is (x0, 100) in the sheet"""
    return [(x0 + x / 2, 100 + y / 2) for x, y in zoomed]

# areas to erase (Alf, Jo, Jo's legs), traced just outside Muller's outline
CEL1 = [pts(0, [(0,0),(600,0),(600,330),(590,355),(580,390),(576,418),(553,421),(500,422),(460,438),(418,464),
                (384,494),(358,524),(333,570),(298,625),(290,660),(290,720),(296,766),(330,772),(316,800),(302,830),
                (288,850),(268,920),(262,960),(258,992),(250,1025),(240,1045),(213,1080),(198,1100),(0,1100)]),
        pts(0, [(412,722),(445,738),(473,752),(468,830),(448,925),(454,962),(450,968),(374,968),(364,945),
                (372,880),(392,840),(405,790)])]
CEL3 = [pts(1086, [(0,0),(640,0),(640,350),(610,350),(570,358),(534,388),(509,425),(501,465),(507,502),(527,538),
                   (558,562),(576,572),(546,590),(546,608),(534,624),(505,592),(470,577),(426,578),(420,570),(410,560),(400,556),(413,550),(423,538),(422,529),(413,510),(404,495),(409,470),(398,452),(384,440),(378,426),(374,415),(374,400),(353,390),(348,384),(328,384),(308,388),(294,400),(276,408),(264,432),(260,446),(245,462),(251,466),(249,480),(254,500),(264,514),(281,530),(286,548),(313,556),(328,565),(338,581),
                   (333,600),(303,640),(289,690),
                   (298,730),(318,775),(335,800),(298,825),(274,870),(266,895),(254,925),(248,1000),(242,1045),
                   (220,1072),(205,1100),(0,1100)])]
BOX = (96, 130, 541, 690)        # common crop, relative to each cel's left edge (keeps registration)

def erase(sheet, polys):
    big = Image.new('L', (sheet.width * SS, sheet.height * SS), 255)
    d = ImageDraw.Draw(big)
    for p in polys:
        d.polygon([(x * SS, y * SS) for x, y in p], fill=0)
    out = sheet.copy()
    out.putalpha(ImageChops.multiply(out.getchannel('A'), big.resize(sheet.size, Image.Resampling.LANCZOS)))
    return out

def trophy(sheet, zoomed):
    p = pts(1629, zoomed)
    mask = Image.new('L', (sheet.width * SS, sheet.height * SS))
    ImageDraw.Draw(mask).polygon([(x * SS, y * SS) for x, y in p], fill=255)
    cel = sheet.copy()
    cel.putalpha(ImageChops.multiply(cel.getchannel('A'), mask.resize(sheet.size, Image.Resampling.LANCZOS)))
    return cel.crop(cel.getchannel('A').getbbox())

CUP = [(396,800),(404,782),(430,778),(445,792),(520,786),(584,794),(592,782),(618,780),(630,800),(624,850),
       (600,905),(578,935),(560,965),(538,985),(540,1010),(552,1040),(580,1060),(596,1095),(596,1112),(560,1125),
       (510,1128),(450,1122),(430,1110),(434,1090),(450,1060),(478,1040),(490,1010),(486,985),(462,965),
       (448,940),(420,905),(400,850)]
BALL = [(645,920),(648,880),(668,845),(700,820),(748,810),(795,820),(828,845),(848,880),(852,920),(842,960),
        (820,995),(790,1018),(790,1028),(845,1030),(848,1075),(872,1080),(872,1110),(705,1124),(636,1104),
        (636,1074),(655,1070),(657,1028),(712,1026),(700,1015),(672,995),(652,960)]

def cels(sid, src):
    sheet = Image.open(src / 'poses.png').convert('RGBA')
    sheet.putalpha(sheet.getchannel('A').point(lambda a: round(max(0, a - 211) * 255 / 44)))
    clean = erase(sheet, CEL1 + CEL3)
    def cel(i):
        x = i * 543
        return clean.crop((x + BOX[0], BOX[1], x + BOX[2], BOX[3]))
    opening, lifting = cel(0), cel(2)
    ball, cup = trophy(sheet, BALL), trophy(sheet, CUP)
    def down(base, *props):
        out = base.copy()
        for prop, centre, foot in props:
            out.alpha_composite(prop, (centre - prop.width // 2, foot - prop.height))
        return out
    one = down(opening, (ball, 292, 548))
    two = down(opening, (ball, 292, 548), (cup, 188, 550))
    return [opening, lifting, one, two]

ns = load(SRC / '070/render.py', [
    ("dest=folder/'review-frames'", "dest=OUT"),
    ("cy=round(1410 - c.height", "cy=round(1555 - c.height"),
])
ns.update(OUT=OUT, sprites=cels)
ns['STAGES']['s2k1'] = ('interview-clean', 765)
ns['render']('s2k1', 50, 'World Cup, Champions League', [1, 11, 21, 31, 41])
