#!/usr/bin/env python3
"""Assemble the Télam supporter footage and exact-match photographs."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parent
REF = runpy.run_path(str(PRODUCTION / '178' / 'render.py'))
SOURCE = HERE / 'source-review' / 'telam-S0M6DieLD2M.mp4'
MASTER = HERE / '169-messi-iran-90-plus-1.mp4'
W, H, FPS = 1080, 1920, 24
CAMERA = (0, 542, 1080, 608)
END_FRAME = 768
PHOTO_RANGES = ((0, 30, 'messi-match-warm.jpg'), (512, 528, 'messi-celebration.jpg'))
ART_FIRST, ART_END = 453, 477
WINDOWS = (
    (64, 4.67, 'Opening celebration close-up'),
    (119, 8.85, 'Supporters in both colours'),
    (174, 25.90, 'Messi’s name on a flag'),
    (228, 29.30, 'People walking alongside the stadium'),
    (291, 13.10, 'Group waves at the camera'),
    (351, 79.70, 'A supporter drops to his knees'),
    (409, 23.30, 'Flags and face paint'),
    (459, 45.55, 'Chaco sign and supporters'),
    (512, 125.00, 'Wider festival gathering'),
    (567, 128.30, 'Crowd close-up'),
    (633, 131.60, 'Flags over the crowd'),
    (705, 115.50, 'Supporters in front of the Mineirão exterior'),
    (END_FRAME, 119.70, 'Post-match crowd with original atmospheric sound'),
)
DRAW = REF['line']
WHITE, GOLD = REF['WHITE'], REF['GOLD']
LANCZOS = Image.Resampling.LANCZOS


def camera(source_in, count):
    x, y, width, height = CAMERA
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', str(source_in), '-i', str(SOURCE),
           '-an', '-vf', f'fps={FPS},scale={width}:{height}:flags=lanczos', '-frames:v', str(count),
           '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    with sp.Popen(cmd, stdout=sp.PIPE) as archive:
        background = None
        for _ in range(count):
            raw = archive.stdout.read(width * height * 3)
            assert len(raw) == width * height * 3, source_in
            native = Image.frombytes('RGB', (width, height), raw)
            if background is None:
                background = REF['backdrop'](native)
            canvas = background.copy()
            canvas.paste(native, (x, y))
            yield canvas
        assert archive.wait() == 0


def cards():
    opener = ImageOps.contain(REF['opened'](HERE / 'media' / PHOTO_RANGES[0][2]), (347, 435), LANCZOS)
    celebration = ImageOps.contain(REF['opened'](HERE / 'media' / PHOTO_RANGES[1][2]), (581, 340), LANCZOS)
    return opener, celebration


def popouts(frame, index, opener, celebration, sprite):
    if index < PHOTO_RANGES[0][1]:
        frame.paste(opener, (91, 62), opener)
        draw = ImageDraw.Draw(frame)
        DRAW(draw, 686, 206, 'MESSI', 119, WHITE, 560, stroke=10)
        DRAW(draw, 686, 334, '90+1′', 154, GOLD, 560, stroke=11)
    if PHOTO_RANGES[1][0] <= index < PHOTO_RANGES[1][1]:
        frame.paste(celebration, (W // 2 - celebration.width // 2, 133), celebration)
    if ART_FIRST <= index < ART_END:
        cel = Image.new('RGBA', (W, H))
        progress = (index - ART_FIRST) / (ART_END - ART_FIRST - 1)
        ease = 1 - (1 - progress) ** 2
        cel.alpha_composite(sprite, (round(220 + 242 * ease), round(1500 - 282 * ease)))
        cel.save(HERE / 'frames' / 'curve' / f'{index - ART_FIRST:03d}.png', compress_level=1)
        frame.paste(cel, (0, 0), cel)


def word_cues(timing):
    prominent = {
        'iran', 'almost', 'stole', 'messi', 'gap', 'scoreless', 'through', 'sergio', 'romero', 'saved',
        'first', 'space', 'outside', 'box', 'left', 'far', 'stoppage', 'argentina', 'one-nil', 'fans', 'stadium',
    }
    cues = []
    for beat in timing['beats']:
        words = beat['words']
        for i, current in enumerate(words):
            key = current['word'].strip(' ,.!?').lower()
            show, stop, emphasis = key.upper(), current['end'], False
            if key == 'ninety':
                show, stop, emphasis = '90 MINUTES', words[i + 1]['end'], True
            elif key in ('left', 'far'):
                show, stop = ('LEFT FOOT' if key == 'left' else 'FAR CORNER'), words[i + 1]['end']
            elif key == 'stoppage':
                show, stop, emphasis = '90+1′', words[i + 1]['end'], True
            elif key == 'one-nil':
                show, emphasis = '1–0', True
            elif key not in prominent:
                continue
            start = current['start']
            cues.append((start, max(start + .18, stop), show, emphasis))
    return cues


def poster():
    scale = 2
    canvas = ImageOps.fit(REF['opened'](HERE / 'art' / 'stadium-plate.png'), (W*scale, H*scale), LANCZOS)
    canvas = ImageEnhance.Brightness(canvas).enhance(.66)
    opener = REF['opened'](HERE / 'media' / PHOTO_RANGES[0][2]).resize((586*scale, 910*scale), LANCZOS)
    keeper = ImageOps.contain(REF['opened'](HERE / 'media' / 'haghighi-match.jpg'), (504*scale, 440*scale), LANCZOS)
    canvas.paste(opener, (64*scale, 475*scale), opener)
    canvas.paste(keeper, ((W-63)*scale-keeper.width, 764*scale), keeper)
    badge = REF['opened'](REF['BRAND']).resize((284*scale, 76*scale), LANCZOS)
    canvas.paste(badge, (69*scale, 100*scale), badge)
    d = ImageDraw.Draw(canvas)
    DRAW(d, 64*scale, 247*scale, 'IRAN ALMOST', 112*scale, WHITE, 952*scale, 10*scale, anchor='lm')
    DRAW(d, 64*scale, 377*scale, 'HELD MESSI.', 126*scale, WHITE, 952*scale, 10*scale, anchor='lm')
    DRAW(d, 802*scale, 1158*scale, 'ALIREZA HAGHIGHI', 31*scale, WHITE, 408*scale, 3*scale, italic=False)
    DRAW(d, 540*scale, 1500*scale, '90+1′', 215*scale, GOLD, 977*scale, 12*scale)
    DRAW(d, 540*scale, 1689*scale, 'ARGENTINA 1–0 IRAN', 75*scale, WHITE, 958*scale, 6*scale)
    DRAW(d, 540*scale, 1802*scale, '21 JUN 2014 · FIFA WORLD CUP', 38*scale, WHITE, 958*scale, 4*scale, italic=False)
    canvas = canvas.convert('RGB')
    canvas.save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    canvas.resize((W,H), LANCZOS).save(HERE / 'poster.jpg', quality=94, subsampling=0)


def main():
    timing = json.loads((HERE / '169-voice-timing.json').read_text())
    cues = word_cues(timing)
    stamps = [cue[0] for cue in cues]
    opener, celebration = cards()
    raw_sprite = REF['opened'](HERE / 'art' / 'curve-sprite.png')
    sprite = ImageOps.contain(raw_sprite.crop(raw_sprite.getbbox()), (288, 238), LANCZOS)
    (HERE / 'frames' / 'curve').mkdir(parents=True, exist_ok=True)
    silent = HERE / 'video-silent.mp4'
    writer_cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pixel_format', 'rgb24',
                  '-video_size', '1080x1920', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-crf', '18',
                  '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '5', str(silent)]
    edits = []
    first = 0
    with sp.Popen(writer_cmd, stdin=sp.PIPE) as writer:
        for end, source_in, content in WINDOWS:
            for i, frame in enumerate(camera(source_in, end-first), first):
                popouts(frame, i, opener, celebration, sprite)
                t = i / FPS
                j = bisect_right(stamps, t) - 1
                if j >= 0:
                    a, b, text, emphasis = cues[j]
                    if a <= t < b and i >= 30:
                        DRAW(ImageDraw.Draw(frame), 540, 1024, text, 149 if emphasis else 128,
                             GOLD if emphasis else WHITE, 956, 12)
                writer.stdin.write(frame.tobytes())
            edits.append({'start_frame': first, 'end_frame': end, 'source_start_seconds': source_in,
                          'source_end_seconds': source_in+(end-first)/FPS, 'content': content})
            first = end
        writer.stdin.close()
        assert writer.wait() == 0 and first == END_FRAME

    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(HERE / '169-mix.wav'),
           '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
           '-ac', '2', '-movflags', '+faststart', '-t', '32', str(MASTER)]
    sp.run(cmd, check=True)
    (HERE / 'edl.json').write_text(json.dumps({
        'fps': FPS, 'total_frames': END_FRAME, 'source_rectangle': CAMERA, 'clean_thumbnail_time': .416667,
        'source': str(SOURCE.relative_to(HERE)), 'camera_windows': edits, 'photo_overlays': PHOTO_RANGES,
        'illustration_overlay': (ART_FIRST, ART_END), 'caption_zone_centre_y': 1024,
    }, ensure_ascii=False, indent=2) + '\n')
    srt = (HERE / '169.srt').read_text().upper()
    (HERE / '169-en-GB.srt').write_text(srt)
    poster()


if __name__ == '__main__':
    main()
