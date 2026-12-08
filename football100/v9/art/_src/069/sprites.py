"""Isolate authored art cels and apply local upper-body flex to them."""
import numpy as np
from PIL import Image, ImageFilter
from composite import SRC, SIZE, isolated
CUTS = {}
SOLO = {'s1k1','s1k2','s2k1','s3k1','s3k3','s4k3','s4k4','s5k2','s6k1','s6k3','s7k3'}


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


