#!/usr/bin/env python3
"""Render the internal 040 cut with archive stills and the approved match facts."""

import bisect
from array import array
import json
import math
from functools import lru_cache
from pathlib import Path
from random import Random
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
MUSIC = HERE.parents[3] / 'video_build' / 'music'
W, H, FPS = 1080, 1920, 24
AMBER = (255, 195, 72)
WHITE = (247, 246, 232)
INK = (11, 24, 42)
BLACK = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def load(name):
    return json.loads((HERE / name).read_text())


def font(path, size):
    return ImageFont.truetype(path, size)


def letter(draw, xy, text, size, colour, *, anchor='lm', width=912):
    face = font(BLACK, size)
    while draw.textlength(text, font=face) > width and size > 22:
        size -= 2
        face = font(BLACK, size)
    draw.text(xy, text, font=face, fill=colour, anchor=anchor)


def allocate(plan, voice):
    shots = []
    edges = [round(row['start'] * FPS) for row in voice['beats']]
    edges.append(round((voice['seconds'] + 0.6) * FPS))
    for i, beat in enumerate(plan['beats']):
        start, end = edges[i:i+2]
        if i == 0:
            shots.append((start, start + 12, {'kind': 'poster', 'asset': plan['poster']}))
            start += 12
        weights = [shot.get('weight', 1) for shot in beat['shots']]
        stops = [start + round((end - start) * sum(weights[:n]) / sum(weights)) for n in range(len(weights) + 1)]
        for j, shot in enumerate(beat['shots']):
            a, b = stops[j:j+2]
            assert 0 < b - a <= round(3.5 * FPS), (i, j, b - a)
            shots.append((a, b, shot))
    return shots, edges[-1]


def flat_background():
    backdrop = Image.new('RGB', (W, H))
    draw = ImageDraw.Draw(backdrop)
    for y in range(H):
        mix = y / H
        draw.line((0, y, W, y), fill=(round(14 + 5 * mix), round(27 + 4 * mix), round(48 + 2 * mix)))
    return backdrop


@lru_cache(maxsize=10)
def photo_base(asset):
    im = ImageOps.exif_transpose(Image.open(HERE / asset)).convert('RGB')
    im.thumbnail((1200, 1450), Image.Resampling.LANCZOS)
    return im


def photo_frame(shot, elapsed, ordinal, backdrop):
    canvas = backdrop.copy()
    photo = photo_base(shot['asset'])
    wide = photo.width > photo.height
    box_w, box_h = (900, 815) if wide else (868, 828)
    scale = min(box_w / photo.width, box_h / photo.height) * (1.025 + elapsed * 0.04)
    image = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.Resampling.BICUBIC)
    x = (W - image.width) // 2 + round(((-1) ** ordinal) * (elapsed - .5) * 29)
    y = 365 + (838 - image.height) // 2
    canvas.paste(image, (x, y))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((x, y, x + image.width, y + image.height), outline=(222, 169, 80), width=3)
    draw.line((78, 333, 1001, 333), fill=(125, 103, 70), width=2)
    draw.text((78, 287), 'ABOUT FOOTBALL', fill=AMBER, font=font(BOLD, 29), anchor='lm')
    draw.text((1000, 287), '3 NOV 2026  /  CHAMPIONS LEAGUE', fill=WHITE, font=font(BOLD, 27), anchor='rm')
    draw.text((82, y + image.height + 36), shot['label'], fill=AMBER, font=font(BOLD, 28), anchor='lm')
    attribution = ' · '.join(shot['source'].split(' · ')[:2]).replace(' / www.arne-mueseler.com', '')
    draw.text((82, y + image.height + 69), attribution, fill=WHITE, font=font(BOLD, 23), anchor='lm')
    letter(draw, (82, 1361), shot['overlay'], 57, WHITE)
    return canvas


def illustration_frame(shot, elapsed):
    folder = (HERE / shot['asset']).with_suffix('')
    sequence = min(72, max(1, 1 + round(elapsed * 71)))
    with Image.open(folder / f'f{sequence:04d}.png') as frame:
        canvas = frame.convert('RGB')
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((76, 1319, 1004, 1400), fill=INK)
    letter(draw, (91, 1358), shot['overlay'], 54, WHITE)
    return canvas


def paint_captions(canvas, groups, starts, seconds):
    current = bisect.bisect_right(starts, seconds) - 1
    if current < 0 or seconds > groups[current][-1]['e'] + 0.16:
        return
    live = groups[current]
    words = [entry['w'].upper() for entry in live]
    draw = ImageDraw.Draw(canvas)
    face = font(BLACK, 62)
    while draw.textlength(' '.join(words), font=face) > 908:
        face = font(BLACK, face.size - 2)
    x = (W - draw.textlength(' '.join(words), font=face)) / 2
    active = bisect.bisect_right([entry['s'] for entry in live], seconds) - 1
    for index, word in enumerate(words):
        draw.text((x, 1517), word, font=face, fill=AMBER if index == active else WHITE,
                  anchor='lm', stroke_width=7, stroke_fill=(5, 10, 20))
        x += draw.textlength(f'{word} ', font=face)


def encode_picture(plan, shots, groups, silent):
    base = flat_background()
    poster = Image.open(HERE / plan['poster']).convert('RGB')
    starts = [group[0]['s'] for group in groups]
    command = [
        'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-video_size', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-an', '-c:v', 'libx264', '-threads', '3', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', str(silent),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for ordinal, (start, end, shot) in enumerate(shots):
            for i in range(start, end):
                elapsed = (i - start) / max(1, end - start - 1)
                if shot['kind'] == 'poster':
                    picture = poster
                elif shot['kind'] == 'animation':
                    picture = illustration_frame(shot, elapsed)
                else:
                    picture = photo_frame(shot, elapsed, ordinal, base)
                if shot['kind'] != 'poster':
                    paint_captions(picture, groups, starts, i / FPS)
                encoder.stdin.write(picture.tobytes())
            print(f'Shot {ordinal + 1:02}/{len(shots)}', flush=True)
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError('Picture did not encode')


def synth_effects(shots, duration):
    rate = 44100
    result = array('h', [0]) * round(duration * rate)
    contact = {'s01': 34, 's02': 32, 's03': 38}
    for start, end, shot in shots:
        if shot['kind'] != 'animation':
            continue
        at_contact = (start + (end - start) * contact[Path(shot['asset']).stem] / 71) / FPS
        at = max(0, round((at_contact - 0.12) * rate))
        random = Random(start)
        previous = 0.0
        for i in range(round(0.31 * rate)):
            seconds = i / rate
            previous += 0.14 * (random.uniform(-1, 1) - previous)
            whoosh = 0.045 * previous * math.sin(math.pi * min(1, seconds / 0.16)) ** 2
            impact_time = seconds - 0.12
            bass = 0 if impact_time < 0 else .085 * math.exp(-impact_time * 24) * math.sin(2 * math.pi * 73 * impact_time)
            if at + i < len(result):
                result[at + i] += round(32767 * (whoosh + bass))
    path = HERE / '.archive-effects.wav'
    with wave.open(str(path), 'wb') as sound:
        sound.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        sound.writeframes(result.tobytes())
    return path


def mix(silent, duration, shots):
    effects = synth_effects(shots, duration)
    proc = [
        'ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(HERE / 'voice-dry.wav'),
        '-stream_loop', '-1', '-i', str(MUSIC / 'bass140.mp3'), '-stream_loop', '-1', '-i', str(MUSIC / 'drums140.mp3'),
        '-i', str(effects),
        '-filter_complex', '[1:a]aformat=channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=2.8,volume=1.45,asplit=2[v][side];'
        '[2:a]aformat=channel_layouts=stereo,volume=.05[b];[3:a]aformat=channel_layouts=stereo,volume=.06[d];'
        '[b][d]amix=inputs=2:duration=longest:normalize=0[bed];'
        '[bed][side]sidechaincompress=threshold=0.03:ratio=5:attack=24:release=100[ducked];'
        '[4:a]aformat=channel_layouts=stereo[fx];'
        f'[v][ducked][fx]amix=inputs=3:duration=longest:normalize=0,atrim=duration={duration},'
        f'afade=t=out:st={duration-0.7}:d=0.7,loudnorm=I=-14:TP=-1.60:LRA=6,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
        str(HERE / '040-archive-proof.mp4'),
    ]
    try:
        subprocess.run(proc, check=True)
    finally:
        effects.unlink()


def main():
    plan, voice, words = load('render-plan.json'), load('voice-beat-timing.json'), load('voice-words.json')
    shots, total = allocate(plan, voice)
    workfile = HERE / '.archive-picture.mp4'
    encode_picture(plan, shots, words['groups'], workfile)
    mix(workfile, total / FPS, shots)
    workfile.unlink()
    counts = {
        k: sum(b - a for a, b, shot in shots if shot['kind'] == k)
        for k in ('photo', 'animation', 'poster')
    }
    ledger = {
        'total_frames': total, 'fps': FPS, 'authentic_archive_video_frames': 0, 'frames_by_kind': counts,
        'timeline': [{'first_frame': a, 'end_frame': b, **shot} for a, b, shot in shots],
        'release': 'internal archive-based full-length timing proof, no event footage cleared',
    }
    (HERE / '040-proof-edl.json').write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + '\n')
    print(f'{total/FPS:.3f}s · photo {counts["photo"]/total:.2%} · generated {counts["animation"]/total:.2%} · hybrid poster {counts["poster"]/total:.2%}', flush=True)


if __name__ == '__main__':
    main()
