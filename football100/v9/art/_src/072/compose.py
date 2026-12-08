"""Compose registered, independently moving, illustrated cels for video 072."""
from pathlib import Path
import json
import math
import sys
import hashlib
from io import BytesIO
import fcntl
import os

from PIL import Image, ImageDraw, ImageOps
import numpy as np

SRC = Path(__file__).parent
SIZE = (1080, 1920)
RESAMPLE = Image.Resampling.BICUBIC
LANCZOS = Image.Resampling.LANCZOS


def shade_cel(image, height, matte):
    alpha = image.getchannel('A')
    if matte == 'thin':
        alpha = alpha.point(lambda a: 0 if a < 105 else round(255 * (a - 105) / 150))
        image.putalpha(alpha)
    elif matte == 'paper':
        rgba = np.asarray(image)
        rgb = rgba[:, :, :3].astype(int)
        pale = ((rgb.max(axis=2) - rgb.min(axis=2) < 27) & (rgb.min(axis=2) > 176))
        alpha = Image.fromarray(np.where(pale | (rgba[:, :, 3] < 130), 0,
                                         rgba[:, :, 3]).astype('uint8'))
        image.putalpha(alpha)
    elif matte == 'cream':
        rgba = np.asarray(image)
        rgb = rgba[:,:,:3].astype(int)
        pale=(rgb.min(axis=2)>190)&(rgb.max(axis=2)-rgb.min(axis=2)<63)
        bg=Image.fromarray(np.where(pale | (rgba[:,:,3]<125),255,0).astype('uint8'))
        seeds=[(x,0) for x in range(0,image.width,8)] + [(0,y) for y in range(0,image.height,8)]
        for point in seeds:
            if bg.getpixel(point)==255:
                ImageDraw.floodfill(bg,point,120)
        alpha=Image.fromarray(np.where(np.asarray(bg)==120,0,rgba[:,:,3]).astype('uint8'))
        image.putalpha(alpha)
    box = alpha.point(lambda value: 255 if value > 150 else 0).getbbox()
    if not box:
        raise ValueError('key cel is empty')
    image = image.crop(box)
    return image.resize((round(image.width * height / image.height), height), LANCZOS)


def load_strip(source, count, height, gutters=None, boxes=None, matte=None, heights=None):
    image = Image.open(source).convert('RGBA')
    if not boxes:
        edges = gutters or [i / count for i in range(count + 1)]
        boxes = [(a, 0, b, 1) for a, b in zip(edges, edges[1:])]
    if len(boxes) != count:
        raise ValueError(f'{source}: expected {count} sprite boxes, got {len(boxes)}')
    dimensions = (*image.size, *image.size)
    result = []
    for i, box in enumerate(boxes):
        crop = image.crop(tuple(round(v * d) for v, d in zip(box, dimensions)))
        result.append(shade_cel(crop, heights[i] if heights else height, matte))
    return result


def ease(t):
    return t * t * (3 - 2 * t)


def tween(points, frame):
    for (a, v), (b, w) in zip(points, points[1:]):
        if frame <= b:
            fraction = ease(max(0, (frame - a) / (b - a)))
            return v + (w - v) * fraction
    return points[-1][1]


def wipe_ball(scene, source, index):
    sizes = [126, 223, 392, 689, 1085, 1510, 1575, 1294, 755, 408, 222, 125]
    ball = Image.open(source).convert('RGBA')
    ball = ball.crop(ball.getchannel('A').getbbox())
    size = sizes[index]
    cel = ball.resize((size, size), LANCZOS).rotate(index * 17, RESAMPLE)
    cx = 965 - 73 * index
    cy = 1055 - round(math.sin(index * math.pi / 12) * 20)
    scene.alpha_composite(cel, (cx - size // 2, cy - size // 2))


def wipe_boots(scene, source, index):
    atlas = Image.open(source).convert('RGBA')
    atlas = atlas.crop(atlas.getchannel('A').getbbox())
    width = 1710
    cel = atlas.resize((width, round(atlas.height * width / atlas.width)), LANCZOS)
    cel = cel.rotate(16 - index * 3, RESAMPLE, expand=True)
    cx = -735 + 231 * index
    scene.alpha_composite(cel, (round(cx - cel.width / 2), 940 - cel.height // 2))


def sway_cel(cel, bend):
    """Move the upper body while keeping the foot line planted."""
    width, height = cel.size
    padded = Image.new('RGBA', (width + 20, height))
    padded.alpha_composite(cel, (10, 0))
    width += 20
    mesh = []
    for band in range(12):
        y0, y1 = [round(height * i / 12) for i in (band, band + 1)]
        x0, x1 = [bend * (1 - y / height) ** 2 for y in (y0, y1)]
        mesh.append(((0, y0, width, y1),
                     (-x0, y0, -x1, y1, width - x1, y1, width - x0, y0)))
    return padded.transform(padded.size, Image.Transform.MESH, mesh, RESAMPLE)


def main():
    shot = sys.argv[1]
    folder = SRC / shot
    spec = json.loads((folder / 'motion.json').read_text())
    plate = ImageOps.fit(Image.open(folder / spec.get('plate', 'plate.png')).convert('RGBA'), SIZE, LANCZOS, centering=(spec.get('crop_x', .5), .5))
    beach = ImageOps.fit(Image.open(folder / spec['end_plate']).convert('RGBA'), SIZE, LANCZOS) if 'end_plate' in spec else None
    items = []
    for track in spec['tracks']:
        items.append((track, load_strip(folder / track['image'], len(track['keys']),
                                       track.get('height'), track.get('gutters'), track.get('boxes'),
                                       track.get('matte'), track.get('heights'))))
    out = folder / 'frames'
    out.mkdir(exist_ok=True)
    for f in range(1, spec['frames'] + 1):
        scene = (beach if beach and f >= spec['end_plate_at'] else plate).copy()
        for track, cels in items:
            if 'visible' in track and not track['visible'][0] <= f <= track['visible'][1]:
                continue
            key = max(i for i, frame in enumerate(track['keys']) if frame <= f)
            cel = cels[key]
            if track.get('mirror'):
                cel = ImageOps.mirror(cel)
            if 'scale' in track:
                scale = tween(track['scale'], f)
                cel = cel.resize((round(cel.width * scale), round(cel.height * scale)), LANCZOS)
            x = tween(track['x'], f) + (f - 1) * track.get('travel_dx', 0)
            y = tween(track['y'], f)
            character = track['image'] in {'sharp.png', 'bev.png', 'norm.png'}
            if character:
                cel = sway_cel(cel, 7.5 * math.sin(f * .29 + key * .9))
            if 'clock_turn' in track:
                cel = cel.copy()
                cx,cy=cel.width/2,cel.height/2
                phase=tween(track['clock_turn'],f)*math.tau
                r=.345*min(cel.size)
                painter=ImageDraw.Draw(cel)
                painter.line((cx,cy,cx+r*math.sin(phase),cy-r*math.cos(phase)),fill='#231b16',width=7)
                painter.ellipse((cx-8,cy-8,cx+8,cy+8),fill='#b58342')
            if 'counter_turn' in track:
                cel = cel.copy()
                for column in (.23,.43,.63):
                    w,h=cel.size
                    rect=(round((column-.075)*w),round(.42*h),round((column+.075)*w),round(.72*h))
                    block=cel.crop(rect)
                    shift=round(block.height*tween(track['counter_turn'],f))
                    if shift:
                        cel.paste(Image.fromarray(np.roll(np.asarray(block),shift,axis=0)),rect)
            amplitude = track.get('rock', 0)
            phase = f * math.tau / track.get('period', 12)
            spin = amplitude * math.sin(phase)
            if spin:
                cel = cel.rotate(spin, RESAMPLE, expand=True)
            origin = (round(x - cel.width / 2), round(y - cel.height / 2))
            if 'submerge' in track:
                fraction = tween(track['submerge'], f)
                mask = cel.getchannel('A')
                pencil = ImageDraw.Draw(mask)
                cut = round(cel.height * fraction)
                if cut < cel.height:
                    edge = [(i, cut + round(math.sin(i / 24 + f / 3) * 5))
                            for i in range(0, cel.width, 6)]
                    edge.extend([(cel.width, cut), (cel.width, cel.height), (0, cel.height)])
                    pencil.polygon(edge, fill=0)
                    cel = cel.copy()
                    cel.putalpha(mask)
            if track.get('extend_sleeve'):
                source_y = cel.height - 4
                end = origin[1] + source_y
                if end < SIZE[1]:
                    sleeve = cel.crop((0, source_y, cel.width, source_y + 1))
                    sleeve = sleeve.resize((cel.width, SIZE[1] - end))
                    scene.alpha_composite(sleeve, (origin[0], end))
            scene.alpha_composite(cel, origin)
        if spec.get('ball') == 'out' and f > spec['frames'] - 6:
            wipe_ball(scene, SRC / 'ball.png', f - spec['frames'] + 5)
        elif spec.get('ball') == 'in' and f <= 6:
            wipe_ball(scene, SRC / 'ball.png', f + 5)
        if spec.get('prop_wipe') == 'out' and f > spec['frames'] - 6:
            wipe_boots(scene, SRC / 'boots.png', f - spec['frames'] + 5)
        elif spec.get('prop_wipe') == 'in' and f <= 6:
            wipe_boots(scene, SRC / 'boots.png', f + 5)
        if spec.get('whip') == 'out' and f > spec['frames'] - 6:
            dx = (f - spec['frames'] + 6) ** 2 * 6
        elif spec.get('whip') == 'in' and f <= 6:
            dx = -((7 - f) ** 2 * 6)
        else:
            dx = 0
        dx *= spec.get('whip_direction', 1)
        if dx:
            shear = .00055 * dx
            width, height = scene.size
            transformed = scene.transform(scene.size, Image.Transform.AFFINE,
                                          (1, -shear, -dx, 0, 1, 0), RESAMPLE)
            edge = min(width // 3, abs(dx) * 2 + 8)
            start = 0 if dx > 0 else width - edge
            texture = transformed.crop((edge if dx > 0 else width - edge - 4, 0,
                                        edge + 4 if dx > 0 else width - edge, height))
            transformed.paste(texture.resize((edge, height)), (start, 0))
            scene = transformed
        punch = spec.get('punch')
        if punch and (punch == 'out' and f > spec['frames'] - 6 or punch == 'in' and f <= 6):
            i = f - spec['frames'] + 6 if punch == 'out' else 7 - f
            zoom = 1 + .6 * (i / 6) ** 2
            focus = spec.get('focus', (832, 1146))
            width, height = scene.size
            new_w, new_h = width / zoom, height / zoom
            left = round((1 - 1 / zoom) * focus[0])
            top = round((1 - 1 / zoom) * focus[1])
            scene = scene.crop((left, top, round(left + new_w), round(top + new_h))).resize(SIZE, RESAMPLE)
        encoded = BytesIO()
        scene.convert('RGB').save(encoded, format='PNG', compress_level=3)
        output = out / f'f{f:04d}.png'
        pending = output.with_suffix(f'.{os.getpid()}.tmp')
        pending.write_bytes(encoded.getvalue())
        pending.replace(output)
    files = sorted(out.glob('f*.png'))
    assert len(files) == len({hashlib.sha256(p.read_bytes()).digest() for p in files}) == spec['frames']


if __name__ == '__main__':
    with (SRC / sys.argv[1] / 'render.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        main()
