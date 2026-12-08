"""Compose registered, independently moving, illustrated cels for video 096."""
from pathlib import Path
import json
import math
import sys
import hashlib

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


def wipe_map(scene, source, index):
    atlas = Image.open(source).convert('RGBA')
    atlas = atlas.crop((round(atlas.width * .395), 0, round(atlas.width * .683), atlas.height))
    atlas = atlas.crop(atlas.getchannel('A').getbbox())
    width = 1710
    cel = atlas.resize((width, round(atlas.height * width / atlas.width)), LANCZOS)
    cel = cel.rotate(16 - index * 3, RESAMPLE, expand=True)
    cx = -735 + 231 * index
    scene.alpha_composite(cel, (round(cx - cel.width / 2), 940 - cel.height // 2))


def route_stroke(cel, frame, route):
    points = [(round(x * cel.width), round(y * cel.height)) for x, y in route['points']]
    start, stop = route['frames']
    progress = max(0, min(len(points) - 1, (frame - start) * (len(points)-1) / (stop - start)))
    complete = int(progress)
    startp = points[complete]
    endp = points[min(complete + 1, len(points) - 1)]
    delta = progress - complete
    end = tuple(round(a + (b-a)*delta) for a,b in zip(startp,endp))
    if progress:
        painted = cel.copy()
        draw = ImageDraw.Draw(painted)
        draw.line(points[:complete + 1] + [end], fill='#b51b26', width=8, joint='curve')
        return painted
    return cel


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
            key = max(i for i, frame in enumerate(track['keys']) if frame <= f)
            cel = cels[key]
            if track.get('mirror'):
                cel = ImageOps.mirror(cel)
            if 'scale' in track:
                scale = tween(track['scale'], f)
                cel = cel.resize((round(cel.width * scale), round(cel.height * scale)), LANCZOS)
            x = tween(track['x'], f)
            y = tween(track['y'], f)
            if 'route' in track:
                cel = route_stroke(cel, f, track['route'])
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
            scene.alpha_composite(cel, origin)
        if spec.get('ball') == 'out' and f > spec['frames'] - 6:
            wipe_ball(scene, SRC / 'ball.png', f - spec['frames'] + 5)
        elif spec.get('ball') == 'in' and f <= 6:
            wipe_ball(scene, SRC / 'ball.png', f + 5)
        if spec.get('map_wipe') == 'out' and f > spec['frames'] - 6:
            wipe_map(scene, SRC / 's1k2/map-v2.png', f - spec['frames'] + 5)
        elif spec.get('map_wipe') == 'in' and f <= 6:
            wipe_map(scene, SRC / 's1k2/map-v2.png', f + 5)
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
        scene.convert('RGB').save(out / f'f{f:04d}.png', compress_level=2)
    files = sorted(out.glob('f*.png'))
    assert len(files) == len({hashlib.sha256(p.read_bytes()).digest() for p in files}) == spec['frames']


if __name__ == '__main__':
    main()
