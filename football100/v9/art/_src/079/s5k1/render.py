"""King's powerful strike with six key cels and match-shape opening."""
from pathlib import Path
import math
import runpy
from PIL import Image, ImageOps

SRC = Path(__file__).parent
P = runpy.run_path(str(SRC.parent / 's3k1/render.py'))
R, B, SIZE, trim = (P[x] for x in ('R', 'B', 'SIZE', 'trim'))


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate.png').convert('RGBA'), SIZE, R)
    art = Image.open(SRC / 'poses.png').convert('RGBA')
    edges = [round(art.width * i / 900) for i in (0, 110, 247, 407, 584, 771, 900)]
    cels = [trim(art.crop((a, 0, b, art.height))) for a, b in zip(edges, edges[1:])]
    ball = trim(Image.open(SRC.parent / 's1k2/ball.png').convert('RGBA'))
    out = SRC / 'review-frames'
    out.mkdir(exist_ok=True)
    for f in range(1, 45):
        im = plate.copy()
        p = sum(f >= i for i in (7, 11, 15, 22, 32))
        pose = cels[p]
        height = round((720, 692, 724, 690, 638, 698)[p] + 8*math.sin(f*.49))
        pose = pose.resize((round(pose.width*height/pose.height), height), R)
        pose = pose.rotate(2.5 * math.sin(f*.38), B, expand=True)
        im.alpha_composite(pose, (round(234+2.7*f), 1439-pose.height-12*(p==4)))
        if f <= 6:
            x, y = 880-26*f, 882+79*f
            diameter = (760, 530, 350, 235, 155, 91)[f-1]
        elif f < 16:
            x, y = 724-3*f, 1398-2*(f-7)
            diameter = 84
        else:
            flight = (f-16)/28
            x, y = 675 + 475 * flight, 1380-534*flight-125*math.sin(math.pi*flight)
            diameter = max(31, round(84-51*flight))
        if x < 1110:
            overlay = ball.resize((diameter, diameter), R).rotate(f*23, B)
            im.alpha_composite(overlay, (round(x-diameter/2), round(y-diameter/2)))
        im.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
