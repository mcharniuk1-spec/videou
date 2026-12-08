#!/usr/bin/env python3
"""Edit El Tri's own native portrait pictures and render the original comic insert."""

from bisect import bisect_right
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
REFERENCE = runpy.run_path(str(PRODUCTION / '178' / 'render.py'))
DRAW, OPEN = REFERENCE['line'], REFERENCE['opened']
WHITE, GOLD = REFERENCE['WHITE'], REFERENCE['GOLD']
FPS, W, H = 24, 1080, 1920
LANCZOS = Image.Resampling.LANCZOS
SOURCE = HERE / 'media' / 'mexico-ceremony-1080.mp4'
MASTER = HERE / '142-ochoa-sixth-world-cup.mp4'
FRAMES = 774
ART_FIRST, ART_END = 407, 431
ART_BOX = (70, 1270, 580, 1690)

# First frames are rising source movements rather than freeze frames.
# Original team video is portrait 1080×1920, so the complete native rectangle is kept.
WINDOWS = (
    (43, 2.533333, 'Memo Ochoa salutes inside the training centre'),
    (70, 6.466667, 'Ochoa in profile outside the team building'),
    (108, 4.600000, 'Wide shot of the Mexico delegation in the training centre'),
    (149, 20.966667, 'Claudia Sheinbaum holds the flag'),
    (274, 53.866667, 'Ochoa receives the flag and lifts the pole'),
    (330, 60.800000, 'Ochoa turns and carries the flag away'),
    (355, 10.200000, 'Gilberto Mora walks out of the team building'),
    (434, 12.700000, 'El Tri players line up before the flag ceremony'),
    (501, 44.200000, 'The named squad stand together in the ceremonial line'),
    (563, 78.566667, 'The president greets the squad after handing over the flag'),
    (586, 87.733333, 'The president continues greeting players'),
    (658, 72.533333, 'Ochoa salutes the ceremonial guard'),
    (713, 65.433333, 'Ochoa is in front of the players as the ceremony continues'),
    (FRAMES, 89.400000, 'Ochoa and the team applaud in the final ceremony shot'),
)

CUES = (
    (.20, .79, 'OCHOA'), (1.00, 1.83, 'WORLD CUP'), (2.16, 2.95, 'THIS TEAMMATE'), (3.45, 4.29, 'BORN'),
    (4.82, 5.37, 'MEXICO'), (5.75, 6.66, 'MEMO OCHOA'), (6.81, 7.48, 'THE FLAG'),
    (7.98, 8.33, 'SIXTH', True), (8.35, 9.35, 'WORLD CUP SQUAD'), (9.67, 10.55, 'THE FIELD'),
    (11.43, 12.02, 'GERMANY'), (12.18, 13.74, '2006', True), (13.82, 14.77, 'GILBERTO MORA'),
    (14.95, 16.37, '2008', True), (17.35, 18.24, '17', True), (18.86, 20.19, 'WORLD CUP DEBUT'),
    (20.70, 21.35, 'CZECHIA'), (21.75, 22.11, 'SET UP'), (22.72, 23.88, 'SECOND GOAL'),
    (24.58, 25.02, 'OCHOA'), (25.36, 25.97, 'HIS TURN'), (26.39, 27.53, '78′', True),
    (27.68, 28.24, 'MEXICO'), (28.54, 30.23, '3–0', True),
)


def camera(source_in, count):
    cmd = ['ffmpeg', '-v', 'error', '-threads', '4', '-ss', str(source_in), '-i', str(SOURCE), '-an',
           '-vf', f'fps={FPS}', '-frames:v', str(count), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    with sp.Popen(cmd, stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw = archive.stdout.read(W * H * 3)
            if len(raw) != W * H * 3:
                raise RuntimeError(f'Source ended during camera shot at {source_in}s')
            yield Image.frombytes('RGB', (W, H), raw)
        assert archive.wait() == 0


def still(at, name):
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(at), '-i', str(SOURCE),
           '-frames:v', '1', '-q:v', '2', str(HERE / 'media' / name)]
    sp.run(cmd, check=True)
    return OPEN(HERE / 'media' / name)


def split_atlas():
    atlas = OPEN(HERE / 'art' / 'ochoa-atlas.png')
    atlas.crop((0, 0, 1024, 768)).save(HERE / 'art' / 'pitch-plate.png')
    rectangles = ((3, 909, 346, 1330), (363, 917, 655, 1332), (673, 907, 1024, 1330))
    sprites = []
    for key, rect in zip(('keeper-hand', 'keeper-release', 'flag-prop'), rectangles):
        rgba = np.asarray(atlas.crop(rect)).copy()
        red, green, blue = rgba[:, :, :3].astype(np.int16).transpose(2, 0, 1)
        screen = (blue - green >= 23) & (green - red >= 30) & (blue > 130)
        rgba[screen, 3] = 0
        sprite = Image.fromarray(rgba)
        sprite = sprite.crop(sprite.getbbox())
        sprite.save(HERE / 'art' / f'{key}.png')
        sprites.append(sprite)
    return sprites


def animation(index, sprites):
    t = (index - ART_FIRST) / (ART_END - ART_FIRST - 1)
    cel = Image.new('RGBA', (W, H))
    if t < .63:
        sprite = ImageOps.contain(sprites[int(t >= .34)], (300, 322), LANCZOS)
        cel.alpha_composite(sprite, (97 + round(125 * (1-(1-t)**3)), 1333 + round(29 * t)))
    if t > .26:
        prop = ImageOps.contain(sprites[2], (236, 280), LANCZOS)
        prop = prop.rotate(-19 + round(28 * t), resample=Image.Resampling.BICUBIC, expand=True)
        cel.alpha_composite(prop, (round(272 + 13*t), round(1350 - 57*t)))
    assert cel.getbbox() is not None
    x, y, x1, y1 = cel.getbbox()
    assert ART_BOX[0] <= x < x1 <= ART_BOX[2] and ART_BOX[1] <= y < y1 <= ART_BOX[3]
    cel.save(HERE / 'frames' / f'{index - ART_FIRST:03d}.png', compress_level=1)
    return cel


def poster():
    scale = 2
    canvas = ImageOps.fit(OPEN(HERE / 'art' / 'pitch-plate.png'), (W*scale, H*scale), LANCZOS)
    canvas = ImageEnhance.Brightness(canvas).enhance(.58)
    cover_ochoa = still(3.55, 'ochoa-ceremony.jpg').crop((128, 290, 995, 1320))
    cover_mora = still(10.633333, 'mora-ceremony.jpg').crop((395, 350, 1030, 1298))
    cover_flag = still(21.333333, 'sheinbaum-ceremony.jpg').crop((90, 385, 1010, 1480))
    draw = ImageDraw.Draw(canvas)
    for im, pos, size, centering in (
        (cover_ochoa, (52, 501), (591, 703), (.5, 0)),
        (cover_mora, (662, 501), (367, 430), (.45, 0)),
        (cover_flag, (662, 950), (367, 430), (.55, 0)),
    ):
        x,y = (n*scale for n in pos)
        width,height = (n*scale for n in size)
        draw.rectangle((x-5*scale,y-5*scale,x+width+4*scale,y+height+4*scale),fill=GOLD)
        canvas.paste(ImageOps.fit(im, (width,height), LANCZOS, centering=centering), (x,y))
    badge = OPEN(REFERENCE['BRAND']).resize((284*scale, 76*scale), LANCZOS)
    canvas.alpha_composite(badge, (57*scale, 97*scale))
    DRAW(draw, 55*scale, 263*scale, 'OCHOA MADE', 113*scale, WHITE, 959*scale, 10*scale, anchor='lm')
    DRAW(draw, 52*scale, 397*scale, 'SIX WORLD CUP SQUADS', 125*scale, GOLD, 970*scale, 10*scale, anchor='lm')
    DRAW(draw, 347*scale, 1262*scale, 'MEMO OCHOA', 56*scale, WHITE, 570*scale, 5*scale)
    DRAW(draw, 347*scale, 1363*scale, 'MORA WASN’T EVEN', 47*scale, WHITE, 578*scale, 4*scale)
    DRAW(draw, 347*scale, 1420*scale, 'BORN YET.', 47*scale, WHITE, 578*scale, 4*scale)
    DRAW(draw, 542*scale, 1550*scale, '2006 → 2026', 148*scale, GOLD, 958*scale, 8*scale)
    DRAW(draw, 542*scale, 1720*scale, 'MEXICO · 8 JUN 2026', 45*scale, WHITE, 956*scale, 4*scale, italic=False)
    out = canvas.convert('RGB')
    out.save(HERE / 'poster-4k.jpg', quality=94, subsampling=0)
    out.resize((W,H), LANCZOS).save(HERE / 'poster.jpg', quality=94, subsampling=0)


def main():
    sprites = split_atlas()
    silent = HERE / 'media' / 'edit-silent.mp4'
    starts = [c[0] for c in CUES]
    writer_cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pixel_format', 'rgb24',
                  '-video_size', '1080x1920', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
                  '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '5', str(silent)]
    edits, first = [], 0
    with sp.Popen(writer_cmd, stdin=sp.PIPE) as writer:
        for end, source_in, content in WINDOWS:
            for i, frame in enumerate(camera(source_in, end-first), first):
                if ART_FIRST <= i < ART_END:
                    cel = animation(i, sprites)
                    frame.paste(cel, (0, 0), cel)
                t = i / FPS
                j = bisect_right(starts, t) - 1
                if j >= 0:
                    a,b,word,*accent = CUES[j]
                    if a <= t < b:
                        DRAW(ImageDraw.Draw(frame), 540, 1020, word, 154 if accent else 129,
                             GOLD if accent else WHITE, 952, 12)
                writer.stdin.write(frame.tobytes())
            edits.append({'start_frame': first, 'end_frame': end, 'source_start_seconds': source_in,
                          'source_end_seconds': source_in + (end-first)/FPS, 'content': content})
            first = end
        writer.stdin.close()
        assert writer.wait() == 0 and first == FRAMES
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(HERE / 'media' / 'mix.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
            '-ac', '2', '-movflags', '+faststart', '-t', str(FRAMES/FPS), str(MASTER)], check=True)
    (HERE / 'edl.json').write_text(json.dumps({
        'fps': FPS, 'total_frames': FRAMES, 'source_rectangle': [0,0,W,H], 'clean_thumbnail_time': .416667,
        'source': str(SOURCE.relative_to(HERE)), 'camera_windows': edits, 'photo_overlays': [],
        'illustration_overlay': [ART_FIRST, ART_END], 'illustration_box': ART_BOX,
        'caption_zone_centre_y': 1020, 'caption_overlays': CUES,
    }, ensure_ascii=False, indent=2) + '\n')
    (HERE / '142-en-GB.srt').write_text((HERE / '142.srt').read_text().upper())
    poster()


if __name__ == '__main__':
    main()
