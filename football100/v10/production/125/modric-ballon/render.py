"""Render the original club camera, UK narration, and compact Ballon d’Or edit."""

import json
from functools import lru_cache
from pathlib import Path
import math
import runpy
import subprocess as sp
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
CAMERA = ROOT / 'media/real-madrid-modric.mp4'
OUT = ROOT / 'export'
PUBLIC_TITLE = '10 YEARS OF MESSI OR RONALDO. THEN MODRIĆ WON.'
WIDTH, HEIGHT, FPS = 1080, 1920, 24
PANEL_WIDTH, PANEL_HEIGHT, PANEL_TOP = 1080, 608, 551
RATE = 44100
GOLD, CREAM = '#ffd053', '#fffdf1'
TYPESET = runpy.run_path(str(PRODUCTION / '163/render.py'))
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
EDL = ROOT / '125-edl.json'

CAPTIONS = [
    [('10 YEARS.', 2), ('10 BALLONS D’OR.', 3), ('ALL WON BY', 3), ('MESSI OR RONALDO.', 3)],
    [('THEN LUKA MODRIĆ', 3), ('FLEW TO PARIS.', 3), ('THE MIDFIELDER', 2), ('HAD WON', 2),
     ('THE CHAMPIONS LEAGUE', 3), ('WITH MADRID', 2), ('AND HELPED TAKE', 3), ('CROATIA', 1),
     ('TO ITS FIRST', 3), ('WORLD CUP FINAL.', 3)],
    [('FRANCE FOOTBALL', 2), ('PICKED MODRIĆ.', 2), ('RONALDO FINISHED 2ND.', 3), ('MESSI WAS 5TH.', 3)],
    [('THE NEXT DAY', 3), ('MODRIĆ BROUGHT', 2), ('THE TROPHY', 2), ('TO TRAINING.', 2),
     ('HIS TEAMMATES', 2), ('CROWDED IN', 2), ('FOR THE PICTURE.', 3)],
    [('ONE WINNER.', 2), ('A WHOLE TEAM', 3), ('IN THE FRAME.', 3)],
]


def load_plan():
    return json.loads((ROOT / 'picture-plan.json').read_text())


def read_frame(seconds):
    pixels = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str(seconds), '-i', str(CAMERA),
        '-frames:v', '1', '-vf', 'scale=1920:1080:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return Image.frombytes('RGB', (1920, 1080), pixels)


def crop(photo, pos, size):
    return ImageOps.fit(photo.crop(tuple(pos)), size, method=Image.Resampling.LANCZOS)


def make_cover(plan, scale):
    width, height = WIDTH * scale, HEIGHT * scale
    face_at, face_box = plan['face']
    group_at, group_box = plan['team']
    face = crop(read_frame(face_at), face_box, (width, 888 * scale))
    group = crop(read_frame(group_at), group_box, (936 * scale, 393 * scale))
    result = TYPESET['soft_background'](face, (width, height))
    fade = Image.new('L', face.size)
    grad = ImageDraw.Draw(fade)
    for y in range(face.height):
        grad.line((0, y, width, y), fill=min(255, max(0, round((face.height - y) * 255 / (185 * scale)))))
    result.paste(face, (0, 0), fade)
    result.paste('#ffcb58', (68 * scale, 1316 * scale, 1012 * scale, 1717 * scale))
    result.paste(group, (72 * scale, 1320 * scale))
    d = ImageDraw.Draw(result)
    title = TYPESET['title']
    title(d, '10 YEARS.', width // 2, 866 * scale, 183 * scale, GOLD, 990 * scale)
    title(d, 'MESSI OR RONALDO.', width // 2, 1031 * scale, 99 * scale, CREAM, 967 * scale)
    title(d, 'THEN MODRIĆ.', width // 2, 1184 * scale, 124 * scale, GOLD, 960 * scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336 * scale, 90 * scale), Image.Resampling.LANCZOS)
    result.paste(badge, (372 * scale, 1780 * scale), badge)
    return result


def formatted(seconds):
    ms = round(1000 * seconds)
    return f'{ms//3600000:02d}:{(ms//60000)%60:02d}:{(ms//1000)%60:02d},{ms%1000:03d}'


def assemble_captions(timing):
    result = []
    for beat, phrases in zip(timing['beats'], CAPTIONS, strict=True):
        words = beat['words']
        position = 0
        for phrase, count in phrases:
            tokens = words[position:position + count]
            assert len(tokens) == count
            first = max(0, tokens[0]['start'] - .045)
            end = tokens[-1]['end'] + .07
            result.append((first, end, phrase))
            position += count
        assert position == len(words)
    return [(start, min(end, result[i + 1][0]) if i + 1 < len(result) else end, phrase)
            for i, (start, end, phrase) in enumerate(result)]


def camera_rgb24(start, count, trim_subtitles=False):
    w, h = PANEL_WIDTH, PANEL_HEIGHT
    scaling = f'scale={w}:{h}:flags=lanczos'
    if trim_subtitles:
        scaling = f'crop=1920:896:0:0,scale={w}:504:flags=lanczos,pad={w}:{h}:0:0:color=0x141820'
    command = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(CAMERA), '-an',
        '-vf', f'fps=24,{scaling},format=rgb24', '-frames:v', str(count),
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    decoder = sp.Popen(command, stdout=sp.PIPE)
    stride = w * h * 3
    for _ in range(count):
        buf = decoder.stdout.read(stride)
        if len(buf) != stride:
            raise RuntimeError(f'Original camera ended early at source {start}.')
        yield Image.frombytes('RGB', (w, h), buf)
    decoder.stdout.close()
    if decoder.wait():
        raise RuntimeError(f'Original camera decode failed at source {start}.')


@lru_cache(maxsize=48)
def accent_frame(index, count):
    """Ten drawn tally strokes appear under the uninterrupted archive picture."""
    canvas = Image.new('RGBA', (425, 123))
    d = ImageDraw.Draw(canvas)
    progress = index / (count - 1)
    visible = min(10, math.floor(11 * progress) + 1)
    alpha = min(255, round(255 * min(1, (index + 1) / 3, (count - index) / 5)))
    for i in range(visible):
        x = i * 36 + 15
        y = 16 + (i % 3) * 4
        d.line((x, 97, x + 24, y), fill=(141, 77, 29, alpha), width=15)
        d.line((x + 2, 95, x + 24, y), fill=(255, 207, 87, alpha), width=9)
    if progress > .72:
        d.line((14, 63, 354, 28), fill=(255, 245, 180, alpha), width=5)
    return canvas


def render_picture(plan, cues, frames):
    make_cover(plan, 1).save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    make_cover(plan, 2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    title = TYPESET['title']
    accent_first, accent_end = 12, 49
    cuts = plan['cuts']
    assert cuts[0][0] == 0 and cuts[-1][0] < frames
    active = 0
    edits = []
    encoder = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{WIDTH}x{HEIGHT}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '18', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', str(ROOT / 'picture.mp4')], stdin=sp.PIPE)
    for (first, start, context, crop_text), (end, _, _, _) in zip(cuts, [*cuts[1:], [frames, 0, '', False]]):
        for n, panel in zip(range(first, end), camera_rgb24(start, end - first, crop_text), strict=True):
            frame = TYPESET['soft_background'](panel)
            frame.paste(panel, (0, PANEL_TOP))
            draw = ImageDraw.Draw(frame)
            if n < 52 or 498 <= n < 549:
                group = 'PARIS · 3 DEC 2018' if n < 52 else 'MADRID · 4 DEC 2018'
                title(draw, group, 524, 496, 46, max_width=900, stroke=5)
            while active + 1 < len(cues) and n / FPS >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            if cue_start <= n / FPS < cue_end:
                highlight = any(token in words for token in ('10', '2ND', '5TH', 'MODRIĆ', 'WINNER'))
                title(draw, words, 524, 1290, 127 if highlight else 108,
                      GOLD if highlight else CREAM, max_width=942)
            if accent_first <= n < accent_end:
                accent = accent_frame(n - accent_first, accent_end - accent_first)
                frame.paste(accent, (346, 1475), accent)
            encoder.stdin.write(frame.tobytes())
        edits.append(dict(first=first, end=end, camera=CAMERA.name, source_in=start,
            source_out=round(start + (end - first) / FPS, 6), context=context, subtitle_crop=crop_text))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encoding failed')
    EDL.write_text(json.dumps({'fps': FPS, 'frames': frames, 'shots': edits,
        'generated_overlay': dict(first=accent_first, end=accent_end, asset='original hand-drawn tally',
        region='below the preserved moving picture panel')}, indent=2) + '\n')


def make_mix(frames, cuts):
    length = frames / FPS
    score = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(125)
    t = np.arange(round(.5 * RATE)) / RATE
    notes = (61.735, 73.416, 82.407, 65.406)
    pulse_t = np.arange(round(.19 * RATE)) / RATE
    def place(at, waveform, left=1, right=1):
        i = round(at * RATE)
        size = min(len(waveform), len(score) - i)
        if size > 0:
            score[i:i+size, :] += waveform[:size, None] * np.array([left, right])
    for k, onset in enumerate(np.arange(.3, length, 60 / 109)):
        hz = notes[(k // 4) % len(notes)]
        bass = .032 * np.sin(2 * np.pi * hz * t) * (1 - np.exp(-50 * t)) * np.exp(-7 * t)
        kick = .051 * np.sin(2 * np.pi * (55 * t + 3 * (1 - np.exp(-34 * t)))) * np.exp(-13 * t)
        place(onset, bass + kick)
        hat = .01 * rng.normal(size=len(pulse_t)) * np.exp(-29 * pulse_t)
        place(onset + .275, hat, .75, 1.15)
    for onset in [cut[0]/FPS for cut in cuts[2::2]] + [.55, .86, 1.24, 1.65, 20.7, 26.75]:
        ping = .037 * (np.sin(2 * np.pi * 710 * pulse_t) + .27 * np.sin(2 * np.pi * 1130 * pulse_t))
        place(onset, ping * (1 - np.exp(-75 * pulse_t)) * np.exp(-16 * pulse_t), 1.04, .91)
    fade = round(.3 * RATE)
    score[-fade:] *= np.linspace(1, 0, fade)[:, None]
    stem = ROOT / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    destination = OUT / '125-modric-ballon.mp4'
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ROOT / 'picture.mp4'), '-i', str(ROOT / '125-voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={PUBLIC_TITLE}', str(destination)], check=True)


def main():
    plan = load_plan()
    timing = json.loads((ROOT / '125-voice-timing.json').read_text())
    frames = math.ceil(timing['duration'] * FPS)
    cues = assemble_captions(timing)
    (OUT / '125.srt').write_text('\n'.join(f'{i}\n{formatted(start)} --> {formatted(min(end, frames/FPS))}\n{words}\n'
        for i, (start, end, words) in enumerate(cues, 1)) + '\n')
    render_picture(plan, cues, frames)
    make_mix(frames, plan['cuts'])


if __name__ == '__main__':
    main()
