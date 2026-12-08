#!/usr/bin/env python3
"""Composite the generated 040 character, football and stadium layers at 24 fps."""

import argparse
import bisect
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ART = HERE / 'art'
W, H, FPS, FRAMES = 1080, 1920, 24, 72
AMBER = (255, 195, 72)
SILK = (244, 246, 232)
INK = (11, 23, 42)
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
SHOTS = {
    's01': {
        'sprite': 's01-yamal-sprites.png', 'poses': (0, 11, 23, 34, 39, 55),
        'actor': ((0, 355, 1315, 720), (0.34, 421, 1305, 738), (0.47, 489, 1312, 749), (1, 567, 1278, 719)),
        'ball': ((0, 46, 1388, 78), (0.32, 468, 1328, 64), (0.475, 662, 1284, 56), (0.59, 771, 1128, 43), (0.79, 899, 927, 33), (1, 921, 899, 20)),
        'contact': 34, 'camera': (1.025, 0.53, 0.45),
    },
    's02': {
        'sprite': 's02-raphinha-sprites.png', 'poses': (0, 9, 20, 32, 41, 58),
        'actor': ((0, 284, 1306, 745), (0.33, 372, 1294, 756), (0.45, 431, 1304, 770), (1, 524, 1278, 738)),
        'ball': ((0, 304, 1370, 76), (0.31, 543, 1310, 68), (0.455, 641, 1260, 60), (0.61, 800, 1054, 46), (0.68, 839, 1006, 36), (1, 946, 931, 23)),
        'contact': 32, 'camera': (1.045, 0.52, 0.52),
    },
    's03': {
        'sprite': 's03-raphinha-sprites.png', 'poses': (0, 12, 27, 38, 45, 58),
        'actor': ((0, 541, 1322, 724), (0.28, 577, 1308, 745), (0.54, 607, 1300, 742), (1, 650, 1291, 718)),
        'ball': ((0, 42, 1400, 74), (0.33, 456, 1341, 66), (0.54, 695, 1284, 58), (0.64, 820, 1086, 47), (0.82, 930, 974, 34), (1, 942, 964, 22)),
        'contact': 38, 'camera': (1.105, 0.7, 0.56),
    },
}


def poses(path):
    source = Image.open(path).convert('RGBA')
    width, height = source.width // 3, source.height // 2
    for row in range(2):
        for column in range(3):
            centre = source.crop((column * width, row * height, (column + 1) * width, (row + 1) * height))
            mask = centre.getchannel('A')
            bounds = mask.point(lambda opacity: 255 if opacity >= 140 else 0).getbbox()
            if bounds is None or min(bounds[2] - bounds[0], bounds[3] - bounds[1]) < 160:
                raise ValueError(f'No full generated player in {path} cell {row},{column}')
            margin = 4
            bx0, by0, bx1, by1 = bounds
            crop = (max(bx0 - margin, 0), max(by0 - margin, 0), min(bx1 + margin, width), min(by1 + margin, height))
            yield centre.crop(crop)


def track(keys, t):
    nxt = min(len(keys) - 1, bisect.bisect_right([item[0] for item in keys], t))
    a, b = keys[nxt - 1], keys[nxt]
    local = max(0, min(1, (t - a[0]) / (b[0] - a[0])))
    return tuple(left + local * (right - left) for left, right in zip(a[1:], b[1:]))


def paste_center(canvas, image, cx, cy):
    canvas.alpha_composite(image, (round(cx - image.width / 2), round(cy - image.height / 2)))


def draw_rain(layer, i):
    draw = ImageDraw.Draw(layer)
    for number in range(17):
        y = 230 + (177 * number + 13 * i) % 1190
        x = (241 * number - 5 * i) % 1080
        draw.line((x, y, x - 12, y + 23), fill=(*SILK, 17 + number % 4 * 3), width=2)


def draw_ball_trail(layer, keys, t, i, contact):
    draw = ImageDraw.Draw(layer)
    if i < contact:
        return
    for step in range(1, 9):
        a, b, d = track(keys, max(0, t - step * 0.014))
        radius = max(2, d * 0.065 - step / 7)
        draw.ellipse((a - radius, b - radius, a + radius, b + radius), fill=(*AMBER, 143 - step * 13))
    if contact <= i < contact + 6:
        bx, by, _ = track(keys, contact / (FRAMES - 1))
        length = 11 + (i - contact) * 5
        for ray in range(7):
            angle = math.tau * ray / 7
            dx, dy = math.cos(angle), math.sin(angle)
            draw.line((bx + dx * 33, by + dy * 33, bx + dx * (33 + length), by + dy * (33 + length)), fill=(*AMBER, 210 - (i - contact) * 26), width=4)


def background(plate, framing, t):
    base_zoom, x, y = framing
    zoom = base_zoom + 0.025 * t
    bw, bh = (round(dim * zoom) for dim in (W, H))
    view = plate.resize((bw, bh), Image.Resampling.BICUBIC)
    left, top = round((bw - W) * x), round((bh - H) * y)
    return view.crop((left, top, left + W, top + H)).convert('RGBA')


def animate(id_, save_png):
    settings = SHOTS[id_]
    cast = list(poses(ART / settings['sprite']))
    prop = Image.open(ART / 'ball-clean.png').convert('RGBA')
    prop = prop.crop(prop.getchannel('A').point(lambda alpha: 255 if alpha >= 120 else 0).getbbox())
    plate = ImageOps.fit(Image.open(ART / 'stadium-clean.png').convert('RGB'), (W,H), Image.Resampling.LANCZOS)
    ink_label = ImageFont.truetype(FONT, 32)
    frames_dir = ART / id_
    if save_png:
        frames_dir.mkdir(exist_ok=True)
    output = ART / f'{id_}.mp4'
    command = [
        'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-video_size', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for index in range(FRAMES):
            t = index / (FRAMES - 1)
            canvas = background(plate, settings['camera'], t)
            cx, cy, height = track(settings['actor'], t)
            cel = cast[bisect.bisect_right(settings['poses'], index) - 1]
            cel = cel.resize((round(cel.width * height / cel.height), round(height)), Image.Resampling.LANCZOS)
            shadow = Image.new('RGBA', (212, 55))
            ImageDraw.Draw(shadow).ellipse((8, 12, 204, 48), fill=(7, 21, 14, 110))
            paste_center(canvas, shadow, cx, cy)
            paste_center(canvas, cel, cx, cy - cel.height / 2)
            effects = Image.new('RGBA', canvas.size)
            draw_rain(effects, index)
            draw_ball_trail(effects, settings['ball'], t, index, settings['contact'])
            canvas.alpha_composite(effects)
            bx, by, size = track(settings['ball'], t)
            ball = prop.resize((round(size), round(size)), Image.Resampling.LANCZOS)
            ball = ball.rotate(-7 * index, resample=Image.Resampling.BICUBIC, expand=True)
            paste_center(canvas, ball, bx, by)
            draw = ImageDraw.Draw(canvas)
            draw.rounded_rectangle((76, 254, 367, 316), radius=7, fill=INK)
            draw.text((93, 283), 'AI ILLUSTRATION', font=ink_label, fill=SILK, anchor='lm')
            frame = canvas.convert('RGB')
            if save_png:
                frame.save(frames_dir / f'f{index + 1:04d}.png', compress_level=1)
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError(f'Could not encode {output}')
    print(f'{id_}: {FRAMES} frames, six poses, {output.name}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shot', choices=(*SHOTS, 'all'), default='all', nargs='?')
    parser.add_argument('--png', action='store_true', help='also retain a PNG for each 1080×1920 rendered frame')
    args = parser.parse_args()
    for shot in SHOTS if args.shot == 'all' else (args.shot,):
        animate(shot, args.png)


if __name__ == '__main__':
    main()
